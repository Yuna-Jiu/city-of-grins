shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx;
uniform vec3 site_origin = vec3(0.0);

uniform vec4 surface_color : source_color = vec4(0.7, 0.68, 0.62, 1.0);
uniform sampler2D base_texture : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D rough_texture : hint_default_white, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D detail_normal : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D irradiance_texture : hint_default_black, filter_linear_mipmap, repeat_disable;
uniform bool use_textures = false;
uniform vec3 stone_tint = vec3(1.0);
uniform float stone_polish = 1.0;
uniform bool inlaid_verdigris = false;
uniform bool waterline = false;
uniform bool satin_hardware = false;
uniform bool sounding_metal = false;
uniform bool dressed_floor = false;
uniform bool honed_flag = false;
varying vec3 world_position;
varying vec3 stone_normal;
uniform float surface_roughness : hint_range(0.0, 1.0) = 0.7;
uniform float surface_metallic : hint_range(0.0, 1.0) = 0.0;
uniform float normal_strength : hint_range(0.0, 2.0) = 0.3;
uniform vec3 opal_light = vec3(0.0);
uniform float baked_energy : hint_range(0.0, 4.0) = 1.0;

void vertex() {
    world_position = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz - site_origin;
    stone_normal = MODEL_NORMAL_MATRIX * NORMAL;
}

void fragment() {
    vec3 color = surface_color.rgb;
    float rough = surface_roughness;
    float polish = 0.0;
    float tooth = 0.0;
    if (use_textures) {
        vec3 block = texture(base_texture, UV).rgb;
        color = block * stone_tint;
        if (inlaid_verdigris) {
            color = clamp(color * vec3(3.8, 3.0, 3.1) + vec3(.026,.039,.035), vec3(.0), vec3(.47));
        }
        rough = texture(rough_texture, UV).r * stone_polish;
        NORMAL_MAP = texture(detail_normal, UV).rgb;
        NORMAL_MAP_DEPTH = normal_strength;
        if (dressed_floor) {
            // Fine shell fragments, sparse calcite and a mineral cloud run
            // in the slab's own UVs. Filter by the footprint to keep seams
            // and detail stable at the far end of the transept.
            float near_weight = 1.0 - smoothstep(4.0, 15.0, length(VERTEX));
            vec2 grain_uv = UV.yx * vec2(-3.71, 3.71);
            vec3 grain = texture(base_texture, grain_uv).rgb;
            float detail = texture(rough_texture, grain_uv).r;
            vec2 slope = texture(detail_normal, grain_uv).yx - .5;
            float pore = texture(rough_texture, UV * 13.25).r;
            float field = texture(rough_texture, mat2(vec2(.8,-.46),vec2(.19,1.65)) * UV
                          + .17 * (grain.rg-.31) + .16 * slope).r;
            float line = (field-.428) + .26*(detail-.428);
            float aa = max(fwidth(line)*.6,.001);
            float vein = 1.-smoothstep(.001, .0045+aa, abs(line+.023));
            float stone = .97 + .03*smoothstep(.40,.46,detail);
            stone += .17*(pore-.428) - .16*smoothstep(.477,.532,pore);
            stone += .084*vein*(1.-smoothstep(.006,.024,aa));
            stone += .30*(field-.428) + .75*(grain.r-block.r);
            color *= clamp(stone, .73, 1.23);
            rough = clamp(rough + .60*(detail-.43) + .7*(pore-.428),.21,.84);
            NORMAL_MAP.xy += vec2(slope.x,-slope.y)*.65*near_weight;
            NORMAL_MAP_DEPTH *= 2.4;
            if (honed_flag) {
                // Walking paths soften across the nave, cross aisle and the
                // two approaches to the rotundas. Follow the actual stone UVs.
                vec2 p = abs(world_position.xz);
                float nave = p.x + max(0.,p.y-62.);
                float crossing = abs(p.y-52.5) + max(0.,p.x-44.);
                float aisle = abs(p.y-26.8) + max(0.,p.x-40.);
                float track = min(nave,min(crossing,aisle));
                tooth = clamp((field-.428)*5.5 + (detail-.428)*3.8,-1.,1.);
                polish = (1.-smoothstep(.7,3.65,track+.5*tooth)) * (.80-.20*tooth);
                rough = clamp(rough - .085*polish, .26, .78);
                float shade = clamp((COLOR.r-.982)*4.0,-.087,.087);
                color *= vec3(1.+shade,1.+shade*.82,1.+shade*.66);
            }
        }
    }
    color *= COLOR.rgb;
    if (waterline && world_position.y < 1.12) {
        vec3 p = vec3(abs(world_position.x),world_position.y,-world_position.z);
        float run = p.x > 73. ? min(abs(p.z-27.5),abs(p.z-48.5)) : abs(p.z-17.5);
        float dx = abs(p.x-(p.x > 73. ? 74.772 : 18.449));
        float pool = length((p.xz-vec2(0.,68.75))/vec2(1.42,1.25));
        float wing = length(p.xz-vec2(57.,38.));
        float wet=0.;
        if (dx<.772 && run<1.637 && p.y>.54) {
            wet=1.-smoothstep(.742,.849+.028*sin(63.*p.z+11.*p.x),p.y);
        } else if ((pool<2.81 || wing<5.15) && p.y>.077) {
            wet=1.-smoothstep(.318,.409+.014*sin(31.*p.z+27.*p.x),p.y);
        }
        rough=mix(rough,.185,wet);
        color*=mix(vec3(1.),vec3(.49,.56,.565),wet);
    }
    // Preserve specular reflections while excluding the town's ambient fill.
    IRRADIANCE = vec4(0.0, 0.0, 0.0, 1.0);
    ALBEDO = color;
    ROUGHNESS = clamp(rough, 0.12, 0.98);
    METALLIC = surface_metallic;
    SPECULAR = 0.5;
    // Cycles irradiance is baked without surface color. Reflections remain real-time.
    vec3 irradiance = texture(irradiance_texture, UV2).rgb * baked_energy;
    if (dressed_floor) {
        // The continuous XY bake carries the broad light cast by the dome.
        // Restore local occlusion on real stone returns, joints and risers.
        vec3 n = normalize(stone_normal);
        float up = max(n.y,0.);
        float shadow = smoothstep(-.037, .002, world_position.y);
        float wall = mix(.21, 1., up*up);
        // The bake is horizontal. Reproject the broad skylight onto cuts
        // and mouldings that are finer than one irradiance texel.
        vec3 to_drum = normalize(vec3(0.,15.,-52.5)-world_position);
        float tilt = dot(n.xz,to_drum.xz);
        float relief = clamp(wall + 1.16*tilt*up,.16,1.45);
        if (honed_flag) {
            // Grazing light catches the worn shoulder before falling off into
            // the deep joint. Attenuate the narrow highlight in the distance.
            float close_up = 1.-smoothstep(4.0,17.0,length(VERTEX));
            float slope = length(n.xz);
            float lip = smoothstep(.014,.14,slope)*(1.-smoothstep(.44,.81,slope));
            float facing = tilt/max(.035,slope);
            float broad = .092 + .43*facing;
            relief = clamp(relief + lip * broad * (.86+.26*tooth) * close_up,.19,1.66);
            vec3 eye = normalize((CAMERA_POSITION_WORLD - site_origin) - world_position);
            vec3 bounce = normalize(eye + to_drum);
            float shine = pow(max(0.,dot(n,bounce)),mix(23.,10.,rough));
            float grazing = 1.-max(0.,dot(eye,n));
            float satin = (.045+.115*polish+.17*grazing)*shine;
            relief += (satin + lip*.052) * up * (1.-.35*tooth) * close_up;
        }
        irradiance *= relief * mix(.20,1.,shadow);
    }
    EMISSION = color * irradiance * (1.0 - surface_metallic * 0.88) + opal_light;
    if (satin_hardware) {
        // Baked diffuse energy approximates the blurred vault in the brushed finish.
        float rim=pow(1.-max(0.,dot(NORMAL,VIEW)),3.);
        EMISSION += color * irradiance * (.36 + .24*rim);
        if (sounding_metal) {
            // A broad reflection lobe on the casting follows the turned
            // geometry as the player walks around the socket.
            vec3 n = normalize(stone_normal);
            vec3 eye = normalize((CAMERA_POSITION_WORLD - site_origin) - world_position);
            vec3 light = normalize(vec3(0.,18.,-52.5) - world_position);
            vec3 h = normalize(light + eye);
            float sheen = pow(max(dot(n,h),0.), 19.);
            float edge = 1. - smoothstep(.0,.68,abs(n.y));
            float well = smoothstep(-.033,.003,world_position.y);
            EMISSION += color * vec3(1.,.92,.75) * well *
                        (.11 + .93*sheen + .065*edge + .16*rim);
        }
    }
}
