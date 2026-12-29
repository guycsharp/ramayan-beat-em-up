## Patala, the underworld: the green hall where Ahiravana holds Rama and Lakshmana.
class_name PatalaScenery
extends Scenery

const PILLARS: Array[String] = ["patala/pillar_1", "patala/pillar_2"]
const LAMPS: Array[String] = ["patala/lamp"]
const GREEN_FIRES: Array[String] = ["patala/green_fire", "patala/crystals"]
const THINGS: Array[String] = [
	"patala/snake_1", "patala/treasure", "cave/crystal_purple", "patala/snake_2",
	"nikumbhila/snake_pillar",
]
const WALL_AT := -11.0
const WALL_HEIGHT := 11.5


func _init() -> void:
	_fires = LAMPS
	_lamplit = GREEN_FIRES


func _add_details(length: float) -> void:
	var from := -MARGIN
	var to := length + MARGIN
	_add_paved_ground("patala/path", "patala/floor", length)
	_add_band("patala/wall", length, Vector3(0.0, -0.6, WALL_AT), WALL_HEIGHT)
	_add_row(PILLARS, from, to, Vector2(-8.6, -8.0), Vector2(6.0, 6.8), Vector2(8.0, 10.0))
	_add_row(GREEN_FIRES, from + 3.0, to, Vector2(-5.8, -5.2), Vector2(1.5, 2.0), Vector2(6.0, 9.0))
	# In the story five lamps in five directions guard Ahiravana's life.
	_add_row(LAMPS, from + 6.0, to, Vector2(-4.8, -4.6), Vector2(2.2, 2.3), Vector2(10.0, 13.0))
	_add_row(THINGS, from + 1.0, to, Vector2(-4.9, -4.1), Vector2(1.2, 1.8), Vector2(5.0, 7.5))
