## Sends one projectile straight ahead.
class_name ProjectileDelivery
extends AttackDelivery

const START_OFFSET := Vector3(Projectile.START_METRES, 1.05, 0.0)

var _launched := false


func start(attack: AttackDefinition) -> void:
	super(attack)
	_launched = false


func strike() -> void:
	if _launched:
		return
	_launched = true
	var offset := START_OFFSET * Vector3(_actor.facing, 1, 1)
	var projectile := Projectile.new(_attack, _actor.definition, _actor.facing, _battle)
	projectile.position = _actor.position + offset
	_actor.get_parent().add_child(projectile)
	projectile.struck.connect(_actor.magic.add_for_hit)
	_battle.projectile_launched.emit(projectile)
