## Decides who plays each level. Add a new way to play by adding a subclass.
@abstract
class_name GameMode
extends RefCounted


## Whether the player must pick a hero before the next level.
@abstract func asks_for_hero() -> bool


@abstract func hero_for(level: LevelDefinition) -> StringName


## Whether the levels follow each other as one story, which is remembered and has an end.
func is_story() -> bool:
	return false
