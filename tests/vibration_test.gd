extends TestSuite

var _felt: Array[int] = []


func test_it_shakes_for_as_long_as_it_is_told() -> void:
	_vibration().play(40)
	check_equal(_felt, [40] as Array[int])


func test_it_keeps_still_when_it_is_turned_off() -> void:
	var vibration := _vibration()
	vibration.is_on = false
	vibration.play(40)
	check_equal(_felt, [] as Array[int])


func test_only_the_settings_of_a_phone_offer_it() -> void:
	var catalog := ConfigRepository.new("res://config", ControllerTypes.settings()).load_all().catalog
	for device: StringName in catalog.screen_sizes:
		var page := ComfortMenu.new(catalog.screen_sizes[device], SavedProgress.new())
		var chosen: Array[StringName] = []
		page.chosen.connect(func(choice: StringName) -> void: chosen.append(choice))
		for button: Button in page.find_children("*", "Button", true, false):
			button.pressed.emit()
		check_equal(ComfortMenu.VIBRATION in chosen, device == DefinitionCatalog.PHONE)
		page.free()


func test_the_line_says_whether_it_is_on() -> void:
	var catalog := ConfigRepository.new("res://config", ControllerTypes.settings()).load_all().catalog
	var languages := Languages.new()
	languages.use(catalog.languages)
	var progress := SavedProgress.new()
	var page := ComfortMenu.new(catalog.screen_sizes[DefinitionCatalog.PHONE], progress)
	var on := _texts(page)
	progress.vibrates = false
	page.show_choices(progress)
	check(on != _texts(page), "the line stays the same")
	page.free()


func _texts(page: MenuPage) -> Array:
	return page.find_children("*", "Button", true, false).map(
		func(button: Button) -> String: return button.text)


func _vibration() -> Vibration:
	return Vibration.new(func(milliseconds: int) -> void: _felt.append(milliseconds))
