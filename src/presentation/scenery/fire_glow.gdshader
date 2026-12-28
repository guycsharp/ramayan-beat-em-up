// Warm light around a fire, brighter and dimmer as the flames move.
shader_type spatial;
render_mode unshaded, blend_add, depth_draw_never, shadows_disabled;

uniform vec3 color : source_color = vec3(1.0, 0.5, 0.15);
uniform float strength = 0.5;
uniform float phase = 0.0;

void fragment() {
	float edge = 1.0 - smoothstep(0.0, 1.0, length(UV - 0.5) * 2.0);
	float flicker = 0.88 + 0.08 * sin(TIME * 9.0 + phase) + 0.04 * sin(TIME * 23.0 + phase * 2.0);
	ALBEDO = color * edge * edge * strength * flicker;
}
