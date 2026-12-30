## Shows an actor on screen. The only place that knows about model files.
class_name ModelView
extends Node3D

## Less than a quarter turn, so that the face stays partly towards the camera.
const SIDE_ANGLE := deg_to_rad(45.0)
const TURN_SPEED := 16.0
## How fast someone unseen comes into sight, in shares per second.
const APPEAR_SPEED := 4.0
## How much further from the camera a rider and their mount are drawn, so that a hero who comes
## close is seen in front of the mount and not inside it.
const MOUNT_BEHIND_METRES := 3.0
## How far somebody leans into a dodge, and how much of its time it takes to lean and to rise.
const DODGE_LEAN := deg_to_rad(28.0)
const DODGE_CROUCH := 0.86
const DODGE_LEAN_SHARE := 0.3

var _body: ModelBody
var _height: float
var _target_angle := SIDE_ANGLE
var _actor: Actor
var _visible_share := 1.0
var _is_mounted := false
var _lean_angle := 0.0
var _body_scale := 1.0


func _init(definition: ModelDefinition) -> void:
	if ResourceLoader.exists(definition.file):
		_body = FileBody.new(definition)
	else:
		print("%s does not exist yet, so %s uses a stand-in" % [definition.file, definition.id])
		_body = StandInBody.new(definition.stand_in)
	add_child(_body)
	_body_scale = _body.scale.y
	if definition.mount != null:
		_body.position.y = definition.mount.deck_metres
		add_child(Mount.new(definition.mount))
		_is_mounted = true
		process_priority = 1  # after the camera has moved
	_height = definition.stand_in.height
	rotation.y = _target_angle


func attach_to(actor: Actor, casts_shadow := true) -> void:
	_actor = actor
	stand_on(actor, casts_shadow, actor.definition.body_metres)
	actor.animation_requested.connect(_body.play)
	actor.faced.connect(turn)
	actor.dodged.connect(_lean_into_dodge)
	actor.resized.connect(func(factor: float) -> void: scale = Vector3.ONE * factor)
	_target_angle = SIDE_ANGLE * actor.facing
	rotation.y = _target_angle


## For anyone who is not in the fight.
func stand_on(place: Node3D, casts_shadow := true, body_metres := 0.0) -> void:
	# Goes on moving in a cutscene, while the fight stands still.
	process_mode = Node.PROCESS_MODE_PAUSABLE
	place.add_child(self)
	if casts_shadow:
		var shadow := ContactShadow.new()
		shadow.process_mode = Node.PROCESS_MODE_PAUSABLE
		shadow.attach_to(place, _height, body_metres)


func play(animation: StringName, seconds := 0.0) -> void:
	_body.play(animation, seconds)


## Someone who can fly does so from now on instead of standing and walking.
func fly() -> void:
	_body.replace(&"idle", &"fly")
	_body.replace(&"walk", &"fly")


## direction is 1 for right and -1 for left.
func turn(direction: int) -> void:
	_target_angle = SIDE_ANGLE * direction


## Someone without the right bone, such as a tail, goes without.
func wear(effect: WornEffect) -> void:
	var skeletons := find_children("*", "Skeleton3D", true, false)
	if skeletons.is_empty() or not effect.wear(skeletons[0] as Skeleton3D):
		effect.queue_free()
		return
	add_child(effect)


func _process(delta: float) -> void:
	rotation.y = lerpf(rotation.y, _target_angle, 1.0 - exp(-TURN_SPEED * delta))
	if _is_mounted and _actor != null:
		_draw_further_back()
	if _actor != null and _actor.definition.unseen_beyond_metres > 0.0:
		_visible_share = move_toward(
			_visible_share, 0.0 if _actor.is_unseen() else 1.0, APPEAR_SPEED * delta)
		_body.show_share(_visible_share)


## The models have no movement of their own for it.
func _lean_into_dodge(direction: Vector2, seconds: float) -> void:
	var lean := -direction.x * DODGE_LEAN
	var tween := create_tween()
	tween.tween_method(_lean, 0.0, 1.0, seconds * DODGE_LEAN_SHARE)
	tween.tween_interval(seconds * (1.0 - 2.0 * DODGE_LEAN_SHARE))
	tween.tween_method(_lean, 1.0, 0.0, seconds * DODGE_LEAN_SHARE)
	_lean_angle = lean


func _lean(share: float) -> void:
	rotation.z = _lean_angle * share
	_body.scale.y = _body_scale * lerpf(1.0, DODGE_CROUCH, share)


## Larger by as much as it is further away, so that it looks the same size in the same place.
func _draw_further_back() -> void:
	var camera := get_viewport().get_camera_3d()
	if camera == null:
		return
	var eye := camera.global_position
	var line := _actor.global_position - eye
	var factor := 1.0 + MOUNT_BEHIND_METRES / line.length()
	global_position = eye + line * factor
	scale = Vector3.ONE * factor
