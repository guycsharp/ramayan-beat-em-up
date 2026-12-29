## One painting standing in the level.
class_name PaintedSprite
extends MeshInstance3D

const SHADER := preload("res://src/presentation/scenery/painted_sprite.gdshader")
const PRIORITY_PER_METRE := 3.0


## at is the middle of its bottom edge. The width follows from the painting.
func _init(painting: Texture2D, at: Vector3, height: float, mirrored: bool) -> void:
	var quad := QuadMesh.new()
	quad.size = Vector2(height * painting.get_width() / painting.get_height(), height)
	mesh = quad
	position = at + Vector3(0.0, height / 2.0, 0.0)
	scale.x = -1.0 if mirrored else 1.0
	var look := ShaderMaterial.new()
	look.shader = SHADER
	look.set_shader_parameter(&"painting", painting)
	# Nearer paintings cover the ones behind them.
	look.render_priority = clampi(floori(at.z * PRIORITY_PER_METRE), -127, 127)
	material_override = look


## Keeps the flames and lamps in the painting bright. Not for paintings with orange flowers.
func keep_lamps_bright() -> void:
	(material_override as ShaderMaterial).set_shader_parameter(&"is_lamplit", true)


## share goes from 0, where nothing can be seen, to 1.
func show_share(share: float) -> void:
	(material_override as ShaderMaterial).set_shader_parameter(&"visible_share", share)


func light(tint: Color, haze: Color, haze_amount: float) -> void:
	var look := material_override as ShaderMaterial
	look.set_shader_parameter(&"tint", tint)
	look.set_shader_parameter(&"haze", haze)
	look.set_shader_parameter(&"haze_amount", haze_amount)
