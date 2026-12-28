## Holds on-screen text and bars clear of a phone's notch, camera hole and rounded corners.
class_name SafeArea
extends Control


func _init() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_IGNORE


func _ready() -> void:
	get_viewport().size_changed.connect(_update)
	_update()


## Keeps the contents inside safe, a part of the screen in the same units as screen.
func fit(screen: Vector2, safe: Rect2, canvas: Vector2) -> void:
	var insets := insets_for(screen, safe, canvas)
	offset_left = insets.position.x
	offset_top = insets.position.y
	offset_right = -insets.size.x
	offset_bottom = -insets.size.y


## Returns the space to leave: left and top in position, right and bottom in size. Both sides get
## the larger of the two, so that the screen stays balanced whichever way the phone is turned.
static func insets_for(screen: Vector2, safe: Rect2, canvas: Vector2) -> Rect2:
	var scale_to_canvas := canvas / screen
	var side := maxf(safe.position.x, screen.x - safe.end.x) * scale_to_canvas.x
	return Rect2(
		maxf(side, 0.0), maxf(safe.position.y, 0.0) * scale_to_canvas.y,
		maxf(side, 0.0), maxf(screen.y - safe.end.y, 0.0) * scale_to_canvas.y)


func _update() -> void:
	# On a computer the safe area is about the desktop, not the game's window.
	if OS.has_feature("mobile"):
		fit(
			DisplayServer.window_get_size(), DisplayServer.get_display_safe_area(),
			get_viewport().get_visible_rect().size)
