## A short scene played with the game's own characters, as described in config/cutscenes.
class_name CutsceneDefinition
extends RefCounted

## Names a level gives to those who are already there when the scene begins.
const HERO := &"hero"
const BEATEN := &"beaten"
const ARRIVING := &"arriving"

var id: StringName
## The scene only makes sense for this hero. Empty when anyone may play it.
var needs_hero := &""
## Those who are only here for this scene, by the name the cues use.
var cast: Dictionary[StringName, CastMember] = {}
## Paintings of the place itself that the cues use, by the names the scenery gives them.
var props: Array[StringName] = []
var steps: Array[CutsceneStep] = []
