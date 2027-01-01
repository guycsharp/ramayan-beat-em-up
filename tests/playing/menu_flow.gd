## Goes through the menus, and wins, falls, pauses and changes the hero.
extends "res://tests/playing/playing_test.gd"

const LEVEL := &"dandaka_forest"


func play() -> void:
	await _free_play()
	await _story()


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
