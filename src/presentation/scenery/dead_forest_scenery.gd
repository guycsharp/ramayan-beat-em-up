## Kabandha's forest: dead trees, roots and thorns in the mist.
class_name DeadForestScenery
extends Scenery

const TREES: Array[String] = ["dead_forest/tree_1", "dead_forest/tree_2", "war_road/dead_tree_1"]
const FAR_FORESTS: Array[String] = ["dead_forest/far_forest"]
const ROCKS: Array[String] = [
	"dead_forest/standing_stones", "dead_forest/bare_tree", "dead_forest/mossy_rock", "dead_forest/thorn_bush",
]
const PLANTS: Array[String] = [
	"dead_forest/thorns", "dead_forest/mushrooms", "dead_forest/fern", "dead_forest/log",
	"dead_forest/thorns", "dead_forest/stump", "dead_forest/fern",
]
const GRASS: Array[String] = ["war_road/grass_1", "war_road/grass_2"]


func _add_details(length: float) -> void:
	var from := -MARGIN
	var to := length + MARGIN
	_add_sky("dead_forest/sky", length)
	_add_ground("dead_forest/path", "war_road/meadow", length)
	_add_row(FAR_FORESTS, from - 12.0, to + 12.0, Vector2(-26, -24), Vector2(6.5, 8.0), Vector2(10, 13))
	_add_row(FAR_FORESTS, from - 8.0, to + 8.0, Vector2(-18, -17), Vector2(5.0, 6.0), Vector2(12, 16))
	_add_meadow_grass(GRASS, length)
	_add_row(TREES, from, to, Vector2(-12.0, -10.0), Vector2(6.0, 7.5), Vector2(6.0, 9.0))
	_add_row(TREES, from + 3.0, to, Vector2(-7.0, -5.0), Vector2(4.6, 5.8), Vector2(8.0, 12.0))
	_add_row(ROCKS, from + 2.0, to, Vector2(-4.4, -3.6), Vector2(0.8, 1.2), Vector2(5.0, 8.0))
	_add_row(PLANTS, from, to, Vector2(-4.8, -3.2), Vector2(0.6, 1.1), Vector2(1.8, 3.2))
	_add_path_grass(GRASS, length)
