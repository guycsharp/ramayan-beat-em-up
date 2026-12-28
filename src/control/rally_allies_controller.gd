## Stays away from the target and spurs the others on, as long as there are others.
class_name RallyAlliesController
extends Controller

const ATTACK_EVERY_SECONDS := &"attack_every_seconds"
const DISTANCE_METRES := &"distance_metres"
## Walks closer outside this share of its distance, so that it does not keep stepping about.
const TOO_FAR_SHARE := 1.4

var _attack_every_seconds: float
var _distance_metres: float
var _seconds_until_attack := 0.0


func _init(character: CharacterDefinition) -> void:
	_attack_every_seconds = character.controller_settings[ATTACK_EVERY_SECONDS]
	_distance_metres = character.controller_settings[DISTANCE_METRES]


func next_intent(surroundings: Surroundings, delta: float) -> Intent:
	var intent := Intent.new()
	if not surroundings.has_target:
		return intent
	var to_target := surroundings.target_position.x - surroundings.position.x
	intent.look = signf(to_target)
	_seconds_until_attack -= delta
	if _seconds_until_attack <= 0.0 and not surroundings.ally_positions.is_empty():
		_seconds_until_attack = _attack_every_seconds
		intent.attack = true
	elif absf(to_target) < _distance_metres:
		intent.move.x = -signf(to_target)
	elif absf(to_target) > _distance_metres * TOO_FAR_SHARE:
		intent.move.x = signf(to_target)
	return intent
