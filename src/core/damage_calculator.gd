## The damage formula. Every number in it comes from the config files.
class_name DamageCalculator
extends RefCounted

var _minimum_damage: float
var _difficulty: DifficultyDefinition


func _init(minimum_damage: float, difficulty: DifficultyDefinition) -> void:
	_minimum_damage = minimum_damage
	_difficulty = difficulty


func damage(
	attack: AttackDefinition, attacker: CharacterDefinition, target: CharacterDefinition
) -> int:
	var amount := attack.damage * attacker.power
	if attacker.team == CharacterDefinition.ENEMIES:
		amount *= _difficulty.enemy_damage
	amount *= 1.0 - target.resistances.get(attack.damage_type, 0.0)
	return roundi(maxf(amount, _minimum_damage))


## How far a moment brings the next strike of a character who chooses its own moments.
func seconds_towards_attack(seconds: float, character: CharacterDefinition) -> float:
	if character.team == CharacterDefinition.ENEMIES:
		return seconds * _difficulty.enemy_attack_rate
	return seconds


func starting_health(character: CharacterDefinition) -> int:
	if character.team == CharacterDefinition.ENEMIES:
		return ceili(character.max_health * _difficulty.enemy_health)
	return ceili(character.max_health)
