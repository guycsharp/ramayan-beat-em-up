## A ball of fire thrown by hand, with its flames trailing behind.
class_name FireView
extends ProjectileView

const FLAME := preload("res://assets/effects/magic/burst_fire.png")

@export var flame_height := 1.3


func _build() -> void:
	var flame := MagicSprite.new(FLAME, flame_height)
	# The painting stands on its bright end, which should lead.
	flame.rotation.z = PI / 2.0
	flame.position = Vector3(-flame_height * 0.3, 0.15, 0.0)
	_parts.add_child(flame)
