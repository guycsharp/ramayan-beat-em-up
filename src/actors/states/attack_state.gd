## Plays one attack and strikes during its hit time.
## Pressing attack again during it continues the combo, holding it ends in a heavy blow, and dodging
## breaks it off.
class_name AttackState
extends ActorState

var _attack: AttackDefinition
var _elapsed_seconds := 0.0
var _continue_combo := false
var _has_struck_out := false
## Whether the button has been down from the first moment.
var _is_held := false
var _is_heavy_next := false


func enter() -> void:
	_is_held = actor.heavy_attack != null and not _is_heavy_next
	_attack = actor.heavy_attack if _is_heavy_next else actor.combo.take_next_attack()
	_is_heavy_next = false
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
	_is_held = _is_held and intent.attack_held
	if _elapsed_seconds >= _attack.hit_from_seconds and _elapsed_seconds <= _attack.hit_to_seconds:
		if not _has_struck_out:
			_has_struck_out = true
			actor.struck_out.emit(_attack)
		_rush_forward(delta)
		actor.combat.strike()
	if _elapsed_seconds < _attack.duration_seconds:
		return &""
	actor.face(intent.move.x)
	_is_heavy_next = _is_held
	return ATTACK if _continue_combo or _is_held else IDLE


func _rush_forward(delta: float) -> void:
	if _attack.lunge_metres > 0.0:
		var seconds := maxf(_attack.hit_to_seconds - _attack.hit_from_seconds, delta)
		actor.movement.slide(_attack.lunge_metres * delta / seconds * actor.facing)
