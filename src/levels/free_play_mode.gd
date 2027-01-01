## The player picks any hero, who then plays every level until another is picked.
class_name FreePlayMode
extends GameMode

var _hero: StringName


func choose(hero: StringName) -> void:
	_hero = hero


func asks_for_hero() -> bool:
	return _hero.is_empty()


func hero_for(_level: LevelDefinition) -> StringName:
	return _hero
