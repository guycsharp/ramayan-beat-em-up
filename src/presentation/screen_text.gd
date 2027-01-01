## White text with a dark outline, readable over any scenery.
class_name ScreenText
extends RefCounted

## How much larger the text is for players who ask for that.
const LARGE := 1.25
## Text of this size is large enough for everyone.
const ENOUGH := 40
const PLAIN_SIZE := &"plain_size"

static var is_large := false


static func style(label: Label, size: int) -> void:
	label.set_meta(PLAIN_SIZE, size)
	_size(label)
	label.add_theme_color_override("font_color", Color.WHITE)
	label.add_theme_color_override("font_outline_color", Color("#1d3557"))
	label.add_theme_constant_override("outline_size", 8)


## Changes the texts that are on the screen already.
static func refresh(screen: Node) -> void:
	for label: Label in screen.find_children("*", "Label", true, false):
		if label.has_meta(PLAIN_SIZE):
			_size(label)


static func _size(label: Label) -> void:
	var size: int = label.get_meta(PLAIN_SIZE)
	label.add_theme_font_size_override(
		"font_size", roundi(size * LARGE) if is_large and size < ENOUGH else size)
