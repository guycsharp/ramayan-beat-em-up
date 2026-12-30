extends TestSuite

const SCREEN := Vector2(1600, 720)


func test_the_stick_goes_where_the_thumb_lands() -> void:
	check_equal(TouchControls.stick_middle(Vector2(400, 300), SCREEN, 95.0), Vector2(400, 300))


func test_the_stick_stays_on_the_screen() -> void:
	check_equal(TouchControls.stick_middle(Vector2(10, 715), SCREEN, 95.0), Vector2(95, 625))
