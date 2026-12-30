## A quick jump out of the way of a hit: where the player points, or else backwards.
class_name DodgeState
extends ActorState

var _rules: DodgeRules
var _elapsed_seconds := 0.0
## Along the level and across its depth. Zero until the first tick has told where to go.
var _direction := Vector2.ZERO


func _init(owner: Actor, rules: DodgeRules) -> void:
	super(owner)
	_rules = rules


func enter() -> void:
	_elapsed_seconds = 0.0
	_direction = Vector2.ZERO
	actor.combo.start_again()


func can_be_hit() -> bool:
	return false


func update(intent: Intent, delta: float) -> StringName:
	if _direction == Vector2.ZERO:
		_direction = (intent.move.normalized() if intent.move != Vector2.ZERO
			else Vector2(-actor.facing, 0.0))
		actor.show_animation(&"walk", _rules.seconds)
		actor.dodged.emit(_direction, _rules.seconds)
	# Never further than the whole distance, however long the last tick is.
	var share := minf(delta, _rules.seconds - _elapsed_seconds) / _rules.seconds
	_elapsed_seconds += delta
	actor.movement.dash(_direction * _rules.distance_metres * share)
	if _elapsed_seconds < _rules.seconds:
		return &""
	actor.rest_after_dodge(_rules.rest_seconds)
	return IDLE
