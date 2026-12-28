## One or more thrown daggers, side by side.
class_name DaggerView
extends ProjectileView

const SPACING := 0.22

@export var count := 1


func _ready() -> void:
	for index in count:
		_add_dagger((index - (count - 1) / 2.0) * SPACING)


func _build() -> void:
	pass  # count is known only once the scene has been loaded.


func _add_dagger(up: float) -> void:
	var blade := PrismMesh.new()
	blade.size = Vector3(0.12, 0.42, 0.04)
	_place(_add(blade, Color("#e6f1fa"), 0.12), up)
	var guard := BoxMesh.new()
	guard.size = Vector3(0.05, 0.2, 0.06)
	_place(_add(guard, Color("#f2b632"), -0.1), up)
	var handle := BoxMesh.new()
	handle.size = Vector3(0.17, 0.055, 0.05)
	_place(_add(handle, Color("#a83248"), -0.2), up)


func _place(part: MeshInstance3D, up: float) -> void:
	part.position.y = up
	if part.mesh is PrismMesh:
		part.rotation.z = -PI / 2.0
