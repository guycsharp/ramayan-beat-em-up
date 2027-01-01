## Every menu of the game: its texts and its choices. What a choice does is up to Main.
class_name GameMenus
extends RefCounted

const CONTINUE := &"continue"
const STORY := &"story"
const FREE_PLAY := &"free_play"
const SETTINGS := &"settings"
const QUIT := &"quit"
const FROM_THE_START := &"from_the_start"
const CHOOSE_LEVEL := &"choose_level"
const BACK := &"back"
const RESUME := &"resume"
const RESTART := &"restart"
const CHANGE_HERO := &"change_hero"
const LEAVE := &"leave"
const GAME_TITLE_SIZE := 84

## In the order the page with the controls shows them, with the keys of their names.
const ACTION_NAMES: Dictionary[StringName, StringName] = {
	&"jump": &"controls.jump", &"attack": &"controls.attack", &"dodge": &"controls.dodge",
	&"magic": &"controls.magic", &"confirm": &"controls.confirm", &"menu": &"controls.menu",
}

var _catalog: DefinitionCatalog
var _progress: SavedProgress
var _sizes: ScreenSizesDefinition


func _init(catalog: DefinitionCatalog, progress: SavedProgress) -> void:
	_catalog = catalog
	_progress = progress
	_sizes = catalog.screen_sizes[Device.kind()]


func start(focus: StringName) -> ChoiceMenu:
	var choices: Array[MenuChoice] = []
	if _catalog.campaign.has(_progress.last_level()):
		choices.append(MenuChoice.new(CONTINUE, Texts.of(&"menu.continue"), Texts.of(
			&"menu.continue_free_play" if _progress.was_free_play else &"menu.continue_story",
			{"place": _place(_progress.last_level())})))
	choices.append_array([
		MenuChoice.new(STORY, Texts.of(&"menu.story"), Texts.of(&"menu.story_about")),
		MenuChoice.new(FREE_PLAY, Texts.of(&"menu.free_play"), Texts.of(&"menu.free_play_about")),
		MenuChoice.new(SETTINGS, Texts.of(&"menu.settings"), Texts.of(&"menu.settings_about")),
	] as Array[MenuChoice])
	# On a phone the back button of the phone leaves the game.
	if not Device.is_phone():
		choices.append(MenuChoice.new(QUIT, Texts.of(&"menu.quit")))
	return ChoiceMenu.new(
		_sizes, Texts.of(&"menu.title"), "", choices, focus, false, GAME_TITLE_SIZE)


## Asked only when a story has been begun.
func story() -> ChoiceMenu:
	return ChoiceMenu.new(_sizes, Texts.of(&"menu.story"), "", [
		MenuChoice.new(CONTINUE, Texts.of(&"menu.continue"), _place(_progress.story_level)),
		MenuChoice.new(FROM_THE_START, Texts.of(&"menu.begin_again"),
			Texts.of(&"menu.begin_again_about")),
		MenuChoice.new(BACK, Texts.of(&"menu.back")),
	])


## Asked only when free play has been begun.
func free_play() -> ChoiceMenu:
	return ChoiceMenu.new(_sizes, Texts.of(&"menu.free_play"), "", [
		MenuChoice.new(CONTINUE, Texts.of(&"menu.continue"), _place(_progress.free_level)),
		MenuChoice.new(CHOOSE_LEVEL, Texts.of(&"menu.choose_level"),
			Texts.of(&"menu.choose_level_about")),
		MenuChoice.new(BACK, Texts.of(&"menu.back")),
	])


func levels() -> ChoiceMenu:
	var choices: Array[MenuChoice] = []
	for index in _catalog.campaign.size():
		var level := _catalog.levels[_catalog.campaign[index]]
		choices.append(MenuChoice.new(
			level.id, Texts.of(
				&"menu.level_in_list", {"number": index + 1, "name": level.display_name}), level.intro))
		choices[-1].stars = _progress.stars_of(level.id)
	return _with_way_back(ChoiceMenu.new(
		_sizes, Texts.of(&"menu.choose_level"), "", choices, _progress.free_level, true))


func heroes(level: LevelDefinition) -> HeroMenu:
	var characters: Array[CharacterDefinition] = []
	var magic: Dictionary[StringName, Array] = {}
	for hero in _catalog.game.heroes:
		characters.append(_catalog.characters[hero])
		magic[hero] = _catalog.magic_for(_catalog.characters[hero])
	return _with_way_back(
		HeroMenu.new(_sizes, _place(level.id), characters, magic, _progress.free_hero))


func settings(focus := &"") -> SettingsMenu:
	return _with_way_back(SettingsMenu.new(
		_sizes,
		_catalog.languages[StringName(TranslationServer.get_locale())].name,
		_catalog.game.difficulty, focus))


func sound() -> SoundMenu:
	return SoundMenu.new(
		_sizes, _progress.music_volume, _progress.effects_volume, _progress.voice_volume)


func comfort() -> ComfortMenu:
	return ComfortMenu.new(_sizes, _progress)


func languages() -> LanguageMenu:
	return LanguageMenu.new(
		_sizes, _catalog.languages.values(), StringName(TranslationServer.get_locale()))


func controls() -> ControlsPage:
	var rows: Dictionary[String, String] = {}
	if TouchControls.are_needed():
		rows = {
			Texts.of(&"controls.move"): Texts.of(_progress.touch.text_for_hand(&"controls.touch_move")),
			Texts.of(&"controls.touch_fight"): Texts.of(_progress.touch.text_for_hand(&"controls.touch_fight_how")),
			Texts.of(&"controls.touch_pause"): Texts.of(&"controls.touch_pause_how"),
		}
		return ControlsPage.new(_sizes, rows, &"touch.title")
	var moving := ControlNames.of_moving(_catalog)
	rows[Texts.of(&"controls.move")] = moving if ControlNames.has_gamepad() \
		else Texts.of(&"controls.move_keys", {"keys": moving})
	for action in ACTION_NAMES:
		rows[Texts.of(ACTION_NAMES[action])] = ControlNames.of_action(_catalog, action)
	return ControlsPage.new(_sizes, rows, &"controls.change")


func touch() -> MenuPage:
	return _with_way_back(TouchMenu.new(_sizes, _catalog.touch_layout))


func keys() -> KeysMenu:
	return KeysMenu.new(_catalog)


func pause(can_change_hero: bool) -> ChoiceMenu:
	var choices: Array[MenuChoice] = [
		MenuChoice.new(RESUME, Texts.of(&"menu.resume")),
		MenuChoice.new(RESTART, Texts.of(&"menu.restart")),
		MenuChoice.new(SETTINGS, Texts.of(&"menu.settings")),
		MenuChoice.new(LEAVE, Texts.of(&"menu.leave")),
	]
	if can_change_hero:
		choices.insert(2, MenuChoice.new(CHANGE_HERO, Texts.of(&"menu.choose_warrior")))
	return ChoiceMenu.new(_sizes, Texts.of(&"menu.paused"), "", choices)


## Asked before the won fights of a level are lost. choice is the line of the pause menu.
func question(choice: StringName) -> ChoiceMenu:
	return ChoiceMenu.new(_sizes, Texts.of(&"menu.sure"), Texts.of(&"menu.sure_about"), [
		MenuChoice.new(BACK, Texts.of(&"menu.back")),
		MenuChoice.new(choice, Texts.of(&"menu.%s" % choice)),
	])


func ending() -> ChoiceMenu:
	return ChoiceMenu.new(_sizes, Texts.of(&"ending.title"), Texts.of(&"ending.text"), [
		MenuChoice.new(LEAVE, Texts.of(&"menu.return")),
	])


## For a page without a line that leads back.
func _with_way_back(page: MenuPage) -> MenuPage:
	if _sizes.made_for_touch:
		page.add_back_button()
	return page


func _place(level: StringName) -> String:
	return Texts.of(&"menu.level", {
		"number": _catalog.campaign.find(level) + 1, "name": _catalog.levels[level].display_name})
