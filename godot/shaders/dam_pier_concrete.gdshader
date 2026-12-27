shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx, ambient_light_disabled;

uniform vec3 site_origin = vec3(0.0);
uniform sampler2D wave_field : repeat_enable, filter_linear_mipmap_anisotropic;

varying vec3 pos;
varying vec3 world_n;

void vertex() {
	pos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz - site_origin;
	world_n = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz);
}

float g_noise(vec2 p) {
	return texture(wave_field, p).b * 2.0 - 1.0;
}

vec3 relief_normal(vec3 p, vec3 n, float h) {
	vec3 dx = dFdx(p);
	vec3 dy = dFdy(p);
	vec3 rx = cross(dy, n);
	vec3 ry = cross(n, dx);
	float det = dot(dx, rx);
	vec3 grad = (dFdx(h) * rx + dFdy(h) * ry) * sign(det);
	return normalize(n - grad / max(abs(det), 1e-7));
}

void fragment() {
	vec3 wn = normalize(world_n);
	// Tri-planar metric coordinates in local dam metres so vertical pier cheeks,
	// chamfered noses and top ledges never stretch.
	vec2 p = abs(wn.y) > 0.72
		? pos.xz
		: vec2(abs(wn.x) > abs(wn.z) ? pos.z : pos.x, pos.y);
	float px = max(0.0005, length(fwidth(p)));
	float near_detail = 1.0 - smoothstep(0.015, 0.085, px);

	// Architectural poured-concrete board formwork, aggregate grit & vertical rain/mist streaks.
	float broad = g_noise(p * 0.095) * 0.62 + g_noise(p.yx * 0.19 + vec2(3.1, -1.7)) * 0.38;
	float grit = g_noise(p * 1.95) * 0.56 + g_noise(p.yx * 6.85 + vec2(-2.4, 4.2)) * 0.44;
	float micro = g_noise(p * 18.5) * 0.55 + g_noise(p.yx * 42.0) * 0.45;
	float streaks = g_noise(p * vec2(0.85, 0.065)) * 0.55 + g_noise(p * vec2(2.35, 0.14)) * 0.45;

	// Horizontal concrete pour-lift seams (every 1.65 m) and subtle vertical panel joints (every 2.55 m).
	vec2 grid = vec2(p.x / 2.55, p.y / 1.65);
	vec2 fw = max(fwidth(grid), vec2(0.0004));
	vec2 dist = abs(fract(grid + 0.5) - 0.5);
	vec2 seams = vec2(1.0) - smoothstep(vec2(0.0045), vec2(0.0045) + fw * 1.35, dist);
	seams *= min(vec2(1.0), vec2(0.012) / fw);
	float joint = max(seams.x * 0.62, seams.y);

	// Subtle cast-concrete tie-rod dimples centered inside each pour panel.
	vec2 tie_uv = fract(grid + vec2(0.25, 0.5)) - vec2(0.5);
	float tie_d = length(tie_uv * vec2(2.55, 1.65));
	float tie_hole = (1.0 - smoothstep(0.022, 0.044 + px, tie_d)) * near_detail;

	// Authentic waterfall-mist & stepping-stone waterline dampness + subtle mossy verdigris stain!
	float splash_h = pos.y + 0.38 * streaks + 0.14 * grit;
	float waterline = 1.0 - smoothstep(0.15, 2.35, splash_h);
	float moss_band = (1.0 - smoothstep(-0.35, 1.25, splash_h)) * smoothstep(-0.15, 0.65, broad + 0.45 * streaks);
	float runoff = smoothstep(0.12, 0.92, streaks + 0.25 * grit) * (1.0 - abs(wn.y));

	// Base weathered coastal architectural concrete (warm limestone-slate grey matching the dam!).
	vec3 dry_col = mix(vec3(0.415, 0.422, 0.404), vec3(0.525, 0.514, 0.478), clamp(0.52 + 0.38 * broad, 0.0, 1.0));
	dry_col *= 1.0 + 0.055 * grit + 0.042 * micro * near_detail - 0.105 * runoff;
	dry_col *= 1.0 - 0.26 * joint - 0.22 * tie_hole;

	// Wet splash zone darkens concrete and cools/mosses slightly near the pool.
	vec3 wet_col = dry_col * vec3(0.52, 0.58, 0.57);
	vec3 final_col = mix(dry_col, wet_col, waterline * 0.74);
	final_col = mix(final_col, vec3(0.165, 0.235, 0.195), moss_band * 0.34);

	// Subtle world-space normal perturbation from aggregate grit & horizontal pour-lift grooves.
	float h_relief = (grit * 0.0042 + micro * 0.0022 * near_detail - joint * 0.0085 - tie_hole * 0.006);
	vec3 view_n = normalize(NORMAL);
	vec3 v_pos = (VIEW_MATRIX * vec4(pos + site_origin, 1.0)).xyz;
	NORMAL = relief_normal(v_pos, view_n, h_relief);

	ALBEDO = final_col;
	ROUGHNESS = clamp(0.86 - 0.38 * waterline - 0.10 * runoff + 0.06 * grit, 0.36, 0.94);
	SPECULAR = mix(0.22, 0.46, waterline);
}
