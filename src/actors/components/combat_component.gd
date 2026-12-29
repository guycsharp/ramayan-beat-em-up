## Carries out attacks, each in the way its "delivery" names. Add new kinds of attack here.
class_name CombatComponent
extends RefCounted

var _deliveries: Dictionary[StringName, AttackDelivery]
var _current: AttackDelivery


func _init(actor: Actor, battle: Battle) -> void:
	_deliveries = {
		AttackDefinition.MELEE: MeleeDelivery.new(actor, battle),
		AttackDefinition.PROJECTILE: ProjectileDelivery.new(actor, battle),
		AttackDefinition.RALLY: RallyDelivery.new(actor, battle),
		AttackDefinition.GRAB: GrabDelivery.new(actor, battle),
		AttackDefinition.SHOCKWAVE: ShockwaveDelivery.new(actor, battle),
	}


func start_attack(attack: AttackDefinition) -> void:
	_current = _deliveries[attack.delivery]
	_current.start(attack)


## Call on every tick of the attack's hit time.
func strike() -> void:
	_current.strike()
