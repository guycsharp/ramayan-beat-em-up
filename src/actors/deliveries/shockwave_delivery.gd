## Shakes the ground on both sides of the attacker, once per attack. A jump avoids it.
class_name ShockwaveDelivery
extends AttackDelivery

const JUMP_OVER_HEIGHT := 0.35

var _is_done := false


func start(attack: AttackDefinition) -> void:
	super(attack)
	_is_done = false


func strike() -> void:
	if _is_done:
		return
	_is_done = true
	_actor.shook_ground.emit(_attack.reach_metres)
	for target in _battle.opponents_of(_actor):
		if target.can_be_hit() and _reaches(target):
			_hit(target)


func _reaches(target: Actor) -> bool:
	var offset := target.position - _actor.position
	return (
		absf(offset.x) <= _attack.reach_metres + target.definition.body_metres
		and absf(offset.z) <= _attack.depth_metres
		and offset.y < JUMP_OVER_HEIGHT
	)
