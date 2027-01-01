## Sends projectiles straight ahead: one, or several side by side.
class_name ProjectileDelivery
extends AttackDelivery

const START_OFFSET := Vector3(Projectile.START_METRES, Projectile.FLIGHT_HEIGHT, 0.0)
## Room in depth between two that fly at once.
const SPACING := 0.95

var _launched := false


func start(attack: AttackDefinition) -> void:
	super(attack)
	_launched = false


func strike() -> void:
	if _launched:
		return
	_launched = true
	for index in _attack.projectile_count:
		_launch((index - (_attack.projectile_count - 1) / 2.0) * SPACING)


func _launch(depth: float) -> void:
	var offset := START_OFFSET * Vector3(_actor.facing, 1, 1) + Vector3(0.0, 0.0, depth)
	var projectile := Projectile.new(_attack, _actor.definition, _actor.facing, _battle)
	projectile.position = _actor.position + offset
	_actor.get_parent().add_child(projectile)
	projectile.struck.connect(_actor.magic.add_for_hit)
	_battle.projectile_launched.emit(projectile)
