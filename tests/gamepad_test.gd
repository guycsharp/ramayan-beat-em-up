extends TestSuite

var _catalog: DefinitionCatalog


func _init() -> void:
	_catalog = ConfigRepository.new("res://config", ControllerTypes.settings()).load_all().catalog
	InputBindings.apply(_catalog.controls, _catalog.gamepad)


func test_buttons_and_keys_both_work() -> void:
	check(_button(JOY_BUTTON_X).is_action_pressed(&"attack"), "X does not attack")
	check(_button(JOY_BUTTON_A).is_action_pressed(&"jump"), "A does not jump")
	check(not _button(JOY_BUTTON_A).is_action_pressed(&"confirm"), "a jump would skip a scene")
	var key := InputEventKey.new()
	key.physical_keycode = KEY_J
	key.pressed = true
	check(key.is_action_pressed(&"attack"), "J does not attack")


func test_a_button_chooses_in_the_menus() -> void:
	check(_button(JOY_BUTTON_A).is_action_pressed(&"ui_accept"), "A does not choose")


func test_the_left_stick_moves() -> void:
	check(_stick(JOY_AXIS_LEFT_X, -1.0).is_action_pressed(&"move_left"), "left")
	check(_stick(JOY_AXIS_LEFT_X, 1.0).is_action_pressed(&"move_right"), "right")
	check(_stick(JOY_AXIS_LEFT_Y, -1.0).is_action_pressed(&"move_away"), "away")
	check(_stick(JOY_AXIS_LEFT_Y, 1.0).is_action_pressed(&"move_closer"), "closer")
	check(not _stick(JOY_AXIS_LEFT_X, 0.1).is_action_pressed(&"move_right"), "a stick at rest")


func test_the_names_are_those_of_what_is_used() -> void:
	check_equal(ControlNames.of_action(_catalog, &"attack", false), "J")
	check_equal(ControlNames.of_action(_catalog, &"attack", true), "X")
	check_equal(ControlNames.of_moving(_catalog, false), "W A S D")
	check_equal(ControlNames.of_moving(_catalog, true), Texts.of(&"controls.stick"))


func test_a_button_skips_the_practice() -> void:
	var finished := [0]
	var practice := Practice.new(null, 1.0)
	practice.finished.connect(func() -> void: finished[0] += 1)
	practice._unhandled_input(_button(JOY_BUTTON_RIGHT_SHOULDER))
	check_equal(finished[0], 1)
	practice.free()


func _button(index: JoyButton) -> InputEventJoypadButton:
	var event := InputEventJoypadButton.new()
	event.button_index = index
	event.pressed = true
	return event


func _stick(axis: JoyAxis, value: float) -> InputEventJoypadMotion:
	var event := InputEventJoypadMotion.new()
	event.axis = axis
	event.axis_value = value
	return event
