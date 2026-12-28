extends TestSuite


func test_a_notch_leaves_the_same_space_on_both_sides() -> void:
	var insets := SafeArea.insets_for(
		Vector2(2400, 1080), Rect2(120, 0, 2280, 1040), Vector2(1600, 720))
	check_near(insets.position.x, 80.0, 0.01)
	check_near(insets.size.x, 80.0, 0.01)
	check_near(insets.size.y, 26.67, 0.01)


func test_a_screen_without_a_notch_leaves_no_space() -> void:
	var screen := Vector2(1280, 720)
	check_equal(SafeArea.insets_for(screen, Rect2(Vector2.ZERO, screen), screen), Rect2())
