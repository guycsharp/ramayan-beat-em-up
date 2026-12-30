## Moves an actor along the level, across its depth, and through jumps.
class_name MovementComponent
extends RefCounted

const PUSH_SECONDS := 0.25

## x is the walkable range along the level, y is the walkable range in depth.
var bounds: Rect2
## Above 1 while the actor is spurred on.
var speed_factor := 1.0

var _body: Node3D
var _character: CharacterDefinition
var _balance: BalanceDefinition
var _vertical_speed := 0.0
var _push_speed := 0.0
var _push_seconds_left := 0.0


func _init(
	body: Node3D, character: CharacterDefinition, balance: BalanceDefinition, walkable_area: Rect2
) -> void:
	_body = body
	_character = character
	_balance = balance
	bounds = walkable_area


func walk(direction: Vector2, delta: float) -> void:
	var step := direction.limit_length() * _character.walk_speed * speed_factor * delta
	step.y *= _balance.depth_speed_factor
	_move_by(step)


## Which way leads into the walkable range: 1 for right, -1 for left, 0 when already inside.
func way_in() -> int:
	if _body.position.x < bounds.position.x:
		return 1
	return -1 if _body.position.x > bounds.end.x else 0


## From now on the actor may go anywhere.
func leave_bounds() -> void:
	bounds = bounds.grow(1000.0)


func start_jump() -> void:
	_vertical_speed = sqrt(2.0 * _balance.gravity * _character.jump_height)


## Returns true on the tick the actor lands.
func fall(delta: float) -> bool:
	_body.position.y += _vertical_speed * delta - 0.5 * _balance.gravity * delta * delta
	_vertical_speed -= _balance.gravity * delta
	if _body.position.y > 0.0:
		return false
	_body.position.y = 0.0
	_vertical_speed = 0.0
	return true


## Lets go of an actor in the air. Returns how many seconds it takes to reach the ground.
func start_drop() -> float:
	_vertical_speed = 0.0
	return sqrt(2.0 * maxf(_body.position.y, 0.1) / _balance.gravity)


## Moves the actor along the level at once. A negative distance moves it left.
func slide(distance: float) -> void:
	_move_by(Vector2(distance, 0.0))


## Moves the actor at once in any direction on the ground.
func dash(step: Vector2) -> void:
	_move_by(Vector2(step.x, step.y * _balance.depth_speed_factor))


## Slides the actor along the level. A negative distance slides it left.
func start_push(distance: float) -> void:
	_push_speed = distance / PUSH_SECONDS
	_push_seconds_left = PUSH_SECONDS


func push(delta: float) -> void:
	var seconds := minf(delta, _push_seconds_left)
	_push_seconds_left -= seconds
	_move_by(Vector2(_push_speed * seconds, 0.0))


func _move_by(step: Vector2) -> void:
	var from := Vector2(_body.position.x, _body.position.z)
	# Someone outside may come in, but never go further out.
	var ground := (from + step).clamp(bounds.position.min(from), bounds.end.max(from))
	_body.position.x = ground.x
	_body.position.z = ground.y
