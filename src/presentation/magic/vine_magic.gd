## The earth opens under every enemy, and vines rise out of it to pull them down.
class_name VineMagic
extends BurstMagic

const OPENING_SECONDS := 0.35
## Vines come up this long before they pull.
const VINES_BEFORE_SECONDS := 0.27
## In front of the feet, so that the enemy stands in the opening.
const RIFT_IN_FRONT := 0.35

@export var rift: Texture2D
@export var rift_height := 0.95

var _is_open := false
var _has_grown := false


func _advance(_delta: float) -> void:
	if not _is_open and _elapsed >= _magic.release_seconds:
		_is_open = true
		for target in _targets:
			if is_instance_valid(target):
				_open_under(target)
	if not _has_grown and _elapsed >= _magic.strike_seconds - VINES_BEFORE_SECONDS:
		_has_grown = true
		_burst_on_targets()


## The vines are already there when they pull.
func _strike() -> void:
	pass


func _open_under(target: Actor) -> void:
	var sprite := MagicSprite.new(rift, rift_height)
	add_child(sprite)
	sprite.open(target.position + Vector3(0.0, 0.02, RIFT_IN_FRONT), OPENING_SECONDS,
		_magic.duration_seconds - _elapsed)
	_add_sparks(target.position + Vector3(0.0, 0.1, RIFT_IN_FRONT), 12)
