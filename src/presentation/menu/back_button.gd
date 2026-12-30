## The way back, in the upper left corner, for a screen without keys.
class_name BackButton
extends SafeArea

signal pressed

const SIZE := Vector2(190, 84)
const EDGE := 28.0


func _init() -> void:
	super()
	var button := MenuStyle.button("Back", SIZE)
	button.position = Vector2(EDGE, EDGE)
	button.focus_mode = Control.FOCUS_NONE
	button.pressed.connect(pressed.emit)
	add_child(button)
