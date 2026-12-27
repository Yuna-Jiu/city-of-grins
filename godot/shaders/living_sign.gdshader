shader_type spatial;
render_mode fog_disabled;

#include "res://shaders/city_common.gdshaderinc"

// Crisp printed signage, glazed noticeboard & enamel plaque shader:
//   - 16x anisotropic readable typography with subtle glass / baked-enamel sheen
//   - Fully integrated into city summer_color() + sea_haze() + real sun shadows

uniform sampler2D sign_tex : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform float rough_val = 0.34;
uniform float spec_val = 0.36;
uniform float paper_fade = 0.92;

varying vec3 v_ambient;
varying vec3 v_sun_col;
varying float v_haze;

void fragment() {
	vec3 base = texture(sign_tex, UV).rgb * paper_fade;
	ROUGHNESS = rough_val;
	SPECULAR = spec_val;

	vec3 nrm = normalize(mat3(INV_VIEW_MATRIX) * NORMAL);
	vec3 sun = normalize(vec3(0.616, 1.0, -0.57));
	float direct = max(0.0, dot(nrm, sun));
	float light = 0.56 + 0.18 * nrm.y;

	v_haze = sea_haze(length(VERTEX));
	v_ambient = base * mix(vec3(0.80, 0.85, 0.92), vec3(1.0, 1.05, 1.08), light) * light;
	v_sun_col = base * vec3(1.45, 1.26, 1.02) * direct;
	ALBEDO = summer_color(v_ambient, v_haze);
}

void light() {
	if (LIGHT_IS_DIRECTIONAL) {
		vec3 lit = summer_color(v_ambient + v_sun_col * ATTENUATION, v_haze);
		DIFFUSE_LIGHT += max(lit / max(ALBEDO, vec3(0.0001)) - 1.0, vec3(0.0));
	}
}
