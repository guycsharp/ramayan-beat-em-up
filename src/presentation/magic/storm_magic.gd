## Wing beats send whirlwinds out to both sides, and feathers burst on every enemy.
class_name StormMagic
extends BurstMagic

const BEATS := 2
const SECONDS_BETWEEN_BEATS := 0.3
const FIRST_AT := 1.2

@export var whirl_height := 2.2
## How far each whirlwind runs along the level.
@export var whirl_metres := 6.0

var _beats_shown := 0


func _advance(_delta: float) -> void:
	if (_beats_shown < BEATS
			and _elapsed >= _magic.release_seconds + _beats_shown * SECONDS_BETWEEN_BEATS):
		_beats_shown += 1
		_send_whirl(1.0)
		_send_whirl(-1.0)


func _send_whirl(side: float) -> void:
	var from := Vector3(_caster.position.x + side * FIRST_AT, -burst_depth,
		_caster.position.z - 0.7)
	var sprite := MagicSprite.new(burst, whirl_height)
	add_child(sprite)
	sprite.burst(from, from + Vector3(side * whirl_metres, 0.0, 0.0))
	_add_sparks(from + Vector3(0.0, 0.5, 0.0), 10)
