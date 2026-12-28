## Walks up to one side of the target, waits for its moment, and strikes.
class_name SurroundAndStrikeController
extends Controller

const ATTACK_EVERY_SECONDS := &"attack_every_seconds"
## Shares of the attack's reach. Below 1, so that a small step does not cause a miss.
const STANDING_SHARE := 0.8
const STRIKING_SHARE := 0.95
## Someone nearer than this share steps back.
const CLOSEST_SHARE := 0.7
const CLOSE_ENOUGH_METRES := 0.05
## Room left between allies who wait behind each other.
const QUEUE_SPACING := 0.9

var _attack_every_seconds: float
var _seconds_until_attack: float
## The side of the target to stand on: -1 is left, 1 is right, 0 is not chosen yet.
var _side := 0.0


func _init(character: CharacterDefinition) -> void:
	_attack_every_seconds = character.controller_settings[ATTACK_EVERY_SECONDS]
	# Half the usual wait, so that it does not strike the moment it arrives.
	_seconds_until_attack = _attack_every_seconds / 2.0


func next_intent(surroundings: Surroundings, delta: float) -> Intent:
	var intent := Intent.new()
	if not surroundings.has_target:
		return intent
	var to_target := surroundings.target_position - surroundings.position
	intent.look = signf(to_target.x)
	if _in_reach(to_target, surroundings.reach):
		_seconds_until_attack -= delta
		if _seconds_until_attack <= 0.0 and surroundings.target_can_be_hit:
			_seconds_until_attack = _attack_every_seconds
			intent.attack = true
			return intent
	var to_place := _place_to_stand(surroundings) - surroundings.position
	if to_place.length() > CLOSE_ENOUGH_METRES:
		intent.move = to_place.normalized()
	return intent


func _in_reach(to_target: Vector2, reach: Vector2) -> bool:
	return (absf(to_target.x) <= reach.x * STRIKING_SHARE
		and absf(to_target.y) <= reach.y * STRIKING_SHARE)


func _place_to_stand(surroundings: Surroundings) -> Vector2:
	_choose_side(surroundings)
	var own_distance := surroundings.position.distance_to(surroundings.target_position)
	var ahead := _count_allies(_side, own_distance, surroundings)
	var reach := surroundings.reach.x
	var distance := reach * STANDING_SHARE + ahead * QUEUE_SPACING
	if ahead == 0:
		# Stands its ground when the target comes nearer, instead of backing away for ever.
		var gap := (surroundings.position.x - surroundings.target_position.x) * _side
		distance = clampf(gap, reach * CLOSEST_SHARE, distance)
	return surroundings.target_position + Vector2(_side * distance, 0.0)


## Takes the near side, or walks round to the far side when an ally got there first.
## A side without room, because the target stands at the edge of the fight, is never taken.
func _choose_side(surroundings: Surroundings) -> void:
	var near := -1.0 if surroundings.position.x < surroundings.target_position.x else 1.0
	var own_distance := surroundings.position.distance_to(surroundings.target_position)
	if not _has_room(near, surroundings):
		_side = -near
	elif not _has_room(-near, surroundings):
		_side = near
	elif _side == -near:
		# Already on the way round: turn back only if the near side is empty.
		if _count_allies(near, INF, surroundings) == 0:
			_side = near
	elif (_count_allies(near, own_distance, surroundings) > 0
			and _count_allies(-near, INF, surroundings) == 0):
		_side = -near
	else:
		_side = near


func _has_room(side: float, surroundings: Surroundings) -> bool:
	var place := surroundings.target_position.x + side * surroundings.reach.x * STANDING_SHARE
	return place >= surroundings.bounds.position.x and place <= surroundings.bounds.end.x


## How many allies stand on this side of the target, nearer to it than the given distance.
func _count_allies(side: float, within: float, surroundings: Surroundings) -> int:
	var target := surroundings.target_position
	var count := 0
	for ally in surroundings.ally_positions:
		if signf(ally.x - target.x) == side and ally.distance_to(target) < within:
			count += 1
	return count
