## Controls drawn on a phone's screen: a stick for the left thumb and buttons for the right.
class_name TouchControls
extends CanvasLayer

signal pause_pressed

const STICK_RADIUS := 95.0
const KNOB_RADIUS := 42.0
const DEAD_SHARE := 0.2
## Distance from the lower left corner to the middle of the stick.
const STICK_AT := Vector2(170, 170)
## A finger this far left of the middle of the screen moves the stick.
const STICK_SIDE := 0.45
const FACE := Color(0.11, 0.17, 0.27, 0.55)
const EDGE := Color(1.0, 0.96, 0.84, 0.8)
const HELD := Color(1.0, 0.79, 0.3, 0.75)
const FONT_SIZE := 22

## Action, label, distance from the lower right corner to the middle, and radius.
const BUTTONS: Array[Dictionary] = [
	{"action": &"attack", "label": &"touch.attack", "at": Vector2(140, 135), "radius": 75.0},
	{"action": &"jump", "label": &"touch.jump", "at": Vector2(300, 95), "radius": 58.0},
	{"action": &"magic", "label": &"touch.magic", "at": Vector2(265, 245), "radius": 58.0},
	{"action": &"dodge", "label": &"touch.dodge", "at": Vector2(110, 285), "radius": 58.0},
]
const PAUSE_AT := Vector2(0.5, 46.0)
const PAUSE_RADIUS := 32.0

var _area := SafeArea.new()
var _canvas := Control.new()
var _stick_finger := -1
var _pause_finger := -1
var _stick := Vector2.ZERO
## Finger number to the action it holds down.
var _held: Dictionary[int, StringName] = {}


static func are_needed() -> bool:
	return DisplayServer.is_touchscreen_available()


func _init() -> void:
	_canvas.set_anchors_preset(Control.PRESET_FULL_RECT)
	_canvas.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_canvas.draw.connect(_draw_controls)
	_area.add_child(_canvas)
	add_child(_area)


func _exit_tree() -> void:
	for finger: int in _held.keys():
		_let_go(finger)
	_move_stick(Vector2.ZERO)


func _input(event: InputEvent) -> void:
	if event is InputEventScreenTouch:
		var touch := event as InputEventScreenTouch
		if touch.pressed:
			_touch(touch.index, _on_canvas(touch.position))
		else:
			_let_go(touch.index)
	elif event is InputEventScreenDrag:
		var drag := event as InputEventScreenDrag
		if drag.index == _stick_finger:
			_point_stick(_on_canvas(drag.position))


func _touch(finger: int, at: Vector2) -> void:
	if at.distance_to(_pause_place()) <= PAUSE_RADIUS * 1.4:
		_pause_finger = finger
		return
	for button in BUTTONS:
		if at.distance_to(_canvas.size - button.at) <= button.radius * 1.15:
			_held[finger] = button.action
			Input.action_press(button.action)
			_canvas.queue_redraw()
			return
	if at.x < _canvas.size.x * STICK_SIDE and _stick_finger < 0:
		_stick_finger = finger
		_point_stick(at)


## Pausing waits for the finger to lift, or the same touch would also press a button of the menu.
func _let_go(finger: int) -> void:
	if finger == _pause_finger:
		_pause_finger = -1
		pause_pressed.emit()
	elif finger == _stick_finger:
		_stick_finger = -1
		_move_stick(Vector2.ZERO)
	elif _held.has(finger):
		Input.action_release(_held[finger])
		_held.erase(finger)
		_canvas.queue_redraw()


func _point_stick(at: Vector2) -> void:
	_move_stick(((at - _stick_place()) / STICK_RADIUS).limit_length())


func _move_stick(to: Vector2) -> void:
	_stick = to
	var pushed := to if to.length() > DEAD_SHARE else Vector2.ZERO
	_push(&"move_left", -pushed.x)
	_push(&"move_right", pushed.x)
	_push(&"move_away", -pushed.y)
	_push(&"move_closer", pushed.y)
	_canvas.queue_redraw()


func _push(action: StringName, strength: float) -> void:
	if strength > 0.0:
		Input.action_press(action, strength)
	else:
		Input.action_release(action)


func _on_canvas(at: Vector2) -> Vector2:
	return at - _canvas.global_position


func _stick_place() -> Vector2:
	return Vector2(STICK_AT.x, _canvas.size.y - STICK_AT.y)


func _pause_place() -> Vector2:
	return Vector2(_canvas.size.x * PAUSE_AT.x, PAUSE_AT.y)


func _draw_controls() -> void:
	_draw_disc(_stick_place(), STICK_RADIUS, FACE)
	_draw_disc(_stick_place() + _stick * STICK_RADIUS * 0.6, KNOB_RADIUS, HELD)
	for button in BUTTONS:
		var at: Vector2 = _canvas.size - button.at
		_draw_disc(at, button.radius, HELD if button.action in _held.values() else FACE)
		_draw_label(at, Texts.of(button.label), button.radius)
	_draw_disc(_pause_place(), PAUSE_RADIUS, FACE)
	for side: float in [-1.0, 1.0]:
		_canvas.draw_rect(
			Rect2(_pause_place() + Vector2(side * 8.0 - 3.5, -12.0), Vector2(7.0, 24.0)), EDGE)


func _draw_disc(at: Vector2, radius: float, color: Color) -> void:
	_canvas.draw_circle(at, radius, color, true, -1.0, true)
	_canvas.draw_circle(at, radius, EDGE, false, 3.0, true)


func _draw_label(at: Vector2, text: String, radius: float) -> void:
	_canvas.draw_string(ThemeDB.fallback_font, at + Vector2(-radius, FONT_SIZE * 0.35), text,
		HORIZONTAL_ALIGNMENT_CENTER, radius * 2.0, FONT_SIZE, Color.WHITE)
