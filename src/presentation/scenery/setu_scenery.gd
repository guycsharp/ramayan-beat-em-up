## The Setu, the bridge of floating stones over the sea, with Lanka on the horizon.
class_name SetuScenery
extends Scenery

const ROCKS: Array[String] = ["setu/rocks_1", "setu/rocks_3", "setu/rocks_2"]
const LANKA: Array[String] = ["setu/lanka_1", "setu/lanka_2"]
const SEA_AT := -18.0
const SEA_HEIGHT := 9.0
const SEA_BOTTOM := -3.6
## The painting is mostly empty above and below the waves.
const WAVES_HEIGHT := 3.0


func _add_details(length: float) -> void:
	var from := -MARGIN
	var to := length + MARGIN
	_add_sky("forest/sky", length)
	_add_ground("setu/path", "setu/water", length)
	_add_row(LANKA, from + 14.0, to, Vector2(-19.5, -19.0), Vector2(2.6, 3.4), Vector2(34.0, 40.0), 0.6)
	_add_band("setu/sea", length, Vector3(0.0, SEA_BOTTOM, SEA_AT), SEA_HEIGHT)
	_add_row(ROCKS, from, to, Vector2(-14.0, -8.0), Vector2(1.4, 2.6), Vector2(8.0, 13.0), -0.2)
	_add_band("setu/waves", length, Vector3(-3.0, -0.35, -7.0), WAVES_HEIGHT)
	_add_band("setu/waves", length, Vector3(0.0, -0.4, -4.2), WAVES_HEIGHT)
	_add_band("setu/waves", length, Vector3(-5.0, -1.2, 3.2), WAVES_HEIGHT)
