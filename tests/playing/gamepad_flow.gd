## Begins the story, skips, practises, fights, pauses and goes on with nothing but a gamepad.
extends "res://tests/playing/playing_test.gd"


func play() -> void:
	await _press(JOY_BUTTON_A)
	check(main._screen is LevelSession, "A does not begin the story")
	var session: Variant = main._screen
	if session._cutscene != null:
		await _press(JOY_BUTTON_RIGHT_SHOULDER)
	check(session._cutscene == null, "RB does not skip the scene")
	await _press(JOY_BUTTON_RIGHT_SHOULDER)
	check(main._progress.has_practised, "RB does not skip the practice")
	var hero: Actor = session._run._hero
	var from := hero.position.x
	_push_stick(1.0)
	await _ticks(40)
	_push_stick(0.0)
	check(hero.position.x > from + 0.5, "the stick does not move the hero")
	await _ticks(10)
	await _press(JOY_BUTTON_X)
	check(hero.state_name == ActorState.ATTACK, "X does not attack")
	await _press(JOY_BUTTON_START)
	check(paused, "Start does not pause")
	await _press(JOY_BUTTON_START)
	check(not paused, "Start does not go back to the fight")
	session._run._finish(session._run.won)
	await _ticks(4)
	if session._cutscene != null:
		await _press(JOY_BUTTON_RIGHT_SHOULDER)
	await _press(JOY_BUTTON_RIGHT_SHOULDER)
	check(main._level_index == 1, "RB does not lead to the next level")


func _press(button: JoyButton) -> void:
	for is_down: bool in [true, false]:
		var event := InputEventJoypadButton.new()
		event.button_index = button
		event.pressed = is_down
		Input.parse_input_event(event)
		await _ticks(4)


func _push_stick(to: float) -> void:
	var event := InputEventJoypadMotion.new()
	event.axis = JOY_AXIS_LEFT_X
	event.axis_value = to
	Input.parse_input_event(event)


func _ticks(count: int) -> void:
	for tick in count:
		await physics_frame
