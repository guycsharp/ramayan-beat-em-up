## Lake Pampa below the hill of Rishyamuka, with the bones of the buffalo Dundubhi.
class_name LakePampaScenery
extends Scenery

const ROCKS: Array[String] = ["lake_pampa/rocks_1", "lake_pampa/rocks_2"]
const BONES: Array[String] = ["lake_pampa/buffalo_bones_1", "lake_pampa/buffalo_bones_2"]
const WATER_PLANTS: Array[String] = [
	"panchavati/reeds", "panchavati/lotus", "panchavati/reeds", "panchavati/reeds",
]
const TREES: Array[String] = ["forest/sal_1", "forest/flame_tree_1", "forest/banyan_2"]
const PLANTS: Array[String] = [
	"forest/fern", "panchavati/jasmine", "forest/boulder", "forest/pink_flowers", "forest/bush",
]
const GRASS: Array[String] = ["forest/grass_1", "forest/grass_2"]
const LAKE_AT := -15.0
const LAKE_HEIGHT := 9.5
const LAKE_BOTTOM := -2.4


func _add_details(length: float) -> void:
	var from := -MARGIN
	var to := length + MARGIN
	_add_sky("forest/sky", length)
	_add_ground("forest/path", "forest/meadow", length)
	_add_band("lake_pampa/lake", length, Vector3(0.0, LAKE_BOTTOM, LAKE_AT), LAKE_HEIGHT)
	_add_row(WATER_PLANTS, from, to, Vector2(-10.5, -9.5), Vector2(0.9, 1.4), Vector2(1.6, 3.2), -0.2)
	_add_meadow_grass(GRASS, length, -9.0)
	_add_row(ROCKS, from + 2.0, to, Vector2(-8.0, -6.5), Vector2(4.4, 5.4), Vector2(13.0, 18.0))
	_add_row(TREES, from + 9.0, to, Vector2(-8.5, -7.0), Vector2(4.6, 5.4), Vector2(15.0, 21.0))
	_add_row(BONES, from + 18.0, to, Vector2(-5.4, -5.0), Vector2(2.1, 2.5), Vector2(19.0, 25.0))
	_add_row(PLANTS, from, to, Vector2(-4.6, -3.2), Vector2(0.6, 1.0), Vector2(2.2, 3.8))
	_add_path_grass(GRASS, length)
