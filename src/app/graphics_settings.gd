## Draws the game as finely as config/graphics.json asks for on this kind of device.
class_name GraphicsSettings
extends RefCounted

const SMOOTHING: Dictionary[int, Viewport.MSAA] = {
	0: Viewport.MSAA_DISABLED,
	2: Viewport.MSAA_2X,
	4: Viewport.MSAA_4X,
	8: Viewport.MSAA_8X,
}


static func apply(
	graphics: Dictionary[StringName, GraphicsDefinition], viewport: Viewport
) -> void:
	var chosen := graphics[device()]
	viewport.scaling_3d_scale = chosen.sharpness
	viewport.msaa_3d = SMOOTHING[chosen.smooth_edges]
	Engine.max_fps = chosen.pictures_per_second


static func device() -> StringName:
	return GraphicsDefinition.PHONE if OS.has_feature("mobile") else GraphicsDefinition.COMPUTER
