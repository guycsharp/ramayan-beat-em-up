## The open field before Lanka, torn up by days of war.
class_name BattlefieldScenery
extends Scenery

const CITY: Array[String] = ["setu/lanka_1", "setu/lanka_2"]
const BROKEN_TREES: Array[String] = ["war_road/dead_tree_1", "war_road/dead_tree_2"]
const ROCKS: Array[String] = [
	"battlefield/rock_1", "battlefield/stump_1", "battlefield/stones_2", "battlefield/rock_2",
	"battlefield/stump_2", "battlefield/stones_1",
]
const BANNERS: Array[String] = ["battlefield/banner_1", "war_road/banner_2", "battlefield/banner_2"]
const THINGS: Array[String] = [
	"battlefield/arrows_1", "battlefield/shield_1", "battlefield/chariot_1",
	"battlefield/arrows_2", "battlefield/shield_2", "battlefield/chariot_2",
]
const GRASS: Array[String] = ["war_road/grass_1", "war_road/grass_2"]


func _add_details(length: float) -> void:
	var from := -MARGIN
	var to := length + MARGIN
	_add_sky("battlefield/sky", length)
	_add_ground("battlefield/path", "battlefield/path", length)
	_add_row(CITY, from - 10.0, to + 12.0, Vector2(-30, -28), Vector2(7.0, 8.0), Vector2(26, 32), -0.2)
	_add_row(BANNERS, from, to, Vector2(-17.0, -12.0), Vector2(3.0, 3.8), Vector2(4.0, 7.0))
	_add_row(ROCKS, from, to, Vector2(-14.0, -9.0), Vector2(1.6, 2.6), Vector2(4.0, 6.5))
	_add_row(BROKEN_TREES, from + 2.0, to, Vector2(-9.0, -7.0), Vector2(4.0, 5.2), Vector2(11.0, 16.0))
	_add_row(GRASS, from, to, Vector2(-11.0, -5.5), Vector2(0.4, 0.55), Vector2(1.4, 2.4))
	_add_row(BANNERS, from + 5.0, to, Vector2(-5.9, -5.4), Vector2(2.8, 3.2), Vector2(9.0, 13.0))
	_add_row(THINGS, from, to, Vector2(-5.0, -3.8), Vector2(1.1, 1.6), Vector2(3.6, 5.6))
	_add_path_grass(GRASS, length)
