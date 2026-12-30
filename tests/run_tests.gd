## Runs every test without graphics:
##   godot --headless --path . --script res://tests/run_tests.gd
extends SceneTree

const SUITES: Array[Script] = [
	preload("res://tests/config_test.gd"),
	preload("res://tests/combo_test.gd"),
	preload("res://tests/actor_test.gd"),
	preload("res://tests/damage_test.gd"),
	preload("res://tests/fight_test.gd"),
	preload("res://tests/magic_test.gd"),
	preload("res://tests/level_test.gd"),
	preload("res://tests/game_mode_test.gd"),
	preload("res://tests/safe_area_test.gd"),
	preload("res://tests/touch_controls_test.gd"),
	preload("res://tests/camera_test.gd"),
	preload("res://tests/boss_moves_test.gd"),
	preload("res://tests/saved_progress_test.gd"),
	preload("res://tests/cutscene_test.gd"),
	preload("res://tests/menu_test.gd"),
]


func _init() -> void:
	var count := 0
	var failures: Array[String] = []
	for script in SUITES:
		for method in script.get_script_method_list():
			var test_name: String = method.name
			if not test_name.begins_with("test_"):
				continue
			var suite: TestSuite = script.new()
			suite.current_test = test_name
			suite.call(test_name)
			failures.append_array(suite.failures)
			count += 1
	for failure in failures:
		printerr("FAILED ", failure)
	print("%d tests run, %d problems" % [count, failures.size()])
	quit(1 if not failures.is_empty() or count == 0 else 0)
