extends TestSuite


func test_every_screen_shows_the_whole_fight() -> void:
	for shape: float in [4.0 / 3.0, 3.0 / 2.0, 16.0 / 9.0, 20.0 / 9.0]:
		check_equal(_half_width(shape) > LevelRun.HALF_VIEW, true)


func test_enemies_enter_from_out_of_sight_on_the_widest_phone() -> void:
	check_equal(_half_width(20.0 / 9.0) < LevelRun.ENTRY_DISTANCE, true)


## Half of the level that is seen at the middle of the path, in metres.
func _half_width(shape: float) -> float:
	var camera := SideCamera.new()
	camera.fit(shape)
	var result := tan(deg_to_rad(camera.fov / 2.0)) * shape * SideCamera.OFFSET.z
	camera.free()
	return result
