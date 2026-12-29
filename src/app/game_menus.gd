## Every menu of the game: its text and its choices. What a choice does is up to Main.
class_name GameMenus
extends RefCounted

const CONTINUE_STORY := &"continue_story"
const NEW_STORY := &"new_story"
const FREE_PLAY := &"free_play"
const DIFFICULTY := &"difficulty"
const SOUND := &"sound"
const RESUME := &"resume"
const RESTART := &"restart"
const LEAVE := &"leave"

var _catalog: DefinitionCatalog
var _progress: SavedProgress


func _init(catalog: DefinitionCatalog, progress: SavedProgress) -> void:
	_catalog = catalog
	_progress = progress


func start(focus: StringName) -> ChoiceMenu:
	var choices: Array[MenuChoice] = []
	if _catalog.campaign.has(_progress.story_level):
		choices.append(MenuChoice.new(CONTINUE_STORY, "Continue story",
			"Level %d: %s" % [_catalog.campaign.find(_progress.story_level) + 1,
				_catalog.levels[_progress.story_level].display_name]))
	choices.append(MenuChoice.new(
		NEW_STORY, "Story mode", "The story chooses the hero for each level"))
	choices.append(MenuChoice.new(FREE_PLAY, "Free play", "You choose the level and the hero"))
	choices.append(MenuChoice.new(
		DIFFICULTY, "Difficulty: %s" % _catalog.game.difficulty, "Changes how hard enemies hit"))
	choices.append(MenuChoice.new(SOUND, "Sound: %s" % ("on" if _progress.is_sound_on else "off")))
	return ChoiceMenu.new("Ramayan", "", choices, focus)


func levels() -> ChoiceMenu:
	var choices: Array[MenuChoice] = []
	for index in _catalog.campaign.size():
		var level := _catalog.levels[_catalog.campaign[index]]
		choices.append(MenuChoice.new(level.id, "%d. %s" % [index + 1, level.display_name]))
	return ChoiceMenu.new("Choose a level", "", choices, &"", 2)


func heroes(level: LevelDefinition) -> ChoiceMenu:
	var choices: Array[MenuChoice] = []
	for hero in _catalog.game.heroes:
		choices.append(MenuChoice.new(hero, _catalog.characters[hero].display_name))
	return ChoiceMenu.new("Choose your hero", level.display_name, choices)


func pause() -> ChoiceMenu:
	return ChoiceMenu.new("Paused", "", [
		MenuChoice.new(RESUME, "Go on"),
		MenuChoice.new(RESTART, "Start the level again"),
		MenuChoice.new(LEAVE, "Leave to the menu"),
	])


func ending() -> ChoiceMenu:
	return ChoiceMenu.new(_catalog.game.ending.title, _catalog.game.ending.text, [
		MenuChoice.new(LEAVE, "Return to the menu"),
	])
