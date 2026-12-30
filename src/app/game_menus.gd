## Every menu of the game: its text and its choices. What a choice does is up to Main.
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
const LEAVE := &"leave"
const GAME_TITLE_SIZE := 84

const ACTION_NAMES: Dictionary[StringName, String] = {
	&"jump": "Jump", &"attack": "Attack", &"magic": "Magic", &"confirm": "Go on, skip a scene",
	&"menu": "Pause, go back",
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
		choices.append(MenuChoice.new(CONTINUE, "Continue", "%s. %s" % [
			"Free play" if _progress.was_free_play else "Story", _place(_progress.last_level())]))
	choices.append_array([
		MenuChoice.new(STORY, "Story mode", "The story chooses the hero for each level"),
		MenuChoice.new(FREE_PLAY, "Free play", "You choose the warrior, and any level is open"),
		MenuChoice.new(SETTINGS, "Settings", "Volume, difficulty and controls"),
	] as Array[MenuChoice])
	# On a phone the back button of the phone leaves the game.
	if not Device.is_phone():
		choices.append(MenuChoice.new(QUIT, "Quit"))
	return ChoiceMenu.new(_sizes, "Ramayan", "", choices, focus, false, GAME_TITLE_SIZE)


## Asked only when a story has been begun.
func story() -> ChoiceMenu:
	return ChoiceMenu.new(_sizes, "Story mode", "", [
		MenuChoice.new(CONTINUE, "Continue", _place(_progress.story_level)),
		MenuChoice.new(FROM_THE_START, "Begin again", "From level 1. The old place is forgotten"),
		MenuChoice.new(BACK, "Back"),
	])


## Asked only when free play has been begun.
func free_play() -> ChoiceMenu:
	return ChoiceMenu.new(_sizes, "Free play", "", [
		MenuChoice.new(CONTINUE, "Continue", _place(_progress.free_level)),
		MenuChoice.new(CHOOSE_LEVEL, "Choose a level", "Every level is open"),
		MenuChoice.new(BACK, "Back"),
	])


func levels() -> ChoiceMenu:
	var choices: Array[MenuChoice] = []
	for index in _catalog.campaign.size():
		var level := _catalog.levels[_catalog.campaign[index]]
		choices.append(MenuChoice.new(
			level.id, "%d. %s" % [index + 1, level.display_name], level.intro))
	return _with_way_back(
		ChoiceMenu.new(_sizes, "Choose a level", "", choices, _progress.free_level, true))


func heroes(level: LevelDefinition) -> HeroMenu:
	var characters: Array[CharacterDefinition] = []
	var magic: Dictionary[StringName, Array] = {}
	for hero in _catalog.game.heroes:
		characters.append(_catalog.characters[hero])
		magic[hero] = _catalog.magic_for(_catalog.characters[hero])
	return _with_way_back(
		HeroMenu.new(_sizes, _place(level.id), characters, magic, _progress.free_hero))


func settings(focus := &"") -> SettingsMenu:
	return SettingsMenu.new(
		_sizes, _progress.music_volume, _progress.effects_volume, _catalog.game.difficulty, focus)


func controls() -> ControlsPage:
	var rows: Dictionary[String, String] = {}
	if TouchControls.are_needed():
		rows = {
			"Move": "Left thumb, anywhere on the left", "Attack, jump, magic": "Buttons on the right",
			"Pause": "Button at the top",
		}
		return ControlsPage.new(_sizes, rows)
	var keys := _catalog.controls
	var letters := PackedStringArray()
	for action: StringName in [&"move_away", &"move_left", &"move_closer", &"move_right"]:
		letters.append(keys[action][0] if not keys[action].is_empty() else "-")
	rows["Move"] = "%s or arrows" % " ".join(letters)
	for action in ACTION_NAMES:
		rows[ACTION_NAMES[action]] = " or ".join(keys[action])
	return ControlsPage.new(_sizes, rows)


func pause() -> ChoiceMenu:
	return ChoiceMenu.new(_sizes, "Paused", "", [
		MenuChoice.new(RESUME, "Go on"),
		MenuChoice.new(RESTART, "Start the level again"),
		MenuChoice.new(SETTINGS, "Settings", "Volume, difficulty and controls"),
		MenuChoice.new(LEAVE, "Leave to the menu"),
	])


func ending() -> ChoiceMenu:
	return ChoiceMenu.new(_sizes, _catalog.game.ending.title, _catalog.game.ending.text, [
		MenuChoice.new(LEAVE, "Return to the menu"),
	])


## For a page without a line that leads back.
func _with_way_back(page: MenuPage) -> MenuPage:
	if _sizes.made_for_touch:
		page.add_back_button()
	return page


func _place(level: StringName) -> String:
	return "Level %d: %s" % [_catalog.campaign.find(level) + 1, _catalog.levels[level].display_name]
