class_name WalkState
extends GroundedState


func enter() -> void:
	actor.show_animation(&"walk")


func _move(intent: Intent, delta: float) -> StringName:
	if intent.move == Vector2.ZERO:
		return IDLE
	if intent.look == 0.0:
		actor.face(intent.move.x)
	actor.movement.walk(intent.move, delta)
	return &""
