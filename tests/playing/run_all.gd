## Runs every test that plays the game, several at the same time:
##   godot --headless --path . --script res://tests/playing/run_all.gd
extends SceneTree

const AT_ONCE := 8
const LEVELS := 25
const LANGUAGES: Array[String] = ["en", "fr", "hi", "ta"]

var _waiting: Array[PackedStringArray] = []
## Process number to what it runs.
var _running: Dictionary[int, String] = {}
var _failed: Array[String] = []


func _init() -> void:
	_waiting.append(PackedStringArray(["menu_flow"]))
	_waiting.append(PackedStringArray(["gamepad_flow"]))
	_waiting.append(PackedStringArray(["vibration_flow"]))
	_waiting.append(PackedStringArray(["touch_flow", Device.AS_PHONE]))
	for language in LANGUAGES:
		_waiting.append(PackedStringArray(["pages_fit", language]))
		_waiting.append(PackedStringArray(["pages_fit", language, Device.AS_PHONE]))
	for level in LEVELS:
		_waiting.append(PackedStringArray(["play_level", str(level + 1)]))
		_waiting.append(PackedStringArray(["play_level", str(level + 1), "beginner"]))


func _process(_delta: float) -> bool:
	for process: int in _running.keys():
		if OS.is_process_running(process):
			continue
		var has_passed := OS.get_process_exit_code(process) == 0
		print("ok      " if has_passed else "FAILED  ", _running[process])
		if not has_passed:
			_failed.append(_running[process])
		_running.erase(process)
	while _running.size() < AT_ONCE and not _waiting.is_empty():
		_begin(_waiting.pop_front())
	OS.delay_msec(100)
	if not _running.is_empty():
		return false
	print("%d problems" % _failed.size())
	quit(1 if not _failed.is_empty() else 0)
	return true


func _begin(test: PackedStringArray) -> void:
	var arguments := PackedStringArray([
		"--headless", "--fixed-fps", "60", "--path", ProjectSettings.globalize_path("res://"),
		"--script", "res://tests/playing/%s.gd" % test[0], "--"])
	arguments.append_array(test.slice(1))
	_running[OS.create_process(OS.get_executable_path(), arguments)] = " ".join(test)
