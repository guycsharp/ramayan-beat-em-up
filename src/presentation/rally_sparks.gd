## Red sparks over someone who has been spurred on.
class_name RallySparks
extends RefCounted

const COLOR := Color("#ff6a3c")
const COUNT := 16


static func show_over(actor: Actor) -> void:
	var sparks := MagicSparks.new(COLOR, 1.5, COUNT)
	sparks.position = Vector3(0.0, 1.3, 0.3)
	actor.add_child(sparks)
