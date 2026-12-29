## Something that goes wherever one bone of a character goes, but always stands upright.
class_name WornEffect
extends Node3D

var bone: StringName

var _skeleton: Skeleton3D
var _bone_index := -1


## Returns false when the character has no such bone.
func wear(skeleton: Skeleton3D) -> bool:
	_skeleton = skeleton
	_bone_index = skeleton.find_bone(bone)
	top_level = true
	return _bone_index >= 0


func _process(_delta: float) -> void:
	global_position = _skeleton.global_transform * _skeleton.get_bone_global_pose(_bone_index).origin
