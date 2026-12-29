## The look of the menu buttons: dark blue, and gold for the one that is chosen.
class_name MenuStyle
extends RefCounted

const FONT_SIZE := 31
const SMALL_FONT_SIZE := 20
const GOLD := Color("#ffc94d")
const LIGHT_GOLD := Color("#ffe08a")
const DARK := Color("#1d2b45")


static func make_small(button: Button) -> void:
	button.add_theme_font_size_override("font_size", SMALL_FONT_SIZE)


static func apply(button: Button) -> void:
	button.add_theme_font_size_override("font_size", FONT_SIZE)
	button.add_theme_stylebox_override("normal", BarStyle.box(DARK))
	button.add_theme_stylebox_override("hover", BarStyle.box(GOLD))
	button.add_theme_stylebox_override("pressed", BarStyle.box(LIGHT_GOLD))
	button.add_theme_stylebox_override("focus", StyleBoxEmpty.new())
	button.add_theme_color_override("font_color", Color.WHITE)
	for state: String in ["font_hover_color", "font_pressed_color", "font_focus_color",
			"font_hover_pressed_color"]:
		button.add_theme_color_override(state, DARK)
	button.focus_entered.connect(func() -> void:
		button.add_theme_stylebox_override("normal", BarStyle.box(GOLD)))
	button.focus_exited.connect(func() -> void:
		button.add_theme_stylebox_override("normal", BarStyle.box(DARK)))
