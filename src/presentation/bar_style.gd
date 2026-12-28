## The look shared by every bar on the screen.
class_name BarStyle
extends RefCounted

const EMPTY := Color("#1d2b45")


static func box(color: Color) -> StyleBoxFlat:
	var result := StyleBoxFlat.new()
	result.bg_color = color
	result.border_color = Color("#fff4d6")
	result.set_border_width_all(3)
	result.set_corner_radius_all(8)
	return result
