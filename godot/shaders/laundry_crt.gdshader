shader_type spatial;
render_mode unshaded, cull_disabled, fog_disabled;
#include "res://shaders/city_common.gdshaderinc"

uniform sampler2D raster : source_color, filter_nearest, repeat_disable;
uniform vec3 origin;
uniform int layer;
uniform float hold;
varying vec2 panel;

void vertex() {
	vec3 local = VERTEX - origin;
	panel = vec2(local.x, dot(local.yz, vec2(0.96078, -0.27732)));
}

void fragment() {
	vec2 uv = vec2(0.5) + panel / vec2(0.736, -0.558);
	vec4 pixel = texture(raster, uv);
	float scan = 1.0 + 0.062 * cos(panel.y * 700.0);
	vec3 base = vec3(0.013, 0.046, 0.049) * (1.11 - 0.54 * dot(uv - 0.5, uv - 0.5));
	vec3 green = vec3(0.255, 0.73, 0.58);
	vec3 amber = vec3(1.15, 0.55, 0.17);
	bool message = abs(panel.y) < 0.153;
	bool one_up = panel.y > 0.18 && panel.x < -0.225;
	bool paused = panel.y > 0.18 && panel.x > 0.12;
	// The original extruded characters stay on the glass, even between notices.
	if (message && layer == 1) {
		base *= 1.0 - 0.48 * hold;
	} else if (message && layer == 2) {
		base = mix(base, green, 0.038 + 0.962 * hold);
	} else if (one_up && layer == 2) {
		base = green;
	} else if (paused && layer == 3) {
		base = mix(base, amber, hold);
	}
	float wash = abs(panel.y) < 0.187 ? 0.97 * hold : 0.0;
	vec3 light = mix(base, pixel.rgb * 1.22, pixel.a * (1.0 - wash));
	ALBEDO = summer_color(light * scan, sea_haze(length(VERTEX)));
}
