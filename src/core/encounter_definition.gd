## A group of enemies that appears when the hero gets this far.
class_name EncounterDefinition
extends RefCounted

var at_metres: float
var characters: Array[StringName] = []
## Whether the first of the characters is a boss. The others only help.
var is_boss := false
## How many fight at the same time. The others come in as these fall. 0 means all.
var at_once := 0
## Who the boss turns into when beaten, on the same spot. Empty for one who stays beaten.
var changes_into := &""
## The cutscene that shows the change. Empty for none.
var change_scene := &""
## The cutscene after the boss is beaten for good. Empty for none.
var defeat_scene := &""
## The words shown when it begins. Empty for an ordinary wave.
var title_key := &""
