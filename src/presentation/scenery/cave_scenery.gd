## Mayavi's cave: an old hall under the earth, lit by crystals.
class_name CaveScenery
extends Scenery

const PILLARS: Array[String] = ["cave/pillar_1", "cave/pillar_2", "cave/pillar_3"]
const CRYSTALS: Array[String] = ["cave/crystal_green", "cave/crystal_purple"]
const THINGS: Array[String] = [
	"cave/rock", "cave/crystal_green", "cave/fallen_shield", "cave/crystal_purple", "cave/rock",
	"dead_forest/mushrooms",
]
const NEAR_ROCKS: Array[String] = ["cave/rock", "cave/crystal_purple", "cave/rock", "cave/crystal_green"]
const WALL_AT := -10.0
const WALL_HEIGHT := 11.0
const ROOF_AT := -7.0
const ROOF_BOTTOM := 4.0
const ROOF_HEIGHT := 3.2


func _init() -> void:
	_lamplit = CRYSTALS


func _add_details(length: float) -> void:
	var from := -MARGIN
	var to := length + MARGIN
	_add_ground("cave/path", "cave/path", length)
	_add_band("cave/wall", length, Vector3(0.0, -0.9, WALL_AT), WALL_HEIGHT)
	_add_band("cave/stalactites", length, Vector3(0.0, ROOF_BOTTOM, ROOF_AT), ROOF_HEIGHT)
	_add_row(PILLARS, from, to, Vector2(-8.5, -6.5), Vector2(2.8, 4.2), Vector2(4.5, 8.0))
	_add_row(CRYSTALS, from + 2.0, to, Vector2(-6.0, -5.0), Vector2(1.2, 1.9), Vector2(5.0, 8.0))
	_add_row(THINGS, from, to, Vector2(-4.4, -3.4), Vector2(0.6, 1.0), Vector2(2.4, 4.2))
	_add_row(NEAR_ROCKS, from, to, Vector2(2.9, 3.1), Vector2(0.5, 0.7), Vector2(4.0, 7.0), -0.25)
