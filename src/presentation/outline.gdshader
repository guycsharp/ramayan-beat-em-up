// A thin dark line around a model, the same width near and far.
shader_type spatial;
render_mode unshaded, cull_front, shadows_disabled;

uniform vec3 ink : source_color = vec3(0.10, 0.05, 0.09);
// In pixels on a screen 720 pixels high.
uniform float width = 1.2;
uniform float visible_share = 1.0;

void vertex() {
	vec4 at = PROJECTION_MATRIX * MODELVIEW_MATRIX * vec4(VERTEX, 1.0);
	vec2 outward = (PROJECTION_MATRIX * vec4(MODELVIEW_NORMAL_MATRIX * NORMAL, 0.0)).xy;
	float ratio = VIEWPORT_SIZE.x / VIEWPORT_SIZE.y;
	outward.x *= ratio;
	outward /= max(length(outward), 0.0001);
	outward.x /= ratio;
	at.xy += outward * width / 360.0 * at.w;
	POSITION = at;
}

void fragment() {
	if (visible_share < 0.95) {
		discard;
	}
	ALBEDO = ink;
}
