## Inside the walls of Lanka at dusk, before the great golden gate of the inner city.
class_name LankaGateScenery
extends Scenery

const GATES: Array[String] = ["lanka/gate_1", "lanka/gate_2"]
const CITY: Array[String] = ["lanka/tower_2", "lanka/house_2", "lanka/tower_1", "lanka/house_3"]
const LAMPS: Array[String] = ["lanka/street_lamp"]
const HOUSES: Array[String] = ["lanka/house_1", "lanka/house_3", "lanka/house_2"]
const BANNERS: Array[String] = ["war_road/banner_1", "war_road/banner_3"]
const THINGS: Array[String] = [
	"lanka/pillar", "lanka/jars", "lanka/shield_1", "lanka/broken_pillar", "lanka/jars",
]


func _init() -> void:
	_fires = LAMPS
	_lamplit = HOUSES


func _add_details(length: float) -> void:
	var from := -MARGIN
	var to := length + MARGIN
	_add_sky("war_camp/sky", length)
	_add_paved_ground("lanka/path", "lanka/street", length)
	_add_row(CITY, from - 8.0, to + 8.0, Vector2(-25, -22), Vector2(9.0, 12.0), Vector2(6, 9))
	_add_band("lanka/wall", length, Vector3(0.0, -0.2, -13.0), 4.0)
	_add_row(GATES, from + 20.0, to, Vector2(-11.6, -11.4), Vector2(8.0, 8.4), Vector2(30.0, 34.0))
	_add_row(HOUSES, from + 7.0, to, Vector2(-11.4, -11.0), Vector2(6.4, 7.4), Vector2(30.0, 34.0))
	_add_row(BANNERS, from + 2.0, to, Vector2(-6.4, -6.0), Vector2(3.0, 3.4), Vector2(9.0, 12.0), -0.35)
	_add_row(LAMPS, from + 6.0, to, Vector2(-4.7, -4.5), Vector2(2.5, 2.6), Vector2(9.0, 11.0))
	_add_row(THINGS, from, to, Vector2(-5.2, -4.0), Vector2(1.0, 1.7), Vector2(4.5, 7.0))
