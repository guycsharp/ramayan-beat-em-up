## Base for the scenery scenes in assets/environments. Puts paintings in the level and lights them.
class_name Scenery
extends Node3D

const FOLDER := "res://assets/environments/"
const GROUND_SHADER := preload("res://src/presentation/scenery/painted_ground.gdshader")
const SKY_AT := -60.0
const SKY_HEIGHT := 26.0
const SKY_BOTTOM := -2.0
const GROUND_DEPTH := 60.0
## How far the scenery goes on past both ends of the level.
const MARGIN := 12.0

## Paintings that a cutscene may move or hide, by name.
var props: Dictionary[StringName, Node3D] = {}
## In the air nobody casts a shadow.
var has_ground := true

## Paintings of fires, which light up what is around them.
var _fires: Array[String] = []
## Paintings with a lamp somewhere in them, such as a hut with a lit window.
var _lamplit: Array[String] = []
var _lighting: LightingDefinition
## The same every time, so that the scenery never changes between runs.
var _random := RandomNumberGenerator.new()


## Call once, before showing it. length is the length of the level in metres.
func build(length: float, lighting: LightingDefinition) -> void:
	_lighting = lighting
	_random.seed = 7
	RenderingServer.global_shader_parameter_set(&"character_light", lighting.character_light)
	RenderingServer.global_shader_parameter_set(&"scenery_light", Color.WHITE)
	_add_details(length)


## Called again and again with how far along the level the hero is.
func hero_is_at(_x: float) -> void:
	pass


## Subclasses add everything that belongs to the place.
func _add_details(_length: float) -> void:
	pass


## Fills a band of the level with paintings, taking the names in turn. depth holds the far and
## near edge of the band; heights and spacing hold the smallest and largest value to pick from.
## Returns the paintings from left to right.
func _add_row(
	names: Array[String], from: float, to: float, depth: Vector2, heights: Vector2,
	spacing: Vector2, bottom := 0.0
) -> Array[PaintedSprite]:
	var row: Array[PaintedSprite] = []
	var x := from
	var index := 0
	while x < to:
		row.append(_add_sprite(
			names[index % names.size()],
			Vector3(x, bottom, _random.randf_range(depth.x, depth.y)),
			_random.randf_range(heights.x, heights.y),
			_random.randf() < 0.4))
		x += _random.randf_range(spacing.x, spacing.y)
		index += 1
	return row


## One painting repeated along the level without gaps, such as a river or a wall. It must join up
## with itself at the sides. at holds the height of its bottom edge and its depth, and overlap the
## share of its width that lies behind the next one.
func _add_band(
	painting: String, length: float, at: Vector3, height: float, overlap := 0.0
) -> void:
	var texture := _painting(painting)
	var width := height * texture.get_width() / texture.get_height()
	var x := -MARGIN * 2.0
	while x < length + MARGIN * 2.0 + width:
		_add_sprite(painting, Vector3(x, at.y, at.z), height)
		x += width * (1.0 - overlap)


## Grass in rows across the ground behind the path, up to the given depth.
func _add_meadow_grass(names: Array[String], length: float, farthest := -20.0) -> void:
	for depth: float in [-19.0, -15.5, -12.5, -10.0, -8.0, -6.6, -5.4]:
		if depth < farthest:
			continue
		_add_row(names, -MARGIN - 4.0, length + MARGIN + 4.0, Vector2(depth - 0.4, depth),
			Vector2(0.45, 0.6), Vector2(2.6, 4.2))


## Grass along both edges of the path.
func _add_path_grass(names: Array[String], length: float) -> void:
	var from := -MARGIN
	var to := length + MARGIN
	_add_row(names, from, to, Vector2(-2.9, -2.6), Vector2(0.4, 0.5), Vector2(2.2, 2.9))
	_add_row(names, from, to, Vector2(2.6, 2.75), Vector2(0.38, 0.46), Vector2(2.0, 2.4))
	_add_row(names, from, to, Vector2(3.0, 3.1), Vector2(0.6, 0.68), Vector2(1.8, 2.3), -0.3)


func _add_sprite(
	painting: String, at: Vector3, height: float, mirrored := false, glows := true
) -> PaintedSprite:
	var sprite := PaintedSprite.new(_painting(painting), at, height, mirrored)
	sprite.light(_lighting.tint, _lighting.haze, clampf(-at.z * _lighting.haze_per_metre, 0.0, 1.0))
	if painting in _fires or painting in _lamplit:
		sprite.keep_lamps_bright()
	if glows and painting in _fires:
		add_child(FireGlow.new(at, height))
	add_child(sprite)
	return sprite


## name is the folder and file, such as "forest/fern".
func _painting(name_in_folder: String) -> Texture2D:
	return load(FOLDER + name_in_folder + ".png") as Texture2D


## The painting must join up with itself at the sides.
func _add_sky(sky_name: String, length: float) -> void:
	var painting := _painting(sky_name)
	var width := SKY_HEIGHT * painting.get_width() / painting.get_height()
	# From this far the camera sees much more than the level.
	var x := -MARGIN * 4.0
	while x < length + MARGIN * 4.0 + width:
		_add_sky_piece(painting, Vector3(x, SKY_BOTTOM, SKY_AT))
		# Seen above the first on squarer screens, upside down so that the two join up.
		_add_sky_piece(painting, Vector3(x, SKY_BOTTOM + SKY_HEIGHT - 0.1, SKY_AT)).scale.y = -1.0
		x += width


func _add_sky_piece(painting: Texture2D, at: Vector3) -> PaintedSprite:
	var sky := PaintedSprite.new(painting, at, SKY_HEIGHT, false)
	sky.light(_lighting.sky_tint, _lighting.haze, 0.0)
	add_child(sky)
	return sky


## A path in a street or a hall has painted edges that stay in sight. On other paths they lie under
## the grass.
func _add_paved_ground(path: String, beside: String, length: float) -> void:
	var look := _add_ground(path, beside, length)
	look.set_shader_parameter(&"path_near", 3.7)
	look.set_shader_parameter(&"path_blend", 0.008)


func _add_ground(path: String, meadow: String, length: float) -> ShaderMaterial:
	var look := ShaderMaterial.new()
	look.shader = GROUND_SHADER
	look.set_shader_parameter(&"path", _painting(path))
	look.set_shader_parameter(&"meadow", _painting(meadow))
	look.set_shader_parameter(&"tint", _lighting.tint)
	look.set_shader_parameter(&"haze", _lighting.haze)
	look.set_shader_parameter(&"haze_per_metre", _lighting.haze_per_metre)
	look.set_shader_parameter(&"camera_distance", SideCamera.OFFSET.z)
	var plane := PlaneMesh.new()
	plane.size = Vector2(length + MARGIN * 10.0, GROUND_DEPTH)
	var ground := MeshInstance3D.new()
	ground.mesh = plane
	ground.material_override = look
	ground.position = Vector3(length / 2.0, 0.0, SideCamera.OFFSET.z - GROUND_DEPTH / 2.0)
	add_child(ground)
	return look
