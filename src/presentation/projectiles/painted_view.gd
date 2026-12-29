## A painting that flies, such as a boulder or a whirl of dark wind.
class_name PaintedView
extends ProjectileView

@export var painting: Texture2D:
	set(value):
		painting = value
		_rebuild()
@export var height := 0.8:
	set(value):
		height = value
		_rebuild()
@export var tilt_degrees := 0.0:
	set(value):
		tilt_degrees = value
		_rebuild()


## The settings of the scene arrive one by one, after the view has been made.
func _build() -> void:
	pass


func _rebuild() -> void:
	for part in _parts.get_children():
		part.free()
	if painting != null:
		var sprite := MagicSprite.new(painting, height)
		sprite.rotation_degrees.z = tilt_degrees
		_parts.add_child(sprite)
