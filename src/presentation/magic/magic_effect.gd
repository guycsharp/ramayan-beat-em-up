## Base for the scenes in assets/effects. Shows one use of magic, then removes itself.
class_name MagicEffect
extends Node3D

## The scenery is this dark while the magic lasts.
const SHADE := Color(0.42, 0.42, 0.58)
const SHADE_SECONDS := 0.25
## The magic stays visible this long after the hero can move again.
const LAST_SECONDS := 0.5

signal struck

var _caster: Actor
var _magic: MagicDefinition
## Only decides who is shown being struck. The magic itself is worked out in src/actors.
var _targets: Array[Actor]
var _elapsed := 0.0
var _has_struck := false


func _init() -> void:
	# Everything in it moves on every drawn frame, not in physics steps.
	physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF


## Call before adding it to the level.
func setup(caster: Actor, magic: MagicDefinition, targets: Array[Actor]) -> void:
	_caster = caster
	_magic = magic
	_targets = targets


func _process(delta: float) -> void:
	_elapsed += delta
	var end := _magic.duration_seconds + LAST_SECONDS
	var shade := minf(_elapsed, end - _elapsed) / SHADE_SECONDS
	_light_scenery(Color.WHITE.lerp(SHADE, clampf(shade, 0.0, 1.0)))
	_advance(delta)
	if not _has_struck and _elapsed >= _magic.strike_seconds:
		_has_struck = true
		_strike()
		struck.emit()
	if _elapsed >= end:
		queue_free()


func _exit_tree() -> void:
	_light_scenery(Color.WHITE)


## Subclasses show what happens on every frame.
func _advance(_delta: float) -> void:
	pass


## Subclasses show the moment the enemies are struck.
func _strike() -> void:
	pass


func _light_scenery(light: Color) -> void:
	RenderingServer.global_shader_parameter_set(&"scenery_light", light)
