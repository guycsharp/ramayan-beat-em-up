class_name ArrowView
extends ProjectileView

const LENGTH := 0.8


func _build() -> void:
	var shaft := BoxMesh.new()
	shaft.size = Vector3(LENGTH, 0.035, 0.035)
	_add(shaft, Color("#8a5a3b"), 0.0)
	var feathers := BoxMesh.new()
	feathers.size = Vector3(0.16, 0.12, 0.03)
	_add(feathers, Color("#f04a3a"), -LENGTH / 2.0)
	var tip := PrismMesh.new()
	tip.size = Vector3(0.11, 0.18, 0.04)
	_add(tip, Color("#dfe8f0"), LENGTH / 2.0).rotation.z = -PI / 2.0
