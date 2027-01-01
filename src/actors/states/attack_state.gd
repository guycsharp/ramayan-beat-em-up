## Plays one attack and strikes during its hit time.
## Pressing attack again during it continues the combo, and dodging breaks it off.
class_name AttackState
extends ActorState

var _attack: AttackDefinition
var _elapsed_seconds := 0.0
var _continue_combo := false
var _has_struck_out := false


func enter() -> void:
	_attack = actor.combo.take_next_attack()
	_elapsed_seconds = 0.0
	_continue_combo = false
	_has_struck_out = false
	actor.combat.start_attack(_attack)
	if actor.is_boss and _attack.reaction == AttackDefinition.KNOCK_DOWN:
		actor.big_attack_began.emit(_attack)
	actor.show_animation(_attack.animation, _attack.duration_seconds)


func update(intent: Intent, delta: float) -> StringName:
	if intent.dodge and actor.can_dodge():
		return DODGE
	_elapsed_seconds += delta
	_continue_combo = _continue_combo or intent.attack
	if _elapsed_seconds >= _attack.hit_from_seconds and _elapsed_seconds <= _attack.hit_to_seconds:
		if not _has_struck_out:
			_has_struck_out = true
			actor.struck_out.emit(_attack)
		_rush_forward(delta)
		actor.combat.strike()
	if _elapsed_seconds < _attack.duration_seconds:
		return &""
	actor.face(intent.move.x)
	return ATTACK if _continue_combo else IDLE


func _rush_forward(delta: float) -> void:
	if _attack.lunge_metres > 0.0:
		var seconds := maxf(_attack.hit_to_seconds - _attack.hit_from_seconds, delta)
		actor.movement.slide(_attack.lunge_metres * delta / seconds * actor.facing)
