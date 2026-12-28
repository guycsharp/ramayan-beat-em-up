## A sunny forest: a worn path, grass, flowers, mossy boulders and old trees.
class_name ForestScenery
extends Scenery

const TREES: Array[String] = [
	"forest/banyan_1", "forest/sal_1", "forest/flame_tree_2", "forest/banyan_2", "forest/sal_2",
]
const FAR_FORESTS: Array[String] = ["forest/far_forest_1", "forest/far_forest_2"]
const BOULDERS: Array[String] = ["forest/boulders", "forest/boulder"]
const PLANTS: Array[String] = [
	"forest/fern", "forest/bush", "forest/yellow_flowers",
	"forest/fern", "forest/pink_flowers", "forest/bush",
]
const GRASS: Array[String] = ["forest/grass_1", "forest/grass_2"]


func _add_details(length: float) -> void:
	var from := -MARGIN
	var to := length + MARGIN
	_add_sky("forest/sky", length)
	_add_ground("forest/path", "forest/meadow", length)
	_add_row(FAR_FORESTS, from - 12.0, to + 12.0, Vector2(-26, -24), Vector2(6.0, 7.5), Vector2(11, 14))
	_add_row(TREES, from - 4.0, to + 4.0, Vector2(-15, -11), Vector2(5.5, 6.8), Vector2(5, 8))
	_add_meadow_grass(GRASS, length)
	_add_row(TREES, from, to, Vector2(-6.5, -5.0), Vector2(5.2, 6.2), Vector2(8.5, 12.0))
	_add_row(BOULDERS, from, to, Vector2(-4.4, -3.9), Vector2(1.0, 1.5), Vector2(9, 14))
	_add_row(PLANTS, from, to, Vector2(-4.6, -3.2), Vector2(0.55, 0.95), Vector2(1.6, 3.2))
	_add_path_grass(GRASS, length)
