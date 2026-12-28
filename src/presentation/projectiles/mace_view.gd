## A golden mace that spins as it flies.
class_name MaceView
extends ProjectileView

const LENGTH := 0.9
const GOLD := Color("#f2b632")


func _build() -> void:
	var handle := CylinderMesh.new()
	handle.top_radius = 0.045
	handle.bottom_radius = 0.045
	handle.height = LENGTH
	_add(handle, Color("#8a5a3b"), 0.0).rotation.z = -PI / 2.0
	var head := SphereMesh.new()
	head.radius = 0.23
	head.height = 0.46
	_add(head, GOLD, LENGTH / 2.0)
	var ring := CylinderMesh.new()
	ring.top_radius = 0.27
	ring.bottom_radius = 0.27
	ring.height = 0.09
	_add(ring, Color("#b8432f"), LENGTH / 2.0).rotation.z = -PI / 2.0
