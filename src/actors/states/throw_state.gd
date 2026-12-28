## Holds the opponent that has just been grabbed, lifts them overhead, and lets go.
class_name ThrowState
extends ActorState

## Where the opponent is held, in front of the thrower and then above.
const IN_FRONT := Vector2(0.8, 0.0)
const OVERHEAD := Vector2(0.1, 1.9)

var _held: Actor
var _attack: AttackDefinition
var _elapsed_seconds := 0.0
var _seconds_until_lift := 0.0
var _has_lifted := false


## Call before entering.
func seize(target: Actor, attack: AttackDefinition) -> void:
	_held = target
	_attack = attack
	target.be_held()


func enter() -> void:
	# The rest of the grab is played first.
	_seconds_until_lift = _attack.duration_seconds - _attack.hit_from_seconds
	_elapsed_seconds = 0.0
	_has_lifted = false


func can_be_hit() -> bool:
	return false


func update(_intent: Intent, delta: float) -> StringName:
	if _seconds_until_lift > 0.0:
		_seconds_until_lift -= delta
		_place(0.0)
		return &""
	if not _has_lifted:
		_has_lifted = true
		actor.show_animation(_attack.throw_animation, _attack.throw_seconds)
		if _is_holding():
			# Lies on their back overhead, and stays so in flight.
			_held.show_animation(&"knocked_down", _attack.lifted_at_seconds)
	_elapsed_seconds += delta
	if _is_holding():
		_place(smoothstep(0.0, _attack.lifted_at_seconds, _elapsed_seconds))
		if _elapsed_seconds >= _attack.release_at_seconds:
			_held.be_thrown(actor, _attack)
			_held = null
	return IDLE if _elapsed_seconds >= _attack.throw_seconds else &""


## Magic may have felled them in the meantime.
func _is_holding() -> bool:
	return is_instance_valid(_held) and _held.state_name == HELD


func _place(lifted: float) -> void:
	if _is_holding():
		var offset := IN_FRONT.lerp(OVERHEAD, lifted)
		_held.position = actor.position + Vector3(offset.x * actor.facing, offset.y, 0.02)
