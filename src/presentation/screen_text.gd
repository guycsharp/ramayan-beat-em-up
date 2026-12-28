## White text with a dark outline, readable over any scenery.
class_name ScreenText
extends RefCounted


static func style(label: Label, size: int) -> void:
	label.add_theme_font_size_override("font_size", size)
	label.add_theme_color_override("font_color", Color.WHITE)
	label.add_theme_color_override("font_outline_color", Color("#1d3557"))
	label.add_theme_constant_override("outline_size", 8)
