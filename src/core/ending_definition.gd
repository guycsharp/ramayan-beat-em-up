## What is shown after the last level of story mode, as described in config/game.json.
class_name EndingDefinition
extends RefCounted

var title: String
var text: String
## The level whose scenery it is shown in.
var level: StringName
## Who stands there, from left to right.
var heroes: Array[StringName] = []
