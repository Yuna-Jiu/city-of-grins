shader_type spatial;
render_mode unshaded, cull_back, fog_disabled;

// One set of materials per interior. Light on the large architectural surfaces
// includes furniture shadows and coloured bounce from the Blender collection.
uniform sampler2D light_map : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform mat4 world_to_room;
uniform vec3 warmth = vec3(1.0);
uniform int finish;
varying vec3 place;

void vertex() {
	place = (world_to_room * MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

vec3 sheen(vec3 r) {
	float height = smoothstep(-0.55,0.56,r.y);
	float ribbon = exp(-abs(r.y - 0.14) * 22.0);
	float source = pow(max(0.0,dot(r,normalize(vec3(0.58,0.88,0.41)))),18.0);
	float cross = pow(max(0.0,dot(r,normalize(vec3(-0.81,0.46,-0.62)))),16.0);
	return mix(vec3(0.38,0.25,0.19),vec3(1.0,1.09,1.23),height)
		+ ribbon * 0.85 + (source + cross) * vec3(1.45,1.40,1.23);
}

void fragment() {
	mat3 to_room = mat3(world_to_room) * mat3(INV_VIEW_MATRIX);
	vec3 n = normalize(to_room * NORMAL);
	vec3 eye = normalize(to_room * VIEW);
	vec3 r = reflect(-eye,n);
	float rim = pow(1.0-max(dot(n,eye),0.0),3.0);
	vec3 pigment = COLOR.rgb;
	vec3 lit;
	if (finish == 3) {
		vec3 baked = texture(light_map,UV).rgb;
		float grain = fract(52.982 * fract(dot(place.xz+place.y,vec2(25.776,73.231))));
		lit = pigment * (0.217 + 1.48*baked) * warmth * (0.97 + 0.055*grain);
		lit += sheen(r) * smoothstep(0.55,1.0,n.y) * (0.012 + rim*0.039);
	} else if (finish == 4) {
		lit = pigment * 1.44 + vec3(0.12);
	} else {
		vec3 key = normalize(vec3(0.58,0.88,0.41));
		vec3 fill = normalize(vec3(-0.81,0.46,-0.62));
		float diffuse = 0.67*max(0.0,dot(n,key)) + 0.44*max(0.0,dot(n,fill));
		float foot = 0.68 + 0.32*smoothstep(0.02,0.52,place.y);
		vec3 ambient = vec3(0.46,0.49,0.51) + vec3(1.,1.,0.97) * diffuse;
		if (finish == 1) {
			lit = pigment * (0.19*ambient + sheen(r)*1.17) + vec3(0.28)*pow(max(0.,dot(key,r)),72.);
		} else if (finish == 2) {
			lit = pigment*ambient;
		} else {
			float highlight = pow(max(0.,dot(key,r)),36.)+pow(max(0.,dot(fill,r)),23.)*0.57;
			lit = pigment * ambient + vec3(0.21)*highlight + sheen(r)*(0.014+0.1*rim);
		}
		lit *= foot * warmth;
	}
	ALBEDO = min(lit, vec3(0.73)) + 0.27*(1.0-exp(-max(lit-0.73,vec3(0.0))*3.71));
}
