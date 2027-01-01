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
const BUTTON_WIDTH := 400.0
## With the buttons in pairs, because those for a finger are too high for one column.
const WIDE := 920.0

var _sizes: ScreenSizesDefinition
var _difficulty: Button
var _buttons: Container = body


func _init(
	sizes: ScreenSizesDefinition, language: String, difficulty: StringName, focus := &""
) -> void:
	_sizes = sizes
	super(Texts.of(&"menu.settings"), WIDE if sizes.made_for_touch else WIDTH)
	var about := _centred(Texts.of(&"settings.difficulty_about"), sizes.small_text, MenuStyle.FAINT)
	if sizes.made_for_touch:
		_buttons = _pairs()
		body.add_child(_buttons)
		body.add_child(about)
	_add_button(SOUND, Texts.of(&"settings.sound"), focus)
	_add_button(LANGUAGE, Texts.of(&"settings.language", {"language": language}), focus)
	_difficulty = _add_button(DIFFICULTY, "", focus)
	show_difficulty(difficulty)
	if not sizes.made_for_touch:
		body.add_child(about)
	_add_button(COMFORT, Texts.of(&"settings.comfort"), focus)
	_add_button(CONTROLS, Texts.of(&"controls.title"), focus)
	# On a phone the button in the corner leads back.
	if not sizes.made_for_touch:
		_add_button(BACK, Texts.of(&"menu.back"), focus)


func show_difficulty(difficulty: StringName) -> void:
	_difficulty.text = Texts.of(
		&"settings.difficulty", {"difficulty": Texts.of("settings.%s" % difficulty)})


func _add_button(id: StringName, text: String, focus: StringName) -> Button:
	var button := MenuStyle.button(text, Vector2(BUTTON_WIDTH, _sizes.low_button_height))
	button.pressed.connect(chosen.emit.bind(id))
	_make_choosable(button, id == focus)
	_buttons.add_child(button)
	return button


func _pairs() -> GridContainer:
	var grid := GridContainer.new()
	grid.columns = 2
	grid.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	grid.add_theme_constant_override("h_separation", 16)
	grid.add_theme_constant_override("v_separation", 8)
	return grid
