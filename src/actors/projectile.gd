## Something in flight. It hits the first opponent it meets, and can be jumped over.
class_name Projectile
extends Node3D

signal struck(defeated: bool)

## How far in front of the thrower it starts. The reach is counted from the thrower.
const START_METRES := 0.5
const HIT_RADIUS := 0.35
## Above the ground. What is thrown from higher up comes down to it on its way.
const FLIGHT_HEIGHT := 1.05
## Someone whose feet are higher than this is above the projectile.
const JUMP_OVER_HEIGHT := 0.8

var direction: int
## The scene that shows it.
var look: String

var _attack: AttackDefinition
var _shooter: CharacterDefinition
var _battle: Battle
var _metres_left: float


func _init(
	attack: AttackDefinition, shooter: CharacterDefinition, facing: int, battle: Battle
) -> void:
	_attack = attack
	look = attack.projectile_scene
	_shooter = shooter
	direction = facing
	_battle = battle
	_metres_left = attack.reach_metres - START_METRES


func _physics_process(delta: float) -> void:
	advance(delta)


func advance(delta: float) -> void:
	if is_queued_for_deletion():
		return
	var step := minf(_attack.projectile_speed * delta, _metres_left)
	position.x += step * direction
	if position.y > FLIGHT_HEIGHT:
		position.y = maxf(position.y - step, FLIGHT_HEIGHT)
	_metres_left -= step
	for target in _battle.opponents_of_team(_shooter.team):
		if target.can_be_hit() and _touches(target):
			var damage := _battle.rules.damage(_attack, _shooter, target.definition)
			target.receive_hit(_attack, damage, position.x - direction)
			struck.emit(not target.health.is_alive())
			queue_free()
			return
	if _metres_left <= 0.0:
		queue_free()


func _touches(target: Actor) -> bool:
	return (
		absf(target.position.x - position.x) <= HIT_RADIUS + target.definition.body_metres
		and absf(target.position.z - position.z) <= _attack.depth_metres
		and target.position.y < JUMP_OVER_HEIGHT
	)
