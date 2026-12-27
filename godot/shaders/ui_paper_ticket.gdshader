shader_type canvas_item;

// Direction 1: Tactile 300gsm vintage seaside paper ticket / amusement stub shader.
// Renders warm cotton-cardstock grain, crisp semicircular punch notches on left/right edges,
// double-ruled offset-print ink framing, and an optional vertical perforated tear-off seam.

uniform vec4 paper_color : source_color = vec4(0.976, 0.945, 0.871, 1.0);
uniform vec4 outer_ink   : source_color = vec4(0.082, 0.286, 0.318, 0.92);
uniform vec4 inner_ink   : source_color = vec4(0.835, 0.310, 0.239, 0.58);
uniform vec4 shadow_col  : source_color = vec4(0.035, 0.110, 0.125, 0.32);

uniform vec2 box_size = vec2(260.0, 44.0);
uniform float corner_radius = 6.0;
uniform float notch_radius = 6.5;
uniform float margin_px = 5.0;       // shadow breathing margin around ticket
uniform float inner_inset = 4.5;     // inner double-line printing rule inset
uniform float stub_split_x = -1.0;   // 0..1 normalized ticket X for vertical perforated tear seam (<0 disables)
uniform bool vertical_notches = false; // top/bottom semicircular punch notches at stub_split_x

float hash21(vec2 p) {
	p = fract(p * vec2(123.34, 456.21));
	p += dot(p, p + 45.32);
	return fract(p.x * p.y);
}

float paper_noise(vec2 p) {
	vec2 i = floor(p);
	vec2 f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(
		mix(hash21(i), hash21(i + vec2(1.0, 0.0)), f.x),
		mix(hash21(i + vec2(0.0, 1.0)), hash21(i + vec2(1.0, 1.0)), f.x),
		f.y
	);
}

float sd_rounded_box(vec2 p, vec2 b, float r) {
	vec2 q = abs(p) - b + vec2(r);
	return min(max(q.x, q.y), 0.0) + length(max(q, vec2(0.0))) - r;
}

float ticket_sdf(vec2 p, vec2 half_sz) {
	float d = sd_rounded_box(p, half_sz, corner_radius);
	// Left & right semicircular ticket punch notches
	if (notch_radius > 0.5) {
		float nl = length(p - vec2(-half_sz.x, 0.0)) - notch_radius;
		float nr = length(p - vec2( half_sz.x, 0.0)) - notch_radius;
		d = max(d, -min(nl, nr));
	}
	// Optional top & bottom punch notches right on the tear-off seam (Cover B boarding pass)
	if (vertical_notches && stub_split_x > 0.0 && stub_split_x < 1.0) {
		float sx = (stub_split_x - 0.5) * 2.0 * half_sz.x;
		float nt = length(p - vec2(sx, -half_sz.y)) - (notch_radius * 1.15);
		float nb = length(p - vec2(sx,  half_sz.y)) - (notch_radius * 1.15);
		d = max(d, -min(nt, nb));
	}
	return d;
}

void fragment() {
	vec2 px = UV * box_size;
	vec2 half_sz = max(vec2(8.0), box_size * 0.5 - vec2(margin_px));
	vec2 p = px - box_size * 0.5;

	float d = ticket_sdf(p, half_sz);
	float d_sh = ticket_sdf(p - vec2(0.0, 2.6), half_sz);

	// Soft physical cardstock drop shadow
	float sh_alpha = (1.0 - smoothstep(-1.5, margin_px + 2.5, d_sh)) * shadow_col.a;
	// Crisp anti-aliased paper body mask
	float body = 1.0 - smoothstep(-0.75, 0.75, d);

	// Tactile warm cotton cardstock fiber grain + gentle edge ink warmth
	float grain1 = paper_noise(px * 0.42);
	float grain2 = paper_noise(px * 1.65 + vec2(17.3, -9.1));
	float fiber = (grain1 - 0.5) * 0.036 + (grain2 - 0.5) * 0.024;
	float edge_warmth = smoothstep(-18.0, 0.0, d) * 0.028;
	vec3 col = paper_color.rgb * (1.0 + fiber) - vec3(edge_warmth * 0.4, edge_warmth * 0.7, edge_warmth * 1.2);

	// Outer ink border hugging the notched paper silhouette
	float outer_line = (1.0 - smoothstep(0.0, 1.35, abs(d + 1.1))) * body;
	col = mix(col, outer_ink.rgb, outer_line * outer_ink.a);

	// Inner offset-print hairline rectangle (respecting notches cleanly)
	if (inner_inset > 1.5 && half_sz.x > inner_inset + 6.0 && half_sz.y > inner_inset + 6.0) {
		float d_in = sd_rounded_box(p, half_sz - vec2(inner_inset), max(2.0, corner_radius - 2.0));
		float near_notch = 1.0;
		if (notch_radius > 0.5) {
			float nl = length(p - vec2(-half_sz.x, 0.0));
			float nr = length(p - vec2( half_sz.x, 0.0));
			near_notch = smoothstep(notch_radius + 1.5, notch_radius + 3.0, min(nl, nr));
		}
		float inner_line = (1.0 - smoothstep(0.0, 1.15, abs(d_in))) * body * near_notch;
		col = mix(col, inner_ink.rgb, inner_line * inner_ink.a);
	}

	// Optional vertical perforated tear-off dashed seam
	if (stub_split_x > 0.0 && stub_split_x < 1.0) {
		float sx = (stub_split_x - 0.5) * 2.0 * half_sz.x;
		float on_x = 1.0 - smoothstep(0.5, 1.4, abs(p.x - sx));
		float dash = step(0.42, fract((p.y + half_sz.y) / 9.0));
		float inside_y = 1.0 - smoothstep(half_sz.y - (vertical_notches ? notch_radius * 1.35 : 4.0), half_sz.y - 2.0, abs(p.y));
		float perf = on_x * dash * inside_y * body;
		col = mix(col, outer_ink.rgb, perf * 0.55);
	}

	vec4 out_col = vec4(shadow_col.rgb, sh_alpha);
	out_col = mix(out_col, vec4(col, paper_color.a), body);
	COLOR = out_col;
}
