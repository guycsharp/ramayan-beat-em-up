## The rich streets of Lanka, where every house catches fire as the hero passes it.
class_name LankaSetAlightScenery
extends LankaStreetsScenery

const BURNING: Array[String] = ["lanka/burning_house_1", "lanka/burning_house_2"]
const BEAMS: Array[String] = ["lanka/burning_beams"]
const FLARE_SECONDS := 0.9
## A house burns when the hero has come this far past its middle.
const PAST_METRES := 0.5

## Houses that still stand, from left to right.
var _untouched: Array[PaintedSprite] = []
## What appears where a house stood, in the same order.
var _flames: Array[Node3D] = []


func _init() -> void:
	super()
	_fires = LAMPS + BEAMS
	_lamplit = HOUSES + BURNING


func hero_is_at(x: float) -> void:
	while not _untouched.is_empty() and x > _untouched[0].position.x + PAST_METRES:
		_set_alight(_untouched.pop_front(), _flames.pop_front())


func _add_near_houses(from: float, to: float) -> void:
	_untouched = _add_row(HOUSES, from, to, Vector2(-9.0, -7.8), Vector2(6.0, 7.0), Vector2(7.0, 9.0))
	for index in _untouched.size():
		var house := _untouched[index]
		var height := (house.mesh as QuadMesh).size.y
		var foot := house.position - Vector3(0.0, height / 2.0, 0.0)
		var fire := Node3D.new()
		fire.hide()
		add_child(fire)
		_add_sprite(BURNING[index % BURNING.size()], foot, height).reparent(fire, false)
		_add_burning(BEAMS[0], foot + Vector3(2.3, 0.0, 3.2), 1.7, fire)
		fire.add_child(FireGlow.new(foot + Vector3(0.0, 1.0, 0.2), height * 0.6))
		_flames.append(fire)


func _add_burning(painting: String, at: Vector3, height: float, parent: Node3D) -> void:
	var sprite := _add_sprite(painting, at, height, false, false)
	sprite.reparent(parent, false)
	parent.add_child(FireGlow.new(at, height))


func _set_alight(house: PaintedSprite, fire: Node3D) -> void:
	fire.show()
	var flare := create_tween()
	for sprite: PaintedSprite in fire.find_children("*", "PaintedSprite", false, false):
		sprite.show_share(0.0)
		flare.parallel().tween_method(sprite.show_share, 0.0, 1.0, FLARE_SECONDS)
	# The old house goes only when the new one hides it.
	flare.tween_method(house.show_share, 1.0, 0.0, FLARE_SECONDS / 2.0)
