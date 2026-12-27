shader_type spatial;
render_mode cull_disabled, fog_disabled;

#include "res://shaders/city_common.gdshaderinc"

// Realistic sun-dried woven cotton/linen clothesline fabric shader:
//   - Gentle sea-breeze billowing pinned at top edge (UV.y = 0 at clothespin, 1 at bottom hem!)
//   - Fine woven linen PBR normal & roughness + soft translucent sunlight bounce
//   - Matches city summer_color() + sea_haze() + real directional shadows

uniform sampler2D albedo_tex : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D normal_tex : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D rough_tex  : filter_linear_mipmap_anisotropic, repeat_enable;

varying vec3 v_ambient;
varying vec3 v_sun_col;
varying float v_haze;

void vertex() {
	vec3 wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	// Pin top hem cleanly to the clothesline; let lower fabric ripple softly in the coastal breeze
	// (glTF export flips V -> 1.0 - V, so UV.y = 1.0 is the top clothespin and 0.0 is the bottom hem!)
	float hang = clamp(1.0 - UV.y, 0.0, 1.0);
	float sway_mask = hang * hang;
	float t = TIME * 1.45 + wp.x * 0.55 + wp.z * 0.42;
	float billow = (sin(t) * 0.055 + sin(t * 2.1 + wp.y * 2.6) * 0.020) * sway_mask;
	float twist  = cos(t * 0.85 + wp.x * 0.9) * 0.022 * sway_mask;
	VERTEX.z += billow;
	VERTEX.x += twist;
}

void fragment() {
	vec2 uv_tile = UV * vec2(2.6, 2.6);
	vec3 tex_lin = texture(albedo_tex, uv_tile).rgb;
	vec3 nm = texture(normal_tex, uv_tile).rgb * 2.0 - 1.0;
	nm.xy *= 0.85;
	NORMAL_MAP = normalize(nm) * 0.5 + 0.5;
	NORMAL_MAP_DEPTH = 1.0;

	vec3 base = tex_lin * COLOR.rgb;
	ROUGHNESS = clamp(texture(rough_tex, uv_tile).r, 0.72, 0.98);
	SPECULAR = 0.08;

	vec3 n_view = normalize(NORMAL + TANGENT * nm.x + BINORMAL * nm.y);
	vec3 nrm = normalize(mat3(INV_VIEW_MATRIX) * n_view);
	vec3 sun = normalize(vec3(0.616, 1.0, -0.57));
	float ndl = dot(nrm, sun);
	// Soft double-sided sunlit cotton translucency
	float direct = max(0.0, ndl) + max(0.0, -ndl) * 0.34;
	float light = 0.54 + 0.19 * nrm.y;

	v_haze = sea_haze(length(VERTEX));
	v_ambient = base * mix(vec3(0.78, 0.84, 0.92), vec3(1.0, 1.05, 1.08), light) * light;
	v_sun_col = base * vec3(1.48, 1.28, 1.02) * direct;
	ALBEDO = summer_color(v_ambient, v_haze);
}

void light() {
	if (LIGHT_IS_DIRECTIONAL) {
		vec3 lit = summer_color(v_ambient + v_sun_col * ATTENUATION, v_haze);
		DIFFUSE_LIGHT += max(lit / max(ALBEDO, vec3(0.0001)) - 1.0, vec3(0.0));
	}
}
