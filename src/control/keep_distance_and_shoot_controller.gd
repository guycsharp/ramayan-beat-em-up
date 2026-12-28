## Lines up with the target from a distance, shoots, and backs away when approached.
class_name KeepDistanceAndShootController
extends Controller

const ATTACK_EVERY_SECONDS := &"attack_every_seconds"
const DISTANCE_METRES := &"distance_metres"
## Backs away inside this share of its distance, and walks closer outside the other.
const TOO_CLOSE_SHARE := 0.6
const TOO_FAR_SHARE := 1.3

var _attack_every_seconds: float
var _distance_metres: float
var _seconds_until_attack: float


func _init(character: CharacterDefinition) -> void:
	_attack_every_seconds = character.controller_settings[ATTACK_EVERY_SECONDS]
	_distance_metres = character.controller_settings[DISTANCE_METRES]
	_seconds_until_attack = _attack_every_seconds / 2.0


func next_intent(surroundings: Surroundings, delta: float) -> Intent:
	var intent := Intent.new()
	if not surroundings.has_target:
		return intent
	var to_target := surroundings.target_position - surroundings.position
	intent.look = signf(to_target.x)
	_seconds_until_attack -= delta
	var lined_up := absf(to_target.y) <= surroundings.reach.y / 2.0
	var too_far := absf(to_target.x) > _distance_metres * TOO_FAR_SHARE
	if lined_up and not too_far and _seconds_until_attack <= 0.0:
		_seconds_until_attack = _attack_every_seconds
		intent.attack = true
		return intent
	if not lined_up:
		intent.move.y = signf(to_target.y)
	if too_far:
		intent.move.x = signf(to_target.x)
	elif absf(to_target.x) < _distance_metres * TOO_CLOSE_SHARE:
		intent.move.x = -signf(to_target.x)
	return intent
