## Looks at every page and every large text in one language, and reports what leaves the screen:
## -- en, and for a phone: -- en phone
extends "res://tests/playing/playing_test.gd"

const SCREENS: Dictionary[StringName, Vector2i] = {
	DefinitionCatalog.COMPUTER: Vector2i(1280, 720),
	DefinitionCatalog.PHONE: Vector2i(1600, 720),
}


func play() -> void:
	# A window without graphics has another size, and the pages would be measured for that.
	root.content_scale_mode = Window.CONTENT_SCALE_MODE_DISABLED
	root.size = SCREENS[Device.kind()]
	await frames(2)
	main._languages.speak(StringName(OS.get_cmdline_user_args()[0]))
	main._progress.story_level = &"dandaka_forest"
	main._progress.free_level = &"dandaka_forest"
	await _check_pages()
	for is_large: bool in [false, true]:
		ScreenText.is_large = is_large
		await _check_large_texts()
		await _check_scenes()


func _check_pages() -> void:
	var menus: GameMenus = main._menus
	var pages: Dictionary[String, MenuPage] = {
		"start": menus.start(&""), "story": menus.story(), "free play": menus.free_play(),
		"levels": menus.levels(), "settings": menus.settings(), "controls": menus.controls(),
		"comfort": menus.comfort(), "sound": menus.sound(), "keys": menus.keys(), "touch": menus.touch(), "question": menus.question(GameMenus.RESTART),
		"languages": menus.languages(), "pause": menus.pause(true), "ending": menus.ending(),
		"heroes": menus.heroes(_catalog().levels[&"dandaka_forest"]),
	}
	for page: String in pages:
		root.add_child(pages[page])
		await frames(3)
		# The text below the buttons is about the one that is chosen.
		for button: Button in pages[page].find_children("*", "Button", true, false):
			button.grab_focus()
			await frames(1)
			_check_inside(pages[page], "the page " + page)
		pages[page].free()


func _check_large_texts() -> void:
	var banner := Banner.new()
	root.add_child(banner)
	for level: LevelDefinition in _catalog().levels.values():
		banner.announce(level.display_name, level.intro)
		await frames(2)
		_check_inside(banner, "the beginning of " + level.id)
	for move in Practice.STEPS:
		banner.announce(LevelSession.practice_title(move), "")
		await frames(2)
		_check_inside(banner, "the practice of " + move)
	for magic: MagicDefinition in _catalog().magic.values():
		banner.announce_in_fight(magic.display_name, magic.meaning, 1.0)
		await frames(2)
		_check_inside(banner, "the magic " + magic.id)
	banner.show_stars(LevelStars.MOST)
	for level: LevelDefinition in _catalog().levels.values():
		banner.announce(level.victory, "%s\n%s" % [
			level.outro, Texts.of(&"fight.key_to_go_on", {"keys": "Enter"})])
		await frames(2)
		_check_inside(banner, "the end of " + level.id)
	banner.free()


func _check_scenes() -> void:
	var line := Label.new()
	ScreenText.style(line, _catalog().screen_sizes[Device.kind()].cutscene_text)
	line.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	root.add_child(line)
	var speaker := Label.new()
	ScreenText.style(speaker, roundi(
		_catalog().screen_sizes[Device.kind()].cutscene_text * CutscenePlayer.SPEAKER_SHARE))
	speaker.text = "Rama"
	root.add_child(speaker)
	line.size.x = SCREENS[Device.kind()].x * 0.86
	for scene: CutsceneDefinition in _catalog().cutscenes.values():
		for step in scene.steps:
			if step.text_key != &"":
				line.text = Texts.of(step.text_key)
				await frames(1)
				var height := line.get_combined_minimum_size().y
				if step.speaker != &"":
					height += speaker.get_combined_minimum_size().y
				check(height <= SCREENS[Device.kind()].y * CutscenePlayer.lower_share(
					_catalog().screen_sizes[Device.kind()]),
					"%s is too long" % step.text_key)
	line.free()
	speaker.free()


func _check_inside(page: Node, what: String) -> void:
	var screen := root.get_visible_rect().grow(1.0)
	for kind: String in ["PanelContainer", "Label", "StarRow"]:
		for part: Control in page.find_children("*", kind, true, false):
			var is_empty := part is Label and (part as Label).text == ""
			if part.is_visible_in_tree() and not is_empty:
				check(screen.encloses(part.get_global_rect()),
					"%s leaves the screen: %s %s" % [what, kind, part.get_global_rect()])


func _catalog() -> DefinitionCatalog:
	return main._catalog
