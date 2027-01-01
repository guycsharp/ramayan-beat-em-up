## The touch buttons, to be dragged to other places.
class_name TouchArranger
extends TouchControls

signal done

const BACKDROP := Color("#120c22e6")
const TEXT_SIZE := 28
const BUTTON_SIZE := Vector2(300, 84)

var _panel := VBoxContainer.new()
## The button under the finger, and where it was before.
var _dragged: TouchButtonDefinition
var _finger := -1
var _was_moved_to: Variant


func _init(layout: TouchLayoutDefinition) -> void:
	super(layout)
	var backdrop := ColorRect.new()
	backdrop.color = BACKDROP
	backdrop.set_anchors_preset(Control.PRESET_FULL_RECT)
	add_child(backdrop)
	move_child(backdrop, 0)
	var hint := MenuStyle.line(Texts.of(&"touch.drag"), TEXT_SIZE)
	hint.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	hint.custom_minimum_size.x = BUTTON_SIZE.x * 1.4
	_panel.add_child(hint)
	var button := MenuStyle.button(Texts.of(&"touch.done"), BUTTON_SIZE)
	button.pressed.connect(done.emit)
	_panel.add_child(button)
	_panel.set_anchors_and_offsets_preset(Control.PRESET_CENTER)
	_panel.grow_horizontal = Control.GROW_DIRECTION_BOTH
	_panel.grow_vertical = Control.GROW_DIRECTION_BOTH
	_canvas.add_child(_panel)


func _input(event: InputEvent) -> void:
	if event is InputEventScreenTouch:
		var touch := event as InputEventScreenTouch
		if touch.pressed and _dragged == null:
			_take(touch.index, _on_canvas(touch.position))
		elif not touch.pressed and touch.index == _finger:
			_drop()
	elif event is InputEventScreenDrag and _dragged != null:
		var drag := event as InputEventScreenDrag
		if drag.index == _finger:
			_layout.move(_dragged, _on_canvas(drag.position), _canvas.size)


func _take(finger: int, at: Vector2) -> void:
	_dragged = _layout.button_at(at, _canvas.size, BUTTON_MARGIN)
	if _dragged != null:
		_finger = finger
		_was_moved_to = _layout.changes.moved.get(_dragged.action)


## Goes back when it would cover something.
func _drop() -> void:
	var place := _layout.place_of(_dragged, _canvas.size)
	var is_on_panel := _panel.get_rect().grow(_layout.radius_of(_dragged)).has_point(place)
	if is_on_panel or not _layout.is_free(_dragged, _canvas.size):
		if _was_moved_to == null:
			_layout.changes.moved.erase(_dragged.action)
		else:
			_layout.changes.moved[_dragged.action] = _was_moved_to
	_dragged = null
	_finger = -1


func _is_held(button: TouchButtonDefinition) -> bool:
	return button == _dragged


func _draw_fight_button(button: TouchButtonDefinition) -> void:
	_draw_button(button, 1.0)
