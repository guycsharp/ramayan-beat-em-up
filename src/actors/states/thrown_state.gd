## Flies through the air, knocks over allies on the way, and is hurt on landing.
class_name ThrownState
extends ActorState

const TOUCH_METRES := 0.7

var _battle: Battle
var _attack: AttackDefinition
var _thrower: Actor
var _direction := 1
var _speed := 0.0
var _already_hit: Array[Actor] = []


func _init(owner: Actor, battle: Battle) -> void:
	super(owner)
	_battle = battle


## Call before entering.
func launch(thrower: Actor, attack: AttackDefinition) -> void:
	_thrower = thrower
	_attack = attack
	_direction = thrower.facing


func enter() -> void:
	_already_hit.clear()
	_speed = _attack.knockback_metres / actor.movement.start_drop()


func can_be_hit() -> bool:
	return false


func update(_intent: Intent, delta: float) -> StringName:
	actor.movement.slide(_speed * _direction * delta)
	for ally in _battle.allies_of(actor):
		if ally not in _already_hit and ally.can_be_hit() and _touches(ally):
			_already_hit.append(ally)
			_hurt(ally)
	if actor.movement.fall(delta):
		_hurt(actor)
	return &""


func _touches(ally: Actor) -> bool:
	return (absf(ally.position.x - actor.position.x) <= TOUCH_METRES
		and absf(ally.position.z - actor.position.z) <= _attack.depth_metres)


func _hurt(target: Actor) -> void:
	var damage := _battle.rules.damage(_attack, _thrower.definition, target.definition)
	target.receive_hit(_attack, damage, target.position.x - _direction)
	_thrower.magic.add_for_hit(not target.health.is_alive())
