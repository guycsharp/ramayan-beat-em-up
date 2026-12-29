## Hits everyone in reach, once per swing.
class_name MeleeDelivery
extends AttackDelivery

## Someone this close is hit even when slightly behind the attacker.
const BEHIND_METRES := 0.25
const HEIGHT_METRES := 1.3

var _already_hit: Array[Actor] = []


func start(attack: AttackDefinition) -> void:
	super(attack)
	_already_hit.clear()


func strike() -> void:
	for target in _battle.opponents_of(_actor):
		if target in _already_hit or not target.can_be_hit() or not _reaches(target):
			continue
		_already_hit.append(target)
		_hit(target)


func _reaches(target: Actor) -> bool:
	var offset := target.position - _actor.position
	var ahead := offset.x * _actor.facing
	var body := target.definition.body_metres
	return (
		ahead >= -BEHIND_METRES - body and ahead <= _attack.reach_metres + body
		and absf(offset.z) <= _attack.depth_metres
		and absf(offset.y) <= HEIGHT_METRES
	)
