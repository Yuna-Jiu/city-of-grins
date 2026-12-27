shader_type spatial;
render_mode cull_disabled, fog_disabled;

#include "res://shaders/city_common.gdshaderinc"

// Dense single-draw-call 3D coastal grass carpet shader (MultiMeshInstance3D):
//   - Gentle breeze sway along UV.y (tip sways, root locked solidly to 3D turf mound)
//   - Base-to-tip sunlit meadow gradient harmonizing with coastal_turf PBR mound
//   - Full real directional sun shadows (ATTENUATION) + sea_haze + summer_color!

varying float v_height_t;
varying float v_tint;
varying vec3 v_world;
varying vec3 v_ambient;
varying vec3 v_sun_col;
varying float v_haze;

void vertex() {
	v_height_t = UV.y;
	v_tint = INSTANCE_CUSTOM.r;
	vec3 wpos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	// Gentle organic coastal breeze sway (zero sway at root, soft sway at tip)
	float phase = TIME * 1.85 + wpos.x * 0.42 + wpos.z * 0.37;
	float sway = (sin(phase) * 0.018 + sin(phase * 2.13 + 1.4) * 0.007) * v_height_t * v_height_t;
	VERTEX.x += sway;
	VERTEX.z += sway * 0.65;
	v_world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

void fragment() {
	vec3 sun = normalize(vec3(0.616, 1.0, -0.57));
	vec3 n = normalize(mat3(INV_VIEW_MATRIX) * NORMAL);
	// Bias normal slightly skyward so grass reads lush & velvety rather than harsh-edged
	vec3 n_soft = normalize(mix(n, vec3(0.0, 1.0, 0.0), 0.58));
	float ndl = max(0.0, dot(n_soft, sun));
	float back_lit = max(0.0, dot(-n_soft, sun)) * 0.28 * v_height_t;

	// Natural coastal meadow palette: shaded root matching turf thatch -> warm sunlit tips
	vec3 root_c = vec3(0.095, 0.175, 0.048);
	vec3 mid_c  = mix(vec3(0.145, 0.285, 0.068), vec3(0.185, 0.315, 0.082), v_tint);
	vec3 tip_c  = mix(vec3(0.245, 0.385, 0.105), vec3(0.325, 0.435, 0.132), v_tint);
	float broad = grain(v_world.xz * 0.24);
	vec3 base = mix(root_c, mid_c, smoothstep(0.0, 0.55, v_height_t));
	base = mix(base, tip_c, smoothstep(0.45, 1.0, v_height_t));
	base *= 0.88 + 0.22 * broad;

	v_haze = sea_haze(length(VERTEX));
	float light = 0.52 + 0.20 * v_height_t;
	v_ambient = base * mix(vec3(0.68, 0.78, 0.86), vec3(0.96, 1.03, 1.06), light) * light;
	v_sun_col = base * vec3(1.56, 1.34, 1.04) * (ndl * 0.85 + 0.15 + back_lit);
	ALBEDO = summer_color(v_ambient, v_haze);
	ROUGHNESS = 0.76;
	SPECULAR = 0.12;
}

void light() {
	if (LIGHT_IS_DIRECTIONAL) {
		vec3 lit = summer_color(v_ambient + v_sun_col * ATTENUATION, v_haze);
		DIFFUSE_LIGHT += max(lit / max(ALBEDO, vec3(0.0001)) - 1.0, vec3(0.0));
	}
}
