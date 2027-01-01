## The look of the menus: night blue panels, red buttons, and gold for the one that is chosen.
## The pictures are drawn by tools/menu_art/make_menu_art.py.
class_name MenuStyle
extends RefCounted

const TITLE_FONT := preload("res://assets/fonts/YatraOne-Regular.ttf")
const PANEL := preload("res://assets/ui/menu/panel.png")
const BUTTON := preload("res://assets/ui/menu/button.png")
const BUTTON_CHOSEN := preload("res://assets/ui/menu/button_chosen.png")
const DIVIDER := preload("res://assets/ui/menu/divider.png")
const CARD := preload("res://assets/ui/menu/card.png")
const CARD_CHOSEN := preload("res://assets/ui/menu/card_chosen.png")
const OPEN_LIST := preload("res://assets/ui/menu/open_list.svg")
const KNOB := preload("res://assets/ui/menu/knob.png")
const KNOB_CHOSEN := preload("res://assets/ui/menu/knob_chosen.png")

const PANEL_CORNER := 110
const PANEL_MARGIN := 42
const BUTTON_END := 44
const BUTTON_FONT_SIZE := 28
const GOLD := Color("#f8cd6b")
const PALE := Color("#fff1d0")
const FAINT := Color("#cdbfe0")
const DARK_RED := Color("#4a1020")
const TROUGH := Color("#0e0920")


static func title(text: String, size: int) -> Label:
	var label := Label.new()
	label.text = text
	label.add_theme_font_override("font", TITLE_FONT)
	label.add_theme_font_size_override("font_size", size)
	label.add_theme_color_override("font_color", GOLD)
	label.add_theme_color_override("font_outline_color", DARK_RED)
	label.add_theme_constant_override("outline_size", roundi(size * 0.16))
	label.add_theme_color_override("font_shadow_color", Color(0.0, 0.0, 0.0, 0.45))
	label.add_theme_constant_override("shadow_offset_y", roundi(size * 0.06))
	label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	return label


## The size at which a title still fits, for languages with longer words.
static func title_size_for(text: String, size: int, width: float) -> int:
	var own_width := TITLE_FONT.get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, size).x
	return size if own_width <= width else floori(size * width / own_width)


static func line(text: String, size: int, color := PALE) -> Label:
	var label := Label.new()
	label.text = text
	label.add_theme_font_size_override("font_size", size)
	label.add_theme_color_override("font_color", color)
	label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	return label


static func divider() -> TextureRect:
	var ornament := TextureRect.new()
	ornament.texture = DIVIDER
	ornament.custom_minimum_size.y = 34
	ornament.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	ornament.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	return ornament


static func panel() -> StyleBoxTexture:
	var box := _framed(PANEL, PANEL_CORNER, PANEL_CORNER)
	box.content_margin_left = PANEL_MARGIN
	box.content_margin_right = PANEL_MARGIN
	box.content_margin_top = 26
	box.content_margin_bottom = 26
	return box


static func button(text: String, size: Vector2, font_size := BUTTON_FONT_SIZE) -> Button:
	return _dressed(Button.new(), text, size, font_size)


## Looks like a button, and opens a list.
static func drop_down(size: Vector2, font_size := BUTTON_FONT_SIZE) -> OptionButton:
	var result := _dressed(OptionButton.new(), "", size, font_size) as OptionButton
	result.fit_to_longest_item = false
	result.alignment = HORIZONTAL_ALIGNMENT_CENTER
	result.add_theme_icon_override("arrow", OPEN_LIST)
	result.add_theme_constant_override("arrow_margin", BUTTON_END)
	var list := result.get_popup()
	list.add_theme_font_override("font", TITLE_FONT)
	list.add_theme_font_size_override("font_size", font_size)
	list.add_theme_color_override("font_color", PALE)
	list.add_theme_color_override("font_hover_color", DARK_RED)
	list.add_theme_constant_override("v_separation", roundi(size.y - font_size * 1.5))
	list.add_theme_stylebox_override("panel", bar_box(TROUGH))
	list.add_theme_stylebox_override("hover", bar_box(GOLD))
	return result


static func _dressed(result: Button, text: String, size: Vector2, font_size: int) -> Button:
	result.text = text
	result.custom_minimum_size = size
	result.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	result.add_theme_font_override("font", TITLE_FONT)
	result.add_theme_font_size_override("font_size", font_size)
	result.clip_text = true
	result.add_theme_color_override("font_color", PALE)
	for state: String in ["font_hover_color", "font_pressed_color", "font_focus_color",
			"font_hover_pressed_color"]:
		result.add_theme_color_override(state, DARK_RED)
	var plain := _framed(BUTTON, BUTTON_END, 38, size.y)
	var chosen := _framed(BUTTON_CHOSEN, BUTTON_END, 38, size.y)
	_give_looks(result, plain, chosen)
	return result


## The one button that a page leads to. Always gold.
static func main_button(text: String, size: Vector2, font_size: int) -> Button:
	var result := button(text, size, font_size)
	result.add_theme_stylebox_override("normal", result.get_theme_stylebox("hover"))
	result.add_theme_color_override("font_color", DARK_RED)
	return result


## A picture that can be chosen.
static func card(picture: Texture2D, size: float) -> Button:
	var result := Button.new()
	result.custom_minimum_size = Vector2(size, size)
	var back := StyleBoxFlat.new()
	back.bg_color = Color("#5a2c62")
	back.set_corner_radius_all(14)
	back.set_expand_margin_all(-9)
	var behind := Panel.new()
	behind.show_behind_parent = true
	behind.add_theme_stylebox_override("panel", back)
	behind.set_anchors_preset(Control.PRESET_FULL_RECT)
	behind.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var portrait := TextureRect.new()
	portrait.texture = picture
	portrait.show_behind_parent = true
	portrait.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	portrait.set_anchors_and_offsets_preset(
		Control.PRESET_FULL_RECT, Control.PRESET_MODE_MINSIZE, 11)
	portrait.mouse_filter = Control.MOUSE_FILTER_IGNORE
	result.add_child(behind)
	result.add_child(portrait)
	_give_looks(result, _framed(CARD, 40, 40), _framed(CARD_CHOSEN, 40, 40))
	return result


static func slider(share: float) -> HSlider:
	var result := HSlider.new()
	result.min_value = 0.0
	result.max_value = 1.0
	result.step = 0.1
	result.value = share
	result.custom_minimum_size = Vector2(300, 52)
	result.add_theme_icon_override("grabber", KNOB)
	result.add_theme_icon_override("grabber_highlight", KNOB_CHOSEN)
	result.add_theme_stylebox_override("slider", bar_box(TROUGH))
	result.add_theme_stylebox_override("grabber_area", bar_box(GOLD))
	result.add_theme_stylebox_override("grabber_area_highlight", bar_box(GOLD))
	return result


static func bar_box(color: Color) -> StyleBoxFlat:
	var box := StyleBoxFlat.new()
	box.bg_color = color
	box.border_color = Color("#96601e")
	box.set_border_width_all(2)
	box.set_corner_radius_all(7)
	box.content_margin_top = 7
	box.content_margin_bottom = 7
	return box


## The pointer and the keys share one mark: whatever has the focus.
static func _give_looks(button_: Button, plain: StyleBox, chosen: StyleBox) -> void:
	button_.add_theme_stylebox_override("normal", plain)
	button_.add_theme_stylebox_override("hover", chosen)
	button_.add_theme_stylebox_override("pressed", chosen)
	button_.add_theme_stylebox_override("focus", StyleBoxEmpty.new())
	button_.focus_entered.connect(button_.add_theme_stylebox_override.bind("normal", chosen))
	button_.focus_exited.connect(button_.add_theme_stylebox_override.bind("normal", plain))


static func _framed(
	picture: Texture2D, side: float, top: float, height := 0.0
) -> StyleBoxTexture:
	var box := StyleBoxTexture.new()
	box.texture = picture
	box.texture_margin_left = side
	box.texture_margin_right = side
	box.texture_margin_top = top
	box.texture_margin_bottom = top
	if height > 0.0:
		# The whole height of the picture is one piece, or its pointed ends would be cut.
		box.texture_margin_top = 0.0
		box.texture_margin_bottom = 0.0
		box.content_margin_left = side * 0.6
		box.content_margin_right = side * 0.6
	return box
