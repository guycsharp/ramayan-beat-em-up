## The game's look: flat, bright colours with a crisp shadow edge and a light rim.
class_name ToonStyle
extends RefCounted


static func material(color: Color) -> StandardMaterial3D:
	var result := StandardMaterial3D.new()
	result.albedo_color = color
	_stylise(result)
	return result


## Gives an imported model the same look while keeping its own textures.
static func apply_to(root: Node) -> void:
	for node in root.find_children("*", "MeshInstance3D", true, false):
		var instance := node as MeshInstance3D
		for surface in instance.mesh.get_surface_count():
			var source := instance.get_active_material(surface) as StandardMaterial3D
			if source == null:
				continue
			var styled := source.duplicate() as StandardMaterial3D
			_stylise(styled)
			instance.set_surface_override_material(surface, styled)


static func _stylise(target: StandardMaterial3D) -> void:
	target.diffuse_mode = BaseMaterial3D.DIFFUSE_TOON
	target.specular_mode = BaseMaterial3D.SPECULAR_DISABLED
	target.roughness = 0.6
	target.metallic = 0.0
	target.rim_enabled = true
	target.rim = 0.35
	target.rim_tint = 0.6
