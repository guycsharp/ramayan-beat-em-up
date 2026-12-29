## A group of enemies that appears when the hero gets this far.
class_name EncounterDefinition
extends RefCounted

var at_metres: float
var characters: Array[StringName] = []
## Whether the first of the characters is a boss. The others only help.
var is_boss := false
## How many fight at the same time. The others come in as these fall. 0 means all.
var at_once := 0
## Shown when it begins. Empty for an ordinary wave.
var title := ""
