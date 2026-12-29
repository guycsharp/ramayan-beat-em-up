## The dark grove of Nikumbhila, where Indrajit makes his offering at night.
class_name NikumbhilaScenery
extends Scenery

const TREES: Array[String] = ["dead_forest/tree_1", "forest/banyan_2", "dead_forest/tree_2"]
const FAR_FORESTS: Array[String] = ["forest/far_forest_1", "dead_forest/far_forest"]
const SHRINES: Array[String] = ["nikumbhila/shrine_1", "nikumbhila/shrine_2"]
const FIRES: Array[String] = ["nikumbhila/fire_1", "nikumbhila/fire_2"]
const CANDLES: Array[String] = ["nikumbhila/candles"]
const THINGS: Array[String] = [
	"nikumbhila/snake_pillar", "nikumbhila/trident", "nikumbhila/cauldron", "dead_forest/thorn_bush",
	"nikumbhila/trident", "dead_forest/mossy_rock",
]
const PLANTS: Array[String] = ["dead_forest/fern", "forest/fern", "dead_forest/thorns"]
const GRASS: Array[String] = ["forest/grass_1", "forest/grass_2"]


func _init() -> void:
	_fires = FIRES
	_lamplit = SHRINES + CANDLES


func _add_details(length: float) -> void:
	var from := -MARGIN
	var to := length + MARGIN
	_add_sky("hermitage/sky", length)
	_add_ground("dead_forest/path", "forest/meadow", length)
	_add_row(FAR_FORESTS, from - 12.0, to + 12.0, Vector2(-26, -24), Vector2(6.0, 7.5), Vector2(9, 12))
	_add_meadow_grass(GRASS, length)
	_add_row(TREES, from, to, Vector2(-12.0, -9.0), Vector2(5.6, 7.0), Vector2(5.5, 8.5))
	_add_row(SHRINES, from + 4.0, to, Vector2(-7.6, -7.0), Vector2(4.0, 4.5), Vector2(17.0, 21.0))
	_add_row(FIRES, from + 9.0, to, Vector2(-5.2, -5.0), Vector2(2.2, 2.4), Vector2(14.0, 18.0))
	_add_row(THINGS, from + 1.0, to, Vector2(-4.9, -4.2), Vector2(1.2, 1.9), Vector2(4.0, 6.0))
	_add_row(CANDLES, from + 3.0, to, Vector2(-3.9, -3.7), Vector2(0.45, 0.5), Vector2(9.0, 13.0))
	_add_row(PLANTS, from, to, Vector2(-4.0, -3.2), Vector2(0.5, 0.9), Vector2(2.6, 4.4))
	_add_path_grass(GRASS, length)
