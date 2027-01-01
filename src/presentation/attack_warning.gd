## Shows where a boss is about to strike, and that there is still time to get away.
class_name AttackWarning
extends Node3D

const TONE := Color("#ff3b1f")
const ABOVE_GROUND := 0.03
const SIGN_ABOVE_HEAD := 0.45
## Higher up it would be hidden by the bars, or off the screen.
const HIGHEST_SIGN := 2.9
## How large the mark is at first, as a share of the place that will be hit.
const FIRST_SHARE := 0.6

var _boss: Actor
var _attack: AttackDefinition
var _mark: MeshInstance3D
var _elapsed := 0.0


static func show_for(
	boss: Actor, attack: AttackDefinition, has_ground: bool, height: float
) -> void:
	boss.add_child(AttackWarning.new(boss, attack, has_ground, height))


## Without ground, as in the sky, there is only the sign over the head.
func _init(boss: Actor, attack: AttackDefinition, has_ground: bool, height := 0.0) -> void:
	_boss = boss
	_attack = attack
	add_child(_sign(minf(height + SIGN_ABOVE_HEAD, HIGHEST_SIGN)))
	if has_ground:
		_mark = _mark_on_ground()
		add_child(_mark)
	advance(0.0)


func _process(delta: float) -> void:
	advance(delta)


func advance(delta: float) -> void:
	_elapsed += delta
	if _elapsed >= _attack.hit_from_seconds or (
			delta > 0.0 and _boss.state_name != ActorState.ATTACK):
		queue_free()
	elif _mark != null:
		_mark.scale = Vector3.ONE * lerpf(FIRST_SHARE, 1.0, _elapsed / _attack.hit_from_seconds)


func _sign(height: float) -> Label3D:
	var mark := Label3D.new()
	mark.text = "!"
	mark.font_size = 160
	mark.outline_size = 40
	mark.pixel_size = 0.005
	mark.modulate = Color("#ffe14d")
	mark.outline_modulate = Color("#8a1210")
	mark.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	mark.no_depth_test = true
	mark.position.y = height
	return mark


func _mark_on_ground() -> MeshInstance3D:
	var reach := _attack.reach_metres + _attack.lunge_metres + _boss.definition.body_metres
	var is_all_round := _attack.delivery == AttackDefinition.SHOCKWAVE
	var plane := PlaneMesh.new()
	plane.size = Vector2(reach * 2.0 if is_all_round else reach, _attack.depth_metres * 2.0)
	var mark := MeshInstance3D.new()
	mark.mesh = plane
	mark.material_override = _look()
	mark.position = Vector3(
		0.0 if is_all_round else reach / 2.0 * _boss.facing, ABOVE_GROUND, 0.0)
	return mark


## Faint in the middle and bright at the edge.
func _look() -> StandardMaterial3D:
	var shape := GradientTexture2D.new()
	shape.fill = GradientTexture2D.FILL_RADIAL
	shape.fill_from = Vector2(0.5, 0.5)
	shape.fill_to = Vector2(0.5, 0.0)
	shape.gradient = Gradient.new()
	shape.gradient.offsets = PackedFloat32Array([0.0, 0.8, 0.94, 1.0])
	shape.gradient.colors = PackedColorArray([
		Color(TONE, 0.3), Color(TONE, 0.45), Color(TONE, 0.95), Color(TONE, 0.0)])
	var look := StandardMaterial3D.new()
	look.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	look.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	look.albedo_texture = shape
	# Drawn after the scenery behind the characters, like their shadows.
	look.render_priority = 1
	return look
