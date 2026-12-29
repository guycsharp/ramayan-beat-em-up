// Lays a path and a meadow, both painted as seen from the side, flat on the ground. The rows of
// the paintings are spaced so that the game's camera sees them as they were painted.
shader_type spatial;
render_mode unshaded, shadows_disabled;

uniform sampler2D path : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D meadow : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform vec3 tint : source_color = vec3(1.0);
uniform vec3 haze : source_color = vec3(0.7, 0.9, 1.0);
// How much of the haze colour is seen one metre further away.
uniform float haze_per_metre = 0.01;
// How far the camera stands from the middle of the path.
uniform float camera_distance = 9.0;
// Metres along the level that each painting covers.
uniform float path_length = 30.0;
uniform float meadow_length = 30.0;
// The painted path shows this much of the ground, in metres from the middle of the path.
uniform float path_far = -3.7;
uniform float path_near = 2.55;
// How much of the painted path it takes to blend into the meadow.
uniform float path_blend = 0.1;
uniform float meadow_far = -30.0;

global uniform vec4 scenery_light : source_color;

varying vec3 at;

void vertex() {
	at = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

// 0 at the far edge and 1 at the near edge, evenly spaced on the screen.
float row(float z, float far, float near) {
	float start = 1.0 / (camera_distance - far);
	float end = 1.0 / (camera_distance - near);
	return (1.0 / (camera_distance - z) - start) / (end - start);
}

void fragment() {
	float meadow_row = row(at.z, meadow_far, path_far + 0.6);
	vec3 grass = texture(meadow, vec2(at.x / meadow_length, clamp(meadow_row, 0.01, 0.99))).rgb;
	float path_row = row(at.z, path_far, path_near);
	vec3 earth = texture(path, vec2(at.x / path_length, clamp(path_row, 0.01, 0.99))).rgb;
	vec3 color = mix(grass, earth, smoothstep(0.0, path_blend, path_row)) * tint;
	ALBEDO = mix(color, haze, clamp(-at.z * haze_per_metre, 0.0, 1.0)) * scenery_light.rgb;
}
