## Changes the touch buttons in the settings like a player, and then fights with them: -- phone
extends "res://tests/playing/playing_test.gd"

const SCREEN := Vector2i(1600, 720)
const PLACE := Vector2(1300, 200)


func play() -> void:
	# A window without graphics has another size.
	root.content_scale_mode = Window.CONTENT_SCALE_MODE_DISABLED
	root.size = SCREEN
	main._start_story(&"dandaka_forest")
	await frames(3)
	main._pause()
	main._show_controls(main._show_over_level, main._show_pause_menu)
	await frames(3)
	await _press(ControlsPage.CHANGE)
	await _press(TouchMenu.LEFT_HANDED)
	await _press(TouchMenu.SIZE)
	await _press(TouchMenu.MOVE)
	var layout: TouchLayoutDefinition = main._catalog.touch_layout
	var attack := layout.buttons[0]
	check(layout.changes.is_left_handed and layout.changes.size_share != 1.0, "the lines do nothing")
	var from := layout.place_of(attack, _screen())
	_finger(from, true)
	_drag(PLACE)
	_finger(PLACE, false)
	await frames(2)
	check(layout.place_of(attack, _screen()).distance_to(PLACE) < 2.0, "it cannot be dragged")
	_finger(PLACE, true)
	_drag(layout.stick_place(_screen()))
	_finger(layout.stick_place(_screen()), false)
	await frames(2)
	check(layout.place_of(attack, _screen()).distance_to(PLACE) < 2.0, "it covers the stick")
	for child in _page().get_children():
		if child is TouchArranger:
			(child as TouchArranger).done.emit()
	await frames(2)
	var saved := SavedProgress.new(_file)
	saved.load_from_disk()
	check(saved.touch.moved.has(&"attack") and saved.touch.is_left_handed, "the changes are not saved")
	main._resume()
	await frames(3)
	_finger(PLACE, true)
	check(Input.is_action_pressed(&"attack"), "the moved button does not attack")
	_finger(PLACE, false)
	_finger(Vector2(_screen().x - 300, 500), true)
	_drag(Vector2(_screen().x - 220, 500))
	check(Input.is_action_pressed(&"move_right"), "the right thumb does not steer")
	_finger(Vector2(_screen().x - 220, 500), false)
	main._pause()
	main._show_touch(main._show_over_level, main._show_pause_menu)
	await frames(3)
	await _press(TouchMenu.RESET)
	check(layout.changes.moved.is_empty() and not layout.changes.is_left_handed
		and layout.changes.size_share == 1.0, "the first buttons do not come back")


func _press(id: StringName) -> void:
	_page().chosen.emit(id)
	await frames(3)


func _page() -> MenuPage:
	return main._pause_menu


func _screen() -> Vector2:
	return root.get_visible_rect().size


func _finger(at: Vector2, is_down: bool) -> void:
	var event := InputEventScreenTouch.new()
	event.position = at
	event.pressed = is_down
	Input.parse_input_event(event)
	Input.flush_buffered_events()


func _drag(to: Vector2) -> void:
	var event := InputEventScreenDrag.new()
	event.position = to
	Input.parse_input_event(event)
	Input.flush_buffered_events()
