## Settings for players whom shaking or small text troubles.
class_name ComfortMenu
extends MenuPage

const SHAKING := &"shaking"
const LARGE_TEXT := &"large_text"
## Only on a phone.
const VIBRATION := &"vibration"
const BACK := &"back"

var _sizes: ScreenSizesDefinition
var _vibration: Button
var _shaking: Button
var _large_text: Button


func _init(sizes: ScreenSizesDefinition, progress: SavedProgress) -> void:
	_sizes = sizes
	super(Texts.of(&"settings.comfort"), SettingsMenu.WIDTH)
	_shaking = _add_button(SHAKING)
	_large_text = _add_button(LARGE_TEXT)
	if sizes.made_for_touch:
		_vibration = _add_button(VIBRATION)
	_add_button(BACK).text = Texts.of(&"menu.back")
	show_choices(progress)


func show_choices(progress: SavedProgress) -> void:
	_shaking.text = _line(&"settings.shaking", progress.shakes)
	_large_text.text = _line(&"settings.large_text", progress.has_large_text)
	if _vibration != null:
		_vibration.text = _line(&"settings.vibration", progress.vibrates)


func _line(text: StringName, is_on: bool) -> String:
	return Texts.of(text, {"state": Texts.of(&"settings.on" if is_on else &"settings.off")})


func _add_button(id: StringName) -> Button:
	var button := MenuStyle.button("", Vector2(SettingsMenu.BUTTON_WIDTH, _sizes.low_button_height))
	button.pressed.connect(chosen.emit.bind(id))
	_make_choosable(button)
	body.add_child(button)
	return button
