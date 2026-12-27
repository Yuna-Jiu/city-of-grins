shader_type spatial;
render_mode fog_disabled;

#include "res://shaders/city_common.gdshaderinc"

// Realistic 3D sun-bleached coastal asphalt boulevard shader:
//   - 1024px crushed-aggregate PBR Albedo / Normal / Roughness (16x anisotropic)
//   - UV.x = signed distance from road centerline in metres ([-2.30, +2.30] on main blvd)
//   - UV.y = continuous distance along boulevard (north n in metres; < 0 for side aprons!)
//   - Crisp directional fwidth() road markings (dashed centerline, edge lines, zebra crosswalks,
//     stop bars, and cheerful coastal crosswalk diamonds) with worn asphalt grit showing through!

uniform sampler2D albedo_tex : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D normal_tex : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D rough_tex  : filter_linear_mipmap_anisotropic, repeat_enable;

varying vec3 v_world;
varying vec3 v_ambient;
varying vec3 v_sun_col;
varying float v_haze;

float rd_ribbon(float d, float hw, float aa) {
	return clamp((hw - abs(d)) / aa + 0.5, 0.0, 1.0) * min(1.0, 2.0 * hw / aa);
}

void vertex() {
	v_world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

void fragment() {
	// Tile realistic asphalt texture smoothly in world metres (~2.8m tile)
	vec2 wuv = v_world.xz * 0.36;
	vec3 tex_lin = texture(albedo_tex, wuv).rgb;
	vec3 nm = texture(normal_tex, wuv).rgb * 2.0 - 1.0;
	nm.xy *= 1.25;
	NORMAL_MAP = normalize(nm) * 0.5 + 0.5;
	NORMAL_MAP_DEPTH = 1.0;

	float r_tex = texture(rough_tex, wuv).r;
	float u = UV.x;           // metres across road from centerline ([-2.05, +2.05], +u = west/inland)
	float n = 1.0 - UV.y;     // glTF flips V on export -> restore exact city north n in [179.5, 474]!
	bool is_main = n > 100.0;

	// Subtle real dual-lane wheel-track polish & darkening (~1.02m left & right of centerline)
	float tracks = is_main ? exp(-pow((abs(u) - 1.02) / 0.40, 2.0)) : 0.0;
	// Subtle warm coastal sand/dust drifting into outer 34cm gutter shoulder
	float edge_dist = max(0.0, 2.05 - abs(u));
	float shoulder_dust = is_main ? (1.0 - smoothstep(0.04, 0.36, edge_dist)) : 0.0;

	vec3 base = tex_lin * (1.0 - 0.10 * tracks);
	base = mix(base, vec3(0.24, 0.23, 0.20), shoulder_dust * 0.26);

	// Crisp sun-faded road markings using directional fwidth() (zero distant blur!)
	float paint_white = 0.0;
	float paint_gold = 0.0;
	if (is_main) {
		float aa_u = max(0.002, fwidth(u));
		float aa_n = max(0.002, fwidth(n));

		// Check if inside one of the 5 pedestrian Zebra Crosswalk zones:
		//   n=238 (Bridge 1), n=316 (Bridge 2), n=348.5 (Apt Courtyard),
		//   n=392 (Cafe Terrace), n=449.5 (Courtesy Bus Terminal!)
		float xw_centers[5] = { 238.0, 316.0, 348.5, 392.0, 449.5 };
		float in_xw_zone = 0.0;
		float xw_bar = 0.0;
		float stop_bar = 0.0;
		float diamond = 0.0;
		for (int i = 0; i < 5; i++) {
			float dn = n - xw_centers[i];
			float half_len = (i == 4) ? 2.4 : 1.65;
			if (abs(dn) < half_len + 0.5) {
				in_xw_zone = max(in_xw_zone, 1.0 - smoothstep(half_len + 0.15, half_len + 0.45, abs(dn)));
				float mask_n = 1.0 - smoothstep(half_len - aa_n, half_len + aa_n, abs(dn));
				float mask_u = 1.0 - smoothstep(1.80 - aa_u, 1.80 + aa_u, abs(u));
				// Crisp 34cm zebra stripes every 68cm across road width
				float stripe_pos = abs(fract((u + 2.04) / 0.68) - 0.5) * 0.68;
				float stripe = 1.0 - smoothstep(0.17 - aa_u, 0.17 + aa_u, stripe_pos);
				xw_bar = max(xw_bar, mask_n * mask_u * stripe);
			}
			// Crisp Stop Bars (停止线) 1.5m before each crosswalk in each travel lane
			float stop_right = rd_ribbon(dn + half_len + 1.35, 0.135, aa_n) * step(0.17, u) * step(u, 1.82);
			float stop_left  = rd_ribbon(dn - half_len - 1.35, 0.135, aa_n) * step(-1.82, u) * step(u, -0.17);
			stop_bar = max(stop_bar, max(stop_right, stop_left));
			// Classic white "pedestrian crossing ahead" hollow diamond (◇) 5.5m before crosswalk!
			float dd_r = abs((u - 1.02) * 1.52) + abs((dn + half_len + 5.2) * 0.62);
			float dd_l = abs((u + 1.02) * 1.52) + abs((dn - half_len - 5.2) * 0.62);
			float d_ring_r = rd_ribbon(dd_r - 0.58, 0.082, max(aa_u, aa_n * 0.45));
			float d_ring_l = rd_ribbon(dd_l - 0.58, 0.082, max(aa_u, aa_n * 0.45));
			diamond = max(diamond, max(d_ring_r, d_ring_l));
		}

		// Continuous unbroken edge lines & amber dashed centerline (zero side-apron cutouts!)
		float end_mask = smoothstep(182.0, 184.0, n) * (1.0 - smoothstep(470.0, 472.0, n));
		// Warm sunlit golden-amber dashed centerline (classic Brazilian / Americas coastal highway!)
		float dash_t = fract(n / 5.4);
		float dash_d = abs(dash_t - 0.5) * 5.4;
		float dash = 1.0 - smoothstep(1.18 - aa_n, 1.18 + aa_n, dash_d);
		paint_gold = rd_ribbon(u, 0.070, aa_u) * dash * (1.0 - in_xw_zone) * end_mask;

		// Continuous crisp white outer lane shoulder edge lines on BOTH sides
		float edge_r = rd_ribbon(u - 1.82, 0.056, aa_u) * end_mask;
		float edge_l = rd_ribbon(u + 1.82, 0.056, aa_u) * end_mask;
		paint_white = max(max(max(edge_r, edge_l), xw_bar), max(stop_bar, diamond * 0.88));
	}

	// Let realistic asphalt pebble grit & slight tire wear show through the traffic paint
	float wear = 0.72 + 0.28 * grain(v_world.xz * 4.8) - 0.14 * tracks;
	vec3 ivory_paint = vec3(0.66, 0.64, 0.58);
	vec3 amber_paint = vec3(0.68, 0.48, 0.12);
	base = mix(base, ivory_paint, clamp(paint_white * wear * 0.90, 0.0, 0.88));
	base = mix(base, amber_paint, clamp(paint_gold * wear * 0.92, 0.0, 0.90));

	float r_val = clamp(r_tex - tracks * 0.14 - max(paint_white, paint_gold) * 0.08, 0.42, 0.96);
	ROUGHNESS = r_val;
	SPECULAR = 0.24 * (1.2 - r_val * 0.45);

	// City-consistent sunlight, sky bounce & grazing road sheen + sea haze
	vec3 n_view = normalize(NORMAL + TANGENT * nm.x + BINORMAL * nm.y);
	vec3 nrm = normalize(mat3(INV_VIEW_MATRIX) * n_view);
	vec3 sun = normalize(vec3(0.616, 1.0, -0.57));
	vec3 v_dir = normalize(mat3(INV_VIEW_MATRIX) * VIEW);
	float ndl = max(0.0, dot(nrm, sun));
	float up = 0.5 + 0.5 * nrm.y;
	vec3 amb = mix(vec3(0.46, 0.39, 0.33), vec3(0.60, 0.72, 0.83), up);
	vec3 h_vec = normalize(sun + v_dir);
	float spec = pow(max(0.0, dot(nrm, h_vec)), mix(28.0, 7.0, r_val)) * (1.0 - r_val) * 0.34;

	v_haze = sea_haze(length(VERTEX));
	v_ambient = base * amb;
	v_sun_col = base * vec3(1.62, 1.39, 1.11) * ndl + vec3(1.0, 0.93, 0.80) * spec * ndl;
	ALBEDO = summer_color(v_ambient, v_haze);
}

void light() {
	if (LIGHT_IS_DIRECTIONAL) {
		vec3 lit = summer_color(v_ambient + v_sun_col * ATTENUATION, v_haze);
		DIFFUSE_LIGHT += max(lit / max(ALBEDO, vec3(0.0001)) - 1.0, vec3(0.0));
	}
}
