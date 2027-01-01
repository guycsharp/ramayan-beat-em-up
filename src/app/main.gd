## Moves between the menus and the levels of the campaign, and reloads the config files.
extends Node3D

const CONFIG_FOLDER := "res://config"
## A finger that was still fighting when the level ended must not wipe away the last words.
const TAPS_WAIT_SECONDS := 1.2
## Heard while the volume of the voices is changed.
const VOICE_SAMPLE := &"cutscenes.ring_for_sita.line_1"

var _catalog: DefinitionCatalog
var _menus: GameMenus
var _progress := SavedProgress.new()
var _overlay := MessageOverlay.new()
var _sounds := SoundPlayer.new()
var _languages := Languages.new()
var _vibration := Vibration.new(Input.vibrate_handheld)
## The menu or the level that is on the screen now.
var _screen: Node
## Shown over a paused level. Null while nothing is paused.
var _pause_menu: MenuPage
## Where the menu key leads from the page that is shown. Empty for the start menu.
var _back := Callable()
## Empty until the player has chosen one in the start menu.
var _mode: GameMode
var _level_index := 0
## Those of the config files, without the changes of the player.
var _first_keys: Dictionary[StringName, PackedStringArray] = {}
var _first_buttons: Dictionary[StringName, PackedStringArray] = {}
## Whether the hero has fallen since the level was begun.
var _has_fallen := false
## What the confirm key does while a finished level waits for it.
var _next_step := Callable()
## Until this time a tap does not count for the next step.
var _taps_from_msec := 0


func _ready() -> void:
	# Keeps listening while a level is paused.
	process_mode = Node.PROCESS_MODE_ALWAYS
	_progress.load_from_disk()
	add_child(_overlay)
	add_child(_sounds)
	_sounds.set_music_volume(_progress.music_volume)
	_sounds.set_effects_volume(_progress.effects_volume)
	_vibration.is_on = _progress.vibrates
	_sounds.set_voice_volume(_progress.voice_volume)
	ScreenText.is_large = _progress.has_large_text
	_load_config()
	Input.joy_connection_changed.connect(_show_hint.unbind(2))


## What a phone tells the game: its back button, and that the player has gone to another app.
## Deferred, because no node can be added while a notification is going round.
func _notification(what: int) -> void:
	if what == NOTIFICATION_WM_GO_BACK_REQUEST:
		_on_back_button.call_deferred()
	elif what == NOTIFICATION_APPLICATION_PAUSED and _screen is LevelSession:
		_pause.call_deferred()


func _on_back_button() -> void:
	if _is_at_start_menu():
		get_tree().quit()
	else:
		_go_back()


## A tap counts when the finger lifts, so that it cannot also press a button of the next menu.
func _unhandled_input(event: InputEvent) -> void:
	if (event is InputEventScreenTouch and not event.is_pressed() and _next_step.is_valid()
			and Time.get_ticks_msec() >= _taps_from_msec):
		_next_step.call()
	elif OS.is_debug_build() and event is InputEventKey and event.is_pressed() \
			and (event as InputEventKey).keycode == KEY_F5:
		_load_config()
	elif _catalog == null:
		return
	elif event.is_action_pressed(&"menu"):
		_go_back()
	elif _next_step.is_valid() and event.is_action_pressed(&"confirm"):
		_next_step.call()


## Also used to reload, so that an edited file can be tried without a restart.
func _load_config() -> void:
	var result := ConfigRepository.new(CONFIG_FOLDER, ControllerTypes.settings()).load_all()
	if not result.is_ok():
		for error in result.errors:
			printerr(error)
		_overlay.show_problems(result.errors)
		return
	_catalog = result.catalog
	_languages.use(_catalog.languages)
	_languages.speak(_progress.language if _languages.has(_progress.language)
		else _languages.of_device())
	if _catalog.balance.difficulty.has(_progress.difficulty):
		_catalog.game.difficulty = _progress.difficulty
	_sounds.use(_catalog.sounds)
	_menus = GameMenus.new(_catalog, _progress)
	GraphicsSettings.apply(_catalog.graphics, get_viewport())
	_catalog.touch_layout.changes = _progress.touch
	_first_keys = _catalog.controls.duplicate()
	_first_buttons = _catalog.gamepad.duplicate()
	KeyChanges.restore(_catalog.controls, _progress.keys)
	KeyChanges.restore(_catalog.gamepad, _progress.buttons)
	_apply_keys()
	_level_index = mini(_level_index, _catalog.campaign.size() - 1)
	if _mode != null:
		_open_level()
	elif _languages.has(_progress.language):
		_show_start_menu()
	else:
		_show_languages(_show_menu, _show_start_menu)


func _show_hint() -> void:
	if _catalog == null:
		return
	_overlay.show_controls(_catalog, OS.is_debug_build())


func _show_start_menu(focus := &"") -> void:
	_mode = null
	_back = Callable()
	var menu := _menus.start(focus)
	menu.chosen.connect(_on_start_choice)
	_show_menu(menu)


func _on_start_choice(choice: StringName) -> void:
	match choice:
		GameMenus.CONTINUE:
			if _progress.was_free_play:
				_start_free_play(_progress.free_level, _progress.free_hero)
			else:
				_start_story(_progress.story_level)
		GameMenus.STORY:
			if _catalog.campaign.has(_progress.story_level):
				_show_mode_menu(_menus.story(), choice)
			else:
				_start_story(_catalog.campaign[0])
		GameMenus.FREE_PLAY:
			if _catalog.campaign.has(_progress.free_level):
				_show_mode_menu(_menus.free_play(), choice)
			else:
				_show_level_menu()
		GameMenus.SETTINGS:
			_show_settings(_show_menu, _show_start_menu.bind(choice))
		GameMenus.QUIT:
			get_tree().quit()


## Asks whether to go on or to begin somewhere else. mode is the line of the start menu it is for.
func _show_mode_menu(menu: ChoiceMenu, mode: StringName) -> void:
	_back = _show_start_menu.bind(mode)
	menu.chosen.connect(_on_mode_choice.bind(mode))
	_show_menu(menu)


func _on_mode_choice(choice: StringName, mode: StringName) -> void:
	match choice:
		GameMenus.CONTINUE:
			if mode == GameMenus.STORY:
				_start_story(_progress.story_level)
			else:
				_start_free_play(_progress.free_level, _progress.free_hero)
		GameMenus.FROM_THE_START:
			_start_story(_catalog.campaign[0])
		GameMenus.CHOOSE_LEVEL:
			_show_level_menu()
		GameMenus.BACK:
			_show_start_menu(mode)


func _start_story(level: StringName) -> void:
	_mode = StoryMode.new()
	_level_index = _catalog.campaign.find(level)
	_open_level()


## Asks for a hero first, unless one is given.
func _start_free_play(level: StringName, hero := &"") -> void:
	var mode := FreePlayMode.new()
	if _catalog.game.heroes.has(hero):
		mode.choose(hero)
	_mode = mode
	_level_index = _catalog.campaign.find(level)
	_open_level()


func _show_level_menu() -> void:
	var menu := _menus.levels()
	menu.chosen.connect(_start_free_play)
	_back = _show_start_menu.bind(GameMenus.FREE_PLAY)
	_show_menu(menu)


## show is how a page gets on the screen, which differs between the start menu and a paused level.
func _show_settings(show: Callable, back: Callable, focus := &"") -> void:
	var menu := _menus.settings(focus)
	var leave := func() -> void:
		_progress.save()
		back.call()
	menu.chosen.connect(func(choice: StringName) -> void:
		if choice == SettingsMenu.DIFFICULTY:
			_change_difficulty()
			menu.show_difficulty(_catalog.game.difficulty)
		elif choice == SettingsMenu.LANGUAGE:
			_show_languages(show, _show_settings.bind(show, back, SettingsMenu.LANGUAGE))
		elif choice == SettingsMenu.SOUND:
			_show_sound(show, _show_settings.bind(show, back, SettingsMenu.SOUND))
		elif choice == SettingsMenu.COMFORT:
			_show_comfort(show, _show_settings.bind(show, back, SettingsMenu.COMFORT))
		elif choice == SettingsMenu.CONTROLS:
			_show_controls(show, _show_settings.bind(show, back, SettingsMenu.CONTROLS))
		else:
			leave.call())
	_back = leave
	show.call(menu)


## Shakes once when it is turned on, so that the player feels what it is.
func _change_vibration() -> void:
	_progress.vibrates = not _progress.vibrates
	_vibration.is_on = _progress.vibrates
	_vibration.play(_catalog.touch_layout.shake_milliseconds)


## The first page of a new player, and later reached from the settings.
func _show_languages(show: Callable, back: Callable) -> void:
	var menu := _menus.languages()
	menu.chosen.connect(func(language: StringName) -> void:
		_progress.language = language
		_progress.save()
		_languages.speak(language)
		_show_hint()
		back.call())
	_back = back
	show.call(menu)


func _show_controls(show: Callable, back: Callable) -> void:
	var page := _menus.controls()
	page.chosen.connect(func(choice: StringName) -> void:
		if choice == ControlsPage.CHANGE:
			var change := _show_touch if TouchControls.are_needed() else _show_keys
			change.call(show, _show_controls.bind(show, back))
		else:
			back.call())
	_back = back
	show.call(page)


func _show_touch(show: Callable, back: Callable) -> void:
	var menu := _menus.touch()
	(menu as TouchMenu).changed.connect(_progress.save)
	_back = back
	show.call(menu)


func _show_keys(show: Callable, back: Callable) -> void:
	var menu := _menus.keys()
	menu.pressed.connect(func(action: StringName, event: InputEvent) -> void:
		var controls := _catalog.controls if event is InputEventKey else _catalog.gamepad
		if KeyChanges.change(controls, action, InputBindings.name_of(event)):
			_keep_keys())
	menu.chosen.connect(func(choice: StringName) -> void:
		if choice == KeysMenu.BACK:
			back.call()
		elif choice == KeysMenu.RESET:
			_catalog.controls.assign(_first_keys)
			_catalog.gamepad.assign(_first_buttons)
			_keep_keys()
			menu.show_keys())
	_back = back
	show.call(menu)


func _keep_keys() -> void:
	_progress.keys = _catalog.controls.duplicate()
	_progress.buttons = _catalog.gamepad.duplicate()
	_progress.save()
	_apply_keys()


func _apply_keys() -> void:
	InputBindings.apply(_catalog.controls, _catalog.gamepad)
	_show_hint()


func _show_sound(show: Callable, back: Callable) -> void:
	var menu := _menus.sound()
	menu.music_changed.connect(func(share: float) -> void:
		_progress.music_volume = share
		_sounds.set_music_volume(share))
	menu.effects_changed.connect(func(share: float) -> void:
		_progress.effects_volume = share
		_sounds.set_effects_volume(share)
		_sounds.play(SoundDefinition.hit_with(&"blade")))
	menu.voices_changed.connect(func(share: float) -> void:
		_progress.voice_volume = share
		_sounds.set_voice_volume(share)
		_sounds.speak(VOICE_SAMPLE))
	var leave := func() -> void:
		_progress.save()
		back.call()
	menu.chosen.connect(func(_choice: StringName) -> void: leave.call())
	_back = leave
	show.call(menu)


func _show_comfort(show: Callable, back: Callable) -> void:
	var menu := _menus.comfort()
	menu.chosen.connect(func(choice: StringName) -> void:
		if choice == ComfortMenu.BACK:
			back.call()
			return
		if choice == ComfortMenu.SHAKING:
			_progress.shakes = not _progress.shakes
		elif choice == ComfortMenu.LARGE_TEXT:
			_progress.has_large_text = not _progress.has_large_text
		elif choice == ComfortMenu.VIBRATION:
			_change_vibration()
		_progress.save()
		_apply_comfort()
		menu.show_choices(_progress))
	_back = back
	show.call(menu)


func _apply_comfort() -> void:
	ScreenText.is_large = _progress.has_large_text
	ScreenText.refresh(self)
	if _screen is LevelSession:
		(_screen as LevelSession).let_camera_shake(_progress.shakes)


func _change_difficulty() -> void:
	var names := _catalog.balance.difficulty.keys()
	var next := (names.find(_catalog.game.difficulty) + 1) % names.size()
	_catalog.game.difficulty = names[next]
	_progress.difficulty = names[next]


## Starts the level, after the player has chosen a hero where the mode asks for one.
func _open_level() -> void:
	_progress.was_free_play = not _mode.is_story()
	if _mode.is_story():
		_progress.story_level = _level().id
	else:
		_progress.free_level = _level().id
	_progress.save()
	if _mode.asks_for_hero():
		_show_hero_menu(_show_level_menu)
	else:
		_start_level()


## Only in free play. fights_won is how far the level has been played already.
func _show_hero_menu(back: Callable, fights_won := 0) -> void:
	var menu := _menus.heroes(_level())
	menu.chosen.connect(func(hero: StringName) -> void:
		(_mode as FreePlayMode).choose(hero)
		_progress.free_hero = hero
		_progress.save()
		_start_level(fights_won))
	_back = back
	_show_menu(menu)
	menu.highlighted.connect((_screen as MenuScreen).show_hero)


## fights_won is how far the hero came in an earlier try.
func _start_level(fights_won := 0) -> void:
	_has_fallen = _has_fallen and fights_won > 0
	var hero := _mode.hero_for(_level())
	var session := LevelSession.new(_catalog, _level(), hero, _sounds, fights_won,
		_level_index == 0 and not _progress.has_practised)
	session.practised.connect(func() -> void:
		_progress.has_practised = true
		_progress.save())
	session.let_camera_shake(_progress.shakes)
	session.pause_wanted.connect(_pause)
	session.felt.connect(_vibration.play)
	session.won.connect(_on_won.bind(session))
	session.lost.connect(_on_lost.bind(session, hero))
	_show(session)


func _on_won(session: LevelSession) -> void:
	_let_taps_wait()
	var finished := _level()
	var stars := LevelStars.earned(
		_has_fallen, session.health_share(), _catalog.balance.star_health_share)
	_progress.keep_stars(finished.id, stars)
	_progress.save()
	if _level_index < _catalog.campaign.size() - 1:
		_level_index += 1
		_next_step = _open_level
	elif _mode.is_story():
		_next_step = _show_ending
	else:
		_next_step = _show_start_menu
	_sounds.play(SoundDefinition.VICTORY)
	session.announce(finished.victory, "%s\n%s" % [
		finished.outro, _how_to_confirm(&"fight.tap_to_go_on", &"fight.key_to_go_on")])
	session.show_stars(stars)


func _let_taps_wait() -> void:
	_taps_from_msec = Time.get_ticks_msec() + roundi(TAPS_WAIT_SECONDS * 1000.0)


func _on_lost(session: LevelSession, hero: StringName) -> void:
	_let_taps_wait()
	_has_fallen = true
	var fights_won := session.fights_won()
	_next_step = _start_level.bind(fights_won)
	if not _mode.is_story():
		_next_step = _show_hero_menu.bind(_next_step, fights_won)
	_sounds.play(SoundDefinition.FALLEN)
	var how := _how_to_confirm(&"fight.tap_to_try_again", &"fight.key_to_try_again")
	if fights_won > 0:
		how = "%s\n%s" % [Texts.of(&"fight.from_here"), how]
	session.announce(
		Texts.of(&"fight.fallen", {"name": _catalog.characters[hero].display_name}), how)


func _show_ending() -> void:
	_progress.story_level = &""
	_progress.save()
	var ending := _catalog.game.ending
	var menu := _menus.ending()
	menu.chosen.connect(func(_choice: StringName) -> void: _show_start_menu())
	var screen := MenuScreen.new(_catalog, _catalog.levels[ending.level])
	screen.gather(ending.heroes)
	_let_be_heard(menu)
	screen.show_page(menu)
	_sounds.play_music(_catalog.sounds.menu_music)
	_show(screen)
	_back = _show_start_menu


## From a level to its pause menu and back, and from any other page to the one before it.
func _go_back() -> void:
	if _screen is LevelSession and not _next_step.is_valid():
		if _pause_menu == null:
			_pause()
		elif _back.is_valid():
			_back.call()
		else:
			_resume()
	elif _back.is_valid():
		var back := _back
		_back = Callable()
		back.call()
	else:
		_show_start_menu()


func _is_at_start_menu() -> bool:
	return _catalog == null or (_screen is MenuScreen and not _back.is_valid())


func _pause() -> void:
	if _pause_menu != null or _next_step.is_valid():
		return
	get_tree().paused = true
	_show_pause_menu()


func _show_pause_menu() -> void:
	_back = Callable()
	var menu := _menus.pause(not _mode.is_story())
	menu.chosen.connect(_on_pause_choice)
	_show_over_level(menu)


func _on_pause_choice(choice: StringName, is_sure := false) -> void:
	var fights_won := (_screen as LevelSession).fights_won()
	if choice == GameMenus.SETTINGS:
		_show_settings(_show_over_level, _show_pause_menu)
		return
	if choice in [GameMenus.RESTART, GameMenus.LEAVE] and fights_won > 0 and not is_sure:
		_ask_whether_sure(choice)
		return
	_resume()
	if choice == GameMenus.RESTART:
		_start_level()
	elif choice == GameMenus.CHANGE_HERO:
		_show_hero_menu(_start_level.bind(fights_won), fights_won)
	elif choice == GameMenus.LEAVE:
		_show_start_menu()


func _ask_whether_sure(choice: StringName) -> void:
	var menu := _menus.question(choice)
	menu.chosen.connect(func(answer: StringName) -> void:
		if answer == choice:
			_on_pause_choice(choice, true)
		else:
			_show_pause_menu())
	_back = _show_pause_menu
	_show_over_level(menu)


func _show_over_level(page: MenuPage) -> void:
	if _pause_menu != null:
		_pause_menu.queue_free()
	_pause_menu = page
	_let_be_heard(page)
	add_child(page)


func _resume() -> void:
	get_tree().paused = false
	_back = Callable()
	if _pause_menu != null:
		_pause_menu.queue_free()
		_pause_menu = null


## Turns the page where a menu is on the screen already, so that its scenery stays.
func _show_menu(page: MenuPage) -> void:
	_sounds.play_music(_catalog.sounds.menu_music)
	_let_be_heard(page)
	page.left.connect(_go_back)
	# The warrior is chosen in the place where the level is played.
	var place := _level() if page is HeroMenu else _catalog.levels[_catalog.game.menu_level]
	if _screen is MenuScreen and (_screen as MenuScreen).shows(place):
		(_screen as MenuScreen).show_page(page)
		return
	var back := _back
	var screen := MenuScreen.new(_catalog, place)
	screen.show_page(page)
	_show(screen)
	_back = back


func _let_be_heard(page: MenuPage) -> void:
	page.moved.connect(_sounds.play.bind(SoundDefinition.MENU_MOVE))
	page.chosen.connect(_sounds.play.bind(SoundDefinition.MENU_CHOOSE).unbind(1))


## Replaces what is on the screen. The old screen may be the one that asked for this, so it is
## removed at the end of the frame.
func _show(screen: Node) -> void:
	_resume()
	_next_step = Callable()
	if _screen != null:
		remove_child(_screen)
		_screen.queue_free()
	_screen = screen
	screen.process_mode = Node.PROCESS_MODE_PAUSABLE
	add_child(screen)


func _level() -> LevelDefinition:
	return _catalog.levels[_catalog.campaign[_level_index]]


func _how_to_confirm(by_touch: StringName, by_key: StringName) -> String:
	if TouchControls.are_needed():
		return Texts.of(by_touch)
	return Texts.of(by_key, {"keys": ControlNames.of_action(_catalog, &"confirm")})
