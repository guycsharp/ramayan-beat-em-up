## Moves between the menus and the levels of the campaign, and reloads the config files.
extends Node3D

const CONFIG_FOLDER := "res://config"
const STORY := &"story"
const FREE_PLAY := &"free_play"

var _catalog: DefinitionCatalog
var _overlay := MessageOverlay.new()
## The menu or the level that is on the screen now.
var _screen: Node
## Empty until the player has chosen one in the start menu.
var _mode: GameMode
var _level_index := 0
## What the confirm key does while a finished level waits for it.
var _next_step := Callable()


func _ready() -> void:
	add_child(_overlay)
	_load_config()


func _unhandled_key_input(event: InputEvent) -> void:
	var key := event as InputEventKey
	if not key.pressed or key.echo:
		return
	if OS.is_debug_build() and key.keycode == KEY_F5:
		_load_config()
	elif _catalog == null:
		return
	elif key.is_action(&"menu"):
		_show_start_menu()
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
	InputBindings.apply(_catalog.controls)
	_overlay.show_controls(_catalog.controls, OS.is_debug_build())
	_level_index = mini(_level_index, _catalog.campaign.size() - 1)
	if _mode == null:
		_show_start_menu()
	else:
		_open_level()


func _show_start_menu() -> void:
	_mode = null
	_level_index = 0
	var menu := ChoiceMenu.new("Ramayan", "", [
		MenuChoice.new(STORY, "Story mode", "The story chooses the hero for each level"),
		MenuChoice.new(FREE_PLAY, "Free play", "You choose the hero for each level"),
	])
	menu.chosen.connect(_start_game)
	_show(MenuScreen.new(_catalog, _level(), menu))


func _start_game(mode: StringName) -> void:
	_mode = StoryMode.new() if mode == STORY else FreePlayMode.new()
	_open_level()


## Starts the level, after the player has chosen a hero where the mode asks for one.
func _open_level() -> void:
	if _mode.asks_for_hero():
		_show_hero_menu(_mode as FreePlayMode)
	else:
		_start_level()


func _show_hero_menu(mode: FreePlayMode) -> void:
	var choices: Array[MenuChoice] = []
	for hero in _catalog.game.heroes:
		choices.append(MenuChoice.new(hero, _catalog.characters[hero].display_name))
	var menu := ChoiceMenu.new("Choose your hero", _level().display_name, choices)
	menu.chosen.connect(func(hero: StringName) -> void:
		mode.choose(hero)
		_start_level())
	var screen := MenuScreen.new(_catalog, _level(), menu)
	menu.highlighted.connect(screen.show_hero)
	_show(screen)


func _start_level() -> void:
	var hero := _mode.hero_for(_level())
	var session := LevelSession.new(_catalog, _level(), hero)
	session.won.connect(_on_won.bind(session))
	session.lost.connect(_on_lost.bind(session, hero))
	_show(session)


func _on_won(session: LevelSession) -> void:
	var subtitle := "%s is safe. Press %s to %s."
	var level_name := _level().display_name
	if _level_index == _catalog.campaign.size() - 1:
		_next_step = _show_start_menu
		session.announce("Victory!", subtitle % [level_name, _confirm_key(), "return to the menu"])
	else:
		_level_index += 1
		_next_step = _open_level
		session.announce("Victory!", subtitle % [level_name, _confirm_key(), "go on"])


func _on_lost(session: LevelSession, hero: StringName) -> void:
	_next_step = _start_level
	session.announce("%s has fallen" % _catalog.characters[hero].display_name,
		"Press %s to try again." % _confirm_key())


## Replaces what is on the screen. The old screen may be the one that asked for this, so it is
## removed at the end of the frame.
func _show(screen: Node) -> void:
	_next_step = Callable()
	if _screen != null:
		remove_child(_screen)
		_screen.queue_free()
	_screen = screen
	add_child(screen)


func _level() -> LevelDefinition:
	return _catalog.levels[_catalog.campaign[_level_index]]


func _confirm_key() -> String:
	return " or ".join(_catalog.controls[&"confirm"])
