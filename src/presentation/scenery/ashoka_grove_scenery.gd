## The Ashoka grove of Lanka: a palace garden with red flowering trees, where Sita was held.
class_name AshokaGroveScenery
extends Scenery

const TREES: Array[String] = ["ashoka_grove/ashoka_1", "ashoka_grove/ashoka_2"]
const PAVILIONS: Array[String] = ["ashoka_grove/pavilion_1", "ashoka_grove/pavilion_2"]
const FAR_FORESTS: Array[String] = ["forest/far_forest_1", "forest/far_forest_2"]
const FOUNTAINS: Array[String] = ["ashoka_grove/fountain"]
const THINGS: Array[String] = [
	"ashoka_grove/flower_pot", "ashoka_grove/peacock_1", "ashoka_grove/bench",
	"ashoka_grove/flower_pot", "ashoka_grove/peacock_2",
]
const PLANTS: Array[String] = [
	"panchavati/jasmine", "forest/pink_flowers", "forest/bush", "forest/yellow_flowers",
]
const GRASS: Array[String] = ["forest/grass_1", "forest/grass_2"]
const WALL_AT := -13.0
const WALL_HEIGHT := 2.4


func _add_details(length: float) -> void:
	var from := -MARGIN
	var to := length + MARGIN
	_add_sky("forest/sky", length)
	_add_ground("ashoka_grove/path", "forest/meadow", length)
	_add_row(FAR_FORESTS, from - 12.0, to + 12.0, Vector2(-26, -24), Vector2(6.0, 7.5), Vector2(11, 14))
	_add_row(TREES, from - 4.0, to + 4.0, Vector2(-16.0, -14.5), Vector2(5.4, 6.4), Vector2(5.5, 7.5))
	_add_band("ashoka_grove/wall", length, Vector3(0.0, 0.0, WALL_AT), WALL_HEIGHT)
	_add_meadow_grass(GRASS, length, -12.0)
	_add_row(TREES, from, to, Vector2(-8.5, -6.0), Vector2(4.8, 5.8), Vector2(8.0, 11.0))
	_add_row(PAVILIONS, from + 15.0, to, Vector2(-7.4, -7.0), Vector2(4.6, 5.0), Vector2(20.0, 26.0))
	_add_row(FOUNTAINS, from + 25.0, to, Vector2(-5.2, -5.0), Vector2(2.1, 2.3), Vector2(21.0, 25.0))
	_add_row(THINGS, from + 3.0, to, Vector2(-4.7, -4.1), Vector2(1.2, 1.5), Vector2(4.5, 6.5))
	_add_row(PLANTS, from, to, Vector2(-4.0, -3.2), Vector2(0.5, 0.8), Vector2(2.6, 4.4))
	_add_path_grass(GRASS, length)
