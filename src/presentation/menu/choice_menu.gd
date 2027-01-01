## A title and one or more columns of buttons, for keys, mouse and touch alike.
class_name ChoiceMenu
extends MenuPage

const WIDTH := 540.0
const BUTTON_WIDTH := 400.0
## What a long list needs beside its buttons: the frame, and room for the bar of a list that rolls.
const LIST_EDGES := 112.0
const DESCRIPTION_HEIGHT := 60.0
const LOW_DESCRIPTION_HEIGHT := 36.0
## How far the corners of the frame reach into the page.
const ORNAMENT_HEIGHT := 34.0
## Of the stars, as a share of the size of the text.
const STAR_SHARE := 1.1
## How far the stars hang out of the button, so that they leave its words free.
const STARS_BELOW := 7.0

var _description := _centred("", 21, MenuStyle.FAINT)


var _sizes: ScreenSizesDefinition


## focus is the choice to begin with, or empty for the first. A long list has several columns.
func _init(
	sizes: ScreenSizesDefinition, title: String, subtitle: String, choices: Array[MenuChoice],
	focus := &"", is_long := false, title_size := TITLE_SIZE
) -> void:
	_sizes = sizes
	var columns := sizes.list_columns if is_long else 1
	super(title, sizes.list_button_width * columns + LIST_EDGES if is_long else WIDTH, title_size)
	if subtitle != "":
		body.add_child(_centred(subtitle, 26))
	var grid := GridContainer.new()
	grid.columns = columns
	grid.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	grid.add_theme_constant_override("h_separation", 6)
	grid.add_theme_constant_override("v_separation", 6 if columns == 1 else 2)
	var is_rolling := is_long and sizes.made_for_touch
	# A list that rolls reads row by row, or the way from 13 to 14 would be a long one.
	for choice in choices if is_rolling else _in_columns(choices, columns):
		grid.add_child(
			_button(choice, is_long, choice.id == focus, is_rolling) if choice != null
			else Control.new())
	if is_rolling:
		# The buttons are too large to be shown all at once, and a finger needs no explanation
		# of a level before it has touched one.
		body.add_child(_rolling(grid))
		body.add_child(_space_above_the_ornaments())
		return
	body.add_child(grid)
	_description.add_theme_font_size_override("font_size", maxi(sizes.small_text, 21))
	_description.custom_minimum_size.y = (
		LOW_DESCRIPTION_HEIGHT if sizes.made_for_touch else DESCRIPTION_HEIGHT)
	body.add_child(_description)


## A list that is pushed up and down with a finger, and opens at the choice that has the focus.
func _rolling(list: Control) -> ScrollContainer:
	var result := ScrollContainer.new()
	result.size_flags_vertical = Control.SIZE_EXPAND_FILL
	result.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	result.follow_focus = true
	list.size_flags_horizontal = Control.SIZE_EXPAND | Control.SIZE_SHRINK_CENTER
	result.add_child(list)
	return result


func _space_above_the_ornaments() -> Control:
	var space := Control.new()
	space.custom_minimum_size.y = ORNAMENT_HEIGHT
	return space


## A grid fills row by row. This puts the choices in the order that lets them read downwards,
## with null for a place that stays empty.
func _in_columns(choices: Array[MenuChoice], columns: int) -> Array[MenuChoice]:
	var result: Array[MenuChoice] = []
	var rows := ceili(choices.size() / float(columns))
	for row in rows:
		for column in columns:
			var index := row + column * rows
			result.append(choices[index] if index < choices.size() else null)
	return result


func _button(
	choice: MenuChoice, is_small: bool, is_first: bool, is_rolling: bool
) -> Button:
	var button := MenuStyle.button(
		choice.label,
		Vector2(_sizes.list_button_width, _sizes.list_button_height) if is_small
		else Vector2(BUTTON_WIDTH, _sizes.button_height),
		_sizes.list_text if is_small else MenuStyle.BUTTON_FONT_SIZE)
	# Lets a finger that lands on a button push the whole list.
	button.mouse_filter = Control.MOUSE_FILTER_PASS
	button.pressed.connect(chosen.emit.bind(choice.id))
	button.focus_entered.connect(func() -> void: _description.text = choice.description)
	if choice.stars > 0:
		var stars := StarRow.new(choice.stars, _sizes.list_text * STAR_SHARE)
		stars.set_anchors_and_offsets_preset(
			Control.PRESET_CENTER_BOTTOM, Control.PRESET_MODE_MINSIZE)
		stars.position.y += STARS_BELOW
		button.add_child(stars)
	_make_choosable(button, is_first, is_rolling)
	return button
