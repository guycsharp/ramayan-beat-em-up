## Turns the vibration off and on in the settings, and lets the hero be hit.
extends "res://tests/playing/playing_test.gd"

var _felt: Array[int] = []


func play() -> void:
	main._vibration._shake = func(milliseconds: int) -> void: _felt.append(milliseconds)
	main._start_story(&"dandaka_forest")
	await frames(3)
	_hit()
	check(_felt.size() == 1, "a hit is not felt")
	main._change_vibration()
	_hit()
	check(_felt.size() == 1, "a hit is felt with the vibration off")
	main._screen._camera.shake()
	check(_felt.size() == 1, "a shake is felt with the vibration off")
	main._change_vibration()
	check(_felt.size() == 2, "turning it on is not felt")
	main._screen._camera.shake()
	check(_felt.size() == 3, "a shake is not felt")


func _hit() -> void:
	main._screen._run._hero.damaged.emit(1)
