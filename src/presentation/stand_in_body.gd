## A simple figure made of basic shapes, shown until the character's model file exists.
class_name StandInBody
extends ModelBody

const POSE_SPEED := 18.0
const STRIDE_SPEED := 11.0

var _colors: StandInDefinition
var _figure := Node3D.new()
var _left_arm := Node3D.new()
var _right_arm := Node3D.new()
var _left_leg := Node3D.new()
var _right_leg := Node3D.new()

var _animation := &"idle"
var _seconds := 0.0
var _elapsed := 0.0


## The figure is built 2 units tall and then scaled to the height in the config.
func _init(colors: StandInDefinition) -> void:
	_colors = colors
	scale = Vector3.ONE * colors.height / 2.0
	add_child(_figure)
	_build_torso()
	_build_head()
	_build_leg(_left_leg, 0.16)
	_build_leg(_right_leg, -0.16)
	_build_arm(_left_arm, 0.38)
	_build_arm(_right_arm, -0.38)
	_build_sword()


func play(animation: StringName, seconds: float) -> void:
	_animation = animation
	_seconds = seconds
	_elapsed = 0.0


func _process(delta: float) -> void:
	_elapsed += delta
	var blend := 1.0 - exp(-POSE_SPEED * delta)
	var pose := _pose()
	_right_arm.rotation = _right_arm.rotation.lerp(pose.right_arm, blend)
	_left_arm.rotation = _left_arm.rotation.lerp(pose.left_arm, blend)
	_right_leg.rotation = _right_leg.rotation.lerp(pose.right_leg, blend)
	_left_leg.rotation = _left_leg.rotation.lerp(pose.left_leg, blend)
	_figure.rotation = _figure.rotation.lerp(pose.figure, blend)
	_figure.position.y = lerpf(_figure.position.y, pose.lift, blend)


func _pose() -> Pose:
	var pose := Pose.new()
	match _animation:
		&"idle":
			pose.lift = sin(_elapsed * 3.0) * 0.02
			pose.right_arm = Vector3(-0.5, 0.0, 0.0)
			pose.left_arm = Vector3(-0.15, 0.0, 0.15)
		&"walk":
			var swing := sin(_elapsed * STRIDE_SPEED) * 0.7
			pose.left_leg.x = swing
			pose.right_leg.x = -swing
			pose.left_arm.x = -swing * 0.8
			pose.right_arm.x = -0.5 + swing * 0.4
			pose.figure.x = 0.08
			pose.lift = absf(cos(_elapsed * STRIDE_SPEED)) * 0.05
		&"jump":
			pose.left_leg.x = -0.9
			pose.right_leg.x = 0.5
			pose.left_arm.x = -2.2
			pose.right_arm.x = -1.2
		&"hurt":
			pose.figure.x = -0.35
			pose.left_arm.x = -0.9
			pose.right_arm.x = 0.6
		&"knocked_down", &"dead":
			pose.figure.x = -PI / 2.0
			pose.lift = 0.3
			pose.left_arm.z = 0.9
			pose.right_arm.z = -0.9
		&"get_up":
			pose.figure.x = 0.5
			pose.left_leg.x = -0.8
		_:
			_pose_swing(pose)
	return pose


func _pose_swing(pose: Pose) -> void:
	var progress := clampf(_elapsed / maxf(_seconds, 0.01), 0.0, 1.0)
	var strike := smoothstep(0.2, 0.5, progress)
	pose.right_leg.x = 0.4
	pose.left_leg.x = -0.5
	pose.left_arm.x = 0.5
	match _animation:
		&"attack_1":
			pose.right_arm.x = lerpf(-3.0, -0.7, strike)
			pose.figure.y = lerpf(-0.4, 0.4, strike)
		&"attack_2":
			pose.right_arm.x = lerpf(0.4, -2.2, strike)
			pose.figure.y = lerpf(0.5, -0.4, strike)
		_:
			pose.right_arm.x = lerpf(-3.4, -0.4, strike)
			pose.figure.x = lerpf(-0.25, 0.4, strike)


func _build_torso() -> void:
	var chest := CapsuleMesh.new()
	chest.radius = 0.27
	chest.height = 0.72
	_add(_figure, chest, _colors.skin, Vector3(0, 1.08, 0))
	var skirt := CylinderMesh.new()
	skirt.top_radius = 0.26
	skirt.bottom_radius = 0.38
	skirt.height = 0.42
	_add(_figure, skirt, _colors.cloth, Vector3(0, 0.72, 0))
	var belt := CylinderMesh.new()
	belt.top_radius = 0.29
	belt.bottom_radius = 0.29
	belt.height = 0.09
	_add(_figure, belt, _colors.accent, Vector3(0, 0.93, 0))


func _build_head() -> void:
	var head := SphereMesh.new()
	head.radius = 0.29
	head.height = 0.58
	_add(_figure, head, _colors.skin, Vector3(0, 1.6, 0))
	var hair := SphereMesh.new()
	hair.radius = 0.31
	hair.height = 0.6
	_add(_figure, hair, Color("#2a1d2e"), Vector3(0, 1.69, -0.1))
	var crown := CylinderMesh.new()
	crown.top_radius = 0.05
	crown.bottom_radius = 0.22
	crown.height = 0.26
	_add(_figure, crown, _colors.cloth, Vector3(0, 1.94, -0.04))
	for side: float in [-1.0, 1.0]:
		var eye := SphereMesh.new()
		eye.radius = 0.045
		eye.height = 0.11
		_add(_figure, eye, Color("#1b1420"), Vector3(0.1 * side, 1.58, 0.265))


func _build_leg(leg: Node3D, x: float) -> void:
	leg.position = Vector3(x, 0.66, 0)
	_figure.add_child(leg)
	var shape := CapsuleMesh.new()
	shape.radius = 0.12
	shape.height = 0.66
	_add(leg, shape, _colors.skin, Vector3(0, -0.33, 0))


func _build_arm(arm: Node3D, x: float) -> void:
	arm.position = Vector3(x, 1.3, 0)
	_figure.add_child(arm)
	var shape := CapsuleMesh.new()
	shape.radius = 0.095
	shape.height = 0.62
	_add(arm, shape, _colors.skin, Vector3(0, -0.25, 0))
	var band := CylinderMesh.new()
	band.top_radius = 0.11
	band.bottom_radius = 0.11
	band.height = 0.09
	_add(arm, band, _colors.cloth, Vector3(0, -0.38, 0))


func _build_sword() -> void:
	var blade := BoxMesh.new()
	blade.size = Vector3(0.05, 0.13, 0.95)
	_add(_right_arm, blade, Color("#e8f1f7"), Vector3(0, -0.52, 0.6))
	var guard := BoxMesh.new()
	guard.size = Vector3(0.1, 0.3, 0.07)
	_add(_right_arm, guard, _colors.accent, Vector3(0, -0.52, 0.12))


func _add(parent: Node3D, mesh: Mesh, color: Color, at: Vector3) -> void:
	var instance := MeshInstance3D.new()
	instance.mesh = mesh
	instance.material_override = PaintedStyle.character(color)
	instance.position = at
	parent.add_child(instance)


class Pose:
	var figure := Vector3.ZERO
	var left_arm := Vector3.ZERO
	var right_arm := Vector3.ZERO
	var left_leg := Vector3.ZERO
	var right_leg := Vector3.ZERO
	var lift := 0.0
