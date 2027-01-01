## Language, volume, difficulty and the way to the page with the controls.
class_name SettingsMenu
extends MenuPage

const LANGUAGE := &"language"
const DIFFICULTY := &"difficulty"
const CONTROLS := &"controls"
const VIBRATION := &"vibration"
const BACK := &"back"
const WIDTH := 600.0
const BUTTON_WIDTH := 400.0
## With the buttons in pairs, because those for a finger are too high for one column.
const WIDE := 920.0

## Both from 0 to 1.
signal music_changed(share: float)
signal effects_changed(share: float)

var _sizes: ScreenSizesDefinition
var _difficulty: Button
## Only on a phone.
var _vibration: Button
var _buttons: Container = body


func _init(
	sizes: ScreenSizesDefinition, language: String, music: float, effects: float,
	difficulty: StringName, vibrates: bool, focus := &""
) -> void:
	_sizes = sizes
	super(Texts.of(&"menu.settings"), WIDE if sizes.made_for_touch else WIDTH)
	_add_volume(Texts.of(&"settings.music"), music, music_changed)
	_add_volume(Texts.of(&"settings.effects"), effects, effects_changed)
	var about := _centred(Texts.of(&"settings.difficulty_about"), sizes.small_text, MenuStyle.FAINT)
	if sizes.made_for_touch:
		_buttons = _pairs()
		body.add_child(_buttons)
		body.add_child(about)
	_add_button(LANGUAGE, Texts.of(&"settings.language", {"language": language}), focus)
	_difficulty = _add_button(DIFFICULTY, "", focus)
	show_difficulty(difficulty)
	if not sizes.made_for_touch:
		body.add_child(about)
	if sizes.made_for_touch:
		_vibration = _add_button(VIBRATION, "", focus)
		show_vibration(vibrates)
	_add_button(CONTROLS, Texts.of(&"controls.title"), focus)
	# On a phone the button in the corner leads back.
	if not sizes.made_for_touch:
		_add_button(BACK, Texts.of(&"menu.back"), focus)


func show_difficulty(difficulty: StringName) -> void:
	_difficulty.text = Texts.of(
		&"settings.difficulty", {"difficulty": Texts.of("settings.%s" % difficulty)})


func show_vibration(vibrates: bool) -> void:
	_vibration.text = Texts.of(
		&"settings.vibration", {"state": Texts.of(&"settings.on" if vibrates else &"settings.off")})


func _add_volume(title: String, share: float, changed: Signal) -> void:
	var row := HBoxContainer.new()
	row.alignment = BoxContainer.ALIGNMENT_CENTER
	row.add_theme_constant_override("separation", 16)
	var label := MenuStyle.line(title, 23)
	label.custom_minimum_size.x = 150
	label.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	var slider := MenuStyle.slider(share)
	slider.custom_minimum_size = Vector2(260, _sizes.slider_height)
	var number := MenuStyle.line(_percent(share), 21, MenuStyle.GOLD)
	number.custom_minimum_size.x = 62
	number.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	slider.value_changed.connect(func(value: float) -> void:
		number.text = _percent(value)
		changed.emit(value))
	slider.focus_entered.connect(func() -> void:
		label.add_theme_color_override("font_color", MenuStyle.GOLD)
		slider.add_theme_icon_override("grabber", MenuStyle.KNOB_CHOSEN))
	slider.focus_exited.connect(func() -> void:
		label.add_theme_color_override("font_color", MenuStyle.PALE)
		slider.add_theme_icon_override("grabber", MenuStyle.KNOB))
	_make_choosable(slider)
	for part: Control in [label, slider, number]:
		row.add_child(part)
	body.add_child(row)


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


func _percent(share: float) -> String:
	return Texts.of(&"settings.percent", {"number": roundi(share * 100.0)})
