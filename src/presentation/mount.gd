## What a character rides on, such as a flying chariot. A plain deck is shown until its file exists.
class_name Mount
extends Node3D

const GOLD := Color("#e8b040")
const RED := Color("#a83232")


func _init(definition: MountDefinition) -> void:
	if ResourceLoader.exists(definition.file):
		var model := (load(definition.file) as PackedScene).instantiate() as Node3D
		model.scale = Vector3.ONE * definition.scale
		add_child(model)
		PaintedStyle.apply_to(model)
	else:
		_build_deck(definition.deck_metres)
	if ResourceLoader.exists(definition.passenger_file):
		_add_passenger(definition)


## The passenger only stands and looks on.
func _add_passenger(definition: MountDefinition) -> void:
	var look := ModelDefinition.new()
	look.file = definition.passenger_file
	look.scale = definition.passenger_scale
	look.animations = {&"idle": &"idle"}
	var passenger := FileBody.new(look)
	passenger.position = Vector3(0.0, definition.deck_metres, -definition.passenger_behind_metres)
	add_child(passenger)
	passenger.play(&"idle", 0.0)


## A shallow golden boat with a flat deck.
func _build_deck(height: float) -> void:
	var hull := SphereMesh.new()
	hull.is_hemisphere = true
	hull.radius = 1.0
	hull.height = 1.0
	var below := _add(hull, GOLD, Vector3(0.0, height, 0.0))
	below.scale = Vector3(0.85, height, 1.5)
	below.rotation.z = PI
	var deck := CylinderMesh.new()
	deck.top_radius = 1.0
	deck.bottom_radius = 1.0
	deck.height = 0.08
	_add(deck, RED, Vector3(0.0, height - 0.04, 0.0)).scale = Vector3(0.88, 1.0, 1.55)
	var post := CylinderMesh.new()
	post.top_radius = 0.05
	post.bottom_radius = 0.09
	post.height = 0.9
	for end: float in [-1.4, 1.4]:
		_add(post, GOLD, Vector3(0.0, height + 0.35, end)).rotation.x = signf(end) * 0.5


func _add(mesh: Mesh, color: Color, at: Vector3) -> MeshInstance3D:
	var instance := MeshInstance3D.new()
	instance.mesh = mesh
	instance.material_override = PaintedStyle.character(color)
	instance.position = at
	add_child(instance)
	return instance
