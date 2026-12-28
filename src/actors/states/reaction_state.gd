## Shared by hurt, knocked down, getting up and dead: a fixed time without control.
class_name ReactionState
extends ActorState

var _animation: StringName
var _seconds: float
var _next: StringName
var _can_be_hit: bool
var _elapsed_seconds := 0.0


func _init(
	owner: Actor, animation: StringName, seconds: float, next: StringName, hittable: bool
) -> void:
	super(owner)
	_animation = animation
	_seconds = seconds
	_next = next
	_can_be_hit = hittable


func enter() -> void:
	_elapsed_seconds = 0.0
	actor.show_animation(_animation, _seconds)


func can_be_hit() -> bool:
	return _can_be_hit


func update(_intent: Intent, delta: float) -> StringName:
	_elapsed_seconds += delta
	actor.movement.push(delta)
	actor.movement.fall(delta)
	return _next if _elapsed_seconds >= _seconds else &""
