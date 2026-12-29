## The golden throne room of Ravana. The throne itself stands where he is fought.
class_name ThroneRoomScenery
extends Scenery

const PILLARS: Array[String] = ["palace/pillar_1", "palace/pillar_2"]
const TORCHES: Array[String] = ["palace/torch"]
const THINGS: Array[String] = [
	"palace/lion_1", "palace/peacock_vase", "palace/parasol", "palace/lion_2",
	"palace/peacock_vase",
]
const WALL_AT := -11.0
const WALL_HEIGHT := 11.5
const THRONE_FROM_END := 8.0


func _init() -> void:
	_fires = TORCHES


func _add_details(length: float) -> void:
	var from := -MARGIN
	var to := length + MARGIN
	var throne := length - THRONE_FROM_END
	_add_paved_ground("palace/path", "palace/floor", length)
	_add_band("palace/wall", length, Vector3(0.0, -0.6, WALL_AT), WALL_HEIGHT)
	_add_row(PILLARS, from, to, Vector2(-8.8, -8.4), Vector2(6.4, 6.8), Vector2(9.0, 11.0))
	_add_row(TORCHES, from + 3.0, throne - 4.0, Vector2(-5.0, -4.8), Vector2(2.4, 2.5), Vector2(7.0, 8.0))
	_add_row(THINGS, from, throne - 4.0, Vector2(-5.2, -4.4), Vector2(1.5, 2.0), Vector2(4.5, 6.5))
	_add_sprite("palace/throne", Vector3(throne, 0.0, -6.5), 5.2)
