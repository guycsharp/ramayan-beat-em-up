## The wide field before the golden gate of Lanka, where Ravana rides out at last.
class_name LastBattleScenery
extends Scenery

const CITY: Array[String] = ["lanka/tower_1", "lanka/tower_2"]
const FLAGS: Array[String] = ["lanka/flag_1", "lanka/flag_2", "lanka/flag_3"]
const THINGS: Array[String] = [
	"battlefield/chariot_1", "battlefield/arrows_1", "battlefield/shield_1", "lanka/stones",
	"battlefield/chariot_2", "battlefield/arrows_2", "lanka/shield_2",
]
const LIONS: Array[String] = ["lanka/lion"]
## The wall has a tower at both ends, and one is enough where two pieces meet.
const WALL_OVERLAP := 0.09
const GRASS: Array[String] = ["war_road/grass_1", "war_road/grass_2"]
## How far before the end of the level the gate stands: behind the place where Ravana waits.
const GATE_BEFORE_END := 10.0


func _add_details(length: float) -> void:
	var from := -MARGIN
	var to := length + MARGIN
	var gate := length - GATE_BEFORE_END
	_add_sky("sky/sky", length)
	_add_ground("battlefield/path", "battlefield/path", length)
	_add_row(CITY, from - 8.0, to + 8.0, Vector2(-31, -28), Vector2(11.0, 15.0), Vector2(8, 13))
	_add_band("lanka/wall", length, Vector3(0.0, -0.2, -22.0), 5.2, WALL_OVERLAP)
	_add_sprite("lanka/gate_1", Vector3(gate, -0.2, -19.0), 11.0)
	_add_row(GRASS, from, to, Vector2(-15.0, -5.5), Vector2(0.4, 0.55), Vector2(1.2, 2.0))
	_add_row(FLAGS, from, to, Vector2(-15.0, -13.0), Vector2(4.4, 5.0), Vector2(6.0, 9.0), -0.2)
	_add_row(LIONS, from + 9.0, to, Vector2(-9.5, -9.0), Vector2(2.4, 2.6), Vector2(16.0, 20.0))
	_add_row(FLAGS, from + 4.0, to, Vector2(-6.4, -6.0), Vector2(3.2, 3.5), Vector2(10.0, 14.0), -0.2)
	_add_row(THINGS, from, to, Vector2(-5.0, -3.8), Vector2(1.0, 1.5), Vector2(3.8, 5.8))
	_add_path_grass(GRASS, length)
