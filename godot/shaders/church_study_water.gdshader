shader_type spatial;
render_mode cull_disabled, depth_draw_opaque;

uniform vec4 water_tint : source_color = vec4(0.12, 0.36, 0.35, 0.58);
uniform sampler2D flow_normal : hint_normal, repeat_enable, filter_linear_mipmap;
uniform float flow_speed = 0.18;

void fragment() {
    vec2 flow_uv = UV * vec2(1.2, 8.0) + vec2(sin(TIME * 0.2) * 0.018, -TIME * flow_speed);
    vec3 n1 = texture(flow_normal, flow_uv).rgb;
    vec3 n2 = texture(flow_normal, flow_uv * 0.67 + vec2(TIME * 0.025, TIME * 0.04)).rgb;
    vec3 broad_ripple = normalize(vec3(sin(UV.x * 28.0 + sin(UV.y * 16.0 - TIME * 2.0)) * 0.13, cos(UV.y * 55.0 - TIME * 3.0) * 0.14, 1.0));
    NORMAL_MAP = mix(mix(n1, n2, 0.36), broad_ripple * 0.5 + 0.5, 0.65);
    NORMAL_MAP_DEPTH = 0.46;
    float ripple = pow(sin(UV.y * 36.0 - TIME * 2.7 + sin(UV.x * 18.0)) * 0.5 + 0.5, 14.0);
    ALBEDO = water_tint.rgb + vec3(0.10, 0.19, 0.18) * ripple;
    ROUGHNESS = 0.16;
    METALLIC = 0.0;
    SPECULAR = 0.7;
    CLEARCOAT = 0.65;
    CLEARCOAT_ROUGHNESS = 0.15;
    EMISSION = water_tint.rgb * 0.055;
    ALPHA = water_tint.a;
}
