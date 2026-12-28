## A title and a column of buttons, for keys, mouse and touch alike.
class_name ChoiceMenu
extends CanvasLayer

signal chosen(id: StringName)
## The player has moved to a choice without confirming it yet.
signal highlighted(id: StringName)

const BUTTON_SIZE := Vector2(400, 60)

var _description := Label.new()
var _buttons: Array[Button] = []


func _init(title: String, subtitle: String, choices: Array[MenuChoice]) -> void:
	var column := VBoxContainer.new()
	column.add_theme_constant_override("separation", 12)
	column.alignment = BoxContainer.ALIGNMENT_CENTER
	# The right half of the screen. The hero stands in the left half.
	column.set_anchors_preset(Control.PRESET_FULL_RECT)
	column.anchor_left = 0.5
	column.add_child(_label(title, 60))
	column.add_child(_label(subtitle, 28))
	for choice in choices:
		column.add_child(_button(choice))
	ScreenText.style(_description, 24)
	_description.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	column.add_child(_description)
	var area := SafeArea.new()
	area.add_child(column)
	add_child(area)


func _ready() -> void:
	# Waits until the whole screen is there, because others act on it.
	_buttons[0].grab_focus.call_deferred()


func _label(text: String, size: int) -> Label:
	var label := Label.new()
	ScreenText.style(label, size)
	label.text = text
	label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	return label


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
		highlighted.emit(choice.id))
	_buttons.append(button)
	return button
