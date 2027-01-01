## Runs every test without graphics:
##   godot --headless --path . --script res://tests/run_tests.gd
## Names of files after -- run only those, so that several can run at the same time:
##   godot --headless --path . --script res://tests/run_tests.gd -- actor_test level_test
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
	preload("res://tests/language_test.gd"),
	preload("res://tests/stars_test.gd"),
	preload("res://tests/practice_test.gd"),
	preload("res://tests/gamepad_test.gd"),
	preload("res://tests/vibration_test.gd"),
	preload("res://tests/comfort_test.gd"),
	preload("res://tests/key_changes_test.gd"),
	preload("res://tests/voice_test.gd"),
]


func _init() -> void:
	var count := 0
	var failures: Array[String] = []
	var wanted := OS.get_cmdline_user_args()
	for script in SUITES:
		if not wanted.is_empty() and script.resource_path.get_file().get_basename() not in wanted:
			continue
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
