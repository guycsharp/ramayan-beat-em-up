## Panchavati: flowering trees on the bank of the Godavari, and the leaf hut Rama lives in.
class_name PanchavatiScenery
extends Scenery

const TREES: Array[String] = [
	"panchavati/orchid_tree_1", "panchavati/golden_tree_1", "panchavati/orchid_tree_2",
	"panchavati/golden_tree_2",
]
const HUTS: Array[String] = ["panchavati/hut"]
const RIVER_PLANTS: Array[String] = [
	"panchavati/reeds", "panchavati/lotus", "panchavati/reeds", "panchavati/banana",
]
const PLANTS: Array[String] = [
	"panchavati/jasmine", "forest/fern", "forest/pink_flowers", "panchavati/banana",
	"forest/yellow_flowers", "panchavati/jasmine",
]
const GRASS: Array[String] = ["forest/grass_1", "forest/grass_2"]
const RIVER_AT := -15.0
const RIVER_HEIGHT := 9.0
const RIVER_BOTTOM := -1.6


func _add_details(length: float) -> void:
	var from := -MARGIN
	var to := length + MARGIN
	_add_sky("forest/sky", length)
	_add_ground("forest/path", "forest/meadow", length)
	_add_band("panchavati/river", length, Vector3(0.0, RIVER_BOTTOM, RIVER_AT), RIVER_HEIGHT)
	_add_row(RIVER_PLANTS, from, to, Vector2(-11.5, -10.5), Vector2(1.1, 1.7), Vector2(1.8, 3.4), -0.2)
	_add_meadow_grass(GRASS, length, -10.0)
	_add_row(TREES, from, to, Vector2(-8.5, -6.0), Vector2(4.6, 5.6), Vector2(7.5, 11.0))
	_add_row(HUTS, from + 17.0, to, Vector2(-6.4, -6.2), Vector2(3.5, 3.7), Vector2(26.0, 32.0))
	_add_row(PLANTS, from, to, Vector2(-4.6, -3.2), Vector2(0.6, 1.0), Vector2(1.8, 3.4))
	_add_path_grass(GRASS, length)
