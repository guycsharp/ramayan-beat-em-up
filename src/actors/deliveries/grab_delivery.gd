## Seizes the nearest opponent and throws them. A boss is too heavy, and is hit instead.
class_name GrabDelivery
extends MeleeDelivery


func strike() -> void:
	var nearest: Actor = null
	for target in _battle.opponents_of(_actor):
		if target.can_be_hit() and _reaches(target):
			if nearest == null or _distance_to(target) < _distance_to(nearest):
				nearest = target
	if nearest == null:
		return
	if nearest.is_boss:
		super()
	else:
		_actor.throw_someone(nearest, _attack)


func _distance_to(target: Actor) -> float:
	return absf(target.position.x - _actor.position.x)
