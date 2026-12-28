## Slows everything almost to a stop for a moment when a hit lands, to give it weight.
class_name HitPause
extends Node

const SLOW_SPEED := 0.05

var _seconds: float
var _pauses := 0


func _init(seconds: float) -> void:
	_seconds = seconds


func play() -> void:
	if _seconds <= 0.0:
		return
	_pauses += 1
	Engine.time_scale = SLOW_SPEED
	await get_tree().create_timer(_seconds, true, false, true).timeout
	_pauses -= 1
	if _pauses == 0:
		Engine.time_scale = 1.0


func _exit_tree() -> void:
	Engine.time_scale = 1.0
