## Picks the next attack in a combo and forgets the combo after a pause.
class_name ComboTracker
extends RefCounted

var _attacks: Array[AttackDefinition]
var _window_seconds: float
var _next_index := 0
var _seconds_since_attack := 0.0


func _init(attacks: Array[AttackDefinition], window_seconds: float) -> void:
	_attacks = attacks
	_window_seconds = window_seconds


## Fights on with other attacks, from the first of them.
func change_attacks(attacks: Array[AttackDefinition]) -> void:
	_attacks = attacks
	_next_index = 0


func start_again() -> void:
	_next_index = 0


func has_attacks() -> bool:
	return not _attacks.is_empty()


func take_next_attack() -> AttackDefinition:
	var attack := _attacks[_next_index]
	_next_index = (_next_index + 1) % _attacks.size()
	_seconds_since_attack = 0.0
	return attack


## Call while the character is not attacking.
func rest(delta: float) -> void:
	_seconds_since_attack += delta
	if _seconds_since_attack > _window_seconds:
		_next_index = 0


## How far the next attack reaches, counting the rush forward, along the level and in depth.
func next_reach() -> Vector2:
	if _attacks.is_empty():
		return Vector2.ZERO
	var attack := _attacks[_next_index]
	return Vector2(attack.reach_metres + attack.lunge_metres, attack.depth_metres)
