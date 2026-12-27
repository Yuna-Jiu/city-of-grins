shader_type canvas_item;

// Sunlit warm honey-teak ferry-deck / pier ticket counter backdrop peeking around the tilted boarding pass.
// Includes a synchronized V-shaped tear-opening mask directly behind the ripping perforation seam so the
// live 3D sunlit harbor literally tears open right out of the cardstock while outer counter edges dissolve cleanly!

uniform vec4 wood_deep  : source_color = vec4(0.365, 0.208, 0.118, 1.0);
uniform vec4 wood_mid   : source_color = vec4(0.525, 0.322, 0.184, 1.0);
uniform vec4 wood_warm  : source_color = vec4(0.675, 0.445, 0.262, 1.0);
uniform vec4 sun_gold   : source_color = vec4(1.000, 0.905, 0.695, 1.0);

uniform vec2 screen_size  = vec2(1600.0, 900.0);
uniform vec2 seam_origin  = vec2(1100.0, 452.0);
uniform vec2 seam_nrm     = vec2(0.9863, 0.1650);
uniform vec2 seam_dir     = vec2(-0.1650, 0.9863);
uniform float ticket_scale = 1.03;
uniform float ticket_h    = 760.0;
uniform float tear_y      = 0.0;    // 0.0 = intact deck; >0 opens V-wedge behind the tearing ticket!
uniform float desk_alpha  = 1.0;

float hash21(vec2 p) {
	p = fract(p * vec2(127.1, 311.7));
	p += dot(p, p + 34.5);
	return fract(p.x * p.y);
}

float vnoise(vec2 p) {
	vec2 i = floor(p);
	vec2 f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(
		mix(hash21(i), hash21(i + vec2(1.0, 0.0)), f.x),
		mix(hash21(i + vec2(0.0, 1.0)), hash21(i + vec2(1.0, 1.0)), f.x),
		f.y
	);
}

void fragment() {
	vec2 uv = UV;
	float alpha = COLOR.a * desk_alpha;

	// Synchronized V-shaped window directly behind the widening torn paper fissure so the live 3D world
	// shines straight out of the rip from the very first millimeter of tearing!
	if (tear_y > 0.001) {
		vec2 px = uv * screen_size;
		vec2 rel = px - seam_origin;
		float lx = dot(rel, seam_nrm) / max(0.01, ticket_scale);
		float ly = dot(rel, seam_dir) / max(0.01, ticket_scale);
		float half_h = ticket_h * 0.5 - 18.0;
		float yn = (ly + half_h) / max(1.0, half_h * 2.0);
		if (yn >= -0.01 && yn < tear_y + 0.02) {
			float open_h = max(0.0, tear_y - max(0.0, yn));
			float half_gap = 10.0 + open_h * 210.0;
			float inside_v = 1.0 - smoothstep(half_gap - 8.0, half_gap + 10.0, abs(lx));
			alpha *= (1.0 - inside_v);
		}
	}
	if (alpha < 0.004) {
		discard;
	}

	float ca = cos(-0.09);
	float sa = sin(-0.09);
	vec2 ruv = mat2(vec2(ca, -sa), vec2(sa, ca)) * (uv - 0.5) + 0.5;

	float plank_id = floor(ruv.y * 8.5);
	float plank_v = fract(ruv.y * 8.5);
	float plank_var = hash21(vec2(plank_id, 13.7));
	float seam = smoothstep(0.0, 0.036, plank_v) * smoothstep(0.0, 0.036, 1.0 - plank_v);

	float ring_warp = vnoise(vec2(ruv.x * 4.5 + plank_var * 7.0, ruv.y * 16.0)) * 2.4;
	float grain_ring = sin((ruv.y * 125.0 + ring_warp * 11.0)) * 0.5 + 0.5;
	float grain_fine = vnoise(vec2(ruv.x * 34.0 + plank_var * 11.0, ruv.y * 230.0));
	float grain = mix(grain_ring, grain_fine, 0.58);

	vec3 col = mix(wood_deep.rgb, wood_mid.rgb, 0.35 + plank_var * 0.42);
	col = mix(col, wood_warm.rgb, grain * 0.44);
	col *= mix(0.46, 1.0, seam);

	float sun_grad = smoothstep(-0.10, 1.12, uv.x * 0.72 + (1.0 - uv.y) * 0.68);
	float sway = sin(TIME * 0.55) * 0.022;
	vec2 leaf_p = vec2(uv.x * 1.40 - uv.y * 0.82 + sway, uv.x * 0.55 + uv.y * 1.20);
	float frond_wave = sin(leaf_p.x * 20.0 + sin(leaf_p.y * 5.8) * 1.35) * 0.5 + 0.5;
	float frond_env = smoothstep(0.16, 0.86, vnoise(leaf_p * 2.6));
	float dapple = mix(0.74, 1.08, smoothstep(0.30, 0.78, frond_wave) * (0.45 + 0.55 * frond_env));

	col = mix(col, col + sun_gold.rgb * 0.17, sun_grad * dapple);
	float vig = smoothstep(0.98, 0.20, length((uv - 0.5) * vec2(1.12, 1.04)));
	col *= mix(0.76, 1.04, vig);

	COLOR = vec4(col, alpha);
}