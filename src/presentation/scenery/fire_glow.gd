## The light a fire throws on the air and the ground around it.
class_name FireGlow
extends Node3D

const SHADER := preload("res://src/presentation/scenery/fire_glow.gdshader")


## at is where the fire stands, and height is how tall it is.
func _init(at: Vector3, height: float) -> void:
	position = at
	var air := QuadMesh.new()
	air.size = Vector2.ONE * height * 4.0
	_add(air, Vector3(0.0, height * 0.6, 0.05), 0.45)
	var ground := PlaneMesh.new()
	ground.size = Vector2(height * 6.0, height * 5.0)
	_add(ground, Vector3(0.0, 0.03, 0.5), 0.5)


func _add(mesh: Mesh, offset: Vector3, strength: float) -> void:
	var look := ShaderMaterial.new()
	look.shader = SHADER
	look.render_priority = 2
	look.set_shader_parameter(&"strength", strength)
	look.set_shader_parameter(&"phase", position.x)
	var instance := MeshInstance3D.new()
	instance.mesh = mesh
	instance.material_override = look
	instance.position = offset
	add_child(instance)
