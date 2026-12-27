shader_type spatial;
render_mode fog_disabled;
#include "res://shaders/city_common.gdshaderinc"

// Pass B Coastal Limestone & Granite Outcrop Shader:
// Seamlessly matches city_paint.gdshader (kind == 33) sun/ambient bounce, mineral palette,
// mossy upward ledges, and proximity-clearing coastal mist (0-55m crisp, 140m+ dreamy sea mist)!

varying vec3 v_world;
varying vec3 v_wnorm;
varying vec3 v_col;
varying vec3 v_ambient;
varying vec3 v_sun_col;
varying float v_haze;

float tri_grain(vec3 p, vec3 an) {
	return grain(p.yz) * an.x + grain(p.xz) * an.y + grain(p.xy) * an.z;
}

void vertex() {
	v_world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	v_wnorm = normalize(mat3(MODEL_MATRIX) * NORMAL);
	v_col = COLOR.rgb;
}

void fragment() {
	vec3 n = normalize(v_wnorm);
	vec3 an = pow(abs(n), vec3(4.0));
	an /= max(0.0001, an.x + an.y + an.z);

	vec3 sun = normalize(vec3(0.616, 1.0, -0.57));
	float d = length(VERTEX);
	vec3 wp = city_position(v_world);
	float px = max(length(dFdx(v_world)), length(dFdy(v_world)));
	float near_f = 1.0 - smoothstep(0.015, 0.14, px);
	float mid_f  = 1.0 - smoothstep(0.10, 0.65, px);

	// World-space coastal limestone/granite geological bedding & fine mineral grit (zero UV stretch!)
	vec3 sp = v_world * vec3(0.48, 1.35, 0.48);
	float strata = tri_grain(sp * 0.72 + vec3(0.0, grain(v_world.xz * 0.22) * 0.55, 0.0), an);
	float strata_band = 0.5 + 0.5 * sin(v_world.y * 4.2 + strata * 3.2);
	float macro  = tri_grain(v_world * 0.30 + vec3(2.1, -1.3, 4.7), an);
	float grit   = tri_grain(v_world * 2.80, an) * 0.56 + tri_grain(v_world * 9.20, an) * 0.44;
	float fissure = 1.0 - smoothstep(0.03, 0.19, abs(tri_grain(v_world * 1.15 + vec3(0.0, strata * 0.55, 0.0), an) - 0.5));

	// Warm sun-baked coastal travertine-limestone mineral palette (ties city stone curb & quay into hillside!)
	float val = clamp(strata * 0.44 + strata_band * 0.20 + macro * 0.24 + (grit - 0.5) * 0.30 * near_f - fissure * 0.18 * mid_f, 0.0, 1.0);
	vec3 stone_dk  = vec3(0.225, 0.222, 0.198);
	vec3 stone_mid = vec3(0.435, 0.412, 0.352);
	vec3 stone_lit = vec3(0.595, 0.562, 0.482);
	vec3 rock = mix(stone_dk, stone_mid, smoothstep(0.10, 0.54, val));
	rock = mix(rock, stone_lit, smoothstep(0.54, 0.90, val));
	// Warm sunlit Mediterranean coastal ochre mineral warmth on sun-facing rock planes
	rock = mix(rock, vec3(0.50, 0.39, 0.27), smoothstep(0.52, 0.86, macro) * 0.26);
	rock *= 1.0 - fissure * 0.22 * mid_f;

	// Vertex color encodes: R = base AO / shade (0.55..1.0), G = extra moss bias (0..1), B = waterline dampness (0..1)
	float base_ao   = clamp(v_col.r, 0.48, 1.05);
	float moss_bias = clamp(v_col.g, 0.0, 1.0);
	float damp_bias = clamp(v_col.b, 0.0, 1.0);

	// Lush mossy coastal turf clinging naturally to upward rock shelves & crevice pockets (matches kind == 33!)
	float up_shelf = smoothstep(0.44 - moss_bias * 0.22, 0.80 - moss_bias * 0.14, n.y + (macro - 0.48) * 0.28);
	float moss_m = clamp(up_shelf * (0.58 + 0.46 * moss_bias), 0.0, 0.95);
	vec3 moss_col = mix(vec3(0.082, 0.192, 0.068), vec3(0.192, 0.312, 0.102), smoothstep(0.18, 0.82, macro * 0.58 + grit * 0.42));
	moss_col *= 0.88 + 0.26 * (grit - 0.5) * near_f;

	vec3 base = mix(rock, moss_col, moss_m);
	// Wet dark river-splash zone near waterline (v_world.y ~ 9.0..10.1)
	float wet_band = (1.0 - smoothstep(9.05, 10.15, v_world.y + (macro - 0.5) * 0.25)) * damp_bias;
	base = mix(base, base * vec3(0.48, 0.58, 0.56), wet_band * 0.68);
	base *= mix(0.68, 1.05, base_ao);

	// Crisp geological micro-relief normal perturbation
	float h_mic = (strata * 0.30 + strata_band * 0.12 + (grit - 0.5) * 0.12 * near_f) * (1.0 - 0.55 * moss_m) * mid_f;
	vec3 dpx = dFdx(v_world);
	vec3 dpy = dFdy(v_world);
	vec3 g_surf = cross(dpy, n) * dFdx(h_mic) + cross(n, dpx) * dFdy(h_mic);
	float det = dot(dpx, cross(dpy, n));
	if (abs(det) > 1e-6) {
		n = normalize(n - clamp(g_surf / det, vec3(-0.42), vec3(0.42)) * 0.52);
	}

	// Same sunlit coastal bounce & proximity-clearing mist as kind == 33 mountain slope!
	float up = 0.5 + 0.5 * n.y;
	vec3 amb = mix(vec3(0.42, 0.40, 0.35), vec3(0.60, 0.72, 0.82), up);
	amb *= mix(0.92, 1.08, 0.5 * (-n.x) - 0.48 * n.z + 0.5);
	v_ambient = base * amb * 0.65;
	v_sun_col = base * vec3(1.68, 1.44, 1.15) * max(0.0, dot(n, sun));

	float near_clear = smoothstep(42.0, 160.0, d);
	float far_mist   = 0.47 + 0.31 * smoothstep(135.0, 520.0, d);
	v_haze = min(0.798, mix(sea_haze(d), far_mist, near_clear));

	ALBEDO = summer_color(v_ambient, v_haze);
	ROUGHNESS = mix(mix(0.80, 0.91, moss_m), 0.34, wet_band);
	SPECULAR = mix(mix(0.16, 0.08, moss_m), 0.42, wet_band);
}

void light() {
	if (LIGHT_IS_DIRECTIONAL) {
		vec3 lit = summer_color(v_ambient + v_sun_col * ATTENUATION, v_haze);
		DIFFUSE_LIGHT += max(lit / max(ALBEDO, vec3(0.0001)) - 1.0, vec3(0.0));
	}
}
