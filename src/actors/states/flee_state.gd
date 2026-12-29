## Beaten, but not dead: staggers or gives up, turns round and runs out of the level.
class_name FleeState
extends ActorState

const RUN_SECONDS := 2.5
const METRES_PER_SECOND := 6.0

var _first: StringName
var _first_seconds: float
var _run: StringName
var _elapsed_seconds := 0.0
var _direction := 1
var _is_running := false
var _finished := false


## first is the animation shown before running, and run the one shown while running.
func _init(owner: Actor, first: StringName, first_seconds: float, run: StringName) -> void:
	super(owner)
	_first = first
	_first_seconds = first_seconds
	_run = run


func enter() -> void:
	# The one who won the fight stands in front.
	_direction = -actor.facing
	actor.show_animation(_first, _first_seconds)


func can_be_hit() -> bool:
	return false


func update(_intent: Intent, delta: float) -> StringName:
	_elapsed_seconds += delta
	actor.movement.push(delta)
	actor.movement.fall(delta)
	if _elapsed_seconds < _first_seconds:
		return &""
	if not _is_running:
		_is_running = true
		actor.movement.leave_bounds()
		actor.face(_direction)
		actor.show_animation(_run)
	actor.movement.slide(_direction * METRES_PER_SECOND * delta)
	if _elapsed_seconds >= _first_seconds + RUN_SECONDS and not _finished:
		_finished = true
		actor.finished_dying.emit()
	return &""
