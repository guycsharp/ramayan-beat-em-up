## A glowing painting that stands in front of the characters.
class_name MagicSprite
extends MeshInstance3D

const SHADER := preload("res://src/presentation/magic/magic_sprite.gdshader")
const PRIORITY := 100
const RISE_SECONDS := 0.14
const STAY_SECONDS := 0.45
const FADE_SECONDS := 0.35

var _look := ShaderMaterial.new()
var _height: float


func _init(painting: Texture2D, height: float) -> void:
	_height = height
	var quad := QuadMesh.new()
	quad.size = Vector2(height * painting.get_width() / painting.get_height(), height)
	mesh = quad
	_look.shader = SHADER
	_look.set_shader_parameter(&"painting", painting)
	_look.render_priority = PRIORITY
	material_override = _look


## Shoots up from the ground at from, moves on to the other place, and fades.
func burst(from: Vector3, to: Vector3) -> void:
	_look.set_shader_parameter(&"sway", 0.012)
	var up := Vector3(0.0, _height / 2.0, 0.0)
	position = from
	scale = Vector3(0.6, 0.01, 1.0)
	var seconds := RISE_SECONDS + STAY_SECONDS + FADE_SECONDS
	var rise := create_tween().set_parallel()
	rise.tween_property(self, "scale", Vector3.ONE, RISE_SECONDS).set_ease(Tween.EASE_OUT)
	rise.tween_property(self, "position:y", from.y + up.y, RISE_SECONDS).set_ease(Tween.EASE_OUT)
	rise.tween_property(self, "position:x", to.x, seconds)
	rise.tween_method(_fade, 1.0, 0.0, FADE_SECONDS).set_delay(RISE_SECONDS + STAY_SECONDS)
	rise.chain().tween_callback(queue_free)


## Opens from the middle to both sides, and closes again after the given time.
func open(at: Vector3, opening_seconds: float, open_seconds: float) -> void:
	position = at
	scale = Vector3(0.01, 0.5, 1.0)
	var change := create_tween()
	change.tween_property(self, "scale", Vector3.ONE, opening_seconds).set_ease(Tween.EASE_OUT)
	change.tween_interval(open_seconds - opening_seconds)
	change.tween_method(_fade, 1.0, 0.0, FADE_SECONDS)
	change.tween_callback(queue_free)


## Grows from nothing around its middle while it fades, like a ring on water.
func spread(at: Vector3, seconds: float) -> void:
	position = at
	scale = Vector3.ONE * 0.1
	var change := create_tween().set_parallel()
	change.tween_property(self, "scale", Vector3.ONE, seconds)
	change.tween_method(_fade, 1.0, 0.0, seconds).set_ease(Tween.EASE_IN).set_trans(Tween.TRANS_QUAD)
	change.chain().tween_callback(queue_free)


func fall(from: Vector3, to: Vector3, seconds: float) -> void:
	position = from
	var change := create_tween()
	change.tween_property(self, "position", to, seconds).set_ease(Tween.EASE_IN).set_trans(
		Tween.TRANS_QUAD)
	change.tween_callback(queue_free)


func _fade(visible_share: float) -> void:
	_look.set_shader_parameter(&"visible_share", visible_share)
