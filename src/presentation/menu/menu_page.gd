## A framed page on the right of the screen, with a title. Every menu is one of these.
class_name MenuPage
extends CanvasLayer

## The player has gone to another line of the page.
signal moved
## The player has confirmed a choice.
signal chosen(id: StringName)
## The player wants the page before this one.
signal left

const EDGE := 28.0
const TITLE_SIZE := 50

## Where a page puts what it shows.
var body := VBoxContainer.new()

var _first_focus: Control
var _has_begun := false


func _init(title: String, width: float, title_size := TITLE_SIZE) -> void:
	var frame := PanelContainer.new()
	frame.add_theme_stylebox_override("panel", MenuStyle.panel())
	frame.anchor_left = 1.0
	frame.anchor_right = 1.0
	frame.anchor_bottom = 1.0
	frame.offset_left = -width - EDGE
	frame.offset_right = -EDGE
	frame.offset_top = EDGE
	frame.offset_bottom = -EDGE
	body.alignment = BoxContainer.ALIGNMENT_CENTER
	body.add_theme_constant_override("separation", 10)
	var room := width - 2.0 * MenuStyle.PANEL_MARGIN
	body.add_child(MenuStyle.title(title, MenuStyle.title_size_for(title, title_size, room)))
	body.add_child(MenuStyle.divider())
	frame.add_child(body)
	var area := SafeArea.new()
	area.add_child(frame)
	add_child(area)


func _ready() -> void:
	if _first_focus != null:
		# Waits until the whole screen is there, because others act on it.
		_first_focus.grab_focus.call_deferred()


## Lets the keys, the pointer and a finger reach it, and tells others when it is reached.
## In a list that rolls, passing over a button must not choose it: the list would roll back to it.
func _make_choosable(control: Control, is_first := false, is_rolling := false) -> void:
	if not is_rolling:
		control.mouse_entered.connect(control.grab_focus)
	control.focus_entered.connect(func() -> void:
		if _has_begun:
			moved.emit()
		_has_begun = true)
	if is_first or _first_focus == null:
		_first_focus = control


func add_back_button() -> void:
	var button := BackButton.new()
	button.pressed.connect(left.emit)
	add_child(button)


func _centred(text: String, size: int, color := MenuStyle.PALE) -> Label:
	var label := MenuStyle.line(text, size, color)
	label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	return label
