// A painting of light, fire, water or wind. Its bright parts are strong and its edges glow.
shader_type spatial;
render_mode unshaded, blend_mix, cull_disabled, depth_draw_never, shadows_disabled;

uniform sampler2D painting : source_color, filter_linear_mipmap, repeat_disable;
uniform float visible_share : hint_range(0.0, 1.0) = 1.0;
// How far the picture sways from side to side, more at the top than at the bottom.
uniform float sway = 0.0;

void fragment() {
	float height = 1.0 - UV.y;
	vec2 at = UV + vec2(sin(TIME * 17.0 + UV.y * 9.0) * sway * height, 0.0);
	vec4 color = texture(painting, at);
	ALBEDO = color.rgb * 1.12;
	ALPHA = color.a * visible_share;
}
