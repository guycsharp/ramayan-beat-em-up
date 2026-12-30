## One thing an actor can be doing. Exactly one state is active at a time.
class_name ActorState
extends RefCounted

const IDLE := &"idle"
const WALK := &"walk"
const JUMP := &"jump"
const ATTACK := &"attack"
const MAGIC := &"magic"
const DODGE := &"dodge"
const HURT := &"hurt"
const KNOCKED_DOWN := &"knocked_down"
const GET_UP := &"get_up"
const DEAD := &"dead"
const THROW := &"throw"
const HELD := &"held"
const THROWN := &"thrown"

var actor: Actor


func _init(owner: Actor) -> void:
	actor = owner


func enter() -> void:
	pass


func can_be_hit() -> bool:
	return true


## Returns the state to change to, or an empty name to stay in this one.
func update(_intent: Intent, _delta: float) -> StringName:
	return &""
