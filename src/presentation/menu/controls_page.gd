## Which key or button does what.
class_name ControlsPage
extends MenuPage

const BACK := &"back"
const CHANGE := &"change"
const WIDTH := 640.0
## For the larger text of a phone.
const WIDE := 940.0


## rows has what it does and how, in turn. change is the text of the line that changes them.
func _init(
	sizes: ScreenSizesDefinition, rows: Dictionary[String, String], change: StringName
) -> void:
	super(Texts.of(&"controls.title"), WIDE if sizes.made_for_touch else WIDTH)
	var grid := GridContainer.new()
	grid.columns = 2
	grid.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	grid.add_theme_constant_override("h_separation", 28)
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
	_add_button(sizes, CHANGE, change)
	_add_button(sizes, BACK, &"menu.back")


func _add_button(sizes: ScreenSizesDefinition, id: StringName, text: StringName) -> void:
	var button := MenuStyle.button(
		Texts.of(text), Vector2(SettingsMenu.BUTTON_WIDTH, sizes.low_button_height))
	button.pressed.connect(chosen.emit.bind(id))
	_make_choosable(button)
	body.add_child(button)
