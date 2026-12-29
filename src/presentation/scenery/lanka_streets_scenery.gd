## A rich street of Lanka at night, on the way to the hall where Kumbhakarna sleeps.
class_name LankaStreetsScenery
extends Scenery

const HOUSES: Array[String] = ["lanka/house_1", "lanka/house_3", "lanka/house_2"]
const TOWERS: Array[String] = ["lanka/tower_1", "lanka/tower_2"]
const LAMPS: Array[String] = ["lanka/street_lamp"]
const STALLS: Array[String] = ["lanka/stall_1", "lanka/stall_2"]
const THINGS: Array[String] = ["lanka/jars", "ashoka_grove/flower_pot", "lanka/pillar", "lanka/jars"]


func _init() -> void:
	_fires = LAMPS
	_lamplit = HOUSES


func _add_details(length: float) -> void:
	var from := -MARGIN
	var to := length + MARGIN
	_add_sky("hermitage/sky", length)
	_add_paved_ground("lanka/path", "lanka/street", length)
	_add_row(TOWERS, from - 8.0, to + 8.0, Vector2(-26, -23), Vector2(11.0, 14.0), Vector2(6, 10))
	_add_row(HOUSES, from - 4.0, to + 6.0, Vector2(-17.0, -15.0), Vector2(7.5, 9.0), Vector2(4.5, 5.5))
	_add_near_houses(from, to)
	_add_row(STALLS, from + 4.0, to, Vector2(-5.6, -5.2), Vector2(2.2, 2.5), Vector2(11.0, 15.0))
	_add_row(LAMPS, from + 1.0, to, Vector2(-4.7, -4.5), Vector2(2.5, 2.6), Vector2(8.0, 9.0))
	_add_row(THINGS, from, to, Vector2(-4.6, -3.8), Vector2(0.9, 1.5), Vector2(4.0, 6.5))


func _add_near_houses(from: float, to: float) -> void:
	_add_row(HOUSES, from, to, Vector2(-9.0, -7.8), Vector2(6.0, 7.0), Vector2(6.5, 9.0))
