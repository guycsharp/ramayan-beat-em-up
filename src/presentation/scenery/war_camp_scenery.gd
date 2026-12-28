## The war camp of Janasthana at sunset: tents and bonfires inside a wall of logs.
class_name WarCampScenery
extends Scenery

const TENTS: Array[String] = ["war_camp/tent_3", "war_camp/tent_2", "war_camp/tent_1"]
const TOWERS: Array[String] = ["war_camp/watchtower_1", "war_camp/watchtower_2"]
const FAR_FORESTS: Array[String] = ["forest/far_forest_1", "forest/far_forest_2"]
const FIRES: Array[String] = ["war_camp/bonfire"]
const BANNERS: Array[String] = ["war_road/banner_1", "war_road/banner_3"]
const THINGS: Array[String] = [
	"war_camp/weapon_rack", "war_camp/crates", "war_camp/drum", "war_camp/totem",
]
const GRASS: Array[String] = ["war_road/grass_1", "war_road/grass_2"]
const WALL_AT := -12.0
const WALL_HEIGHT := 2.6


func _init() -> void:
	_fires = FIRES


func _add_details(length: float) -> void:
	var from := -MARGIN
	var to := length + MARGIN
	_add_sky("war_camp/sky", length)
	_add_ground("war_camp/path", "war_road/meadow", length)
	_add_row(FAR_FORESTS, from - 12.0, to + 12.0, Vector2(-26, -24), Vector2(6.0, 7.5), Vector2(11, 14))
	_add_row(TOWERS, from, to, Vector2(-13.5, -13.0), Vector2(6.0, 6.8), Vector2(15.0, 20.0))
	_add_band("war_camp/palisade", length, Vector3(0.0, 0.0, WALL_AT), WALL_HEIGHT)
	_add_meadow_grass(GRASS, length, -11.0)
	_add_row(TENTS, from, to, Vector2(-8.5, -6.5), Vector2(2.9, 3.4), Vector2(7.5, 9.5))
	_add_row(BANNERS, from + 4.0, to, Vector2(-5.9, -5.6), Vector2(2.9, 3.3), Vector2(9.0, 13.0), -0.25)
	_add_row(FIRES, from + 7.0, to, Vector2(-4.4, -4.2), Vector2(1.7, 2.0), Vector2(11.0, 14.0))
	_add_row(THINGS, from, to, Vector2(-4.8, -3.8), Vector2(1.1, 1.5), Vector2(4.5, 6.5))
	_add_path_grass(GRASS, length)
