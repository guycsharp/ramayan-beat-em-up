## A puff of dust where somebody has jumped out of the way.
class_name DodgeDust
extends RefCounted

const COLOR := Color("#d9c79a")
const LIFT := 0.45
const COUNT := 12


static func show_behind(actor: Actor, direction: Vector2) -> void:
	var dust := MagicSparks.new(COLOR, LIFT, COUNT)
	dust.position = actor.position + Vector3(-direction.x * 0.2, 0.15, 0.4)
	actor.get_parent().add_child(dust)
