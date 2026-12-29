## Lanka in flames.
class_name LankaBurningScenery
extends Scenery

const BURNING: Array[String] = ["lanka/burning_house_1", "lanka/burning_house_2"]
const HOUSES: Array[String] = ["lanka/house_3", "lanka/house_1"]
const CITY: Array[String] = ["lanka/tower_1", "lanka/burning_house_2", "lanka/tower_2", "lanka/house_2"]
const BEAMS: Array[String] = ["lanka/burning_beams"]
const THINGS: Array[String] = [
	"lanka/rubble", "lanka/broken_pillar", "lanka/burnt_cart", "lanka/rubble", "lanka/lion",
]


func _init() -> void:
	_fires = BEAMS
	_lamplit = BURNING + HOUSES


func _add_details(length: float) -> void:
	var from := -MARGIN
	var to := length + MARGIN
	_add_sky("lanka/sky_smoke", length)
	_add_paved_ground("lanka/path", "lanka/street", length)
	_add_row(CITY, from - 8.0, to + 8.0, Vector2(-26, -23), Vector2(9.0, 12.0), Vector2(6, 9))
	_add_row(HOUSES, from, to, Vector2(-15.0, -13.0), Vector2(7.0, 8.0), Vector2(8.0, 11.0))
	_add_row(BURNING, from + 4.0, to, Vector2(-9.0, -7.6), Vector2(6.0, 7.0), Vector2(9.0, 12.0))
	_add_row(BEAMS, from + 8.0, to, Vector2(-4.7, -4.4), Vector2(1.6, 1.9), Vector2(10.0, 13.0))
	_add_row(THINGS, from, to, Vector2(-5.0, -3.9), Vector2(0.9, 1.4), Vector2(3.6, 5.6))
