// The web edition works in projector / city coordinates (z up).
// Convert once here so the same sun, shore and lens positions work in Godot.
vec3 city_axes(vec3 p) {
	return vec3(-p.x, p.z, p.y);
}

vec3 city_position(vec3 p) {
	return city_axes(p) + vec3(-100.0, 321.5, -2.0);
}

float grain_hash(vec2 p) {
	vec3 q = fract(p.xyx * 0.1031);
	q += dot(q, q.yzx + 33.33);
	return fract((q.x + q.y) * q.z);
}

float grain(vec2 p) {
	vec2 i = floor(p);
	vec2 f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(grain_hash(i), grain_hash(i + vec2(1, 0)), f.x),
			   mix(grain_hash(i + vec2(0, 1)), grain_hash(i + vec2(1, 1)), f.x), f.y);
}

vec3 display_to_linear(vec3 c) {
	c = clamp(c, vec3(0.0), vec3(1.0));
	return mix(c / 12.92, pow((c + 0.055) / 1.055, vec3(2.4)), step(vec3(0.04045), c));
}

float sea_haze(float d) {
	return min(0.798, 1.0 - exp(-0.000723 * max(0.0, d - 19.0)));
}

// The original curve already includes its display transform. Forward+ expects linear light.
vec3 summer_color(vec3 lin, float haze) {
	vec3 fg = pow(max(lin * 1.239 / (0.986 + lin * 0.577), vec3(0.0001)), vec3(0.461));
	fg = mix(fg, vec3(dot(fg, vec3(0.2126, 0.7152, 0.0722))), 0.079);
	fg += vec3(0.018, 0.019, 0.025);
	return display_to_linear(mix(fg, vec3(0.807, 0.889, 0.924), haze));
}
