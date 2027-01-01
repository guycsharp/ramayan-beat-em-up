## Which key or button does what.
class_name ControlsPage
extends MenuPage

const BACK := &"back"
const CHANGE := &"change"
const WIDTH := 640.0


## rows has what it does and how, in turn.
func _init(rows: Dictionary[String, String], can_change: bool) -> void:
	super(Texts.of(&"controls.title"), WIDTH)
	var grid := GridContainer.new()
	grid.columns = 2
	grid.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	grid.add_theme_constant_override("h_separation", 28)
	grid.add_theme_constant_override("v_separation", 8)
	for action in rows:
		for text: String in [action, rows[action]]:
			var label := MenuStyle.line(
				text, 23, MenuStyle.GOLD if text == action else MenuStyle.PALE)
			label.autowrap_mode = TextServer.AUTOWRAP_OFF
			grid.add_child(label)
	body.add_child(grid)
	var space := Control.new()
	space.custom_minimum_size.y = 12
	body.add_child(space)
	if can_change:
		_add_button(CHANGE, &"controls.change")
	_add_button(BACK, &"menu.back")


func _add_button(id: StringName, text: StringName) -> void:
	var button := MenuStyle.button(Texts.of(text), SettingsMenu.BUTTON_SIZE)
	button.pressed.connect(chosen.emit.bind(id))
	_make_choosable(button)
	body.add_child(button)
