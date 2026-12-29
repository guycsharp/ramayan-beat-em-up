## Ayodhya on the night Rama comes home, with a lamp at every door.
class_name AyodhyaScenery
extends Scenery

const PALACES: Array[String] = ["ayodhya/palace_2", "ayodhya/palace_1"]
const HOUSES: Array[String] = ["ayodhya/house_1", "ayodhya/house_4", "ayodhya/house_3", "ayodhya/house_2"]
const LAMPS := "ayodhya/lamps"
const POTS: Array[String] = ["heaven/lotus_pot", "heaven/lamp"]


func _init() -> void:
	_lamplit = PALACES + HOUSES
	_lamplit.append(LAMPS)
	_fires = ["heaven/lamp"] as Array[String]


func _add_details(length: float) -> void:
	var from := -MARGIN
	var to := length + MARGIN
	_add_sky("ayodhya/sky", length)
	_add_paved_ground("ayodhya/path", "ayodhya/path", length)
	_add_row(HOUSES, from - 6.0, to + 6.0, Vector2(-24.0, -21.0), Vector2(6.5, 8.0), Vector2(6.0, 8.0))
	_add_row(PALACES, from + 13.0, to, Vector2(-15.0, -14.0), Vector2(8.6, 9.0), Vector2(17.0, 19.0))
	_add_band(LAMPS, length, Vector3(0.0, 0.0, -8.0), 1.6)
	_add_row(POTS, from + 1.0, to, Vector2(-5.2, -4.8), Vector2(1.3, 1.7), Vector2(3.2, 4.6))
	_add_band(LAMPS, length, Vector3(1.0, 0.0, -3.6), 1.3)
