extends TestSuite

const SOURCE := "res://src"

var _catalog: DefinitionCatalog
var _languages := Languages.new()


func _init() -> void:
	_catalog = ConfigRepository.new("res://config", ControllerTypes.settings()).load_all().catalog
	_languages.use(_catalog.languages)


func test_every_language_has_every_word() -> void:
	var english := _catalog.languages[LanguageDefinition.FALLBACK]
	check(_catalog.languages.size() >= 3, "a language is missing")
	for language: LanguageDefinition in _catalog.languages.values():
		for key in english.texts:
			check(language.texts.has(key), "%s has no %s" % [language.id, key])


func test_english_has_every_word_the_code_names() -> void:
	var texts := _catalog.languages[LanguageDefinition.FALLBACK].texts
	var groups := {}
	for key in texts:
		groups[String(key).get_slice(".", 0)] = true
	var named := RegEx.create_from_string("\"([a-z]+)\\.[a-z_]+\"")
	var count := 0
	for file in _files_in(SOURCE):
		for found in named.search_all(FileAccess.get_file_as_string(file)):
			var key := found.get_string().trim_prefix("\"").trim_suffix("\"")
			if groups.has(found.get_string(1)) and not key.ends_with(".json"):
				count += 1
				check(texts.has(StringName(key)), "%s names %s" % [file, key])
	check(count > 60, "only %d words were found in the code" % count)


func test_the_fonts_have_every_letter() -> void:
	for file in Languages.FONTS:
		var font := load(file) as Font
		for language: LanguageDefinition in _catalog.languages.values():
			var missing := {}
			for text: String in language.texts.values() + [language.name]:
				for index in text.length():
					if not _has_letter(font, text.unicode_at(index)):
						missing[text[index]] = true
			check(missing.is_empty(), "%s has no %s for %s" % [file, missing.keys(), language.id])


func test_names_follow_the_language() -> void:
	_languages.speak(&"hi")
	check_equal(_catalog.characters[&"rama"].display_name, "राम")
	_languages.speak(&"ta")
	check_equal(_catalog.characters[&"rama"].display_name, "ராமர்")
	_languages.speak(&"en")
	check_equal(_catalog.characters[&"rama"].display_name, "Rama")


func test_a_word_that_is_not_translated_yet_is_shown_in_english() -> void:
	_catalog.languages[&"hi"].texts.erase(&"menu.back")
	_languages.use(_catalog.languages)
	_languages.speak(&"hi")
	check_equal(Texts.of(&"menu.back"), "Back")
	_languages.speak(&"en")


func test_a_misspelt_word_is_reported() -> void:
	var result := ConfigResult.new()
	result.catalog = _catalog
	_catalog.languages[&"ta"].texts[&"menu.bakc"] = "x"
	_catalog.languages[&"ta"].texts[&"fight.fallen"] = "x"
	LanguageChecker.check(result)
	check_equal(result.errors.size(), 2)


func test_the_languages_are_in_one_list_in_alphabetical_order() -> void:
	var bengali := LanguageDefinition.new()
	bengali.id = &"bn"
	bengali.name = "বাংলা"
	bengali.english_name = "Bengali"
	_catalog.languages[bengali.id] = bengali
	_languages.speak(&"hi")
	var page := GameMenus.new(_catalog, SavedProgress.new()).languages()
	var list := page.find_children("*", "OptionButton", true, false)[0] as OptionButton
	var names: Array[String] = []
	for index in list.item_count:
		names.append(list.get_item_text(index))
	check_equal(names, ["বাংলা (Bengali)", "English", "Français (French)", "हिन्दी (Hindi)", "தமிழ் (Tamil)"] as Array[String])
	check_equal(list.get_item_text(list.selected), "हिन्दी (Hindi)")
	var chosen: Array[StringName] = []
	page.chosen.connect(func(language: StringName) -> void: chosen.append(language))
	list.item_selected.emit(4)
	check_equal(chosen, [&"ta"] as Array[StringName])
	page.free()
	_languages.speak(&"en")


func test_the_titles_of_the_practice_fit_the_screen() -> void:
	var font := load(Languages.FONTS[0]) as Font
	for language: StringName in _catalog.languages:
		_languages.speak(language)
		for move in Practice.STEPS:
			var title := LevelSession.practice_title(move)
			var width := font.get_string_size(
				title, HORIZONTAL_ALIGNMENT_LEFT, -1, Banner.TITLE_SIZE).x
			check(width <= Banner.SUBTITLE_WIDTH, "\"%s\" is %d wide" % [title, width])
	_languages.speak(&"en")


func test_the_level_names_fit_their_buttons() -> void:
	var room := ChoiceMenu.SMALL_BUTTON_SIZE.x - 2.0 * MenuStyle.BUTTON_END * 0.6
	for id: StringName in _catalog.languages:
		_languages.speak(id)
		for index in _catalog.campaign.size():
			var text := Texts.of(&"menu.level_in_list", {
				"number": index + 1, "name": _catalog.levels[_catalog.campaign[index]].display_name})
			var width := MenuStyle.TITLE_FONT.get_string_size(
				text, HORIZONTAL_ALIGNMENT_LEFT, -1, ChoiceMenu.SMALL_FONT_SIZE).x
			check(width <= room, "\"%s\" is %d wide, and there is room for %d" % [text, width, room])
	_languages.speak(&"en")


func test_the_choices_of_the_menus_fit_their_buttons() -> void:
	var room := ChoiceMenu.BUTTON_SIZE.x - 2.0 * MenuStyle.BUTTON_END * 0.6
	for language: LanguageDefinition in _catalog.languages.values():
		_languages.speak(language.id)
		var labels := [Texts.of(&"settings.language", {"language": language.name}),
			Texts.of(&"controls.title")]
		for difficulty: String in ["very_easy", "easy", "normal", "hard"]:
			labels.append(Texts.of(&"settings.difficulty", {
				"difficulty": Texts.of("settings.%s" % difficulty)}))
		for choice: StringName in [&"continue", &"story", &"free_play", &"settings", &"quit",
				&"begin_again", &"choose_level", &"back", &"resume", &"restart", &"leave", &"return"]:
			labels.append(Texts.of("menu.%s" % choice))
		for label: String in labels:
			var width := MenuStyle.TITLE_FONT.get_string_size(
				label, HORIZONTAL_ALIGNMENT_LEFT, -1, MenuStyle.BUTTON_FONT_SIZE).x
			check(width <= room, "\"%s\" is %d wide, and there is room for %d" % [label, width, room])
	_languages.speak(&"en")


func test_the_word_on_the_sign_fits_its_cloth() -> void:
	for id: StringName in _catalog.languages:
		_languages.speak(id)
		var width := MenuStyle.TITLE_FONT.get_string_size(
			Texts.of(&"fight.go"), HORIZONTAL_ALIGNMENT_LEFT, -1, GoSign.SMALLEST_TEXT).x
		check(width <= GoSign.CLOTH.size.x * GoSign.WIDTH, "%s is too long" % Texts.of(&"fight.go"))
	_languages.speak(&"en")


func _has_letter(font: Font, letter: int) -> bool:
	return font.has_char(letter) or font.fallbacks.any(
		func(other: Font) -> bool: return other.has_char(letter))


func _files_in(folder: String) -> PackedStringArray:
	var result := PackedStringArray()
	for file in DirAccess.get_files_at(folder):
		if file.get_extension() == "gd":
			result.append(folder.path_join(file))
	for inner in DirAccess.get_directories_at(folder):
		result.append_array(_files_in(folder.path_join(inner)))
	return result
