shader_type spatial;
render_mode fog_disabled;

#include "res://shaders/city_common.gdshaderinc"

// Clean smooth satin shader for glazed porcelain mugs/saucers, milk bottles,
// smooth painted cast-iron, enameled steel, brass fixtures & rubber garden hose:
//   - Smooth Blender vertex normals + subtle realistic sunlit Fresnel specular sheen
//   - Zero stucco/plaster bump noise so fine close-up craft looks silky and real!

uniform float rough_val = 0.28;
uniform float spec_val = 0.42;
uniform bool mountain_mist = false;

varying vec3 v_ambient;
varying vec3 v_sun_col;
varying float v_haze;

void fragment() {
	vec3 base = COLOR.rgb;
	ROUGHNESS = rough_val;
	SPECULAR = spec_val;

	vec3 n = normalize(mat3(INV_VIEW_MATRIX) * NORMAL);
	vec3 v_dir = normalize(mat3(INV_VIEW_MATRIX) * VIEW);
	vec3 sun = normalize(vec3(0.616, 1.0, -0.57));
	float ndl = max(0.0, dot(n, sun));
	float up = 0.5 + 0.5 * n.y;
	vec3 amb = mix(vec3(0.48, 0.41, 0.36), vec3(0.64, 0.75, 0.86), up);

	// Crisp realistic glazed ceramic / enamel specular highlight + soft Fresnel rim
	vec3 h_vec = normalize(sun + v_dir);
	float spec = pow(max(0.0, dot(n, h_vec)), 42.0) * spec_val * 1.45;
	float fres = pow(1.0 - max(0.0, dot(n, v_dir)), 3.2) * 0.14;

	float d_cam = length(VERTEX);
	if (mountain_mist) {
		float near_clear = smoothstep(42.0, 160.0, d_cam);
		float far_mist = 0.47 + 0.31 * smoothstep(135.0, 520.0, d_cam);
		v_haze = min(0.798, mix(sea_haze(d_cam), far_mist, near_clear));
	} else {
		v_haze = sea_haze(d_cam);
	}
	v_ambient = base * amb + vec3(0.85, 0.90, 0.96) * fres;
	v_sun_col = base * vec3(1.60, 1.38, 1.12) * ndl + vec3(1.0, 0.94, 0.84) * spec * ndl;
	ALBEDO = summer_color(v_ambient, v_haze);
}

void light() {
	if (LIGHT_IS_DIRECTIONAL) {
		vec3 lit = summer_color(v_ambient + v_sun_col * ATTENUATION, v_haze);
		DIFFUSE_LIGHT += max(lit / max(ALBEDO, vec3(0.0001)) - 1.0, vec3(0.0));
	}
}
