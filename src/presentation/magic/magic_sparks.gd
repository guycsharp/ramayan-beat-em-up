## A handful of glowing sparks, drops or leaves that fly apart once.
class_name MagicSparks
extends CPUParticles3D

const SECONDS := 0.9


func _init(tone: Color, lift: float, count: int) -> void:
	amount = count
	lifetime = SECONDS
	one_shot = true
	explosiveness = 0.9
	direction = Vector3.UP
	spread = 70.0
	initial_velocity_min = 1.5
	initial_velocity_max = 5.0
	gravity = Vector3(0.0, lift, 0.0)
	scale_amount_min = 0.4
	scale_amount_max = 1.2
	color = tone
	var fade := Gradient.new()
	fade.set_color(0, Color.WHITE)
	fade.set_color(1, Color(1.0, 1.0, 1.0, 0.0))
	color_ramp = fade
	var quad := QuadMesh.new()
	quad.size = Vector2(0.09, 0.09)
	quad.material = _look()
	mesh = quad
	finished.connect(queue_free)
	emitting = true


func _look() -> StandardMaterial3D:
	var dot := GradientTexture2D.new()
	dot.fill = GradientTexture2D.FILL_RADIAL
	dot.fill_from = Vector2(0.5, 0.5)
	dot.fill_to = Vector2(0.5, 0.0)
	dot.gradient = Gradient.new()
	dot.gradient.set_color(0, Color.WHITE)
	dot.gradient.set_color(1, Color(1.0, 1.0, 1.0, 0.0))
	var look := StandardMaterial3D.new()
	look.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	look.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	# Added light, so the black that Godot draws new sparks in for one frame does not show.
	look.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
	look.vertex_color_use_as_albedo = true
	look.billboard_mode = BaseMaterial3D.BILLBOARD_PARTICLES
	look.albedo_texture = dot
	look.render_priority = MagicSprite.PRIORITY + 1
	return look
