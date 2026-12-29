## High in the air, above a sea of clouds that rush past. There is no ground.
class_name SkyScenery
extends Scenery

const CLOUDS: Array[String] = ["sky/cloud_1", "sky/cloud_2", "sky/cloud_3"]
## How fast the clouds go by, for each metre they are nearer than the far edge.
const RUSH := 0.09
const FARTHEST := -30.0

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
	_add_sky_below(length)
	_add_clouds(Vector2(-29.0, -24.0), Vector2(5.0, 8.0), Vector2(5.0, 8.0), -5.0)
	_add_clouds(Vector2(-16.0, -12.0), Vector2(3.5, 5.0), Vector2(4.5, 7.0), -3.2)
	_add_clouds(Vector2(-7.0, -5.0), Vector2(2.0, 2.8), Vector2(2.6, 4.0), -1.7)
	_add_clouds(Vector2(-2.6, -2.2), Vector2(1.5, 2.0), Vector2(2.2, 3.4), -1.5)
	_add_clouds(Vector2(2.6, 3.1), Vector2(1.2, 1.7), Vector2(2.2, 3.6), -1.35)


## The sky goes on beneath the feet of the fighters, upside down so that the two join up.
func _add_sky_below(length: float) -> void:
	var painting := _painting("sky/sky")
	var width := SKY_HEIGHT * painting.get_width() / painting.get_height()
	var x := -MARGIN * 4.0
	while x < length + MARGIN * 4.0 + width:
		_add_sky_piece(painting, Vector3(x, SKY_BOTTOM - SKY_HEIGHT + 0.1, SKY_AT)).scale.y = -1.0
		x += width


func _add_clouds(depth: Vector2, heights: Vector2, spacing: Vector2, bottom: float) -> void:
	_clouds.append_array(_add_row(CLOUDS, _from, _to, depth, heights, spacing, bottom))
