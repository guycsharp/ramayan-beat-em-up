## Language, volume, difficulty and the way to the page with the controls.
class_name SettingsMenu
extends MenuPage

const LANGUAGE := &"language"
const DIFFICULTY := &"difficulty"
const CONTROLS := &"controls"
const COMFORT := &"comfort"
const BACK := &"back"
const WIDTH := 600.0
const BUTTON_SIZE := Vector2(400, 50)

## Both from 0 to 1.
signal music_changed(share: float)
signal effects_changed(share: float)

var _difficulty: Button


func _init(
	language: String, music: float, effects: float, difficulty: StringName, focus := &""
) -> void:
	super(Texts.of(&"menu.settings"), WIDTH)
	_add_volume(Texts.of(&"settings.music"), music, music_changed)
	_add_volume(Texts.of(&"settings.effects"), effects, effects_changed)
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


func _add_volume(title: String, share: float, changed: Signal) -> void:
	var row := HBoxContainer.new()
	row.alignment = BoxContainer.ALIGNMENT_CENTER
	row.add_theme_constant_override("separation", 16)
	var label := MenuStyle.line(title, 23)
	label.custom_minimum_size.x = 150
	label.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	var slider := MenuStyle.slider(share)
	slider.custom_minimum_size = Vector2(260, 44)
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
	var button := MenuStyle.button(text, BUTTON_SIZE)
	button.pressed.connect(chosen.emit.bind(id))
	_make_choosable(button, id == focus)
	body.add_child(button)
	return button


func _percent(share: float) -> String:
	return Texts.of(&"settings.percent", {"number": roundi(share * 100.0)})
