## What makes the game easier to see and to bear.
extends TestSuite

var _catalog := ConfigRepository.new("res://config", ControllerTypes.settings()).load_all().catalog


func test_the_bar_warns_when_little_health_is_left() -> void:
	var hero := Actor.new()
	hero.setup(_catalog.characters[&"rama"], Battle.new(_catalog, Rect2(0, -2, 9, 4)), Controller.new())
	var bar := HealthBar.new(Color.GREEN, HORIZONTAL_ALIGNMENT_LEFT, 0.33)
	bar.watch(hero)
	check(not bar.is_low(), "it warns a healthy hero")
	hero.health.current = 34
	check(not bar.is_low(), "it warns too early")
	hero.health.current = 33
	check(bar.is_low(), "it does not warn")
	hero.health.current = 0
	check(not bar.is_low(), "it warns someone who has fallen")
	bar.free()
	hero.free()


func test_an_arrow_points_to_who_is_outside_the_screen() -> void:
	check_equal(EdgeArrows.side_of(-5.0, 1280.0), -1)
	check_equal(EdgeArrows.side_of(1300.0, 1280.0), 1)
	check_equal(EdgeArrows.side_of(600.0, 1280.0), 0)


func test_the_camera_keeps_still_for_who_wants_that() -> void:
	var camera := SideCamera.new()
	camera.shakes = false
	camera.shake()
	camera._process(0.05)
	check_equal(camera.v_offset, 0.0)
	camera.shakes = true
	camera.shake()
	camera._process(0.05)
	check(camera.v_offset != 0.0, "the camera never shakes")
	camera.free()


func test_large_text_is_larger() -> void:
	var label := Label.new()
	ScreenText.style(label, 20)
	check_equal(label.get_theme_font_size("font_size"), 20)
	ScreenText.is_large = true
	ScreenText.style(label, 20)
	check_equal(label.get_theme_font_size("font_size"), roundi(20 * ScreenText.LARGE))
	ScreenText.is_large = false
	label.free()


func test_the_line_of_keys_keeps_its_size() -> void:
	var overlay := MessageOverlay.new()
	ScreenText.is_large = true
	ScreenText.refresh(overlay)
	check_equal(overlay._hint.get_theme_font_size("font_size"), 20)
	ScreenText.is_large = false
	overlay.free()


func test_the_choices_are_remembered() -> void:
	var file := "user://comfort_test.json"
	var progress := SavedProgress.new(file)
	check(progress.shakes and not progress.has_large_text, "the game begins with other settings")
	progress.shakes = false
	progress.has_large_text = true
	progress.save()
	var again := SavedProgress.new(file)
	again.load_from_disk()
	check(not again.shakes and again.has_large_text, "the choices are forgotten")
	DirAccess.remove_absolute(file)
