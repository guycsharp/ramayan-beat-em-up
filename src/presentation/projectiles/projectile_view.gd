## Base for the scenes in assets/projectiles. Built from simple painted shapes.
@abstract
class_name ProjectileView
extends Node3D

@export var turns_per_second := 0.0

var _parts := Node3D.new()


func _init() -> void:
	add_child(_parts)
	_build()


func attach_to(projectile: Projectile) -> void:
	scale.x = projectile.direction
	projectile.add_child(self)


func _process(delta: float) -> void:
	_parts.rotation.z -= TAU * turns_per_second * delta


## Subclasses add their parts here, pointing along x.
@abstract func _build() -> void


func _add(mesh: Mesh, color: Color, x: float) -> MeshInstance3D:
	var instance := MeshInstance3D.new()
	instance.mesh = mesh
	instance.material_override = PaintedStyle.character(color)
	instance.position.x = x
	_parts.add_child(instance)
	return instance
