## Looks at the action from the side and follows one actor along the level.
class_name SideCamera
extends Camera3D

const OFFSET := Vector3(0.0, 2.5, 9.0)
const LOOK_HEIGHT := 1.6
const FOLLOW_SPEED := 4.0
const NORMAL_SHAPE := 16.0 / 9.0
## Up and down, on a 16:9 screen.
const VIEW_DEGREES := 34.0

const SHAKE_METRES := 0.09
const SHAKE_SECONDS := 0.4

var _target: Node3D
var _left := 0.0
var _right := 0.0
var _shake_seconds_left := 0.0


func _init() -> void:
	position = OFFSET
	fit(NORMAL_SHAPE)
	physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF


func _ready() -> void:
	get_viewport().size_changed.connect(_on_screen_changed)
	_on_screen_changed()


## shape is the width of the screen divided by its height. Every screen shows at least the
## width that a 16:9 screen shows. A squarer one shows more sky, and a wider one more forest.
func fit(shape: float) -> void:
	var half := tan(deg_to_rad(VIEW_DEGREES / 2.0))
	var half_here := half * maxf(NORMAL_SHAPE / shape, 1.0)
	fov = rad_to_deg(2.0 * atan(half_here))
	# The lower edge of the picture stays where it is, so that all the extra height is sky.
	var down := atan2(OFFSET.y - LOOK_HEIGHT, OFFSET.z) + deg_to_rad(VIEW_DEGREES / 2.0)
	rotation.x = atan(half_here) - down


func follow(target: Node3D) -> void:
	_target = target
	position.x = _wanted_x()


## The camera glides to stay between these two places along the level.
func limit(left: float, right: float) -> void:
	_left = left
	_right = right


func shake() -> void:
	_shake_seconds_left = SHAKE_SECONDS


func _process(delta: float) -> void:
	_shake_seconds_left = maxf(_shake_seconds_left - delta, 0.0)
	var strength := SHAKE_METRES * _shake_seconds_left / SHAKE_SECONDS
	v_offset = strength * sin(_shake_seconds_left * 90.0)
	if is_instance_valid(_target):
		position.x = lerpf(position.x, _wanted_x(), 1.0 - exp(-FOLLOW_SPEED * delta))


func _wanted_x() -> float:
	return clampf(_target.position.x, _left, _right)


func _on_screen_changed() -> void:
	var size := get_viewport().get_visible_rect().size
	fit(size.x / size.y)
