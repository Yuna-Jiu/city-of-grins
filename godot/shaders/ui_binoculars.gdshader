shader_type canvas_item;

// Authentic coastal coin-operated dual-lens binocular mask with brushed brass barrel rim
// and delicate non-intrusive rangefinder ticks.
void fragment() {
	vec2 px = SCREEN_PIXEL_SIZE;
	float aspect = px.y / max(px.x, 1e-6);
	vec2 p = (UV - vec2(0.5)) * vec2(aspect, 1.0);

	// Two overlapping circular optical apertures (twin pier binoculars)
	float sep = 0.255 * min(aspect * 0.56, 1.0);
	float rad = 0.445;
	float d_l = length(p - vec2(-sep, 0.0));
	float d_r = length(p - vec2( sep, 0.0));
	float d = min(d_l, d_r);

	// Soft optical vignette inside the lenses + crisp outer barrel cutoff
	float lens_mask = smoothstep(rad - 0.008, rad + 0.004, d);
	float vig = smoothstep(rad * 0.62, rad, d);

	// Thin antique machined brass inner rim ring right at the lens aperture edge
	float brass_ring = (1.0 - smoothstep(0.003, 0.011, abs(d - rad))) * (1.0 - smoothstep(rad + 0.012, rad + 0.022, d));

	// Subtle horizontal optical stadia tick marks (center stays 100% open & clean!)
	float h_band = 1.0 - smoothstep(0.0012, 0.0024, abs(p.y));
	float v_band = 1.0 - smoothstep(0.0012, 0.0024, abs(p.x));
	float ring_gap = smoothstep(0.045, 0.055, length(p)) * (1.0 - smoothstep(0.16, 0.17, length(p)));
	float ticks = max(h_band, v_band) * ring_gap * (1.0 - lens_mask) * 0.26;
	// Tiny tick notches along horizontal axis
	float notch_x = 1.0 - smoothstep(0.0012, 0.0025, abs(fract(p.x * 16.0 + 0.5) - 0.5) / 16.0);
	float notch_y = 1.0 - smoothstep(0.008, 0.011, abs(p.y));
	float notches = notch_x * notch_y * ring_gap * (1.0 - lens_mask) * 0.22;

	// Outer dark optical housing with slight coastal charcoal-teal tone
	vec3 housing = vec3(0.018, 0.036, 0.042);
	vec3 brass = vec3(0.76, 0.58, 0.29);
	vec3 ink = vec3(0.96, 0.90, 0.76);

	float alpha = clamp(lens_mask * 0.97 + vig * 0.44 + brass_ring * 0.55 + ticks + notches, 0.0, 0.985);
	vec3 col = mix(housing, brass, brass_ring * 0.52);
	col = mix(col, ink, clamp(ticks + notches, 0.0, 1.0));
	COLOR = vec4(col, alpha);
}
