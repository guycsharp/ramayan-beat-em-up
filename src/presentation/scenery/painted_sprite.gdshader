// A painting standing upright in the level. Far things fade into the haze.
shader_type spatial;
render_mode unshaded, blend_mix, cull_disabled, depth_draw_never, shadows_disabled;

uniform sampler2D painting : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform vec3 tint : source_color = vec3(1.0);
uniform vec3 haze : source_color = vec3(0.7, 0.9, 1.0);
uniform float haze_amount : hint_range(0.0, 1.0) = 0.0;
// Flames and lamps in the painting stay bright at any time of day.
uniform bool is_lamplit = false;
uniform float visible_share = 1.0;

// Everything but the characters darkens while magic is used.
global uniform vec4 scenery_light : source_color;

void fragment() {
	vec4 color = texture(painting, UV);
	// Only fire is this much more red than blue.
	float fire = is_lamplit ? smoothstep(0.5, 0.75, color.r - color.b) : 0.0;
	ALBEDO = mix(color.rgb * mix(tint, vec3(1.0), fire), haze, haze_amount * (1.0 - fire)) * scenery_light.rgb;
	ALPHA = color.a * visible_share;
}
