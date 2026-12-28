## Spurs on every ally in reach, once per attack.
class_name RallyDelivery
extends AttackDelivery

var _is_done := false


func start(attack: AttackDefinition) -> void:
	super(attack)
	_is_done = false


func strike() -> void:
	if _is_done:
		return
	_is_done = true
	for ally in _battle.allies_of(_actor):
		if absf(ally.position.x - _actor.position.x) <= _attack.reach_metres:
			ally.speed_up(_attack.speed_factor, _attack.lasts_seconds)
