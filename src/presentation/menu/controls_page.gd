## Which key or button does what.
class_name ControlsPage
extends MenuPage

const BACK := &"back"
const WIDTH := 600.0


## rows has what it does and how, in turn.
func _init(sizes: ScreenSizesDefinition, rows: Dictionary[String, String]) -> void:
	super("Controls", WIDTH)
	var grid := GridContainer.new()
	grid.columns = 2
	grid.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	grid.add_theme_constant_override("h_separation", 40)
	grid.add_theme_constant_override("v_separation", 8)
	for action in rows:
		for text: String in [action, rows[action]]:
			var label := MenuStyle.line(
				text, maxi(sizes.small_text, 23), MenuStyle.GOLD if text == action else MenuStyle.PALE)
			label.autowrap_mode = TextServer.AUTOWRAP_OFF
			grid.add_child(label)
	body.add_child(grid)
	var space := Control.new()
	space.custom_minimum_size.y = 12
	body.add_child(space)
	var button := MenuStyle.button("Back", Vector2(SettingsMenu.BUTTON_WIDTH, sizes.low_button_height))
	button.pressed.connect(chosen.emit.bind(BACK))
	_make_choosable(button)
	body.add_child(button)
