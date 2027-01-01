extends TestSuite

const FILE := "user://key_changes_test.json"

var _catalog: DefinitionCatalog


func _init() -> void:
	_catalog = ConfigRepository.new("res://config", ControllerTypes.settings()).load_all().catalog


func test_a_new_key_takes_the_place_of_the_first_one() -> void:
	KeyChanges.change(_catalog.controls, &"dodge", "H")
	check_equal(_catalog.controls[&"dodge"], PackedStringArray(["H", "Shift"]))


func test_two_actions_trade_their_keys() -> void:
	KeyChanges.change(_catalog.controls, &"attack", "K")
	check_equal(_catalog.controls[&"attack"], PackedStringArray(["K"]))
	check_equal(_catalog.controls[&"magic"], PackedStringArray(["J"]))


func test_the_own_second_key_becomes_the_first() -> void:
	KeyChanges.change(_catalog.controls, &"dodge", "Shift")
	check_equal(_catalog.controls[&"dodge"], PackedStringArray(["Shift", "L"]))


func test_the_keys_of_the_menus_cannot_be_taken() -> void:
	for key: String in ["Enter", "Escape", "F5"]:
		check(not KeyChanges.change(_catalog.controls, &"attack", key), "%s was taken" % key)
	check(not KeyChanges.change(_catalog.gamepad, &"attack", "Start"), "Start was taken")
	check_equal(_catalog.controls[&"attack"], PackedStringArray(["J"]))


func test_a_press_has_the_name_that_the_files_use() -> void:
	var key := InputEventKey.new()
	key.physical_keycode = KEY_H
	check_equal(InputBindings.name_of(key), "H")
	var button := InputEventJoypadButton.new()
	button.button_index = JOY_BUTTON_LEFT_SHOULDER
	check_equal(InputBindings.name_of(button), "LB")
	check_equal(InputBindings.name_of(InputEventMouseMotion.new()), "")


func test_the_changes_are_kept() -> void:
	KeyChanges.change(_catalog.controls, &"attack", "H")
	KeyChanges.change(_catalog.gamepad, &"attack", "LB")
	var progress := SavedProgress.new(FILE)
	progress.keys = _catalog.controls
	progress.buttons = _catalog.gamepad
	progress.save()
	var again := SavedProgress.new(FILE)
	again.load_from_disk()
	var fresh := ConfigRepository.new("res://config", ControllerTypes.settings()).load_all().catalog
	KeyChanges.restore(fresh.controls, again.keys)
	KeyChanges.restore(fresh.gamepad, again.buttons)
	check_equal(fresh.controls, _catalog.controls)
	check_equal(fresh.gamepad, _catalog.gamepad)
	DirAccess.remove_absolute(FILE)


func test_damaged_changes_are_left_out() -> void:
	var file := FileAccess.open(FILE, FileAccess.WRITE)
	file.store_string('{"keys": {"attack": ["Nonsense"], "fly": ["H"], "jump": 3}, "buttons": []}')
	file.close()
	var progress := SavedProgress.new(FILE)
	progress.load_from_disk()
	var before := _catalog.controls.duplicate()
	KeyChanges.restore(_catalog.controls, progress.keys)
	check_equal(_catalog.controls, before)
	DirAccess.remove_absolute(FILE)
