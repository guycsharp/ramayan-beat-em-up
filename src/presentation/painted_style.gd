## The game's look: a hand-painted picture with warm light, cool shadows and thin dark outlines.
class_name PaintedStyle
extends RefCounted

const CHARACTER := preload("res://src/presentation/painted_character.gdshader")
const OUTLINE := preload("res://src/presentation/outline.gdshader")


static func character(color: Color, painting: Texture2D = null) -> ShaderMaterial:
	var outline := ShaderMaterial.new()
	outline.shader = OUTLINE
	var result := ShaderMaterial.new()
	result.shader = CHARACTER
	result.set_shader_parameter(&"tint", color)
	if painting != null:
		result.set_shader_parameter(&"painting", painting)
	result.next_pass = outline
	return result


## Shows an imported model in the painted look, keeping its own colours and textures.
## Returns the new materials.
static func apply_to(root: Node, hue_shift_degrees := 0.0) -> Array[ShaderMaterial]:
	var looks: Array[ShaderMaterial] = []
	for node in root.find_children("*", "MeshInstance3D", true, false):
		var instance := node as MeshInstance3D
		for surface in instance.mesh.get_surface_count():
			var source := instance.get_active_material(surface) as BaseMaterial3D
			if source != null:
				var look := character(source.albedo_color, source.albedo_texture)
				look.set_shader_parameter(&"hue_shift", deg_to_rad(hue_shift_degrees))
				instance.set_surface_override_material(surface, look)
				looks.append(look)
	return looks


## share goes from 0, where nothing can be seen, to 1.
static func show_share(looks: Array[ShaderMaterial], share: float) -> void:
	for look in looks:
		look.set_shader_parameter(&"visible_share", share)
		(look.next_pass as ShaderMaterial).set_shader_parameter(&"visible_share", share)
