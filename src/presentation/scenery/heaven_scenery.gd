## Indra's heaven, where the gods and the demons fight on marble terraces above the clouds.
class_name HeavenScenery
extends Scenery

const PALACES: Array[String] = ["heaven/palace_1", "heaven/palace_2"]
const TREES: Array[String] = ["heaven/tree_1", "heaven/tree_2"]
const FIRE_PILLARS: Array[String] = ["heaven/fire_pillar"]
const LAMPS: Array[String] = ["heaven/lamp"]
const THINGS: Array[String] = [
	"heaven/lotus_pot", "heaven/broken_pillar", "heaven/lamp", "heaven/banner", "heaven/lotus_pot",
	"heaven/broken_pillar",
]
const RAIL_AT := -5.6
const RAIL_HEIGHT := 1.25


func _init() -> void:
	_lamplit = LAMPS + FIRE_PILLARS


func _add_details(length: float) -> void:
	var from := -MARGIN
	var to := length + MARGIN
	_add_sky("heaven/sky", length)
	_add_paved_ground("heaven/path", "heaven/path", length)
	_add_row(PALACES, from - 6.0, to + 10.0, Vector2(-32, -29), Vector2(9.5, 11.5), Vector2(17, 22), 0.4)
	_add_band("sky/clouds", length, Vector3(0.0, -1.0, -24.0), 6.5)
	_add_band("sky/clouds", length, Vector3(4.0, -1.2, -13.0), 3.6)
	_add_row(FIRE_PILLARS, from + 4.0, to, Vector2(-11.0, -9.5), Vector2(4.6, 5.4), Vector2(14, 18), -0.3)
	_add_row(TREES, from, to, Vector2(-8.5, -7.0), Vector2(4.2, 5.2), Vector2(9.0, 14.0))
	_add_band("heaven/rail", length, Vector3(0.0, 0.0, RAIL_AT), RAIL_HEIGHT)
	_add_row(THINGS, from + 1.0, to, Vector2(-5.0, -4.4), Vector2(1.3, 1.8), Vector2(4.5, 7.0))
