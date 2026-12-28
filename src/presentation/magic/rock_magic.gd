## The hero roars, stamps, and rocks fall from the sky on every enemy.
class_name RockMagic
extends BurstMagic

const FALL_FROM := Vector3(0.0, 7.5, 0.0)
const FALL_SECONDS := 0.38
const ROAR_SECONDS := 0.6

@export var roar: Texture2D
@export var roar_height := 5.0
@export var mouth := Vector3(0.5, 1.9, 0.6)
@export var rock: Texture2D
@export var rock_height := 2.6
## Rocks that come down besides the one for each enemy.
@export var extra_rocks := 5

var _rings_shown := 0
var _is_falling := false
var _random := RandomNumberGenerator.new()


func _advance(_delta: float) -> void:
	if _rings_shown < 2 and _elapsed >= _magic.release_seconds + _rings_shown * 0.28:
		_rings_shown += 1
		var sprite := MagicSprite.new(roar, roar_height)
		add_child(sprite)
		sprite.spread(_caster.position + mouth * Vector3(_caster.facing, 1.0, 1.0), ROAR_SECONDS)
	if not _is_falling and _elapsed >= _magic.strike_seconds - FALL_SECONDS:
		_is_falling = true
		for target in _targets:
			if is_instance_valid(target):
				_drop_on(target.position + Vector3(0.0, 0.0, 0.3), FALL_SECONDS)
		var middle := get_viewport().get_camera_3d().position.x
		for index in extra_rocks:
			var share := (index + _random.randf()) / extra_rocks
			_drop_on(Vector3(middle + lerpf(-6.0, 6.0, share), 0.0, -2.2),
				FALL_SECONDS * _random.randf_range(1.0, 1.9))


func _drop_on(at: Vector3, seconds: float) -> void:
	var sprite := MagicSprite.new(rock, rock_height)
	add_child(sprite)
	sprite.fall(at + FALL_FROM, at + Vector3(0.0, rock_height * 0.4, 0.0), seconds)
