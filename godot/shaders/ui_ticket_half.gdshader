shader_type canvas_item;

// Physical Split-Half 300gsm Vintage Ferry Boarding Pass Shader.
// half_side = 0: Left Main Ticket (right edge is the serrated pinhole tear seam)
// half_side = 1: Right Tear-Off Stub (left edge is the serrated pinhole tear seam)
// As tear_progress sweeps 0.0 -> 1.0 top-to-bottom, pinholes unzip into jagged deckle torn paper fibers!

uniform vec4 paper_color  : source_color = vec4(0.980, 0.949, 0.875, 1.0);
uniform vec4 paper_edge   : source_color = vec4(0.925, 0.875, 0.768, 1.0);
uniform vec4 outer_ink    : source_color = vec4(0.075, 0.294, 0.325, 0.95);
uniform vec4 watermark_c  : source_color = vec4(0.145, 0.445, 0.465, 0.068);
uniform vec4 tear_fiber   : source_color = vec4(1.000, 0.992, 0.960, 1.0);
uniform vec4 shadow_col   : source_color = vec4(0.025, 0.085, 0.100, 0.44);

uniform vec2 box_size = vec2(1000.0, 700.0);
uniform int half_side = 0;            // 0 = left main ticket, 1 = right tear-off stub
uniform float corner_radius = 15.0;
uniform float notch_radius = 22.0;    // deep semicircular conductor thumb notch on outer edge
uniform float seam_notch_r = 16.0;    // top & bottom semicircular tear-start notches at the seam
uniform float pinhole_pitch = 13.0;   // vertical distance between serrated tear pinholes
uniform float pinhole_r = 2.65;       // pinhole radius (forms crisp 5.3px circular punch holes when joined!)
uniform float margin_px = 18.0;       // outer shadow margin on non-seam sides
uniform float tear_progress = 0.0;    // 0.0 = intact joined perforation, 1.0 = fully ripped jagged edge!
uniform float shadow_lift = 1.0;      // boosts shadow offset/spread as the stub lifts off the counter

float hash21(vec2 p) {
	p = fract(p * vec2(123.34, 456.21));
	p += dot(p, p + 45.32);
	return fract(p.x * p.y);
}

float pnoise(vec2 p) {
	vec2 i = floor(p);
	vec2 f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(
		mix(hash21(i), hash21(i + vec2(1.0, 0.0)), f.x),
		mix(hash21(i + vec2(0.0, 1.0)), hash21(i + vec2(1.0, 1.0)), f.x),
		f.y
	);
}

// Compute signed distance to this half-ticket silhouette in pixel space.
// Outer 3 sides have margin_px breathing room for soft drop shadow; the seam side sits flush at x = box_size.x (half 0) or x = 0 (half 1)!
float half_ticket_sdf(vec2 px, out float seam_dist, out float is_torn_zone) {
	float x0 = (half_side == 0) ? margin_px : 0.0;
	float x1 = (half_side == 0) ? box_size.x : (box_size.x - margin_px);
	float y0 = margin_px;
	float y1 = box_size.y - margin_px;

	// Distance to seam X (positive inside paper, 0 right on seam)
	float sx = (half_side == 0) ? (x1 - px.x) : (px.x - x0);
	seam_dist = sx;

	float norm_y = clamp((px.y - y0) / max(1.0, y1 - y0), 0.0, 1.0);
	is_torn_zone = 1.0 - smoothstep(tear_progress - 0.045, tear_progress + 0.015, norm_y);

	// Organic paper-fiber jaggedness along the seam ONLY once torn!
	float fiber_jag = 0.0;
	if (tear_progress > 0.001) {
		float f1 = pnoise(vec2(px.y * 0.24, float(half_side) * 7.3)) - 0.5;
		float f2 = pnoise(vec2(px.y * 0.92, float(half_side) * 19.1)) - 0.5;
		fiber_jag = (f1 * 3.4 + f2 * 1.9) * is_torn_zone;
	}

	// Base box with rounded OUTER corners only (seam corners stay square so the two halves join flush!)
	vec2 center = vec2((x0 + x1) * 0.5, (y0 + y1) * 0.5);
	vec2 hsz = vec2((x1 - x0) * 0.5, (y1 - y0) * 0.5);
	vec2 p = px - center;

	// Choose corner radius: 0 on seam side, corner_radius on outer side
	float r = corner_radius;
	if ((half_side == 0 && p.x > 0.0) || (half_side == 1 && p.x < 0.0)) {
		r = 0.0;
	}
	vec2 q = abs(p) - hsz + vec2(r);
	float d = min(max(q.x, q.y), 0.0) + length(max(q, vec2(0.0))) - r;

	// Apply jagged torn fiber displacement along seam edge
	if (sx < 14.0) {
		float seam_d = -(sx - fiber_jag);
		d = max(d, seam_d);
	}

	// Outer conductor semicircular thumb notch
	float outer_x = (half_side == 0) ? x0 : x1;
	float d_outer_notch = length(px - vec2(outer_x, center.y)) - notch_radius;
	d = max(d, -d_outer_notch);

	// Top & bottom semicircular tear-start notches centered right on the seam!
	float seam_x = (half_side == 0) ? x1 : x0;
	float d_top_notch = length(px - vec2(seam_x, y0)) - seam_notch_r;
	float d_bot_notch = length(px - vec2(seam_x, y1)) - seam_notch_r;
	d = max(d, -min(d_top_notch, d_bot_notch));

	// Serrated pinhole perforations running top-to-bottom right along seam_x!
	if (px.y > y0 + seam_notch_r + 3.0 && px.y < y1 - seam_notch_r - 3.0 && sx < pinhole_r + 8.0) {
		float cell_y = mod(px.y - y0, pinhole_pitch) - pinhole_pitch * 0.5;
		float d_pin = length(vec2(px.x - seam_x, cell_y)) - pinhole_r;
		d = max(d, -d_pin);
	}

	return d;
}

void fragment() {
	vec2 px = UV * box_size;
	float seam_dist = 0.0;
	float is_torn = 0.0;
	float d = half_ticket_sdf(px, seam_dist, is_torn);

	// Soft physical drop shadow onto the sunlit harbor counter (suppresses overlap bleed on intact seam!)
	vec2 sh_off = vec2(4.0, 9.5) * shadow_lift;
	float sh_sd = 0.0;
	float sh_it = 0.0;
	float d_sh = half_ticket_sdf(px - sh_off, sh_sd, sh_it);
	float sh_mask = (1.0 - smoothstep(-2.0, margin_px * (0.95 + 0.35 * shadow_lift), d_sh)) * shadow_col.a;
	// Avoid doubling shadow right through intact pinholes or top/bottom seam-notch cutout
	if ((half_side == 0 && px.x > box_size.x - 16.0) || (half_side == 1 && px.x < 16.0)) {
		sh_mask *= smoothstep(0.0, 16.0, seam_dist);
	}

	float body = 1.0 - smoothstep(-0.75, 0.75, d);

	// 1. Tactile 300gsm laid cotton cardstock texture (fine organic grain + horizontal laid paper lines)
	float g1 = pnoise(px * 0.28);
	float g2 = pnoise(px * 1.35 + vec2(21.4, -13.7));
	float laid = sin(px.y * 1.45) * 0.008;
	float fiber = (g1 - 0.5) * 0.038 + (g2 - 0.5) * 0.022 + laid;

	// Warm tea-aged edge tone
	float edge_t = smoothstep(-48.0, 0.0, d);
	vec3 col = mix(paper_color.rgb, paper_edge.rgb, edge_t * 0.58) * (1.0 + fiber);

	// 2. Subtle vintage banknote/ferry guilloche wave-lace background watermark (banishes "too plain" look!)
	vec2 wuv = px * 0.017;
	float wave_a = sin(wuv.x * 2.1 + sin(wuv.y * 1.7) * 1.35);
	float wave_b = sin(wuv.x * 2.1 - sin(wuv.y * 1.7 + 1.57) * 1.35);
	float guil_line = (1.0 - smoothstep(0.0, 0.16, abs(wave_a))) + (1.0 - smoothstep(0.0, 0.16, abs(wave_b)));
	float diamond = 1.0 - smoothstep(0.0, 0.10, abs(sin((px.x + px.y) * 0.045) * sin((px.x - px.y) * 0.045)));
	float wm = clamp(guil_line * 0.45 + diamond * 0.30, 0.0, 1.0);
	// Fade watermark gently near margins
	float wm_mask = smoothstep(-28.0, -56.0, d);
	col = mix(col, watermark_c.rgb, wm * watermark_c.a * wm_mask * 1.85);

	// 3. Crisp outer border ink hugging the cardstock silhouette (skipped on the raw torn seam edge!)
	float outer_border_mask = smoothstep(3.0, 8.0, seam_dist);
	float outer_line = (1.0 - smoothstep(0.0, 1.6, abs(d + 1.4))) * body * outer_border_mask;
	col = mix(col, outer_ink.rgb, outer_line * 0.72);

	// 4. Intact perforation subtle ink dots along seam BEFORE tearing + fibrous bright deckle edge AFTER tearing!
	float near_seam = (1.0 - smoothstep(0.0, 6.5, seam_dist)) * body;
	if (tear_progress > 0.001) {
		// Exposed bright white cotton paper fibers along the ripped serrated edge!
		float deckle = (1.0 - smoothstep(0.0, 4.2, abs(d))) * near_seam * is_torn;
		col = mix(col, tear_fiber.rgb, deckle * 0.88);
		// Active rip-front warm paper crease glint right at tear_progress!
		float norm_y = clamp((px.y - margin_px) / max(1.0, box_size.y - 2.0 * margin_px), 0.0, 1.0);
		float rip_front = exp(-pow((norm_y - tear_progress) * 18.0, 2.0)) * near_seam * step(tear_progress, 0.98);
		col += vec3(0.14, 0.11, 0.06) * rip_front;
	} else {
		// Delicate pre-tear perforation valley crease shadow
		col = mix(col, outer_ink.rgb, (1.0 - smoothstep(0.0, 2.4, seam_dist)) * 0.14 * body);
	}

	vec4 out_col = vec4(shadow_col.rgb, sh_mask);
	out_col = mix(out_col, vec4(col, paper_color.a), body);
	out_col.a *= COLOR.a;
	COLOR = out_col;
}