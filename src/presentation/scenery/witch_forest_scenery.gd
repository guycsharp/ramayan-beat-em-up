## Ayomukhi's wood: strangler figs so thick that no sun gets in. Her cave is where she is fought.
class_name WitchForestScenery
extends Scenery

const TREES: Array[String] = ["witch_forest/tree_1", "witch_forest/tree_2"]
const FAR_FORESTS: Array[String] = ["dead_forest/far_forest"]
const PLANTS: Array[String] = [
	"forest/fern", "dead_forest/mushrooms", "forest/bush", "dead_forest/mossy_rock", "forest/fern",
	"dead_forest/log", "forest/boulder", "dead_forest/bare_tree",
]
const GRASS: Array[String] = ["forest/grass_1", "forest/grass_2"]
const CAVE_FROM_END := 9.0


func _add_details(length: float) -> void:
	var from := -MARGIN
	var to := length + MARGIN
	var cave := length - CAVE_FROM_END
	_add_sky("dead_forest/sky", length)
	_add_ground("dead_forest/path", "forest/meadow", length)
	_add_row(FAR_FORESTS, from - 12.0, to + 12.0, Vector2(-26, -24), Vector2(6.5, 8.0), Vector2(9, 12))
	_add_row(TREES, from - 4.0, to + 4.0, Vector2(-17.0, -13.0), Vector2(6.5, 8.0), Vector2(4.5, 6.5))
	_add_meadow_grass(GRASS, length)
	_add_row(TREES, from, cave - 4.0, Vector2(-8.5, -6.5), Vector2(5.4, 6.6), Vector2(8.0, 11.0))
	_add_sprite("witch_forest/cave", Vector3(cave, -0.1, -6.8), 4.8)
	_add_row(PLANTS, from, to, Vector2(-4.8, -3.4), Vector2(0.6, 1.0), Vector2(2.2, 3.8))
	_add_path_grass(GRASS, length)
