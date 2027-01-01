## How loud the music, the action sounds and the voices are.
class_name SoundMenu
extends MenuPage

const BACK := &"back"

## All from 0 to 1.
signal music_changed(share: float)
signal effects_changed(share: float)
signal voices_changed(share: float)


var _sizes: ScreenSizesDefinition


func _init(sizes: ScreenSizesDefinition, music: float, effects: float, voices: float) -> void:
	_sizes = sizes
	super(Texts.of(&"settings.sound"), SettingsMenu.WIDTH)
	_add_volume(Texts.of(&"settings.music"), music, music_changed)
	_add_volume(Texts.of(&"settings.effects"), effects, effects_changed)
	_add_volume(Texts.of(&"settings.voices"), voices, voices_changed)
	var button := MenuStyle.button(
		Texts.of(&"menu.back"), Vector2(SettingsMenu.BUTTON_WIDTH, sizes.low_button_height))
	button.pressed.connect(chosen.emit.bind(BACK))
	_make_choosable(button)
	body.add_child(button)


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


func _percent(share: float) -> String:
	return Texts.of(&"settings.percent", {"number": roundi(share * 100.0)})
