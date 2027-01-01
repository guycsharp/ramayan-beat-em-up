extends TestSuite

const SCREEN := Vector2(1600, 720)


func test_the_stick_goes_where_the_thumb_lands() -> void:
	check_equal(TouchControls.stick_middle(Vector2(400, 300), SCREEN, 95.0), Vector2(400, 300))


func test_the_stick_stays_on_the_screen() -> void:
	check_equal(TouchControls.stick_middle(Vector2(10, 715), SCREEN, 95.0), Vector2(95, 625))


func test_larger_buttons_keep_their_distance() -> void:
	var layout := _layout()
	var attack := layout.buttons[0]
	layout.changes.size_share = 1.2
	check_equal(layout.radius_of(attack), attack.radius * 1.2)
	check_equal(layout.place_of(attack, SCREEN), SCREEN - attack.from_corner * 1.2)


func test_a_left_handed_player_has_the_buttons_on_the_left() -> void:
	var layout := _layout()
	var attack := layout.buttons[0]
	layout.changes.is_left_handed = true
	check_equal(layout.place_of(attack, SCREEN), Vector2(attack.from_corner.x, SCREEN.y - attack.from_corner.y))
	check_equal(layout.stick_place(SCREEN).x, SCREEN.x - layout.stick_from_corner.x)
	check(layout.is_for_stick(Vector2(1500, 300), SCREEN), "the right thumb does not steer")
	check(not layout.is_for_stick(Vector2(100, 300), SCREEN), "the left thumb still steers")


func test_a_moved_button_stays_where_it_was_put() -> void:
	var layout := _layout()
	for is_left_handed: bool in [false, true]:
		layout.changes.is_left_handed = is_left_handed
		layout.move(layout.buttons[0], Vector2(900, 200), SCREEN)
		check_equal(layout.place_of(layout.buttons[0], SCREEN), Vector2(900, 200))


func test_no_button_leaves_the_screen() -> void:
	var layout := _layout()
	layout.move(layout.buttons[0], Vector2(5000, -80), SCREEN)
	var radius := layout.buttons[0].radius
	check_equal(layout.place_of(layout.buttons[0], SCREEN), Vector2(SCREEN.x - radius, radius))


func test_no_button_may_cover_another() -> void:
	var layout := _layout()
	for share: float in TouchChanges.SIZES:
		layout.changes.size_share = share
		for button in layout.buttons:
			check(layout.is_free(button, SCREEN), "%s is covered at the size %s" % [button.action, share])
	layout.changes.size_share = 1.0
	for taken: Vector2 in [layout.place_of(layout.buttons[1], SCREEN), layout.stick_place(SCREEN),
			layout.pause_place(SCREEN)]:
		layout.move(layout.buttons[0], taken, SCREEN)
		check(not layout.is_free(layout.buttons[0], SCREEN), "a button covers what is at %s" % taken)


func test_the_changes_are_remembered() -> void:
	var file := "user://touch_controls_test.json"
	var progress := SavedProgress.new(file)
	progress.touch.size_share = 1.2
	progress.touch.is_left_handed = true
	progress.touch.moved[&"jump"] = Vector2(500, 200)
	progress.save()
	var again := SavedProgress.new(file)
	again.load_from_disk()
	check_equal(again.touch.size_share, 1.2)
	check(again.touch.is_left_handed, "the hand is forgotten")
	check_equal(again.touch.moved, progress.touch.moved)
	DirAccess.remove_absolute(file)


func test_damaged_changes_are_left_out() -> void:
	var changes := TouchChanges.new()
	changes.read({"size_share": 900, "is_left_handed": "x", "moved": {"jump": [1], "attack": "far"}})
	check_equal(changes.size_share, 1.0)
	check(not changes.is_left_handed and changes.moved.is_empty(), "something damaged was used")


func _layout() -> TouchLayoutDefinition:
	return ConfigRepository.new("res://config", ControllerTypes.settings()).load_all().catalog.touch_layout
