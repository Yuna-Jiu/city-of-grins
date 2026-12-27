shader_type spatial;
render_mode blend_mix, depth_draw_never, cull_disabled, unshaded, fog_disabled;

uniform vec3 water_deep : source_color = vec3(0.04, 0.18, 0.22);
uniform vec3 water_mid  : source_color = vec3(0.09, 0.45, 0.50);
uniform vec3 foam_color : source_color = vec3(0.92, 0.97, 0.97);
uniform float flow_speed = 0.65;

float hash21(vec2 p) {
	p = fract(p * vec2(123.34, 456.21));
	p += dot(p, p + 45.32);
	return fract(p.x * p.y);
}

float vnoise(vec2 p) {
	vec2 i = floor(p);
	vec2 f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	float a = hash21(i);
	float b = hash21(i + vec2(1.0, 0.0));
	float c = hash21(i + vec2(0.0, 1.0));
	float d = hash21(i + vec2(1.0, 1.0));
	return mix(mix(a, b, f.x), mix(c, d, f.x), f.y);
}

void fragment() {
	// UV.x in [0..1] spans West (-12.05) -> East (+5.00) across the 3 arch openings!
	// UV.y in [0..1] spans South river blend edge (N=637.2, 0.0) -> arch mouth (N=642.2, 0.66) -> inside vault (N=644.8, 1.0)!
	float t = TIME * flow_speed;
	vec2 uv = UV;

	// Arch centers along UV.x: West (-9.63 -> 0.142), Center (-3.53 -> 0.500), East (+2.57 -> 0.858)
	float d_w = abs(uv.x - 0.142);
	float d_c = abs(uv.x - 0.500);
	float d_e = abs(uv.x - 0.858);

	float p_w = exp(-pow(d_w / 0.095, 2.0));
	float p_c = exp(-pow(d_c / 0.148, 2.0));
	float p_e = exp(-pow(d_e / 0.095, 2.0));
	float plume = clamp(p_w * 0.90 + p_c * 1.05 + p_e * 0.90, 0.0, 1.0);

	// Southward-traveling stylized foam ripples & frothy discharge crescents (matching 嗤笑之城 crisp graphic water!)
	float n1 = vnoise(vec2(uv.x * 18.0, uv.y * 10.0 + t * 2.2));
	float n2 = vnoise(vec2(uv.x * 34.0 + 4.7, uv.y * 18.0 + t * 3.4));
	float n_comb = n1 * 0.60 + n2 * 0.40;

	// Concentrated churning white foam band right across the 3 arch mouths & iron grates (uv.y = 0.52..0.76)
	float mouth_foam = exp(-pow((uv.y - 0.64) / 0.11, 2.0)) * smoothstep(0.28, 0.72, n_comb + 0.25);

	// Curved stylized outflow ripple arcs radiating southward out of each arch (uv.y = 0.08..0.66)
	float arc_phase_c = (0.68 - uv.y) * 26.0 + d_c * 16.0 - t * 4.5 + n1 * 2.4;
	float arc_phase_w = (0.68 - uv.y) * 26.0 + d_w * 20.0 - t * 4.2 + n1 * 2.4;
	float arc_phase_e = (0.68 - uv.y) * 26.0 + d_e * 20.0 - t * 4.4 + n1 * 2.4;
	float crest_c = smoothstep(0.62, 0.92, sin(arc_phase_c)) * p_c;
	float crest_w = smoothstep(0.64, 0.92, sin(arc_phase_w)) * p_w;
	float crest_e = smoothstep(0.64, 0.92, sin(arc_phase_e)) * p_e;
	float ripples = clamp(crest_c + crest_w + crest_e, 0.0, 1.0) * smoothstep(0.06, 0.36, uv.y) * smoothstep(0.74, 0.56, uv.y);

	// Subtle white collar foam lapping around the 4 cutwater pier noses (uv.y ~ 0.56..0.68)
	float foam = clamp(plume * mouth_foam * 0.92 + ripples * 0.78, 0.0, 1.0);

	// Deep cool water shadow inside the dark vaulted tunnels (uv.y > 0.66)
	float tunnel_dark = smoothstep(0.62, 0.86, uv.y);
	vec3 col = mix(water_mid, water_deep, tunnel_dark);
	col = mix(col, foam_color, clamp(foam, 0.0, 0.95));

	// Seamless fade to 0 at South river edge (uv.y -> 0) and quay edges
	float fade_s = smoothstep(0.0, 0.24, uv.y);
	float fade_x = smoothstep(0.0, 0.025, uv.x) * smoothstep(1.0, 0.975, uv.x);
	float alpha = fade_s * fade_x * clamp(foam * 0.92 + tunnel_dark * 0.92, 0.0, 0.96);

	ALBEDO = col;
	ALPHA = alpha;
}
