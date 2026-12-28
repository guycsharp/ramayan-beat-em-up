// A clear gradient with soft clouds.
shader_type sky;

uniform vec3 top_color : source_color;
uniform vec3 horizon_color : source_color;
uniform vec3 cloud_color : source_color;
uniform float cloud_amount = 0.5;

float hash(vec2 p) {
	return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453);
}

float noise(vec2 p) {
	vec2 cell = floor(p);
	vec2 f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(hash(cell), hash(cell + vec2(1, 0)), f.x),
		mix(hash(cell + vec2(0, 1)), hash(cell + vec2(1, 1)), f.x), f.y);
}

float layers(vec2 p) {
	return noise(p) * 0.5 + noise(p * 2.1 + 7.0) * 0.28 + noise(p * 4.3 + 3.0) * 0.14
		+ noise(p * 9.0) * 0.08;
}

void sky() {
	float height = max(EYEDIR.y, 0.0);
	vec3 color = mix(horizon_color, top_color, smoothstep(0.0, 0.42, height));
	vec2 at = vec2(atan(EYEDIR.x, -EYEDIR.z) * 5.0, height * 13.0);
	float edge = 1.0 - cloud_amount;
	float cloud = smoothstep(edge, edge + 0.22, layers(at));
	COLOR = mix(color, cloud_color, cloud * 0.85);
}
