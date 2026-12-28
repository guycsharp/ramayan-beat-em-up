class_name IdleState
extends GroundedState


func enter() -> void:
	actor.show_animation(&"idle")


func _move(intent: Intent, _delta: float) -> StringName:
	return WALK if intent.move != Vector2.ZERO else &""
