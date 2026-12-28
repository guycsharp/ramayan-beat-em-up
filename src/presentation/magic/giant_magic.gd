## The hero grows into a giant, smashes the ground, and shrinks again.
class_name GiantMagic
extends BurstMagic

const GROW_FROM_SECONDS := 0.35
const SHRINK_FROM_SECONDS := 1.72
const SHRINK_SECONDS := 0.35

@export var giant_size := 2.2
## The burst where the weapon lands, larger than those on the enemies.
@export var smash_height := 3.6
## How far in front of the hero the weapon lands, at the giant's size.
@export var smash_metres := 2.4


func _advance(_delta: float) -> void:
	if not is_instance_valid(_caster):
		return
	var grown := smoothstep(GROW_FROM_SECONDS, _magic.release_seconds, _elapsed)
	var shrunk := smoothstep(SHRINK_FROM_SECONDS, SHRINK_FROM_SECONDS + SHRINK_SECONDS, _elapsed)
	_caster.show_size(lerpf(1.0, giant_size, grown - shrunk))


func _strike() -> void:
	super()
	_add_burst(_caster.position + Vector3(_caster.facing * smash_metres, 0.0, 0.0), smash_height)


func _exit_tree() -> void:
	super()
	if is_instance_valid(_caster):
		_caster.show_size(1.0)
