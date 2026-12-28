## A burning torch that tumbles through the air.
class_name TorchView
extends ProjectileView

const FLAME := preload("res://assets/effects/magic/burst_fire.png")
const LENGTH := 0.6
const FLAME_HEIGHT := 0.85


func _build() -> void:
	var stick := CylinderMesh.new()
	stick.top_radius = 0.05
	stick.bottom_radius = 0.035
	stick.height = LENGTH
	_add(stick, Color("#7a4a2c"), 0.0).rotation.z = -PI / 2.0
	var flame := MagicSprite.new(FLAME, FLAME_HEIGHT)
	flame.position.x = LENGTH / 2.0 + FLAME_HEIGHT * 0.32
	flame.rotation.z = -PI / 2.0
	_parts.add_child(flame)
