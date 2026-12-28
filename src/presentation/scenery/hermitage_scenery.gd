## A hermitage in a clearing at night: thatched huts, open shelters and burning fire altars.
class_name HermitageScenery
extends Scenery

const TREES: Array[String] = ["forest/banyan_1", "forest/sal_1", "forest/banyan_2", "forest/sal_2"]
const FAR_FORESTS: Array[String] = ["forest/far_forest_1", "forest/far_forest_2"]
const HOMES: Array[String] = [
	"hermitage/hut_1", "hermitage/shelter_2", "hermitage/hut_2", "hermitage/shelter_1",
]
const FIRES: Array[String] = ["hermitage/fire_altar"]
const THINGS: Array[String] = [
	"hermitage/water_pots", "hermitage/fence", "hermitage/holy_basil", "hermitage/firewood",
	"hermitage/fence",
]
const PLANTS: Array[String] = ["forest/fern", "forest/bush", "forest/yellow_flowers"]
const GRASS: Array[String] = ["forest/grass_1", "forest/grass_2"]


func _init() -> void:
	_lamplit = HOMES
	_fires = FIRES


func _add_details(length: float) -> void:
	var from := -MARGIN
	var to := length + MARGIN
	_add_sky("hermitage/sky", length)
	_add_ground("forest/path", "forest/meadow", length)
	_add_row(FAR_FORESTS, from - 12.0, to + 12.0, Vector2(-26, -24), Vector2(6.0, 7.5), Vector2(11, 14))
	_add_row(TREES, from - 4.0, to + 4.0, Vector2(-16, -14), Vector2(5.5, 6.8), Vector2(6, 9))
	_add_meadow_grass(GRASS, length)
	_add_row(HOMES, from, to, Vector2(-8.5, -6.5), Vector2(3.6, 4.2), Vector2(7.0, 9.0))
	_add_row(FIRES, from + 4.0, to, Vector2(-4.4, -4.2), Vector2(1.7, 1.9), Vector2(11.0, 14.0))
	_add_row(THINGS, from, to, Vector2(-5.2, -4.6), Vector2(0.8, 1.0), Vector2(3.6, 5.5))
	_add_row(PLANTS, from, to, Vector2(-4.2, -3.2), Vector2(0.5, 0.8), Vector2(2.6, 4.4))
	_add_path_grass(GRASS, length)
