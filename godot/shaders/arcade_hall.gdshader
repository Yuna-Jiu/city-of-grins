shader_type spatial;
render_mode unshaded, cull_back, fog_disabled;

// This windowless room has its own cool light rig. The two local maps are
// rendered by the Blender builder. Positions are in metres from the top step.
uniform sampler2D pool : source_color, filter_linear_mipmap, repeat_disable;
uniform sampler2D room : source_color, filter_linear_mipmap, repeat_enable;
uniform mat4 world_to_hall;
uniform int finish; // 0 enamel, 1 metal, 2 shell, 3 flooring, 4 light strip
varying vec3 place;

void vertex() {
	place = (world_to_hall * MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

vec3 reflection(vec3 ray, float blur) {
	// Correct the apparent position of the probe against a box the size of the hall.
	vec3 limit = mix(vec3(-10.65, 0.0, -7.23), vec3(10.65, 4.65, 7.93), step(vec3(0.0), ray));
	vec3 plane = (limit - place) / (ray + vec3(0.00001));
	vec3 p = place + ray * max(0.0, min(plane.x, min(plane.y, plane.z)));
	vec3 v = normalize(p - vec3(1.5, 0.154, -2.39));
	vec2 uv = vec2(0.5 + atan(v.x, -v.z) / TAU, 0.5 - asin(clamp(v.y, -1.0, 1.0)) / PI);
	return textureLod(room, uv, blur).rgb;
}

void fragment() {
	mat3 camera_to_hall = mat3(world_to_hall) * mat3(INV_VIEW_MATRIX);
	vec3 n = normalize(camera_to_hall * NORMAL);
	vec3 eye = normalize(camera_to_hall * VIEW);
	vec3 r = reflect(-eye, n);
	float rim = 1.0 - clamp(dot(n, eye), 0.0, 1.0);
	vec3 paint = COLOR.rgb;
	vec3 lit;
	if (finish == 4) {
		lit = paint * 1.43 + 0.082;
	} else if (finish == 3) {
		vec3 irradiance = texture(pool, place.xz / vec2(23.2, 17.4) + 0.5).rgb;
		vec3 gloss = reflection(r, 4.05 - 0.55*rim);
		lit = paint * (vec3(0.105, 0.13, 0.14) + irradiance * vec3(1.67, 1.54, 1.37));
		lit += gloss * (0.093 + 0.184 * rim * rim);
	} else {
		vec3 key = normalize(vec3(0.43, 0.85, 0.41));
		vec3 fill = normalize(vec3(-0.83, 0.61, -0.38));
		vec3 edge = normalize(vec3(0.0, 0.35, -0.98));
		float h = clamp(place.y / 2.78, 0.0, 1.0);
		float lambert = max(dot(n,key), 0.0) * 0.62 + max(dot(n,fill), 0.0) * 0.46;
		float from_behind = max(0.0, dot(n, edge));
		float height = smoothstep(0.0, 0.40, place.y);
		vec3 diffuse = vec3(0.36,0.47,0.66) + vec3(0.98,1.09,1.16) * (lambert + from_behind*0.21 + h*0.107);
		diffuse *= (0.59 + height * 0.41);
		float spec = pow(max(dot(r,key), 0.0), 22.0) + 0.55*pow(max(dot(r,fill), 0.0), 19.0);
		if (finish == 1) {
			lit = paint * (diffuse * 0.28 + reflection(r,3.05) * 1.64) + spec * 0.44;
		} else if (finish == 2) {
			lit = paint * diffuse * 0.69 + vec3(0.001,0.009,0.019) * h;
		} else {
			lit = paint * diffuse * 0.90 + vec3(0.15,0.20,0.26) * spec;
			lit += reflection(r,4.6) * (0.019 + 0.185 * rim * rim * rim);
		}
	}
	// Keep some colour in broad white highlights, even under multiple lamps.
	ALBEDO = min(lit, vec3(0.71)) + 0.29 * (1.0 - exp(-max(lit - 0.71, vec3(0.0)) * 3.45));
}
