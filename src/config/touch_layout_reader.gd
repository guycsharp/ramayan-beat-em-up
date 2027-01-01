## Turns config/touch_controls.json into its definition.
class_name TouchLayoutReader
extends RefCounted


## actions are the ones a button can be made for.
static func read(reader: FieldReader, actions: Array[StringName]) -> TouchLayoutDefinition:
	var layout := TouchLayoutDefinition.new()
	layout.button_color = reader.color("button_color")
	layout.edge_color = reader.color("edge_color")
	layout.held_color = reader.color("held_color")
	layout.text_size = int(reader.number("text_size", 1.0))
	_read_stick(reader.section("stick"), layout)
	var buttons := reader.section("buttons")
	for key: String in buttons.keys():
		if StringName(key) not in actions:
			buttons.report(key, "is not an action; the choices are: %s" % ", ".join(actions))
		layout.buttons.append(_read_button(StringName(key), buttons.section(key)))
	var pause := reader.section("pause")
	layout.pause_from_top = pause.number("from_top")
	layout.pause_radius = pause.number("radius", 1.0)
	pause.report_unknown_fields()
	var vibration := reader.section("vibration")
	layout.hit_milliseconds = int(vibration.number("hit_milliseconds"))
	layout.shake_milliseconds = int(vibration.number("shake_milliseconds"))
	vibration.report_unknown_fields()
	reader.report_unknown_fields()
	return layout


static func _read_stick(reader: FieldReader, layout: TouchLayoutDefinition) -> void:
	layout.stick_from_corner = Vector2(reader.number("from_left"), reader.number("from_bottom"))
	layout.stick_radius = reader.number("radius", 1.0)
	layout.knob_radius = reader.number("knob_radius", 1.0)
	layout.dead_share = reader.number("dead_share", 0.0, 0.9)
	layout.stick_screen_share = reader.number("screen_share", 0.1, 0.9)
	reader.report_unknown_fields()


static func _read_button(action: StringName, reader: FieldReader) -> TouchButtonDefinition:
	var button := TouchButtonDefinition.new()
	button.action = action
	button.text_key = StringName("touch.%s" % action)
	button.icon = reader.text("icon")
	button.from_corner = Vector2(reader.number("from_right"), reader.number("from_bottom"))
	button.radius = reader.number("radius", 1.0)
	reader.report_unknown_fields()
	return button
