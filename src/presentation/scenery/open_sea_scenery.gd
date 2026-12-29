## The sea between the southern shore and Lanka, just below someone who flies.
class_name OpenSeaScenery
extends Scenery

const LANKA: Array[String] = ["setu/lanka_1"]
const SEA_AT := -19.0
const SEA_HEIGHT := 9.0
const SEA_BOTTOM := -3.6
const WAVES_HEIGHT := 3.0
const CLIFF_AT := Vector3(-1.6, -0.9, -7.0)
const CLIFF_HEIGHT := 8.4
## Mount Mainaka comes up when the hero gets this close.
const MAINAKA_AT := Vector3(34.0, -0.6, -9.5)
const MAINAKA_HEIGHT := 7.0
const MAINAKA_FROM_METRES := 26.0
const RISE_SECONDS := 3.5

var _mainaka: PaintedSprite


func hero_is_at(x: float) -> void:
	if _mainaka.visible or x < MAINAKA_FROM_METRES:
		return
	_mainaka.show()
	create_tween().tween_property(_mainaka, "position:y", _mainaka.position.y, RISE_SECONDS) \
		.from(_mainaka.position.y - MAINAKA_HEIGHT).set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_CUBIC)


func _add_details(length: float) -> void:
	_add_sky("open_sea/sky", length)
	_add_ground("open_sea/water", "open_sea/water", length)
	_add_row(LANKA, length + 2.0, length + 3.0, Vector2(-19.6, -19.5), Vector2(6.0, 6.0), Vector2(30, 30), 0.4)
	_add_band("setu/sea", length, Vector3(0.0, SEA_BOTTOM, SEA_AT), SEA_HEIGHT)
	_mainaka = _add_sprite("open_sea/mainaka", MAINAKA_AT, MAINAKA_HEIGHT)
	_mainaka.hide()
	_add_band("setu/waves", length, Vector3(-3.0, -0.35, -9.0), WAVES_HEIGHT)
	var cliff := _add_sprite("open_sea/cliff", CLIFF_AT, CLIFF_HEIGHT)
	# The painting ends in the middle of the land, so the mirrored copy goes on with it.
	var width := (cliff.mesh as QuadMesh).size.x - 0.05
	_add_sprite("open_sea/cliff", CLIFF_AT - Vector3(width, 0.0, 0.0), CLIFF_HEIGHT, true)
	_add_band("setu/waves", length, Vector3(0.0, -0.5, -5.6), WAVES_HEIGHT)
	_add_band("setu/waves", length, Vector3(-5.0, -1.3, 3.3), WAVES_HEIGHT)
