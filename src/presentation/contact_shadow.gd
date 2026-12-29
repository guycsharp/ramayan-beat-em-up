## The shadow under a character. It stays on the ground when the character jumps.
class_name ContactShadow
extends MeshInstance3D

const SHADER := preload("res://src/presentation/contact_shadow.gdshader")
const ABOVE_GROUND := 0.02
## Depth is drawn larger than life, because the camera sees the ground at a low angle.
const SHAPE := Vector2(1.5, 0.75)

var _actor: Node3D


## height is how tall the character is, and body_metres how far a long body sticks out.
func attach_to(actor: Node3D, height: float, body_metres := 0.0) -> void:
	_actor = actor
	var plane := PlaneMesh.new()
	plane.size = SHAPE * height / 1.85 + Vector2(body_metres, 0.0)
	mesh = plane
	var look := ShaderMaterial.new()
	look.shader = SHADER
	# Drawn after the scenery behind the characters.
	look.render_priority = 1
	material_override = look
	top_level = true
	actor.add_child(self)
	_process(0.0)


func _process(_delta: float) -> void:
	global_position = Vector3(_actor.global_position.x, ABOVE_GROUND, _actor.global_position.z)
