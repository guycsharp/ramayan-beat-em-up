## Goes through the menus, and wins, falls, pauses and changes the hero.
extends "res://tests/playing/playing_test.gd"

const LEVEL := &"dandaka_forest"


func play() -> void:
	await _free_play()
	await _story()
	await _questions()
	await _comfort()
	await _sound()
	await _keys()


func _free_play() -> void:
	main._start_free_play(LEVEL)
	await frames(3)
	check(_page(HeroMenu) != null, "a level from the list does not ask for the hero")
	await _choose(HeroMenu, &"sita")
	check(_hero() == &"sita", "the level does not start with the chosen hero")
	await _win()
	main._next_step.call()
	await frames(3)
	check(_hero() == &"sita" and _page(HeroMenu) == null, "the next level does not keep the hero")
	main._screen._run._next_encounter = 2
	await _change_hero()
	check(_page(HeroMenu) != null and not paused, "the pause menu does not lead to the heroes")
	main._go_back()
	await frames(3)
	check(_hero() == &"sita" and main._screen._fights_won == 2, "going back loses the hero's place")
	await _change_hero()
	await _choose(HeroMenu, &"hanuman")
	check(_hero() == &"hanuman" and main._screen._fights_won == 2, "a new hero loses the place")
	await _fall()
	check(_page(HeroMenu) != null, "a fall does not offer the heroes")
	await _choose(HeroMenu, &"rama")
	check(_hero() == &"rama" and main._screen._fights_won == 2, "the won fights do not stay won")
	main._show_start_menu()
	await frames(3)
	await _choose(ChoiceMenu, GameMenus.CONTINUE)
	check(_hero() == &"rama", "Continue does not keep the hero")


func _story() -> void:
	main._start_story(LEVEL)
	await frames(3)
	main._pause()
	await frames(3)
	check(_page(ChoiceMenu).find_children("*", "Button", true, false).size() == 4,
		"the story offers another hero")
	main._resume()
	await _fall()
	check(main._screen is LevelSession, "a fall in the story does not begin again")
	await _win()
	check(main._progress.stars_of(LEVEL) > 0, "a won level has no stars")


## Nothing that was won is lost by one wrong press.
func _questions() -> void:
	main._start_story(LEVEL)
	await frames(3)
	main._pause()
	await _choose(ChoiceMenu, GameMenus.RESTART)
	check(not paused, "it asks although nothing can be lost")
	for choice: StringName in [GameMenus.RESTART, GameMenus.LEAVE]:
		main._start_story(LEVEL)
		await frames(3)
		main._screen._run._next_encounter = 2
		main._pause()
		await _choose(ChoiceMenu, choice)
		check(paused and main._screen._run.fights_won() == 2, "%s does not ask" % choice)
		await _choose(ChoiceMenu, GameMenus.BACK)
		check(paused and main._screen._run.fights_won() == 2, "going back loses the fights")
		await _choose(ChoiceMenu, choice)
		await _choose(ChoiceMenu, choice)
		check(not paused, "%s does nothing" % choice)
		check(main._screen is not LevelSession or main._screen._run.fights_won() == 0,
			"%s keeps the fights" % choice)


func _comfort() -> void:
	main._start_story(LEVEL)
	await frames(3)
	main._pause()
	await _choose(ChoiceMenu, GameMenus.SETTINGS)
	await _choose(SettingsMenu, SettingsMenu.COMFORT)
	await _choose(ComfortMenu, ComfortMenu.SHAKING)
	check(not main._screen._camera.shakes, "the camera of a begun level still shakes")
	await _choose(ComfortMenu, ComfortMenu.LARGE_TEXT)
	check(ScreenText.is_large, "the text is not larger")
	await _choose(ComfortMenu, ComfortMenu.BACK)
	check(_page(SettingsMenu) != null, "the comfort page does not lead back")
	main._go_back()
	await frames(3)
	check(_page(ChoiceMenu) != null and paused, "the settings do not lead back")
	main._resume()


func _sound() -> void:
	main._show_start_menu()
	await frames(3)
	await _choose(ChoiceMenu, GameMenus.SETTINGS)
	await _choose(SettingsMenu, SettingsMenu.SOUND)
	(_page(SoundMenu) as SoundMenu).voices_changed.emit(0.3)
	await _choose(SoundMenu, SoundMenu.BACK)
	var saved := SavedProgress.new(_file)
	saved.load_from_disk()
	check(is_equal_approx(saved.voice_volume, 0.3), "the volume of the voices is not saved")
	check(_page(SettingsMenu) != null, "the sound page does not lead back")


func _keys() -> void:
	main._show_start_menu()
	await frames(3)
	await _choose(ChoiceMenu, GameMenus.SETTINGS)
	await _choose(SettingsMenu, SettingsMenu.CONTROLS)
	await _choose(ControlsPage, ControlsPage.CHANGE)
	await _choose(KeysMenu, &"attack")
	await _press_key(KEY_H)
	check(main._catalog.controls[&"attack"][0] == "H", "the key was not changed")
	check(_is_attack(KEY_H) and not _is_attack(KEY_J), "the new key does not attack")
	main._load_config()
	await frames(3)
	check(_is_attack(KEY_H), "the new key is forgotten")
	main._show_keys(main._show_menu, main._show_start_menu)
	await frames(3)
	await _choose(KeysMenu, &"attack")
	await _press_key(KEY_ESCAPE)
	check(_page(KeysMenu) != null and _is_attack(KEY_H), "Escape does not leave the key as it is")
	await _choose(KeysMenu, KeysMenu.RESET)
	check(_is_attack(KEY_J) and not _is_attack(KEY_H), "the first keys do not come back")


func _press_key(code: Key) -> void:
	for is_down: bool in [true, false]:
		var event := InputEventKey.new()
		event.physical_keycode = code
		event.keycode = code
		event.pressed = is_down
		Input.parse_input_event(event)
		await frames(2)


func _is_attack(code: Key) -> bool:
	var event := InputEventKey.new()
	event.physical_keycode = code
	event.pressed = true
	return event.is_action_pressed(&"attack")


func _change_hero() -> void:
	main._pause()
	await _choose(ChoiceMenu, GameMenus.CHANGE_HERO)


func _win() -> void:
	main._screen._run._finish(main._screen._run.won)
	await frames(3)
	if main._screen._cutscene != null:
		main._screen._cutscene.skip()
		await frames(3)
	check(main._next_step.is_valid(), "nothing follows a won level")


func _fall() -> void:
	main._screen._run._next_encounter = 2
	main._screen._run._finish(main._screen._run.lost)
	await frames(3)
	main._next_step.call()
	await frames(3)


func _choose(kind: Variant, choice: StringName) -> void:
	_page(kind).chosen.emit(choice)
	await frames(3)


func _page(kind: Variant) -> MenuPage:
	for page in main.find_children("*", "CanvasLayer", true, false):
		if is_instance_of(page, kind) and not page.is_queued_for_deletion():
			return page
	return null


func _hero() -> StringName:
	return main._screen._run._hero.definition.id if main._screen is LevelSession else &""
