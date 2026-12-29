## Which 3D file a character uses, as described in config/models.
class_name ModelDefinition
extends RefCounted

var id: StringName
var file: String
var scale: float
## Turns every colour of the model round the colour wheel, to make a variant of it.
var hue_shift_degrees := 0.0
## Null for someone who walks on their own feet.
var mount: MountDefinition
## Animation name used by the game to the name inside the model file.
var animations: Dictionary[StringName, StringName] = {}
var stand_in: StandInDefinition
