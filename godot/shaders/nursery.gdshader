shader_type spatial;
render_mode cull_disabled, fog_disabled;
#include "res://shaders/city_common.gdshaderinc"

uniform bool wood = false;
uniform bool inner = false;
uniform bool palm_bark = false;
uniform bool mulch = false;
uniform bool ridge = false;
uniform bool mountain = false;
varying vec3 world;
varying vec3 local;
varying vec3 sun_color;
varying vec3 ambient;
varying float haze;

void vertex() {
	world = (MODEL_MATRIX*vec4(VERTEX,1.0)).xyz;
	local = VERTEX;
}

void fragment() {
	vec3 n = normalize(mat3(INV_VIEW_MATRIX)*NORMAL);
	vec3 sun = normalize(vec3(.616,1.,-.57));
	float direct = dot(n,sun);
	float d = length(VERTEX);
	haze = sea_haze(d);
	vec3 dye = pow(max(COLOR.rgb,vec3(.005)),vec3(2.16));
	vec2 p = vec2(world.x+.54*world.z,world.y-.42*world.z);
	float pixel = max(.001,length(fwidth(p)));
	float fine = 1.0-smoothstep(.026,.14,pixel);
	float light = .44+.26*n.y;
	if (ridge) {
		// Pass A v4: Velvety botanical canopy up close (0-70m) that gracefully softens into calm,
		// painterly sea-misted rainforest masses at city mid-distance (120-350m) — ZERO "green mosaic"!
		vec2 hill = vec2(world.x * 0.88 + world.z * 0.47, world.y * 0.92 - world.z * 0.38 - world.x * 0.18);
		vec2 hill2 = vec2(world.z * 0.94 - world.x * 0.31, world.y * 0.85 + world.x * 0.52);

		// Distance-driven softness: crisp layered foliage up close, velvety smooth crowns from midtown streets
		float close_d = 1.0 - smoothstep(42.0, 145.0, d);
		float mid_d   = 1.0 - smoothstep(75.0, 210.0, d);
		float far_d   = 1.0 - close_d;

		// Soften coarse polygonal facets gently up close, and more generously at mid/far distance so blobs merge smoothly!
		vec3 dome_n = normalize(vec3(n.x * 0.48, max(n.y, 0.22) + 0.52, n.z * 0.48));
		vec3 n_soft = normalize(mix(n, dome_n, mix(0.38, 0.68, far_d)));
		float direct_s = dot(n_soft, sun);

		// Distance-filtered botanical leaf tufts (high-frequency breakup fades cleanly before turning into mid-range mosaic!)
		float f_macro = (1.0 - smoothstep(0.55, 2.20, pixel)) * (0.28 + 0.72 * mid_d);
		float f_med   = (1.0 - smoothstep(0.18, 0.90, pixel)) * (0.14 + 0.86 * close_d);
		float f_fine  = (1.0 - smoothstep(0.04, 0.30, pixel)) * close_d;

		float bough   = grain(hill * 0.24) * 0.58 + grain(hill2 * 0.46 + vec2(4.3, -1.9)) * 0.42;
		float cluster = grain(hill * 1.10) * 0.54 + grain(hill2 * 1.78 + vec2(-2.7, 5.1)) * 0.46;
		float leaves  = grain(hill * 3.60 + vec2(1.4, -3.2)) * 0.55 + grain(hill2 * 5.90) * 0.45;

		// Velvety leaf-cluster shading (rich tactile foliage up close, calm unified forest mass at mid-distance!)
		float pocket_m = clamp(1.85 * (cluster * 0.58 + bough * 0.42 - 0.33), 0.0, 1.0);
		float leaf_m   = clamp(1.80 * (leaves - 0.36), 0.0, 1.0);
		float foliage_occ = mix(1.0, 0.72 + pocket_m * 0.44, f_macro) * mix(1.0, 0.80 + leaf_m * 0.34, f_med);
		float micro_speck = 1.0 + (leaves - 0.5) * 0.28 * f_fine;

		// Harmonize ridge canopies smoothly with sunlit hillside greenery (slightly softer/brighter sage-emerald afar!)
		vec3 near_forest = mix(vec3(0.095, 0.238, 0.088), vec3(0.168, 0.305, 0.112), smoothstep(0.20, 0.80, bough));
		vec3 far_forest  = mix(vec3(0.128, 0.262, 0.116), vec3(0.186, 0.312, 0.132), smoothstep(0.25, 0.78, bough));
		vec3 forest_var  = mix(near_forest, far_forest, far_d * 0.78);
		dye = mix(dye, forest_var, mix(0.66, 0.78, far_d)) * foliage_occ * micro_speck;

		// Warm golden-green sunlit crown tops vs soft sea-tinted undersides (gentle contrast afar!)
		float sunward = clamp(0.48 + 0.36 * n_soft.y + 0.24 * direct_s + (pocket_m - 0.5) * 0.16 * f_med, 0.0, 1.0);
		vec3 shade_tint = mix(vec3(0.68, 0.88, 0.96), vec3(0.78, 0.92, 0.98), far_d);
		vec3 sun_tint   = mix(vec3(1.10, 1.03, 0.86), vec3(1.06, 1.03, 0.92), far_d);
		dye *= mix(shade_tint, sun_tint, sunward);

		// Soft atmospheric crown illumination (never blotchy or black-spotted through mist!)
		light = clamp(mix(0.48, 0.58, far_d) + 0.18 * n_soft.y + (bough - 0.5) * 0.10 * mid_d + (pocket_m - 0.5) * 0.07 * f_med, 0.32, 0.84);
		direct = clamp(mix(0.14, 0.24, far_d) + mix(0.72, 0.56, far_d) * max(direct_s, 0.0) + 0.14 * max(-direct_s, 0.0)
				+ (pocket_m - 0.48) * 0.32 * f_med + (leaf_m - 0.5) * 0.20 * f_fine, 0.08, 1.06);

		// Remaining `ridge` meshes are ONLY distant back-row high peaks (|X| > 180) behind our new real MultiMesh front-slope forests!
		// Keep a soft minimum sea-mist veil (~38%..79%) that matches the upper MultiMesh seam seamlessly!
		float near_clear = 0.46 + 0.54 * smoothstep(70.0, 200.0, d);
		float far_mist = 0.46 + 0.32 * smoothstep(135.0, 520.0, d);
		haze = min(0.798, mix(sea_haze(d), far_mist, near_clear));
	} else if (mulch) {
		vec2 soil = world.xz;
		float grit = .31*grain(soil*13.)+.69*grain(soil*49.);
		dye *= .65+.34*grain(soil*6.)+.72*(grit-.5)*fine;
		dye *= .67+.33*smoothstep(.20,.57,length(local.xz));
		direct = max(direct,0.);
	} else if (wood) {
		vec2 bark = abs(n.x)>abs(n.z)?world.zy:world.xy;
		if (n.y>.92) { bark=world.xz; }
		float coarse = grain(bark*vec2(8.,2.4));
		float fissure = grain(bark*vec2(42.,4.)+coarse*.76);
		float ring = 1.0-abs(fract(local.y*4.65+.14*coarse)-.5)*2.0;
		float palm = palm_bark ? 1.-smoothstep(7.18,7.69,local.y) : 0.;
		dye *= .78+.33*coarse+(.65*(fissure-.5)-.26*pow(ring,5.)*palm)*fine;
		direct = max(direct,0.);
		light = .51+.19*n.y;
	} else {
		float sunward=clamp(.58+.4*n.y+.21*direct,0.,1.);
		float speckle=grain(p*5.9+grain(p*1.5)*.9)*.56+grain(p*13.7)*.44;
		dye *= .98+.24*(grain(p*2.22)-.5)+(.82*speckle-.39)*fine;
		if (inner && fine > 0.0) {
			vec2 branch=vec2(world.x*.91+world.z*.49,world.y*.906+world.z*.34-world.x*.23);
			float cluster=grain(branch*8.34)*.55+grain(vec2(world.z,world.x+world.y)*12.62)*.45;
			float edge = grain(branch*27.9);
			float flutter=clamp(2.55*(cluster+edge*.25-.42),0.,1.);
			dye *= mix(.96,.36+flutter*1.11,fine);
			direct+=fine*(flutter-.48)*.74;
		}
		dye *= mix(vec3(.70,.91,1.04),vec3(1.10,1.03,.88),sunward);
		light=.51+.19*n.y;
		direct=max(0.,direct*.81+.19)+.21*max(0.,-direct);
	}
	if (mountain && !ridge) {
		// Smoothly desaturate & harmonize MultiMesh mountain foliage with the pastel coastal-sage `ridge` peaks
		// so there is ZERO color or mist dividing line between front-slope shrubs and upper back-row ridges!
		float d_blend = smoothstep(42.0, 165.0, d);
		float seam_x = smoothstep(132.0, 198.0, abs(world.x));
		float seam_y = smoothstep(38.0, 96.0, world.y);
		float seam_n = smoothstep(725.0, 825.0, -world.z);
		float ridge_blend = clamp(max(d_blend * 0.82, max(seam_x * 0.90, max(seam_y * 0.85, seam_n * 0.90))), 0.0, 1.0);
		if (wood) {
			float bark_soft = smoothstep(95.0, 210.0, d);
			dye = mix(dye, vec3(0.13, 0.25, 0.13), bark_soft * 0.85);
		} else {
			// 1. Reduce excess green chroma (降低绿色色度) gently everywhere & further along upper/outer ridge seam
			float luma = dot(dye, vec3(0.299, 0.587, 0.114));
			dye = mix(dye, vec3(luma), mix(0.22, 0.44, ridge_blend));
			// 2. Pull foliage hue & brightness smoothly into the exact pastel coastal-sage `far_forest` tone of `ridge`
			vec3 sage_target = mix(vec3(0.135, 0.268, 0.122), vec3(0.175, 0.302, 0.138), clamp(0.45 + 0.55 * n.y, 0.0, 1.0));
			dye = mix(dye, sage_target, mix(0.26, 0.68, ridge_blend));
			// 3. Gently lift dark shadowed leaf undersides near the upper/outer seam so shrubs melt into `ridge` softly!
			light = mix(light, clamp(0.57 + 0.17 * max(n.y, 0.0), 0.48, 0.78), mix(0.20, 0.78, ridge_blend));
			direct = mix(direct, clamp(0.28 + 0.52 * max(dot(n, sun), 0.0) + 0.14 * max(-dot(n, sun), 0.0), 0.20, 0.92), mix(0.18, 0.72, ridge_blend));
		}
		// Match haze curve smoothly right across the outer/upper `ridge` transition seam (ZERO step discontinuity!)
		float near_clear_m = smoothstep(42.0, 160.0, d);
		float near_clear_r = 0.46 + 0.54 * smoothstep(70.0, 200.0, d);
		float seam_haze = clamp(max(seam_x, max(seam_y * 0.85, seam_n)), 0.0, 1.0);
		float near_clear = mix(near_clear_m, near_clear_r, seam_haze);
		float far_mist = 0.46 + 0.32 * smoothstep(135.0, 520.0, d);
		haze = min(0.798, mix(sea_haze(d), far_mist, near_clear));
	}
	ambient=dye*mix(vec3(.75,.82,.92),vec3(1.,1.07,1.11),light)*light;
	sun_color=dye*vec3(1.53,1.31,1.01)*direct;
	ALBEDO=summer_color(ambient,haze);
	ROUGHNESS=wood?.83:.68;
	SPECULAR=.16;
}

void light() {
	if (LIGHT_IS_DIRECTIONAL) {
		vec3 lit=summer_color(ambient+sun_color*ATTENUATION,haze);
		DIFFUSE_LIGHT+=max(lit/max(ALBEDO,vec3(.0001))-1.,vec3(0.));
	}
}
