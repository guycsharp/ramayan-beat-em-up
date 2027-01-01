## Language, difficulty and the way to the other pages with settings.
class_name SettingsMenu
extends MenuPage

const SOUND := &"sound"
const LANGUAGE := &"language"
const DIFFICULTY := &"difficulty"
const CONTROLS := &"controls"
const COMFORT := &"comfort"
const BACK := &"back"
const WIDTH := 600.0
const BUTTON_SIZE := Vector2(400, 50)

var _difficulty: Button


func _init(language: String, difficulty: StringName, focus := &"") -> void:
	super(Texts.of(&"menu.settings"), WIDTH)
	_add_button(SOUND, Texts.of(&"settings.sound"), focus)
	_add_button(LANGUAGE, Texts.of(&"settings.language", {"language": language}), focus)
	_difficulty = _add_button(DIFFICULTY, "", focus)
	show_difficulty(difficulty)
	body.add_child(_centred(Texts.of(&"settings.difficulty_about"), 18, MenuStyle.FAINT))
	_add_button(COMFORT, Texts.of(&"settings.comfort"), focus)
	_add_button(CONTROLS, Texts.of(&"controls.title"), focus)
	_add_button(BACK, Texts.of(&"menu.back"), focus)


func show_difficulty(difficulty: StringName) -> void:
	_difficulty.text = Texts.of(
		&"settings.difficulty", {"difficulty": Texts.of("settings.%s" % difficulty)})


func _add_button(id: StringName, text: String, focus: StringName) -> Button:
	var button := MenuStyle.button(text, BUTTON_SIZE)
	button.pressed.connect(chosen.emit.bind(id))
	_make_choosable(button, id == focus)
	body.add_child(button)
	return button
