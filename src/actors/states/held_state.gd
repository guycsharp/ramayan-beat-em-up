## In somebody's grip, who moves this actor about.
class_name HeldState
extends ActorState


func enter() -> void:
	actor.show_animation(&"hurt")


func can_be_hit() -> bool:
	return false
