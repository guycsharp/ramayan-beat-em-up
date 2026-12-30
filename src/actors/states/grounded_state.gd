## Shared by idle and walk: the actor is free to start something new.
class_name GroundedState
extends ActorState


func update(intent: Intent, delta: float) -> StringName:
	actor.combo.rest(delta)
	if intent.dodge and actor.can_dodge():
		return DODGE
	if intent.magic and actor.magic.is_ready():
		return MAGIC
	if intent.attack and actor.combo.has_attacks():
		return ATTACK
	if intent.jump and actor.definition.jump_height > 0.0:
		return JUMP
	if intent.look != 0.0:
		actor.face(intent.look)
	return _move(intent, delta)


func _move(_intent: Intent, _delta: float) -> StringName:
	return &""
