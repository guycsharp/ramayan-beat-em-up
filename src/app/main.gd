## Moves between the menus and the levels of the campaign, and reloads the config files.
extends Node3D

const CONFIG_FOLDER := "res://config"

var _catalog: DefinitionCatalog
var _menus: GameMenus
var _progress := SavedProgress.new()
var _overlay := MessageOverlay.new()
var _sounds := SoundPlayer.new()
## The menu or the level that is on the screen now.
var _screen: Node
## Shown over a paused level. Null while nothing is paused.
var _pause_menu: ChoiceMenu
## Empty until the player has chosen one in the start menu.
var _mode: GameMode
var _level_index := 0
## What the confirm key does while a finished level waits for it.
var _next_step := Callable()


func _ready() -> void:
	# Keeps listening while a level is paused.
	process_mode = Node.PROCESS_MODE_ALWAYS
	_progress.load_from_disk()
	add_child(_overlay)
	add_child(_sounds)
	_sounds.turn(_progress.is_sound_on)
	_load_config()


## A tap counts when the finger lifts, so that it cannot also press a button of the next menu.
func _unhandled_input(event: InputEvent) -> void:
	if event is InputEventScreenTouch and not event.is_pressed() and _next_step.is_valid():
		_next_step.call()


func _unhandled_key_input(event: InputEvent) -> void:
	var key := event as InputEventKey
	if not key.pressed or key.echo:
		return
	if OS.is_debug_build() and key.keycode == KEY_F5:
		_load_config()
	elif _catalog == null:
		return
	elif key.is_action(&"menu"):
		_go_back()
	elif _next_step.is_valid() and key.is_action(&"confirm"):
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
	if _catalog.balance.difficulty.has(_progress.difficulty):
		_catalog.game.difficulty = _progress.difficulty
	_sounds.use(_catalog.sounds)
	_menus = GameMenus.new(_catalog, _progress)
	InputBindings.apply(_catalog.controls)
	_overlay.show_controls(_catalog.controls, OS.is_debug_build())
	_level_index = mini(_level_index, _catalog.campaign.size() - 1)
	if _mode == null:
		_show_start_menu()
	else:
		_open_level()


func _show_start_menu(focus := &"") -> void:
	_mode = null
	_level_index = 0
	var menu := _menus.start(focus)
	menu.chosen.connect(_on_start_choice)
	_show_menu(MenuScreen.new(_catalog, _level(), menu), menu)


func _on_start_choice(choice: StringName) -> void:
	match choice:
		GameMenus.CONTINUE_STORY:
			_start_story(_catalog.campaign.find(_progress.story_level))
		GameMenus.NEW_STORY:
			_start_story(0)
		GameMenus.FREE_PLAY:
			_mode = FreePlayMode.new()
			_show_level_menu()
		GameMenus.DIFFICULTY:
			_change_difficulty()
			_show_start_menu(choice)
		GameMenus.SOUND:
			_progress.is_sound_on = not _progress.is_sound_on
			_progress.save()
			_sounds.turn(_progress.is_sound_on)
			_show_start_menu(choice)


func _change_difficulty() -> void:
	var names := _catalog.balance.difficulty.keys()
	var next := (names.find(_catalog.game.difficulty) + 1) % names.size()
	_catalog.game.difficulty = names[next]
	_progress.difficulty = names[next]
	_progress.save()


func _start_story(level_index: int) -> void:
	_mode = StoryMode.new()
	_level_index = level_index
	_open_level()


func _show_level_menu() -> void:
	var menu := _menus.levels()
	menu.chosen.connect(func(level: StringName) -> void:
		_level_index = _catalog.campaign.find(level)
		_open_level())
	_show_menu(MenuScreen.new(_catalog, _level(), menu), menu)


## Starts the level, after the player has chosen a hero where the mode asks for one.
func _open_level() -> void:
	if _mode.is_story():
		_progress.story_level = _level().id
		_progress.save()
	if _mode.asks_for_hero():
		_show_hero_menu(_mode as FreePlayMode)
	else:
		_start_level()


func _show_hero_menu(mode: FreePlayMode) -> void:
	var menu := _menus.heroes(_level())
	menu.chosen.connect(func(hero: StringName) -> void:
		mode.choose(hero)
		_start_level())
	var screen := MenuScreen.new(_catalog, _level(), menu)
	menu.highlighted.connect(screen.show_hero)
	_show_menu(screen, menu)


func _start_level() -> void:
	var hero := _mode.hero_for(_level())
	var session := LevelSession.new(_catalog, _level(), hero, _sounds)
	session.pause_wanted.connect(_pause)
	session.won.connect(_on_won.bind(session))
	session.lost.connect(_on_lost.bind(session, hero))
	_show(session)


func _on_won(session: LevelSession) -> void:
	var finished := _level()
	if _level_index < _catalog.campaign.size() - 1:
		_level_index += 1
		_next_step = _open_level
	elif _mode.is_story():
		_next_step = _show_ending
	else:
		_next_step = _show_start_menu
	_sounds.play(SoundDefinition.VICTORY)
	var line := finished.outro if finished.outro != "" else "%s: complete." % finished.display_name
	session.announce("Victory!", "%s\n%s to go on." % [line, _how_to_confirm()])


func _on_lost(session: LevelSession, hero: StringName) -> void:
	_next_step = _start_level
	_sounds.play(SoundDefinition.FALLEN)
	session.announce("%s has fallen" % _catalog.characters[hero].display_name,
		"%s to try again." % _how_to_confirm())


func _show_ending() -> void:
	_progress.story_level = &""
	_progress.save()
	var ending := _catalog.game.ending
	var menu := _menus.ending()
	menu.chosen.connect(func(_choice: StringName) -> void: _show_start_menu())
	var screen := MenuScreen.new(_catalog, _catalog.levels[ending.level], menu)
	screen.gather(ending.heroes)
	_show_menu(screen, menu)


## From a level to its pause menu and back, and from any other menu to the start menu.
func _go_back() -> void:
	if _pause_menu != null:
		_resume()
	elif _screen is LevelSession and not _next_step.is_valid():
		_pause()
	else:
		_show_start_menu()


func _pause() -> void:
	if _pause_menu != null or _next_step.is_valid():
		return
	get_tree().paused = true
	_pause_menu = _menus.pause()
	_pause_menu.chosen.connect(func(choice: StringName) -> void:
		_resume()
		if choice == GameMenus.RESTART:
			_start_level()
		elif choice == GameMenus.LEAVE:
			_show_start_menu())
	_let_be_heard(_pause_menu)
	add_child(_pause_menu)


func _resume() -> void:
	get_tree().paused = false
	if _pause_menu != null:
		_pause_menu.queue_free()
		_pause_menu = null


func _show_menu(screen: MenuScreen, menu: ChoiceMenu) -> void:
	_sounds.play_music(_catalog.sounds.menu_music)
	_let_be_heard(menu)
	_show(screen)


func _let_be_heard(menu: ChoiceMenu) -> void:
	menu.moved.connect(_sounds.play.bind(SoundDefinition.MENU_MOVE))
	menu.chosen.connect(_sounds.play.bind(SoundDefinition.MENU_CHOOSE).unbind(1))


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


func _how_to_confirm() -> String:
	if TouchControls.are_needed():
		return "Tap the screen"
	return "Press " + " or ".join(_catalog.controls[&"confirm"])
