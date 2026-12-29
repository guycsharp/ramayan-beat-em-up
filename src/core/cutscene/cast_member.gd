## Someone or something that is brought in for a cutscene.
class_name CastMember
extends RefCounted

## A name in config/models. Empty for a painting.
var model := &""
## A painting cut out in assets. Empty for a model.
var picture := ""
var picture_metres := 0.0
## Where they stand: along the level, up, and towards the camera, from where the scene happens.
var place := Vector3.ZERO
## 1 for right and -1 for left.
var facing := 1
var is_shown := true
