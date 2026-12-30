## One level, as described in config/levels.
class_name LevelDefinition
extends RefCounted

var id: StringName
var display_name: String:
	get: return Texts.of(key(&"name"))
## One line of the story, shown when the level begins.
var intro: String:
	get: return Texts.of(key(&"intro"))
## One line shown when the level is won.
var outro: String:
	get:
		var own := Texts.if_any(key(&"outro"))
		return own if own != "" else Texts.of(&"fight.complete", {"level": display_name})
## The large words over that line.
var victory: String:
	get:
		var own := Texts.if_any(key(&"victory"))
		return own if own != "" else Texts.of(&"fight.victory")
## Cutscenes before the first step and after the last fight. Empty for none.
var opening_scene := &""
var closing_scene := &""
## Whether the hero flies through the level instead of walking.
var hero_flies := false
## A scene in assets/effects that the hero carries through the level, such as fire on a tail.
var hero_wears := ""
var scenery: String
var lighting: StringName
var music: StringName
var length_metres: float
## Who plays this level in story mode.
var story_hero: StringName
## Where fruit lies on the path, in metres from the start.
var fruit: Array[float] = []
## Waves and bosses together, in the order the hero meets them.
var encounters: Array[EncounterDefinition] = []


## Where config/languages has one of the level's texts, such as its name.
func key(part: StringName) -> StringName:
	return StringName("levels.%s.%s" % [id, part])
