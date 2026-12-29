## The beach where Rama's army lands, below the golden city.
class_name LankaBeachScenery
extends Scenery

const CITY: Array[String] = ["setu/lanka_1", "setu/lanka_2"]
const PALMS: Array[String] = ["lanka_beach/palm_1", "lanka_beach/palm_2"]
const THINGS: Array[String] = [
	"lanka_beach/spears_1", "lanka_beach/boat_1", "lanka_beach/gong_1", "lanka_beach/spears_2",
	"lanka_beach/boat_2", "lanka_beach/gong_2",
]
const PLANTS: Array[String] = [
	"lanka_beach/shells_1", "forest/fern", "forest/boulder", "lanka_beach/shells_2", "forest/bush",
]
const GRASS: Array[String] = ["war_road/grass_1", "war_road/grass_2"]


func _add_details(length: float) -> void:
	var from := -MARGIN
	var to := length + MARGIN
	_add_sky("forest/sky", length)
	_add_ground("lanka_beach/path", "lanka_beach/sand", length)
	_add_row(CITY, from - 10.0, to + 12.0, Vector2(-25, -23), Vector2(7.5, 8.5), Vector2(22, 25), -0.2)
	_add_row(PALMS, from, to, Vector2(-15.0, -11.0), Vector2(5.2, 6.4), Vector2(3.5, 6.0))
	_add_row(GRASS, from, to, Vector2(-11.0, -6.0), Vector2(0.45, 0.6), Vector2(1.0, 1.8))
	_add_row(PALMS, from + 2.0, to, Vector2(-7.5, -5.5), Vector2(4.8, 5.8), Vector2(9.0, 13.0))
	_add_row(THINGS, from + 3.0, to, Vector2(-4.9, -4.3), Vector2(1.4, 1.8), Vector2(6.0, 8.0))
	_add_row(PLANTS, from, to, Vector2(-4.0, -3.2), Vector2(0.4, 0.7), Vector2(2.6, 4.4))
	_add_path_grass(GRASS, length)
