class_name JumpState
extends ActorState


func enter() -> void:
	actor.show_animation(&"jump")
	actor.movement.start_jump()


func update(intent: Intent, delta: float) -> StringName:
	actor.face(intent.move.x)
	actor.movement.walk(intent.move, delta)
	return IDLE if actor.movement.fall(delta) else &""
