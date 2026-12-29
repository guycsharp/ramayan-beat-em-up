## The battlefield below the outer walls of Lanka.
class_name LankaWallsScenery
extends Scenery

const WALL_TOWERS: Array[String] = ["lanka/wall_tower_1", "lanka/wall_tower_2"]
const CITY: Array[String] = ["lanka/tower_1", "lanka/house_1", "lanka/tower_2", "lanka/house_3"]
const SIEGE: Array[String] = ["lanka/catapult", "lanka/ladder", "lanka/shield_1", "lanka/catapult"]
const THINGS: Array[String] = [
	"lanka/stones", "war_road/shield", "lanka/shield_2", "war_road/wheel", "lanka/stones",
	"war_road/log",
]
const BANNERS: Array[String] = ["war_road/banner_1", "war_road/banner_2"]
const GRASS: Array[String] = ["war_road/grass_1", "war_road/grass_2"]


func _init() -> void:
	_lamplit = WALL_TOWERS


func _add_details(length: float) -> void:
	var from := -MARGIN
	var to := length + MARGIN
	_add_sky("war_road/sky", length)
	_add_ground("war_road/path", "war_road/meadow", length)
	_add_row(CITY, from - 8.0, to + 8.0, Vector2(-26, -23), Vector2(9.0, 11.5), Vector2(7, 11))
	_add_band("lanka/wall", length, Vector3(0.0, -0.2, -15.0), 4.6)
	_add_row(WALL_TOWERS, from + 6.0, to, Vector2(-13.8, -13.4), Vector2(7.0, 7.6), Vector2(18.0, 24.0))
	_add_meadow_grass(GRASS, length, -13.0)
	_add_row(SIEGE, from + 2.0, to, Vector2(-7.4, -5.6), Vector2(2.4, 3.2), Vector2(6.0, 9.0))
	_add_row(BANNERS, from + 7.0, to, Vector2(-5.4, -5.2), Vector2(2.7, 3.1), Vector2(12.0, 17.0), -0.25)
	_add_row(THINGS, from, to, Vector2(-4.4, -3.4), Vector2(0.7, 1.1), Vector2(3.4, 5.4))
	_add_path_grass(GRASS, length)
