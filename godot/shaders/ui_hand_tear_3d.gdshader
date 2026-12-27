shader_type canvas_item;

// True 3D Two-Hand Pure-Cardstock Tearing Shader (attached to subdivided ArrayMesh per half).
// Masks strictly to the physical 300gsm boarding-pass silhouette (rounded outer corners + thumb notches +
// top/bottom tear notches) so ONLY the paper ticket bends in 3D — NEVER the wooden desk behind it!
// half_side = 0 (Left Main Ticket): curls FORWARD (+Z) toward viewer from top tear notch!
// half_side = 1 (Right Tear Stub):  curls BACKWARD (-Z) away from viewer from top tear notch!

uniform sampler2D cover_tex : filter_linear_mipmap, repeat_disable;
uniform vec2 screen_size  = vec2(1600.0, 900.0);
uniform vec2 seam_origin  = vec2(1100.0, 452.0);
uniform vec2 seam_nrm     = vec2(0.9863, 0.1650);
uniform vec2 seam_dir     = vec2(-0.1650, 0.9863);
uniform float ticket_scale = 1.03;
uniform float left_w      = 1000.0;
uniform float right_w     = 400.0;
uniform float ticket_h    = 760.0;
uniform float margin_px   = 18.0;

uniform int half_side      = 0;     // 0 = Left (bends forward), 1 = Right (bends backward)
uniform float tear_y       = 0.0;   // 0.0 = top tear notch -> 1.0 = bottom tear notch!
uniform float sweep_t      = 0.0;   // 0.0 -> 1.0 final peel-wide-open sweep after full rip
uniform float sheet_alpha  = 1.0;

varying vec2 v_screen_uv;
varying float v_lx;      // ticket-local X relative to seam (-1000..0 on left, 0..+400 on right)
varying float v_ly;      // ticket-local Y relative to vertical center (-380..+380)
varying float v_ynorm;   // 0.0 at top tear notch -> 1.0 at bottom tear notch
varying float v_bend;
varying float v_z;

float hash21(vec2 p) {
	p = fract(p * vec2(127.1, 311.7));
	p += dot(p, p + 34.5);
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

void vertex() {
	vec2 base_pos = VERTEX;
	v_screen_uv = UV;

	vec2 rel = base_pos - seam_origin;
	float d_seam = dot(rel, seam_nrm);
	float y_along = dot(rel, seam_dir);

	float lx = d_seam / max(0.01, ticket_scale);
	float ly = y_along / max(0.01, ticket_scale);
	float half_h = ticket_h * 0.5 - margin_px;
	float y_norm = clamp((ly + half_h) / max(1.0, half_h * 2.0), 0.0, 1.0);

	v_lx = lx;
	v_ly = ly;
	v_ynorm = y_norm;

	// Diagonal physical bend hinge radiating smoothly outward from active tear tip (0, tear_y)!
	// Below tear_y (y_norm >= tear_y), eff_above == 0 -> lower portion stays 100% flat & joined!
	float s_dist = abs(lx) / max(1.0, left_w);
	float crease_slope = (half_side == 0) ? 0.52 : 0.42;
	float eff_above = max(0.0, tear_y - y_norm - s_dist * crease_slope);

	float b = clamp(eff_above / 0.72, 0.0, 1.0);
	float k = b * b * (1.78 - 0.78 * b);

	float sw = sweep_t * sweep_t * (2.2 - 1.2 * sweep_t);
	float top_w = 1.0 - y_norm * 0.48;

	float z = 0.0;
	float pull_x = 0.0;
	float pull_y = 0.0;

	if (half_side == 0) {
		// LEFT MAIN TICKET: Top torn edge curls FORWARD (+Z toward camera!) & pulls left-down!
		float lip = exp(-s_dist * 4.5);
		z = k * (265.0 + 195.0 * lip) + sw * (210.0 + 140.0 * top_w);
		pull_x = -k * (108.0 + 58.0 * lip) - sw * screen_size.x * (0.54 + 0.16 * top_w);
		pull_y =  k * (46.0 + 26.0 * lip)  + sw * screen_size.y * 0.11;
	} else {
		// RIGHT TEAR STUB: Top torn edge curls BACKWARD (-Z away into depth!) & drops back-right!
		float lip = exp(-s_dist * 3.8);
		z = -k * (300.0 + 235.0 * lip) - sw * (310.0 + 170.0 * top_w);
		pull_x =  k * (118.0 + 62.0 * lip) + sw * screen_size.x * (0.50 + 0.15 * top_w);
		pull_y =  k * (44.0 + 24.0 * lip)  + sw * screen_size.y * 0.16;
	}

	// True 3D pinhole perspective projection back onto screen space!
	float focal = 1120.0;
	float persp = focal / max(280.0, focal - z);
	vec2 p_moved = base_pos + seam_nrm * pull_x + seam_dir * pull_y;
	vec2 screen_center = screen_size * 0.5;
	VERTEX = screen_center + (p_moved - screen_center) * persp;

	v_bend = k;
	v_z = z;
}

float ticket_outer_sdf(float lx, float ly) {
	float x0 = (half_side == 0) ? (-left_w + margin_px) : 0.0;
	float x1 = (half_side == 0) ? 0.0 : (right_w - margin_px);
	float y0 = -ticket_h * 0.5 + margin_px;
	float y1 =  ticket_h * 0.5 - margin_px;

	vec2 center = vec2((x0 + x1) * 0.5, 0.0);
	vec2 hsz = vec2((x1 - x0) * 0.5, (y1 - y0) * 0.5);
	vec2 p = vec2(lx, ly) - center;

	float r = 15.0;
	if ((half_side == 0 && p.x > 0.0) || (half_side == 1 && p.x < 0.0)) {
		r = 0.0;
	}
	vec2 q = abs(p) - hsz + vec2(r);
	float d = min(max(q.x, q.y), 0.0) + length(max(q, vec2(0.0))) - r;

	// Outer conductor thumb notch
	float outer_x = (half_side == 0) ? x0 : x1;
	float d_outer = length(vec2(lx - outer_x, ly)) - 22.0;
	d = max(d, -d_outer);

	// Top & bottom tear-start semicircular notches right on the seam!
	float d_top = length(vec2(lx, ly - y0)) - 16.0;
	float d_bot = length(vec2(lx, ly - y1)) - 16.0;
	d = max(d, -min(d_top, d_bot));
	return d;
}

void fragment() {
	if (v_screen_uv.x < 0.0 || v_screen_uv.x > 1.0 || v_screen_uv.y < 0.0 || v_screen_uv.y > 1.0) {
		discard;
	}

	// 1. Strict physical cardstock silhouette mask (NEVER includes wooden desk outside the boarding pass!)
	float d_card = ticket_outer_sdf(v_lx, v_ly);
	if (d_card > 1.0) {
		discard;
	}

	// 2. Organic hand-torn cotton-cardstock deckle edge along the ripped seam (v_ynorm < tear_y)!
	float dist_in = (half_side == 0) ? (-v_lx) : v_lx;
	float is_torn = 1.0 - smoothstep(tear_y - 0.035, tear_y + 0.008, v_ynorm);

	// Serrated pinhole punch cutouts below the tear tip + jagged fibrous cotton teeth above the tear tip!
	float y_px = v_ly + ticket_h * 0.5 - margin_px;
	float cell_y = mod(y_px, 13.0) - 6.5;
	float pinhole_cut = 1.0;
	if (is_torn < 0.5 && dist_in < 5.0 && y_px > 18.0 && y_px < (ticket_h - 2.0 * margin_px - 18.0)) {
		float d_pin = length(vec2(v_lx, cell_y)) - 2.65;
		if (d_pin < 0.0) {
			discard;
		}
	}

	float tooth = (abs(fract(y_px / 13.0) - 0.5) - 0.25) * 4.5;
	float jag1 = (pnoise(vec2(y_px * 0.12, float(half_side) * 11.7 + 3.1)) - 0.5) * 9.0;
	float jag2 = (pnoise(vec2(y_px * 0.45, float(half_side) * 23.4 + 9.2)) - 0.5) * 4.0;
	float tear_offset = (tooth + jag1 + jag2 + 2.4) * is_torn;

	float edge_signed = dist_in - tear_offset;
	if (edge_signed < 0.0) {
		discard;
	}

	vec4 tex = texture(cover_tex, v_screen_uv);
	vec3 col = tex.rgb;

	// Crisp bright fibrous white cotton-paper thickness right along the hand-torn edge!
	float deckle_rim = (1.0 - smoothstep(0.0, 4.8, edge_signed)) * is_torn;
	float deckle_rough = 0.72 + 0.28 * pnoise(vec2(y_px * 0.78, edge_signed * 0.9));
	col = mix(col, vec3(0.996, 0.986, 0.948), deckle_rim * deckle_rough * 0.94);

	// Subtle paper-crease tension shadow right at the active rip point!
	float rip_tip = exp(-pow((v_ynorm - tear_y) * 22.0, 2.0)) * (1.0 - smoothstep(0.0, 48.0, dist_in)) * step(0.01, tear_y) * step(tear_y, 0.985);
	col *= (1.0 - rip_tip * 0.14);

	// True 3D curved paper lighting:
	// - Left Half (v_z > 0, curling FORWARD): convex belly catches warm sunlit sheen!
	// - Right Half (v_z < 0, curling BACKWARD): recedes smoothly into warm-cool shadow depth!
	if (half_side == 0) {
		float curl_glow = smoothstep(0.05, 0.72, v_bend) * (1.0 - smoothstep(0.0, 340.0, dist_in));
		col += vec3(0.10, 0.086, 0.058) * curl_glow;
		float crease_shade = smoothstep(0.0, 0.28, v_bend) * (1.0 - smoothstep(0.28, 0.78, v_bend)) * 0.085;
		col *= (1.0 - crease_shade);
	} else {
		float back_depth = clamp(-v_z / 440.0, 0.0, 0.86);
		col = mix(col, col * vec3(0.42, 0.44, 0.49), back_depth * 0.70);
		float seam_ao = (1.0 - smoothstep(0.0, 125.0, dist_in)) * smoothstep(0.0, 0.25, v_bend) * 0.22;
		col *= (1.0 - seam_ao);
	}

	float aa_card = 1.0 - smoothstep(-0.7, 0.9, d_card);
	float aa_seam = smoothstep(0.0, 1.35, edge_signed);
	COLOR = vec4(col, tex.a * aa_card * aa_seam * sheet_alpha);
}