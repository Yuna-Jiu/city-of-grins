shader_type sky;
#include "res://shaders/city_common.gdshaderinc"

void sky() {
	float z = EYEDIR.y / max(0.1, length(EYEDIR.xz));
	COLOR = display_to_linear(mix(vec3(0.875, 0.922, 0.936), vec3(0.483, 0.699, 0.88), smoothstep(-0.17, 0.86, z)));
}
