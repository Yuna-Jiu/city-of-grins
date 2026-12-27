shader_type spatial;
render_mode fog_disabled;

#include "res://shaders/city_common.gdshaderinc"

// Semi-realistic PBR shader for 3D coastal boardwalk hardwood, granite curbstones,
// and sculpted turf mounds: uses 16x hardware anisotropic filtering, real normal maps,
// real roughness variation, real directional sun shadows, and native summer_color() grading!

uniform sampler2D albedo_tex : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D normal_tex : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D rough_tex  : filter_linear_mipmap_anisotropic, repeat_enable;
uniform vec3 tint_color = vec3(1.0);
uniform float uv_scale = 1.0;
uniform float normal_strength = 1.0;
uniform float rough_scale = 1.0;
uniform float specular_amt = 0.24;
uniform bool use_vcol = true;
uniform bool mountain_mist = false;

varying vec3 v_ambient;
varying vec3 v_sun_col;
varying float v_haze;

void fragment() {
	vec2 uv = UV * uv_scale;
	vec3 tex_lin = texture(albedo_tex, uv).rgb;
	vec3 vc = use_vcol ? COLOR.rgb : vec3(1.0);
	vec3 base = tex_lin * tint_color * vc;

	// Tangent-space normal map perturbation
	vec3 nm = texture(normal_tex, uv).rgb * 2.0 - 1.0;
	nm.xy *= normal_strength;
	NORMAL_MAP = normalize(nm) * 0.5 + 0.5;
	NORMAL_MAP_DEPTH = 1.0;

	float r_val = clamp(texture(rough_tex, uv).r * rough_scale, 0.25, 0.98);
	ROUGHNESS = r_val;
	SPECULAR = specular_amt * (1.25 - r_val * 0.5);

	// Reconstruct world-space perturbed normal for city-consistent sunlight & sky bounce
	vec3 n_view = normalize(NORMAL + TANGENT * nm.x + BINORMAL * nm.y);
	vec3 n = normalize(mat3(INV_VIEW_MATRIX) * n_view);
	vec3 sun = normalize(vec3(0.616, 1.0, -0.57));
	vec3 v_dir = normalize(mat3(INV_VIEW_MATRIX) * VIEW);
	float ndl = max(0.0, dot(n, sun));
	float up = 0.5 + 0.5 * n.y;
	vec3 amb = mix(vec3(0.46, 0.39, 0.33), vec3(0.60, 0.72, 0.83), up);
	// Subtle grazing sunlit sheen on weathered wood & chiseled granite
	vec3 h_vec = normalize(sun + v_dir);
	float spec_pow = mix(36.0, 8.0, r_val);
	float spec = pow(max(0.0, dot(n, h_vec)), spec_pow) * (1.0 - r_val) * specular_amt * 1.4;

	float d_cam = length(VERTEX);
	if (mountain_mist) {
		float near_clear = smoothstep(42.0, 160.0, d_cam);
		float far_mist = 0.47 + 0.31 * smoothstep(135.0, 520.0, d_cam);
		v_haze = min(0.798, mix(sea_haze(d_cam), far_mist, near_clear));
	} else {
		v_haze = sea_haze(d_cam);
	}
	v_ambient = base * amb;
	v_sun_col = base * vec3(1.62, 1.39, 1.11) * ndl + vec3(1.0, 0.92, 0.78) * spec * ndl;
	ALBEDO = summer_color(v_ambient, v_haze);
}

void light() {
	if (LIGHT_IS_DIRECTIONAL) {
		vec3 lit = summer_color(v_ambient + v_sun_col * ATTENUATION, v_haze);
		DIFFUSE_LIGHT += max(lit / max(ALBEDO, vec3(0.0001)) - 1.0, vec3(0.0));
	}
}
