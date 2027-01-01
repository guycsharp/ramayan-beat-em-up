class_name JumpState
extends ActorState

## Counted from the moment of the attack in the air. Below 0 before there is one.
var _seconds_in_attack := -1.0
var _has_struck_out := false


func enter() -> void:
	_seconds_in_attack = -1.0
	_has_struck_out = false
	actor.show_animation(&"jump")
	actor.movement.start_jump()


func update(intent: Intent, delta: float) -> StringName:
	actor.face(intent.move.x)
	actor.movement.walk(intent.move, delta)
	if actor.jump_attack != null:
		_attack_in_the_air(intent, delta)
	return IDLE if actor.movement.fall(delta) else &""


## Once in a jump. It hits until the landing, so that it also reaches those far below.
func _attack_in_the_air(intent: Intent, delta: float) -> void:
	var attack := actor.jump_attack
	if _seconds_in_attack < 0.0:
		if not intent.attack:
			return
		_seconds_in_attack = 0.0
		actor.combat.start_attack(attack)
		actor.show_animation(attack.animation, attack.duration_seconds)
	_seconds_in_attack += delta
	if _seconds_in_attack < attack.hit_from_seconds:
		return
	if not _has_struck_out:
		_has_struck_out = true
		actor.struck_out.emit(attack)
	actor.combat.strike()
