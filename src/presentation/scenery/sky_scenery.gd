## High in the air, above a sea of clouds that rush past. There is no ground.
class_name SkyScenery
extends Scenery

const CLOUDS: Array[String] = ["sky/cloud_1", "sky/cloud_2", "sky/cloud_3"]
## How fast the clouds go by, for each metre they are nearer than the far edge.
const RUSH := 0.09
const FARTHEST := -30.0
const LAND_AT := -58.0
const LAND_TOP := -1.0
const LAND_HEIGHT := 27.0
const LAND_HAZE := 0.22
## A bank of clouds hides where the land meets the sky.
const HORIZON := Vector3(0.0, -2.6, -54.0)
const HORIZON_HEIGHT := 5.0

var _clouds: Array[PaintedSprite] = []
var _from := 0.0
var _to := 0.0


func _init() -> void:
	has_ground = false


func _process(delta: float) -> void:
	for cloud in _clouds:
		cloud.position.x -= RUSH * (cloud.position.z - FARTHEST) * delta
		if cloud.position.x < _from:
			cloud.position.x += _to - _from


func _add_details(length: float) -> void:
	_from = -MARGIN * 2.0
	_to = length + MARGIN * 2.0
	_add_sky("sky/sky", length)
	_add_land(length)
	_add_horizon(length)
	_add_clouds(Vector2(-29.0, -24.0), Vector2(3.0, 4.5), Vector2(11.0, 17.0), -4.5)
	_add_clouds(Vector2(-16.0, -12.0), Vector2(2.0, 3.0), Vector2(9.0, 14.0), -3.0)
	_add_clouds(Vector2(-7.0, -5.0), Vector2(1.3, 1.9), Vector2(8.0, 13.0), -1.9)
	_add_clouds(Vector2(2.6, 3.1), Vector2(0.8, 1.2), Vector2(9.0, 15.0), -1.3)


## The land far below. It reaches up to where the sky ends.
func _add_land(length: float) -> void:
	var painting := _painting("sky/land")
	var width := LAND_HEIGHT * painting.get_width() / painting.get_height()
	var x := -MARGIN * 4.0
	while x < length + MARGIN * 4.0 + width:
		var land := _add_sprite("sky/land", Vector3(x, LAND_TOP - LAND_HEIGHT, LAND_AT), LAND_HEIGHT)
		land.light(_lighting.tint, _lighting.haze, LAND_HAZE)
		land.sorting_offset = 20.0
		x += width


func _add_horizon(length: float) -> void:
	var painting := _painting("sky/clouds")
	var width := HORIZON_HEIGHT * painting.get_width() / painting.get_height()
	var x := -MARGIN * 4.0
	while x < length + MARGIN * 4.0 + width:
		var bank := _add_sprite("sky/clouds", HORIZON + Vector3(x, 0.0, 0.0), HORIZON_HEIGHT)
		bank.light(_lighting.tint, _lighting.haze, 0.1)
		bank.sorting_offset = 40.0
		x += width


func _add_clouds(depth: Vector2, heights: Vector2, spacing: Vector2, bottom: float) -> void:
	_clouds.append_array(_add_row(CLOUDS, _from, _to, depth, heights, spacing, bottom))
