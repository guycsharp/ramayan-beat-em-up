## Three stars, of which the earned ones shine. Drawn, because the fonts have no stars.
class_name StarRow
extends Control

const EMPTY := Color(0.0, 0.0, 0.0, 0.45)
const INNER_SHARE := 0.45
const POINTS := 5

var lit: int
var _size: float


func _init(earned: int, star_size: float) -> void:
	lit = earned
	_size = star_size
	custom_minimum_size = Vector2(star_size * LevelStars.MOST, star_size)
	size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	mouse_filter = Control.MOUSE_FILTER_IGNORE


func _draw() -> void:
	for star in LevelStars.MOST:
		var middle := Vector2((star + 0.5) * _size, _size / 2.0)
		draw_colored_polygon(_shape(middle, _size * 0.5), MenuStyle.DARK_RED)
		draw_colored_polygon(_shape(middle, _size * 0.38), MenuStyle.GOLD if star < lit else EMPTY)


func _shape(middle: Vector2, radius: float) -> PackedVector2Array:
	var corners := PackedVector2Array()
	for corner in POINTS * 2:
		var far := radius if corner % 2 == 0 else radius * INNER_SHARE
		corners.append(middle + Vector2.UP.rotated(PI * corner / POINTS) * far)
	return corners
