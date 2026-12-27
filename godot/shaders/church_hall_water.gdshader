shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx, cull_disabled;

uniform sampler2D flow_normal : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform vec4 water_tint : source_color = vec4(0.022, 0.075, 0.067, 1.0);
uniform float flow_speed = 0.035;

void fragment() {
    vec2 uv = UV * vec2(1.3, 1.8);
    vec3 n1 = texture(flow_normal, uv + vec2(TIME * 0.008, -TIME * flow_speed)).rgb;
    vec3 n2 = texture(flow_normal, uv * 0.73 + vec2(-TIME * 0.006, TIME * flow_speed * 0.67)).rgb;
    NORMAL_MAP = normalize((mix(n1, n2, 0.45) * 2.0 - 1.0)) * 0.5 + 0.5;
    NORMAL_MAP_DEPTH = 0.25;
    ALBEDO = water_tint.rgb;
    ROUGHNESS = 0.13;
    METALLIC = 0.0;
    SPECULAR = 0.5;
    CLEARCOAT = 0.45;
    CLEARCOAT_ROUGHNESS = 0.12;
    // No emitted light. The local probe supplies reflections from the dome.
}
