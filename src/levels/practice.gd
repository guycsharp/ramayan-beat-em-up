## Lets a new player try each move once, in turn.
class_name Practice
extends Node

signal step_began(move: StringName)
signal finished

## The states of an actor that show that the move was made.
const STEPS: Array[StringName] = [
	ActorState.WALK, ActorState.JUMP, ActorState.ATTACK, ActorState.DODGE, ActorState.MAGIC,
]
const SECONDS_BETWEEN := 0.8

var _hero: Actor
var _step := -1
var _seconds_to_next: float
var _is_waiting := true
var _is_over := false


func _init(hero: Actor, seconds_before: float) -> void:
	_hero = hero
	_seconds_to_next = seconds_before


func _physics_process(delta: float) -> void:
	advance(delta)


func _unhandled_key_input(event: InputEvent) -> void:
	if event.is_action_pressed(&"confirm"):
		skip()


func advance(delta: float) -> void:
	if _is_over:
		return
	if _is_waiting:
		_seconds_to_next -= delta
		if _seconds_to_next <= 0.0:
			_begin_next_step()
	elif _hero.state_name == STEPS[_step]:
		_is_waiting = true
		_seconds_to_next = SECONDS_BETWEEN


func skip() -> void:
	if not _is_over:
		_is_over = true
		finished.emit()


func _begin_next_step() -> void:
	_step += 1
	_is_waiting = false
	if _step == STEPS.size():
		skip()
		return
	if STEPS[_step] == ActorState.MAGIC:
		_hero.magic.fill()
	step_began.emit(STEPS[_step])
