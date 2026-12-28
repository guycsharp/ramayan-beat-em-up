// A hand-painted look: lit from above in one colour, shaded below in another, slightly uneven.
shader_type spatial;
render_mode diffuse_lambert_wrap, specular_disabled;

uniform vec3 light_color : source_color = vec3(0.5, 0.8, 0.3);
uniform vec3 shade_color : source_color = vec3(0.2, 0.45, 0.3);
// How far the surface is pushed in and out, in metres.
uniform float unevenness = 0.0;
// How strongly brush-like patches change the colour.
uniform float patches = 0.25;

varying vec3 world_position;
varying float upward;

float hash(vec3 p) {
	p = fract(p * 0.3183099 + 0.1);
	p *= 17.0;
	return fract(p.x * p.y * p.z * (p.x + p.y + p.z));
}

float noise(vec3 p) {
	vec3 cell = floor(p);
	vec3 f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(
		mix(mix(hash(cell), hash(cell + vec3(1, 0, 0)), f.x),
			mix(hash(cell + vec3(0, 1, 0)), hash(cell + vec3(1, 1, 0)), f.x), f.y),
		mix(mix(hash(cell + vec3(0, 0, 1)), hash(cell + vec3(1, 0, 1)), f.x),
			mix(hash(cell + vec3(0, 1, 1)), hash(cell + vec3(1, 1, 1)), f.x), f.y), f.z);
}

void vertex() {
	vec3 start = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	float bump = noise(start * 2.3) * 0.65 + noise(start * 6.0) * 0.35 - 0.5;
	VERTEX += NORMAL * bump * unevenness * 2.0;
	world_position = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	upward = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz).y;
}

void fragment() {
	float brush = noise(world_position * vec3(1.6, 3.0, 1.6)) * 0.6
		+ noise(world_position * vec3(5.0, 9.0, 5.0)) * 0.4 - 0.5;
	float amount = clamp(upward * 0.5 + 0.55 + brush * patches * 2.0, 0.0, 1.0);
	ALBEDO = mix(shade_color, light_color, smoothstep(0.1, 0.95, amount));
	ROUGHNESS = 1.0;
}
