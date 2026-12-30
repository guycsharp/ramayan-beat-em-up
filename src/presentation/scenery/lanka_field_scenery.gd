## The field below the walls of Lanka at night, with the fires and tents of the siege.
class_name LankaFieldScenery
extends Scenery

const CITY: Array[String] = ["lanka/tower_1", "lanka/house_1", "lanka/tower_2", "lanka/house_3"]
const FLAGS: Array[String] = ["lanka/flag_1", "lanka/flag_2", "lanka/flag_3"]
const TENTS: Array[String] = ["war_camp/tent_1", "war_camp/tent_2"]
const FIRES: Array[String] = ["war_camp/bonfire"]
const TREES: Array[String] = ["war_road/dead_tree_1", "war_road/dead_tree_2"]
const THINGS: Array[String] = [
	"battlefield/rock_1", "war_road/log", "battlefield/stones_2", "war_road/wheel",
	"battlefield/rock_2", "war_road/stump",
]
## The wall has a tower at both ends, and one is enough where two pieces meet.
const WALL_OVERLAP := 0.09
const STREET: Array[String] = ["lanka/house_1", "lanka/house_3", "lanka/house_2"]
const STREET_LAMPS: Array[String] = ["lanka/street_lamp"]
## How far along the level the street reaches that the cutscene shows.
const STREET_LENGTH := 26.0
const GRASS: Array[String] = ["war_road/grass_1", "war_road/grass_2"]


func _init() -> void:
	_fires = FIRES
	_lamplit = STREET + STREET_LAMPS


func _add_details(length: float) -> void:
	var from := -MARGIN
	var to := length + MARGIN
	_add_sky("hermitage/sky", length)
	_add_ground("war_road/path", "war_road/meadow", length)
	_add_row(CITY, from - 8.0, to + 8.0, Vector2(-30, -27), Vector2(10.0, 13.0), Vector2(7, 11))
	_add_band("lanka/wall", length, Vector3(0.0, -0.2, -21.0), 5.2, WALL_OVERLAP)
	_add_row(FLAGS, from + 6.0, to, Vector2(-20.0, -19.6), Vector2(5.0, 5.6), Vector2(9.0, 13.0), -0.2)
	_add_meadow_grass(GRASS, length, -16.0)
	_add_row(TENTS, from, to, Vector2(-12.5, -10.5), Vector2(2.8, 3.4), Vector2(11.0, 16.0))
	_add_row(TREES, from + 5.0, to, Vector2(-8.5, -7.0), Vector2(3.8, 4.8), Vector2(12.0, 17.0))
	_add_row(FIRES, from + 8.0, to, Vector2(-5.2, -4.8), Vector2(1.7, 2.0), Vector2(12.0, 15.0))
	_add_row(THINGS, from, to, Vector2(-4.6, -3.6), Vector2(0.8, 1.3), Vector2(4.0, 6.0))
	_add_path_grass(GRASS, length)
	props[&"street_in_lanka"] = _hidden_street()


## Where Kumbhakarna sleeps, behind the walls. Only a cutscene shows it, in front of the field.
func _hidden_street() -> Node3D:
	var street := Node3D.new()
	add_child(street)
	var from := -MARGIN
	var houses := _add_row(
		STREET, from, STREET_LENGTH, Vector2(-3.5, -3.4), Vector2(6.6, 7.4), Vector2(4.2, 5.0), -0.1)
	houses.append_array(_add_row(
		STREET_LAMPS, from + 2.0, STREET_LENGTH, Vector2(-3.1, -3.0), Vector2(2.3, 2.4), Vector2(6.0, 7.0)))
	for painting in houses:
		painting.reparent(street, false)
	street.hide()
	return street
