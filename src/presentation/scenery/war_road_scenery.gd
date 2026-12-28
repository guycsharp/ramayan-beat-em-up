## The road to Janasthana: a forest trampled and broken by an army, marked with its banners.
class_name WarRoadScenery
extends Scenery

const TREES: Array[String] = [
	"forest/sal_1", "war_road/dead_tree_1", "forest/banyan_2", "war_road/dead_tree_2",
]
const BROKEN_TREES: Array[String] = ["war_road/dead_tree_1", "forest/sal_2", "war_road/dead_tree_2"]
const FAR_FORESTS: Array[String] = ["forest/far_forest_1", "forest/far_forest_2"]
const BANNERS: Array[String] = ["war_road/banner_1", "war_road/banner_2", "war_road/banner_3"]
const THINGS: Array[String] = [
	"war_road/stump", "war_road/wheel", "war_road/log", "war_road/shield", "forest/boulder",
]
const GRASS: Array[String] = ["war_road/grass_1", "war_road/grass_2"]


func _add_details(length: float) -> void:
	var from := -MARGIN
	var to := length + MARGIN
	_add_sky("war_road/sky", length)
	_add_ground("war_road/path", "war_road/meadow", length)
	_add_row(FAR_FORESTS, from - 12.0, to + 12.0, Vector2(-26, -24), Vector2(6.0, 7.5), Vector2(11, 14))
	_add_row(TREES, from - 4.0, to + 4.0, Vector2(-15, -11), Vector2(4.4, 6.0), Vector2(6, 9))
	_add_meadow_grass(GRASS, length)
	_add_row(BROKEN_TREES, from, to, Vector2(-7.0, -5.8), Vector2(3.4, 4.6), Vector2(10.0, 14.0))
	_add_row(BANNERS, from + 3.0, to, Vector2(-5.9, -5.6), Vector2(3.2, 3.6), Vector2(5.0, 9.0), -0.25)
	_add_row(THINGS, from, to, Vector2(-4.4, -3.4), Vector2(0.9, 1.2), Vector2(3.0, 5.0))
	_add_path_grass(GRASS, length)
