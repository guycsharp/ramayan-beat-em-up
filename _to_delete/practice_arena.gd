## A bright forest clearing for trying out characters. Levels will bring their own scenery.
class_name PracticeArena
extends Node3D

const HALF_LENGTH := 14.0
const LANE_NEAR := 1.8
const LANE_FAR := -1.8
const GRASS := Color("#6cbf3a")
const PATH := Color("#d3a76d")
const LEAVES: Array[Color] = [Color("#3f9d3c"), Color("#57b544"), Color("#2f8a4b")]

## The same seed every time, so that the scenery never changes between runs.
var _random := RandomNumberGenerator.new()


func _init() -> void:
	_random.seed = 14
	_add_light()
	_add_sky()
	_add_ground()
	_add_hills()
	_add_trees()
	_add_bushes()


func walkable_area() -> Rect2:
	return Rect2(-HALF_LENGTH, LANE_FAR, HALF_LENGTH * 2.0, LANE_NEAR - LANE_FAR)


func _add_light() -> void:
	var sun := DirectionalLight3D.new()
	sun.rotation_degrees = Vector3(-48, -32, 0)
	sun.light_color = Color("#fff1d2")
	sun.light_energy = 0.72
	sun.shadow_enabled = true
	sun.directional_shadow_max_distance = 40.0
	add_child(sun)


func _add_sky() -> void:
	var colors := ProceduralSkyMaterial.new()
	colors.sky_top_color = Color("#2f9bea")
	colors.sky_horizon_color = Color("#c4ecfb")
	colors.ground_horizon_color = Color("#c4ecfb")
	colors.ground_bottom_color = Color("#8ed1f0")
	colors.sun_angle_max = 0.0
	var sky := Sky.new()
	sky.sky_material = colors
	var environment := Environment.new()
	environment.background_mode = Environment.BG_SKY
	environment.sky = sky
	environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	environment.ambient_light_color = Color("#b9d4f2")
	environment.ambient_light_energy = 0.42
	var world := WorldEnvironment.new()
	world.environment = environment
	add_child(world)


func _add_ground() -> void:
	_add_box(Vector3(90, 1, 60), Vector3(0, -0.52, -18), GRASS)
	_add_box(Vector3(90, 1, LANE_NEAR - LANE_FAR + 0.8), Vector3(0, -0.5, 0), PATH)


func _add_hills() -> void:
	for index in 9:
		var size := _random.randf_range(7.0, 12.0)
		var at := Vector3(index * 9.0 - 36.0, -size * 0.45, -34.0 + _random.randf_range(-3, 3))
		_add_ball(size, at, Color("#8fd06a").lerp(Color("#79c6b4"), _random.randf()))


func _add_trees() -> void:
	for index in 13:
		var x := index * 3.6 - 21.6 + _random.randf_range(-0.8, 0.8)
		var at := Vector3(x, 0, _random.randf_range(-9.5, -4.6))
		var height := _random.randf_range(2.4, 3.6)
		_add_trunk(at, height)
		var leaves := LEAVES[_random.randi() % LEAVES.size()]
		for offset: Vector3 in [Vector3.ZERO, Vector3(-0.9, -0.3, 0.2), Vector3(0.9, -0.2, 0.1)]:
			_add_ball(_random.randf_range(0.9, 1.35), at + Vector3(0, height + 0.5, 0) + offset, leaves)


func _add_bushes() -> void:
	for index in 22:
		var x := index * 2.0 - 21.0 + _random.randf_range(-0.6, 0.6)
		var size := _random.randf_range(0.25, 0.55)
		_add_ball(size, Vector3(x, size * 0.3, _random.randf_range(-3.6, -2.7)), LEAVES[index % 3])


func _add_trunk(at: Vector3, height: float) -> void:
	var trunk := CylinderMesh.new()
	trunk.top_radius = 0.16
	trunk.bottom_radius = 0.3
	trunk.height = height
	_add_mesh(trunk, at + Vector3(0, height / 2.0, 0), Color("#8a5a3b"))


func _add_ball(radius: float, at: Vector3, color: Color) -> void:
	var ball := SphereMesh.new()
	ball.radius = radius
	ball.height = radius * 2.0
	_add_mesh(ball, at, color)


func _add_box(size: Vector3, at: Vector3, color: Color) -> void:
	var box := BoxMesh.new()
	box.size = size
	_add_mesh(box, at, color)


func _add_mesh(mesh: Mesh, at: Vector3, color: Color) -> void:
	var instance := MeshInstance3D.new()
	instance.mesh = mesh
	instance.material_override = ToonStyle.material(color)
	instance.position = at
	add_child(instance)
