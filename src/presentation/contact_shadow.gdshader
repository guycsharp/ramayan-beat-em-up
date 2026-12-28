// A soft dark spot where a character stands.
shader_type spatial;
render_mode unshaded, blend_mix, depth_draw_never, shadows_disabled;

uniform vec3 color : source_color = vec3(0.08, 0.16, 0.10);
uniform float strength = 0.6;

void fragment() {
	float distance_from_middle = length(UV - 0.5) * 2.0;
	ALBEDO = color;
	ALPHA = strength * (1.0 - smoothstep(0.25, 1.0, distance_from_middle));
}
