## Shows an actor on screen. The only place that knows about model files.
class_name ModelView
extends Node3D

## Less than a quarter turn, so that the face stays partly towards the camera.
const SIDE_ANGLE := deg_to_rad(45.0)
const TURN_SPEED := 16.0

var _body: ModelBody
var _height: float
var _target_angle := SIDE_ANGLE


func _init(definition: ModelDefinition) -> void:
	if ResourceLoader.exists(definition.file):
		_body = FileBody.new(definition)
	else:
		print("%s does not exist yet, so %s uses a stand-in" % [definition.file, definition.id])
		_body = StandInBody.new(definition.stand_in)
	add_child(_body)
	_height = definition.stand_in.height
	rotation.y = _target_angle


func attach_to(actor: Actor) -> void:
	actor.add_child(self)
	ContactShadow.new().attach_to(actor, _height)
	actor.animation_requested.connect(_body.play)
	actor.faced.connect(_on_faced)
	actor.resized.connect(func(factor: float) -> void: scale = Vector3.ONE * factor)
	_target_angle = SIDE_ANGLE * actor.facing
	rotation.y = _target_angle


func _process(delta: float) -> void:
	rotation.y = lerpf(rotation.y, _target_angle, 1.0 - exp(-TURN_SPEED * delta))


func _on_faced(direction: int) -> void:
	_target_angle = SIDE_ANGLE * direction
