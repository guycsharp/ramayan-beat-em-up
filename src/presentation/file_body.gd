## Shows a character from its model file.
class_name FileBody
extends ModelBody

const LOOPING: Array[StringName] = [
	&"idle", &"walk", &"run_off", &"fly", &"carry", &"glide_hurt", &"peace", &"sit",
]
const BLEND_SECONDS := 0.1

var _definition: ModelDefinition
var _player: AnimationPlayer
var _looks: Array[ShaderMaterial]
var _replaced: Dictionary[StringName, StringName] = {}


func _init(definition: ModelDefinition) -> void:
	_definition = definition
	var scene := load(definition.file) as PackedScene
	var model := scene.instantiate()
	add_child(model)
	scale = Vector3.ONE * definition.scale
	_looks = PaintedStyle.apply_to(model, definition.hue_shift_degrees)
	_player = _find_player(model)
	_prepare_animations()


func play(animation: StringName, seconds: float) -> void:
	animation = _replaced.get(animation, animation)
	var in_file: StringName = _definition.animations.get(animation, &"")
	if _player == null or not _player.has_animation(in_file):
		return
	var speed := 1.0
	if seconds > 0.0:
		speed = _player.get_animation(in_file).length / seconds
	if seconds <= 0.0 and _player.current_animation == in_file and _player.is_playing():
		return  # Goes on, such as flying after standing still in the air.
	_player.stop(true)
	_player.play(in_file, BLEND_SECONDS, speed)


func replace(animation: StringName, by: StringName) -> void:
	if _definition.animations.has(by):
		_replaced[animation] = by


func show_share(share: float) -> void:
	PaintedStyle.show_share(_looks, share)


func _find_player(model: Node) -> AnimationPlayer:
	var players := model.find_children("*", "AnimationPlayer", true, false)
	return players[0] as AnimationPlayer if not players.is_empty() else null


func _prepare_animations() -> void:
	for animation in _definition.animations:
		var in_file := _definition.animations[animation]
		if _player == null or not _player.has_animation(in_file):
			push_warning("%s has no animation \"%s\"" % [_definition.file, in_file])
		elif animation in LOOPING:
			_player.get_animation(in_file).loop_mode = Animation.LOOP_LINEAR
