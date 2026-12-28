## One level, as described in config/levels.
class_name LevelDefinition
extends RefCounted

var id: StringName
var display_name: String
var scenery: String
var lighting: StringName
var length_metres: float
## Who plays this level in story mode.
var story_hero: StringName
## Waves and bosses together, in the order the hero meets them.
var encounters: Array[EncounterDefinition] = []
