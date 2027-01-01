## Lets a phone shake in the hand, unless the player has turned that off.
class_name Vibration
extends RefCounted

var is_on := true

var _shake: Callable


## shake gets the length in milliseconds.
func _init(shake: Callable) -> void:
	_shake = shake


func play(milliseconds: int) -> void:
	if is_on:
		_shake.call(milliseconds)
