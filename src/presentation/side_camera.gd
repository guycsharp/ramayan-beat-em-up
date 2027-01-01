## Looks at the action from the side and follows one actor along the level.
class_name SideCamera
extends Camera3D

signal shaken

const OFFSET := Vector3(0.0, 2.5, 9.0)
const LOOK_HEIGHT := 1.6
const FOLLOW_SPEED := 4.0
const NORMAL_SHAPE := 16.0 / 9.0
## Up and down, on a 16:9 screen.
const VIEW_DEGREES := 34.0

## How fast it moves in and out in a cutscene.
const ZOOM_SPEED := 3.0

const SHAKE_METRES := 0.09
const SHAKE_SECONDS := 0.4

## How far it glides past its limits, so that nobody fights under a thumb. 0 without touch.
var _spare_metres := 0.0
var _keeps_clear_of_thumbs := false
## Some players cannot bear it.
var shakes := true

var _target: Node3D
var _left := 0.0
var _right := 0.0
var _shake_seconds_left := 0.0
var _shape := NORMAL_SHAPE
## Who a cutscene looks at. Empty in a fight.
var _close_up: Array[Node3D] = []
var _wanted_zoom := 1.0
## How steeply it looks up or down in a cutscene.
var _look_slope := (LOOK_HEIGHT - OFFSET.y) / OFFSET.z
var _wanted_height := LOOK_HEIGHT
var _zoom := 1.0
## How far it is on the way from the view of a fight, 0, to that of a cutscene, 1.
var _close_share := 0.0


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
	_shape = shape
	var half := tan(deg_to_rad(VIEW_DEGREES / 2.0))
	var half_here := half * maxf(NORMAL_SHAPE / shape, 1.0)
	fov = rad_to_deg(2.0 * atan(half_here / _zoom))
	_spare_metres = spare_metres(shape) if _keeps_clear_of_thumbs else 0.0
	# The lower edge of the picture stays where it is, so that all the extra height is sky.
	var down := atan2(OFFSET.y - LOOK_HEIGHT, OFFSET.z) + deg_to_rad(VIEW_DEGREES / 2.0)
	var close_up := atan(_look_slope)
	rotation.x = lerpf(atan(half_here) - down, close_up, _close_share)


## For a screen with controls on it.
func keep_clear_of_thumbs() -> void:
	_keeps_clear_of_thumbs = true
	fit(_shape)


## What a wide screen shows on each side beyond a 16:9 one. Gliding this far never hides anyone.
static func spare_metres(shape: float) -> float:
	var half_height := tan(deg_to_rad(VIEW_DEGREES / 2.0)) * OFFSET.z
	return half_height * maxf(shape - NORMAL_SHAPE, 0.0)


func follow(target: Node3D) -> void:
	_target = target
	position.x = _wanted_x()


## The camera glides to stay between these two places along the level.
func limit(left: float, right: float) -> void:
	_left = left
	_right = right


## For a cutscene: the middle of the picture is this high up on those it looks at.
func look_closer(at: Array[Node3D], zoom: float, height: float) -> void:
	_close_up = at
	_wanted_zoom = zoom
	_wanted_height = height


func look_normally() -> void:
	_close_up = []
	_wanted_zoom = 1.0


func shake() -> void:
	shaken.emit()
	if shakes:
		_shake_seconds_left = SHAKE_SECONDS


func _process(delta: float) -> void:
	_shake_seconds_left = maxf(_shake_seconds_left - delta, 0.0)
	var strength := SHAKE_METRES * _shake_seconds_left / SHAKE_SECONDS
	v_offset = strength * sin(_shake_seconds_left * 90.0)
	_zoom_in_or_out(delta)
	if is_instance_valid(_target):
		position.x = lerpf(position.x, _wanted_x(), 1.0 - exp(-FOLLOW_SPEED * delta))


func _zoom_in_or_out(delta: float) -> void:
	var is_close := not _close_up.is_empty()
	if not is_close and _close_share == 0.0:
		return
	var step := 1.0 - exp(-ZOOM_SPEED * delta)
	_zoom = lerpf(_zoom, _wanted_zoom, step)
	if is_close:
		var middle := _middle_of_close_up()
		var slope := (_wanted_height + middle.y - OFFSET.y) / (OFFSET.z - middle.z)
		_look_slope = slope if _close_share == 0.0 else lerpf(_look_slope, slope, step)
	_close_share = lerpf(_close_share, 1.0 if is_close else 0.0, step)
	if not is_close and _close_share < 0.001:
		_close_share = 0.0
		_zoom = 1.0
	fit(_shape)


func _middle_of_close_up() -> Vector3:
	var sum := Vector3.ZERO
	for node in _close_up:
		sum += node.position
	return sum / _close_up.size()


func _wanted_x() -> float:
	if not _close_up.is_empty():
		return _middle_of_close_up().x
	return clampf(_target.position.x, _left - _spare_metres, _right + _spare_metres)


func _on_screen_changed() -> void:
	var size := get_viewport().get_visible_rect().size
	fit(size.x / size.y)
