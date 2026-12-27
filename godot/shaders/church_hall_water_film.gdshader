shader_type spatial;
render_mode blend_mix, depth_draw_never, diffuse_burley, specular_schlick_ggx, cull_disabled;

uniform sampler2D flow_normal : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform float flow_speed = 0.035;
uniform bool stone_spillways = false;
varying vec3 world_pos;
varying vec3 world_normal;

void vertex() {
	world_pos = (MODEL_MATRIX * vec4(VERTEX,1.)).xyz;
	world_normal = normalize(MODEL_NORMAL_MATRIX * NORMAL);
}

void fragment() {
    vec2 uv = UV * vec2(1.3, 1.8);
    vec3 n1 = texture(flow_normal, uv + vec2(TIME * 0.008, -TIME * flow_speed)).rgb;
    vec3 n2 = texture(flow_normal, uv * 0.73 + vec2(-TIME * 0.006, TIME * flow_speed * 0.67)).rgb;
    NORMAL_MAP = normalize(mix(n1, n2, 0.45) * 2.0 - 1.0) * 0.5 + 0.5;
    NORMAL_MAP_DEPTH = 0.20;
    ALBEDO = vec3(0.025, 0.068, 0.061);
    ROUGHNESS = 0.11;
    METALLIC = 0.0;
    SPECULAR = 0.5;
    CLEARCOAT = 0.55;
    CLEARCOAT_ROUGHNESS = 0.10;
    float grazing = pow(1.0 - clamp(dot(normalize(NORMAL), normalize(VIEW)), 0.0, 1.0), 5.0);
	ALPHA = mix(0.17, 0.92, grazing);
	if (stone_spillways) {
		bool falling = abs(world_normal.y) < 0.36;
		if (falling) {
			vec2 st = vec2((world_pos.x+world_pos.z)*1.04, world_pos.y*.23);
			vec3 a = texture(flow_normal, st + vec2(.009,.36)*TIME).rgb*2.0-1.0;
			vec3 b = texture(flow_normal, st*vec2(1.62,.85)+vec2(-.026,.46)*TIME).rgb*2.0-1.0;
			float moving = clamp(.45+1.25*a.x+.96*b.y,0.0,1.0);
			float flash = pow(moving,3.0);
			float foot = 1.0-smoothstep(.73,1.05,world_pos.y);
			float sheet = step(16.9,abs(world_pos.x));
			float crest = smoothstep(5.30,5.54,world_pos.y);
			float wet = (foot*.9 + crest*.44)*sheet;
			NORMAL_MAP = normalize(mix(a,b,.43))*.5+.5;
			NORMAL_MAP_DEPTH = .39;
			ALBEDO = vec3(.083,.19,.178);
			ROUGHNESS = .17;
			// Approximate diffuse ceiling reflections in the film.
			EMISSION = vec3(.49,.687,.664)*(.042+.127*flash+.107*wet) * (.48+.52*sheet);
			ALPHA = clamp(.54+.27*flash+.27*wet+.09*grazing,0.0,.97);
		} else {
			float glint = smoothstep(.31,.76,(n1.r+n2.g)*.5);
			EMISSION = vec3(.012,.034,.031)*(.57+.95*glint);
			ALPHA = mix(.42,.88,grazing);
		}
	}
}
