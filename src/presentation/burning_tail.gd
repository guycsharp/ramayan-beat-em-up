## Fire on the tip of a tail. Someone without a tail carries none.
class_name BurningTail
extends WornEffect

const FLAME := preload("res://assets/effects/magic/burst_fire.png")
const HEIGHT := 0.9
const FLICKERS_PER_SECOND := 9.0

var _flame := MagicSprite.new(FLAME, HEIGHT)
var _seconds := 0.0


func _init() -> void:
	bone = &"Tail6"
	_flame.position.y = HEIGHT * 0.3
	add_child(_flame)
	add_child(FireGlow.new(Vector3.ZERO, 0.5))


func _process(delta: float) -> void:
	super(delta)
	_seconds += delta
	var flicker := sin(_seconds * FLICKERS_PER_SECOND) * 0.1
	_flame.scale = Vector3(1.0 - flicker, 1.0 + flicker, 1.0)
