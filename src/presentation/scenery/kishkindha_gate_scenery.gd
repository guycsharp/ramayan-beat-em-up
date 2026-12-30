## The forest before Kishkindha. The way ends at the stone gate, with the city in the cliffs behind.
class_name KishkindhaGateScenery
extends Scenery

const TREES: Array[String] = ["forest/banyan_1", "forest/sal_2", "forest/flame_tree_2", "forest/sal_1"]
const CLIFFS: Array[String] = ["kishkindha/cliffs_2", "kishkindha/cliffs_1"]
const THINGS: Array[String] = [
	"forest/boulder", "forest/fern", "forest/yellow_flowers", "forest/boulders", "forest/pink_flowers",
]
const BANNERS: Array[String] = ["kishkindha/banner"]
const GRASS: Array[String] = ["forest/grass_1", "forest/grass_2"]
## How far before the end of the level the gate stands, and how much room is left around it.
const GATE_BEFORE_END := 9.0
const GATE_ROOM := 7.5


func _init() -> void:
	_fires = ["kishkindha/lamp"]


func _add_details(length: float) -> void:
	var from := -MARGIN
	var to := length + MARGIN
	var gate := length - GATE_BEFORE_END
	_add_sky("forest/sky", length)
	_add_ground("forest/path", "forest/meadow", length)
	_add_row(CLIFFS, from - 8.0, to + 12.0, Vector2(-25, -22), Vector2(9.0, 10.5), Vector2(14, 16), -0.3)
	_add_meadow_grass(GRASS, length)
	_add_row(TREES, from, gate - GATE_ROOM, Vector2(-15.0, -11.0), Vector2(4.8, 6.2), Vector2(4.5, 7.0))
	_add_row(TREES, from + 3.0, gate - GATE_ROOM, Vector2(-8.0, -6.5), Vector2(4.4, 5.4), Vector2(9.0, 14.0))
	_add_row(TREES, gate + GATE_ROOM, to, Vector2(-12.0, -9.0), Vector2(4.8, 6.0), Vector2(5.0, 7.0))
	_add_row(BANNERS, from + 30.0, gate - GATE_ROOM, Vector2(-5.2, -5.0), Vector2(2.6, 2.8), Vector2(12.0, 16.0))
	_add_row(THINGS, from, to, Vector2(-4.6, -3.5), Vector2(0.6, 0.9), Vector2(2.6, 4.4))
	_add_gate(gate)
	_add_path_grass(GRASS, length)


func _add_gate(at: float) -> void:
	_add_sprite("kishkindha/gate", Vector3(at, -0.1, -9.5), 6.0)
	for side: float in [-1.0, 1.0]:
		_add_sprite("kishkindha/statue", Vector3(at + side * 4.6, 0.0, -5.6), 2.6, side > 0.0)
		_add_sprite("kishkindha/lamp", Vector3(at + side * 2.9, 0.0, -4.8), 1.8, false, false)
