shader_type spatial;
render_mode unshaded, blend_mix, cull_disabled, fog_disabled, shadows_disabled;

#include "res://shaders/city_common.gdshaderinc"

uniform int kind;
uniform vec3 pigment;
varying vec3 wp;

void vertex() {
	wp = city_position((MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz);
}

void fragment() {
	vec3 n = normalize(city_axes(mat3(INV_VIEW_MATRIX) * NORMAL));
	vec3 v = normalize(city_axes(mat3(INV_VIEW_MATRIX) * VIEW));
	float angle = clamp(abs(dot(n, v)), 0.0, 1.0);
	float rim = pow(1.0 - angle, 4.0);
	vec3 r = reflect(-v, n);
	vec3 sun = normalize(vec3(-0.616, -0.57, 1.0));
	float shine = pow(max(dot(reflect(-sun, n), v), 0.0), 48.0);
	vec3 lin;
	if (kind == 43) {
		// The drum glass catches a narrow sky reflection above the laundry.
		float band = smoothstep(0.11, 0.36, r.z) * (1.0 - smoothstep(0.42, 0.51, r.z));
		ALPHA = 0.094 + rim * 0.54 + 0.12 * band;
		lin = vec3(0.42, 0.72, 0.82) + rim * 0.43 + band * 0.52 + shine;
	} else if (kind == 62) {
		float depth = clamp((57.309 - wp.y) / 20.958, 0.0, 1.0);
		ALPHA = (0.025 + 0.109 * angle) * (0.26 + 0.74 * pow(1.0 - depth, 2.0));
		lin = vec3(1.63, 1.42, 0.823);
	} else {
		vec3 refl = mix(vec3(0.243, 0.281, 0.263), vec3(0.65, 0.874, 1.0), smoothstep(-0.15, 0.24, r.z));
		ALPHA = (kind == 1 ? 0.132 : (kind == 2 ? 0.242 : 0.111)) + rim * 0.35;
		lin = mix(pow(pigment, vec3(2.16)) * 0.91, refl, 0.345 + 0.36 * rim) + shine * 1.36;
	}
	ALBEDO = summer_color(lin, sea_haze(length(VERTEX)));
}
