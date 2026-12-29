// The painting on the model already holds light and shadow. This adds a warm light from the
// upper left, a cool shadow side and a bright edge, whatever way the character turns.
shader_type spatial;
render_mode unshaded;

uniform sampler2D painting : source_color, filter_linear_mipmap_anisotropic, hint_default_white;
// A turn round the colour wheel, in radians.
uniform float hue_shift = 0.0;
uniform vec4 tint : source_color = vec4(1.0);
uniform vec3 shadow_light = vec3(0.50, 0.53, 0.74);
uniform vec3 warm_light = vec3(0.92, 0.80, 0.50);
uniform vec3 edge_light = vec3(1.0, 0.93, 0.72);

// Below 1 the model breaks up into dots, until nothing is left at 0.
uniform float visible_share = 1.0;

global uniform vec4 character_light : source_color;

const vec3 LIGHT_FROM = vec3(-0.45, 0.70, 0.55);
const vec3 EDGE_FROM = vec3(-0.75, 0.55, 0.10);

vec3 turn_hue(vec3 color, float angle) {
	const vec3 GREY = vec3(0.57735);
	return color * cos(angle) + cross(GREY, color) * sin(angle)
		+ GREY * dot(GREY, color) * (1.0 - cos(angle));
}

float dot_pattern(vec2 at) {
	return fract(52.9829189 * fract(dot(floor(at), vec2(0.06711056, 0.00583715))));
}

void fragment() {
	if (dot_pattern(FRAGCOORD.xy) >= visible_share) {
		discard;
	}
	vec3 base = max(turn_hue(texture(painting, UV).rgb, hue_shift), 0.0) * tint.rgb;
	vec3 normal = normalize(NORMAL);
	float warmth = clamp(dot(normal, normalize(LIGHT_FROM)) * 0.6 + 0.4, 0.0, 1.0);
	float edge = pow(max(dot(normal, normalize(EDGE_FROM)), 0.0), 2.0)
		* pow(1.0 - clamp(normal.z, 0.0, 1.0), 1.2);
	vec3 color = base * (shadow_light + warmth * warm_light)
		+ edge * edge_light * (0.25 + 0.9 * base);
	ALBEDO = color * character_light.rgb;
}
