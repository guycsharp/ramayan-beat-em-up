## Dust and broken stone thrown up along the ground by a shockwave.
class_name GroundBurst
extends RefCounted

const PAINTING := preload("res://assets/effects/magic/burst_smash.png")
const HEIGHT := 1.5
const SPACING := 1.7
const DEPTH_BEHIND := 0.6


static func show_around(actor: Actor, reach_metres: float) -> void:
	var from := -floorf(reach_metres / SPACING)
	for step in int(-from) * 2 + 1:
		var x := actor.position.x + (from + step) * SPACING
		var at := Vector3(x, -0.1, actor.position.z - DEPTH_BEHIND)
		var sprite := MagicSprite.new(PAINTING, HEIGHT)
		actor.get_parent().add_child(sprite)
		sprite.burst(at, at)
