## One way for an attack to reach its targets.
class_name AttackDelivery
extends RefCounted

var _actor: Actor
var _battle: Battle
var _attack: AttackDefinition


func _init(actor: Actor, battle: Battle) -> void:
	_actor = actor
	_battle = battle


func start(attack: AttackDefinition) -> void:
	_attack = attack


func strike() -> void:
	pass


func _hit(target: Actor) -> void:
	var damage := _battle.rules.damage(_attack, _actor.definition, target.definition)
	target.receive_hit(_attack, damage, _actor.position.x)
	_actor.magic.add_for_hit(not target.health.is_alive())
