// Metric paving, with relief only in the lighting. Input coordinates are continuous
// across the terrain mesh, local to an arcade, or unwrapped along the bank walk.
vec3 pavement(vec2 p, vec2 ground, vec3 paint, int finish, out float lift) {
	vec2 span = vec2(1.16, 0.58);
	vec3 tone = vec3(0.651, 0.634, 0.594);
	float width = 0.006;
	if (finish == 60) {
		span = vec2(0.88, 0.44);
		tone = paint * 0.80;
	} else if (finish == 55) {
		span = vec2(0.46, 0.46);
		tone = mix(vec3(0.70, 0.68, 0.63), paint * 0.78, 0.72);
		width = 0.004;
	} else if (finish == 56) {
		span = vec2(0.84, 0.42);
		tone = mix(vec3(0.69, 0.65, 0.59), paint * 0.80, 0.65);
	} else if (finish == 57) {
		span = vec2(0.92, 0.46);
		tone = mix(vec3(0.714, 0.646, 0.539), paint * 0.815, 0.64);
	} else if (finish == 58) {
		span = vec2(0.61, 0.305);
		float l58 = dot(paint, vec3(0.299, 0.587, 0.114));
		tone = mix(paint, vec3(l58) * vec3(1.01, 0.97, 0.90), 0.26) * 0.78;
		width = 0.004;
	}
	vec2 pixel = max(fwidth(p), vec2(0.0003));
	float footprint = min(pixel.x, pixel.y) * 0.55 + max(pixel.x, pixel.y) * 0.45;
	vec2 ratio = pixel / span;
	// Anisotropic per-axis fade: keep receding lengthwise joints & brick warmth crisp
	// down long avenues while still box-filtering foreshortened crosswise seams cleanly.
	float detail_x = 1.0 - smoothstep(0.14, 0.56, ratio.x);
	float detail_y = 1.0 - smoothstep(0.14, 0.56, ratio.y);
	float detail = 1.0 - smoothstep(0.18, 0.92, min(ratio.x, ratio.y) * 0.55 + max(ratio.x, ratio.y) * 0.35);
	float close_view = 1.0 - smoothstep(0.014, 0.065, footprint);
	float fine = 1.0 - smoothstep(0.005, 0.022, footprint);
	// Staggered courses with small variations in the street stone length.
	vec2 tile = p / span;
	float course = floor(tile.y);
	if (finish == 54) {
		tile.x *= 0.86 + 0.28 * grain_hash(vec2(course, 91.0));
	}
	if (finish != 55) {
		tile.x += mod(course, 2.0) * 0.5;
	}
	vec2 id = floor(tile);
	vec2 edge = (0.5 - abs(fract(tile) - 0.5)) * span;
	float slab = grain_hash(id + 71.5) - 0.5;
	float warmth = grain_hash(id + 8.7) - 0.5;
	float cloud = grain(ground * 0.31) - 0.5;
	float sand = (grain(ground * 7.4) - 0.5) * detail;
	float grit = (grain(ground * 42.0) - 0.5) * close_view;
	float pits = (grain(ground * 147.0) - 0.5) * fine;
	edge += 0.002 * sand + 0.003 * grit;
	// Box-filter each joint independently along its own axis so grazing views stay sharp
	// without introducing moire flicker on subpixel cross-joints.
	vec2 grout = clamp((vec2(width) - edge) / pixel + 0.5, 0.0, 1.0)
			* min(vec2(1.0), vec2(2.0 * width) / pixel);
	float joint = max(grout.x * detail_x, grout.y * detail_y);
	float gap = min(edge.x, edge.y);
	float bevel = smoothstep(width * 0.67, width + 0.014, gap);
	float wear = (1.0 - smoothstep(0.01, 0.054, gap)) * detail;
	lift = (0.0039 * bevel + sand * 0.0024 + grit * 0.0010 + pits * 0.00037) * close_view;
	tone += vec3(0.038, 0.014, -0.021) * warmth * detail;
	vec3 stone = pow(tone, vec3(2.16));
	stone *= 0.976 + 0.154 * slab * detail + 0.083 * cloud + 0.105 * sand + 0.133 * grit + 0.20 * pits;
	stone *= 1.0 - wear * 0.08 + (1.0 - bevel) * close_view * 0.063;
	return mix(stone, stone * vec3(0.46, 0.466, 0.486), joint);
}
