## Settings for players whom shaking or small text troubles.
class_name ComfortMenu
extends MenuPage

const SHAKING := &"shaking"
const LARGE_TEXT := &"large_text"
const BACK := &"back"

var _shaking: Button
var _large_text: Button


func _init(shakes: bool, has_large_text: bool) -> void:
	super(Texts.of(&"settings.comfort"), SettingsMenu.WIDTH)
	_shaking = _add_button(SHAKING)
	_large_text = _add_button(LARGE_TEXT)
	_add_button(BACK).text = Texts.of(&"menu.back")
	show_choices(shakes, has_large_text)


func show_choices(shakes: bool, has_large_text: bool) -> void:
	_shaking.text = _line(&"settings.shaking", shakes)
	_large_text.text = _line(&"settings.large_text", has_large_text)


func _line(text: StringName, is_on: bool) -> String:
	return Texts.of(text, {"state": Texts.of(&"settings.on" if is_on else &"settings.off")})


func _add_button(id: StringName) -> Button:
	var button := MenuStyle.button("", SettingsMenu.BUTTON_SIZE)
	button.pressed.connect(chosen.emit.bind(id))
	_make_choosable(button)
	body.add_child(button)
	return button
