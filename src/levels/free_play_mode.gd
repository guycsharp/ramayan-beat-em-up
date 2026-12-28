## The player picks any hero for any level.
class_name FreePlayMode
extends GameMode

var _hero: StringName


func choose(hero: StringName) -> void:
	_hero = hero


func asks_for_hero() -> bool:
	return true


func hero_for(_level: LevelDefinition) -> StringName:
	return _hero
