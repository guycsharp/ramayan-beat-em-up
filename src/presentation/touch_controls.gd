## Controls drawn on a phone's screen: a stick for the left thumb and buttons for the right.
class_name TouchControls
extends CanvasLayer

signal pause_pressed

## A finger may land this much outside a button's edge.
const BUTTON_MARGIN := 1.15
const PAUSE_MARGIN := 1.4
const EDGE_WIDTH := 3.0
## How far the knob moves, as a share of the stick's radius.
const KNOB_TRAVEL := 0.6
## The picture on a button and the place of its name, as shares of the button's radius.
const ICON_SHARE := 1.05
const ICON_UP_SHARE := 0.2
const LABEL_DOWN_SHARE := 0.68
const RING_WIDTH := 8.0
const RING_COLOR := Color("#4aa8f0")
const READY_COLOR := Color("#ffc933")
## How much is seen of the magic button before there is any magic.
const WAITING_ALPHA := 0.5
const MAGIC := &"magic"

var _layout: TouchLayoutDefinition
var _area := SafeArea.new()
var _canvas := Control.new()
var _stick_finger := -1
var _pause_finger := -1
var _stick := Vector2.ZERO
## The middle of the stick while a thumb holds it: the place where the thumb landed.
var _stick_held_at := Vector2.ZERO
## Finger number to the action it holds down.
var _held: Dictionary[int, StringName] = {}
var _icons: Dictionary[StringName, Texture2D] = {}
var _hero: Actor


static func are_needed() -> bool:
	return DisplayServer.is_touchscreen_available() or Device.is_phone()


func _init(layout: TouchLayoutDefinition) -> void:
	_layout = layout
	for button in layout.buttons:
		_icons[button.action] = load(button.icon)
	_canvas.set_anchors_preset(Control.PRESET_FULL_RECT)
	_canvas.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_canvas.draw.connect(_draw_controls)
	_area.add_child(_canvas)
	add_child(_area)


func _ready() -> void:
	visibility_changed.connect(_let_go_when_hidden)


## The magic button shows how much magic this hero has gathered.
func watch(hero: Actor) -> void:
	_hero = hero


func _process(_delta: float) -> void:
	_canvas.queue_redraw()


func _exit_tree() -> void:
	_let_go_of_all()


func _input(event: InputEvent) -> void:
	if not visible:
		return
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
	if at.distance_to(_layout.pause_place(_canvas.size)) <= _layout.pause_radius * PAUSE_MARGIN:
		_pause_finger = finger
		return
	var button := _layout.button_at(at, _canvas.size, BUTTON_MARGIN)
	if button != null:
		_held[finger] = button.action
		Input.action_press(button.action)
		_canvas.queue_redraw()
	elif _layout.is_for_stick(at, _canvas.size) and _stick_finger < 0:
		_stick_finger = finger
		_stick_held_at = stick_middle(at, _canvas.size, _layout.stick_size())
		_point_stick(at)


## Where the stick goes for a thumb that lands here: under the thumb, but never off the screen.
static func stick_middle(thumb: Vector2, canvas: Vector2, radius: float) -> Vector2:
	return thumb.clamp(Vector2(radius, radius), canvas - Vector2(radius, radius))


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


## The finger that lifts during a cutscene or the pause menu is not heard here.
func _let_go_when_hidden() -> void:
	if not visible:
		_let_go_of_all()


func _let_go_of_all() -> void:
	_pause_finger = -1
	_stick_finger = -1
	for finger: int in _held.keys():
		_let_go(finger)
	_move_stick(Vector2.ZERO)


func _point_stick(at: Vector2) -> void:
	_move_stick(((at - _stick_place()) / _layout.stick_size()).limit_length())


func _move_stick(to: Vector2) -> void:
	_stick = to
	var pushed := to if to.length() > _layout.dead_share else Vector2.ZERO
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
	if _stick_finger >= 0:
		return _stick_held_at
	return _layout.stick_place(_canvas.size)


func _draw_controls() -> void:
	_draw_disc(_stick_place(), _layout.stick_size(), _layout.button_color)
	_draw_disc(_stick_place() + _stick * _layout.stick_size() * KNOB_TRAVEL,
		_layout.knob_radius * _layout.changes.size_share, _layout.held_color)
	for button in _layout.buttons:
		_draw_fight_button(button)
	var pause := _layout.pause_place(_canvas.size)
	_draw_disc(pause, _layout.pause_radius, _layout.button_color)
	for side: float in [-1.0, 1.0]:
		var bar := Rect2(pause + Vector2(side * 8.0 - 3.5, -12.0), Vector2(7.0, 24.0))
		_canvas.draw_rect(bar, _layout.edge_color)


func _is_held(button: TouchButtonDefinition) -> bool:
	return button.action in _held.values()


func _draw_fight_button(button: TouchButtonDefinition) -> void:
	if button.action != MAGIC:
		_draw_button(button, 1.0)
	elif is_instance_valid(_hero) and _hero.magic.has_magic():
		_draw_button(button, 1.0 if _hero.magic.is_ready() else WAITING_ALPHA)
		_draw_charge(button)


func _draw_button(button: TouchButtonDefinition, alpha: float) -> void:
	var at := _layout.place_of(button, _canvas.size)
	var radius := _layout.radius_of(button)
	_draw_disc(at, radius, _layout.held_color if _is_held(button) else _layout.button_color)
	var side := radius * ICON_SHARE
	var middle := at - Vector2(0.0, radius * ICON_UP_SHARE)
	_canvas.draw_texture_rect(_icons[button.action],
		Rect2(middle - Vector2(side, side) / 2.0, Vector2(side, side)), false, Color(Color.WHITE, alpha))
	_draw_label(at + Vector2(0.0, radius * LABEL_DOWN_SHARE), Texts.of(button.text_key), radius)


## A ring that closes as magic is gathered, and pulses in gold when it can be used.
func _draw_charge(button: TouchButtonDefinition) -> void:
	var at := _layout.place_of(button, _canvas.size)
	var is_ready := _hero.magic.is_ready()
	var color := READY_COLOR if is_ready else RING_COLOR
	var width := RING_WIDTH
	if is_ready:
		width += 3.0 + 3.0 * sin(Time.get_ticks_msec() / 1000.0 * 6.0)
	_canvas.draw_arc(at, _layout.radius_of(button), -PI / 2.0, -PI / 2.0 + TAU * _hero.magic.share(), 48,
		color, width, true)


func _draw_disc(at: Vector2, radius: float, color: Color) -> void:
	_canvas.draw_circle(at, radius, color, true, -1.0, true)
	_canvas.draw_circle(at, radius, _layout.edge_color, false, EDGE_WIDTH, true)


func _draw_label(at: Vector2, text: String, radius: float) -> void:
	_canvas.draw_string(ThemeDB.fallback_font, at + Vector2(-radius, _layout.text_size * 0.35),
		text, HORIZONTAL_ALIGNMENT_CENTER, radius * 2.0, _layout.text_size, Color.WHITE)
