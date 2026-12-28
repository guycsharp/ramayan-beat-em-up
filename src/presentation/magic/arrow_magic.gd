## A divine arrow: it leaves the bow for the sky, comes down as many, and bursts on every enemy.
class_name ArrowMagic
extends BurstMagic

const BOW_AT := Vector3(0.45, 1.35, 0.3)
const AIM := Vector3(0.91, 0.41, 0.0)
const LAUNCH_SPEED := 17.0
const FALL_FROM := Vector3(-4.2, 7.0, 0.0)
const FALL_SECONDS := 0.32
## Where the arrows that hit nobody come down, on both sides of the middle of the picture.
const RAIN_HALF_WIDTH := 6.5

@export var arrow: Texture2D
@export var arrow_length := 2.6
## Arrows that come down besides the one for each enemy.
@export var extra_arrows := 0

var _flying: Array[Flight] = []
var _is_released := false
var _is_falling := false
var _random := RandomNumberGenerator.new()


func _advance(delta: float) -> void:
	if not _is_released and _elapsed >= _magic.release_seconds:
		_is_released = true
		var bow := _caster.position + BOW_AT * Vector3(_caster.facing, 1.0, 1.0)
		var aim := AIM * Vector3(_caster.facing, 1.0, 1.0)
		# The picture is held by its middle, and should leave the bow with its tail.
		bow += aim * arrow_length / 2.0
		_fly(bow, bow + aim * LAUNCH_SPEED, 1.0)
		_add_sparks(bow, 14)
	if not _is_falling and _elapsed >= _magic.strike_seconds - FALL_SECONDS:
		_is_falling = true
		_let_arrows_fall()
	for flight: Flight in _flying.duplicate():
		if flight.advance(delta):
			_flying.erase(flight)
			flight.sprite.queue_free()


func _let_arrows_fall() -> void:
	for target in _targets:
		if is_instance_valid(target):
			var chest := target.position + Vector3(0.0, 0.8, 0.2)
			_fly(chest + FALL_FROM, chest, FALL_SECONDS)
	var middle := get_viewport().get_camera_3d().position.x
	for index in extra_arrows:
		var share := (index + _random.randf()) / extra_arrows
		var at := Vector3(
			middle + lerpf(-RAIN_HALF_WIDTH, RAIN_HALF_WIDTH, share), 0.0,
			_random.randf_range(-2.4, 1.8))
		if absf(at.x - _caster.position.x) < 1.2:
			at.z = -2.4  # Behind the hero, not through them.
		_fly(at + FALL_FROM, at, FALL_SECONDS * _random.randf_range(0.7, 2.6))


func _fly(from: Vector3, to: Vector3, seconds: float) -> void:
	var sprite := MagicSprite.new(arrow, arrow_length * arrow.get_height() / arrow.get_width())
	add_child(sprite)
	_flying.append(Flight.new(sprite, from, to, seconds))


## One arrow on its way.
class Flight:
	var sprite: MagicSprite
	var _from: Vector3
	var _to: Vector3
	var _seconds: float
	var _elapsed := 0.0

	func _init(shown: MagicSprite, from: Vector3, to: Vector3, seconds: float) -> void:
		sprite = shown
		_from = from
		_to = to
		_seconds = seconds
		var way := to - from
		sprite.position = from
		sprite.rotation.z = atan2(way.y, way.x)

	## Returns true once it has arrived.
	func advance(delta: float) -> bool:
		_elapsed += delta
		sprite.position = _from.lerp(_to, minf(_elapsed / _seconds, 1.0))
		return _elapsed >= _seconds
