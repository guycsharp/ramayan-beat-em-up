## Decides who plays each level. Add a new way to play by adding a subclass.
@abstract
class_name GameMode
extends RefCounted


## Whether the player picks a hero before each level.
@abstract func asks_for_hero() -> bool


@abstract func hero_for(level: LevelDefinition) -> StringName
