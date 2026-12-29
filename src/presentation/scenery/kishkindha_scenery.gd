## Kishkindha, the city the monkey people carved out of the cliffs.
class_name KishkindhaScenery
extends Scenery

const HOUSES: Array[String] = ["kishkindha/house_1", "kishkindha/house_2"]
const GATES: Array[String] = ["kishkindha/gate"]
const LAMPS: Array[String] = ["kishkindha/lamp"]
const TREES: Array[String] = ["forest/banyan_1", "forest/flame_tree_2", "forest/sal_2"]
const THINGS: Array[String] = [
	"kishkindha/fruit_basket", "forest/fern", "forest/yellow_flowers", "forest/boulder",
	"forest/pink_flowers",
]
const STATUES: Array[String] = ["kishkindha/statue", "kishkindha/banner"]
const GRASS: Array[String] = ["forest/grass_1", "forest/grass_2"]
const CLIFFS: Array[String] = ["kishkindha/cliffs_2", "kishkindha/cliffs_1", "kishkindha/cliffs_3"]


func _init() -> void:
	_fires = LAMPS
	_lamplit = HOUSES


func _add_details(length: float) -> void:
	var from := -MARGIN
	var to := length + MARGIN
	_add_sky("forest/sky", length)
	_add_ground("kishkindha/path", "forest/meadow", length)
	_add_row(CLIFFS, from - 8.0, to + 12.0, Vector2(-25, -22), Vector2(9.0, 10.5), Vector2(14, 16), -0.3)
	_add_meadow_grass(GRASS, length)
	_add_row(TREES, from, to, Vector2(-13.0, -11.0), Vector2(4.6, 5.8), Vector2(8.0, 13.0))
	_add_row(HOUSES, from + 1.0, to, Vector2(-8.5, -7.5), Vector2(4.8, 5.6), Vector2(9.0, 12.0))
	_add_row(GATES, from + 20.0, to, Vector2(-5.6, -5.4), Vector2(4.0, 4.2), Vector2(27.0, 33.0))
	_add_row(LAMPS, from + 4.0, to, Vector2(-4.4, -4.2), Vector2(1.7, 1.8), Vector2(9.0, 12.0))
	_add_row(THINGS, from, to, Vector2(-4.6, -3.5), Vector2(0.6, 0.9), Vector2(2.6, 4.4))
	_add_row(STATUES, from + 8.0, to, Vector2(-5.0, -4.7), Vector2(1.7, 2.1), Vector2(7.0, 10.0))
	_add_path_grass(GRASS, length)
