## A title and one or more columns of buttons, for keys, mouse and touch alike.
class_name ChoiceMenu
extends MenuPage

const WIDTH := 540.0
const WIDE := 1000.0
const BUTTON_SIZE := Vector2(400, 66)
## For long lists, which are shown in several columns.
const SMALL_BUTTON_SIZE := Vector2(296, 42)
const SMALL_FONT_SIZE := 17

var _description := _centred("", 21, MenuStyle.FAINT)


## focus is the choice to begin with, or empty for the first.
func _init(
	title: String, subtitle: String, choices: Array[MenuChoice], focus := &"", columns := 1,
	title_size := TITLE_SIZE
) -> void:
	super(title, WIDTH if columns == 1 else WIDE, title_size)
	if subtitle != "":
		body.add_child(_centred(subtitle, 26))
	var grid := GridContainer.new()
	grid.columns = columns
	grid.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	grid.add_theme_constant_override("h_separation", 6)
	grid.add_theme_constant_override("v_separation", 6 if columns == 1 else 2)
	for choice in _in_columns(choices, columns):
		grid.add_child(Control.new() if choice == null
			else _button(choice, columns > 1, choice.id == focus))
	body.add_child(grid)
	_description.custom_minimum_size.y = 60
	body.add_child(_description)


## A grid fills row by row. This puts the choices in the order that lets them read downwards, with
## null for the places that stay empty.
func _in_columns(choices: Array[MenuChoice], columns: int) -> Array[MenuChoice]:
	var result: Array[MenuChoice] = []
	var rows := ceili(choices.size() / float(columns))
	for row in rows:
		for column in columns:
			var place := row + column * rows
			result.append(choices[place] if place < choices.size() else null)
	return result


func _button(choice: MenuChoice, is_small: bool, is_first: bool) -> Button:
	var button := MenuStyle.button(
		choice.label, SMALL_BUTTON_SIZE if is_small else BUTTON_SIZE,
		SMALL_FONT_SIZE if is_small else MenuStyle.BUTTON_FONT_SIZE)
	button.pressed.connect(chosen.emit.bind(choice.id))
	button.focus_entered.connect(func() -> void: _description.text = choice.description)
	_make_choosable(button, is_first)
	return button
