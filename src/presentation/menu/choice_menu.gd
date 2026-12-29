## A title and one or more columns of buttons, for keys, mouse and touch alike.
class_name ChoiceMenu
extends CanvasLayer

signal chosen(id: StringName)
## The player has moved to a choice without confirming it yet.
signal highlighted(id: StringName)
## The same, but not for the choice the menu begins with.
signal moved

const BUTTON_SIZE := Vector2(400, 60)
## For long lists, which are shown in several columns.
const SMALL_BUTTON_SIZE := Vector2(300, 45)
const TEXT_WIDTH := 560

var _description := Label.new()
var _buttons: Array[Button] = []
var _focused := 0
var _has_begun := false


## focus is the choice to begin with, or empty for the first.
func _init(
	title: String, subtitle: String, choices: Array[MenuChoice], focus := &"", columns := 1
) -> void:
	var column := VBoxContainer.new()
	column.add_theme_constant_override("separation", 12)
	column.alignment = BoxContainer.ALIGNMENT_CENTER
	# The right half of the screen. The hero stands in the left half.
	column.set_anchors_preset(Control.PRESET_FULL_RECT)
	column.anchor_left = 0.5
	column.add_child(_label(title, 60))
	if subtitle != "":
		column.add_child(_label(subtitle, 28))
	var grid := GridContainer.new()
	grid.columns = columns
	grid.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	var gap := 12 if columns == 1 else 8
	grid.add_theme_constant_override("h_separation", gap)
	grid.add_theme_constant_override("v_separation", gap)
	for row in _in_columns(choices, columns):
		var button := _button(row)
		if columns > 1:
			MenuStyle.make_small(button)
			button.custom_minimum_size = SMALL_BUTTON_SIZE
		if row.id == focus:
			_focused = _buttons.size() - 1
		grid.add_child(button)
	column.add_child(grid)
	ScreenText.style(_description, 24)
	_description.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	column.add_child(_description)
	var area := SafeArea.new()
	area.add_child(column)
	add_child(area)


func _ready() -> void:
	# Waits until the whole screen is there, because others act on it.
	_buttons[_focused].grab_focus.call_deferred()


func _label(text: String, size: int) -> Label:
	var label := Label.new()
	ScreenText.style(label, size)
	label.text = text
	label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	label.custom_minimum_size.x = TEXT_WIDTH
	return label


## A grid fills row by row. This puts the choices in the order that lets them read downwards.
func _in_columns(choices: Array[MenuChoice], columns: int) -> Array[MenuChoice]:
	var result: Array[MenuChoice] = []
	var rows := ceili(choices.size() / float(columns))
	for row in rows:
		for column in columns:
			if row + column * rows < choices.size():
				result.append(choices[row + column * rows])
	return result


func _button(choice: MenuChoice) -> Button:
	var button := Button.new()
	button.text = choice.label
	button.custom_minimum_size = BUTTON_SIZE
	button.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	MenuStyle.apply(button)
	button.pressed.connect(chosen.emit.bind(choice.id))
	button.mouse_entered.connect(button.grab_focus)
	button.focus_entered.connect(func() -> void:
		_description.text = choice.description
		highlighted.emit(choice.id)
		if _has_begun:
			moved.emit()
		_has_begun = true)
	_buttons.append(button)
	return button
