## Points from the edges of the screen to enemies who are outside it.
class_name EdgeArrows
extends Control

const COLOR := Color("#ff5a36")
const EDGE_COLOR := Color("#fff4d6")
const SIZE := Vector2(26, 44)
const FROM_EDGE := 14.0
const CHEST := Vector3(0.0, 1.0, 0.0)

var _enemies: Array[Actor] = []


func _init() -> void:
	set_anchors_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_IGNORE


func watch(enemy: Actor) -> void:
	_enemies.append(enemy)
	enemy.tree_exiting.connect(func() -> void: _enemies.erase(enemy))


## -1 for someone left of the screen, 1 for someone right of it, and 0 for someone on it.
static func side_of(x: float, width: float) -> int:
	return -1 if x < 0.0 else int(x > width)


func _process(_delta: float) -> void:
	queue_redraw()


func _draw() -> void:
	var camera := get_viewport().get_camera_3d()
	if camera == null:
		return
	for enemy in _enemies:
		if not enemy.health.is_alive():
			continue
		var at := camera.unproject_position(enemy.global_position + CHEST)
		var side := side_of(at.x, get_viewport_rect().size.x)
		if side != 0:
			_draw_arrow(side, at.y - global_position.y)


func _draw_arrow(side: int, y: float) -> void:
	var tip := Vector2(FROM_EDGE if side < 0 else size.x - FROM_EDGE, y)
	var shape := PackedVector2Array([
		tip, tip + Vector2(-side * SIZE.x, -SIZE.y / 2.0), tip + Vector2(-side * SIZE.x, SIZE.y / 2.0)])
	draw_colored_polygon(shape, COLOR)
	shape.append(tip)
	draw_polyline(shape, EDGE_COLOR, 3.0, true)
