## Plays one attack and strikes during its hit time.
## Pressing attack again during it continues the combo.
class_name AttackState
extends ActorState

var _attack: AttackDefinition
var _elapsed_seconds := 0.0
var _continue_combo := false


func enter() -> void:
	_attack = actor.combo.take_next_attack()
	_elapsed_seconds = 0.0
	_continue_combo = false
	actor.combat.start_attack(_attack)
	actor.show_animation(_attack.animation, _attack.duration_seconds)


func update(intent: Intent, delta: float) -> StringName:
	_elapsed_seconds += delta
	_continue_combo = _continue_combo or intent.attack
	if _elapsed_seconds >= _attack.hit_from_seconds and _elapsed_seconds <= _attack.hit_to_seconds:
		actor.combat.strike()
	if _elapsed_seconds < _attack.duration_seconds:
		return &""
	actor.face(intent.move.x)
	return ATTACK if _continue_combo else IDLE
