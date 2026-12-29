## Beaten, but not dead: staggers, turns round and runs out of the level.
class_name FleeState
extends ActorState

const STAGGER_SECONDS := 0.5
const RUN_SECONDS := 2.5
const METRES_PER_SECOND := 6.0

var _elapsed_seconds := 0.0
var _direction := 1
var _is_running := false
var _finished := false


func enter() -> void:
	# The one who won the fight stands in front.
	_direction = -actor.facing
	actor.show_animation(&"hurt", STAGGER_SECONDS)


func can_be_hit() -> bool:
	return false


func update(_intent: Intent, delta: float) -> StringName:
	_elapsed_seconds += delta
	actor.movement.fall(delta)
	if _elapsed_seconds < STAGGER_SECONDS:
		return &""
	if not _is_running:
		_is_running = true
		actor.movement.leave_bounds()
		actor.face(_direction)
		actor.show_animation(&"walk")
	actor.movement.slide(_direction * METRES_PER_SECOND * delta)
	if _elapsed_seconds >= STAGGER_SECONDS + RUN_SECONDS and not _finished:
		_finished = true
		actor.finished_dying.emit()
	return &""
