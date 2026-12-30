extends TestSuite

var _catalog := ConfigRepository.new("res://config", ControllerTypes.settings()).load_all().catalog
var _languages := Languages.new()


func test_every_level_name_fits_on_its_button_in_every_language() -> void:
	_languages.use(_catalog.languages)
	for language: StringName in _catalog.languages:
		_languages.speak(language)
		for sizes: ScreenSizesDefinition in _catalog.screen_sizes.values():
			_check_level_names(sizes)
	_languages.speak(&"en")


func _check_level_names(sizes: ScreenSizesDefinition) -> void:
	for index in _catalog.campaign.size():
		var level := _catalog.levels[_catalog.campaign[index]]
		var label := Texts.of(
			&"menu.level_in_list", {"number": index + 1, "name": level.display_name})
		var button := MenuStyle.button(
			label, Vector2(sizes.list_button_width, sizes.list_button_height), sizes.list_text)
		var room := sizes.list_button_width - button.get_theme_stylebox("normal").get_minimum_size().x
		var width := MenuStyle.TITLE_FONT.get_string_size(
			label, HORIZONTAL_ALIGNMENT_LEFT, -1, sizes.list_text).x
		check(width <= room, "%s is %d wide, with room for %d" % [label, width, room])
		button.free()
