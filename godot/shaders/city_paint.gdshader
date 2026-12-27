shader_type spatial;
render_mode cull_disabled, fog_disabled;

#include "res://shaders/city_common.gdshaderinc"
#include "res://shaders/city_paving.gdshaderinc"
#include "res://shaders/river_walk.gdshaderinc"

uniform int kind;
uniform vec3 pigment;
uniform bool use_vertex_paint = false;
uniform bool architectural_finish = false;
uniform bool festa_craft = false;
uniform float roof_height = -1.0;
uniform sampler2D quay_contact : filter_linear, repeat_disable, hint_default_white;
uniform sampler2D pool_contact : filter_linear, repeat_disable, hint_default_white;
uniform sampler2D film : filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D first_surface : filter_nearest, repeat_disable;
uniform bool receives_film = false;
varying vec3 wp;
varying vec2 lot_plane;
varying vec3 pane_id;
varying vec3 shade;
varying vec3 sunlight;
varying float haze;

void vertex() {
	lot_plane = VERTEX.xz;
	wp = city_position((MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz);
	pane_id = vec3(UV2,0.);
}

float oblong(vec2 p, vec2 half_size) {
	vec2 q = abs(p) - half_size;
	return length(max(q, vec2(0.0))) + min(max(q.x, q.y), 0.0);
}

vec3 relief_normal(vec3 p, vec3 normal, float height) {
	vec3 dx = dFdx(p);
	vec3 dy = dFdy(p);
	vec3 rx = cross(dy, normal);
	vec3 ry = cross(normal, dx);
	float determinant = dot(dx, rx);
	vec3 gradient = (dFdx(height) * rx + dFdy(height) * ry) * sign(determinant);
	return normalize(normal - gradient / max(abs(determinant), 0.00000001));
}

float contact(vec3 p, vec3 n) {
	float oc = 1.0;
	if (n.z > 0.68 && p.z > -0.09 && p.z < 0.078) {
		vec2 uv = (p.xy + vec2(61.0, -125.5)) / vec2(64.0, 32.0);
		if (all(lessThan(abs(uv - 0.5), vec2(0.49)))) {
			oc *= texture(quay_contact, uv).r;
		}
	}
	if (n.z > 0.72 && p.z < 0.178) {
		vec2 uv = (p.xy + vec2(111.0, 69.0)) / vec2(140.0, 90.0);
		float h = p.z < -0.6 ? p.z + 1.24 + 0.036 * (p.x + 12.5) : p.z;
		if ((h < 0.059 || kind == 11 || kind == 10) && all(lessThan(abs(uv - 0.5), vec2(0.498)))) {
			float edge = 1.0 - smoothstep(0.474, 0.498, max(abs(uv.x - 0.5), abs(uv.y - 0.5)));
			oc *= mix(1.0, texture(pool_contact, uv).r, edge * (kind == 32 || kind == 30 ? 0.97 : 0.74));
		}
	}
	return oc;
}

// Every receiver shares the same lens. The depth map is bottom-up, the PNG reel top-down.
void project_reel(vec3 p, vec3 n, vec3 base, float oc, float t, inout vec3 fill, inout vec3 ray) {
	vec3 beam = vec3(-31.1 - p.x, 57.309 - p.y, p.z - 2.408);
	vec2 uv = 0.5 + (beam.xz * (15.209 / beam.y) - vec2(0.0, 4.332)) / vec2(20.34, 8.94);
	vec2 edge = abs(2.0 * uv - 1.0);
	float radius = max(edge.x, edge.y);
	if (radius > 1.001) { return; }
	float first = 14.0 + 8.0 * texture(first_surface, uv).r;
	float lit = 1.0 - smoothstep(0.021, 0.055, beam.y - first);
	vec3 dye = pow(texture(film, vec2(uv.x, 1.0 - uv.y)).rgb, vec3(2.16));
	float pulse = 1.0 + 0.013 * sin(t * 30.7) + 0.008 * sin(t * 46.1);
	dye *= (1.0 - 0.071 * dot(edge, edge)) * pulse;
	if (kind == 47) {
		fill = mix(fill, vec3(0.006, 0.011, 0.012) + 1.15 * dye, lit);
		ray *= 1.0 - lit;
	} else {
		float facing = abs(dot(n, normalize(vec3(beam.xy, -beam.z))));
		float fade = (1.0 - smoothstep(0.948, 1.0, radius)) * lit * (0.54 + 0.46 * facing);
		vec3 reflected = dye * (0.59 + 0.47 * sqrt(base)) * (0.79 + 0.21 * oc);
		fill = mix(fill, fill * 0.225 + reflected + vec3(0.026, 0.022, 0.012), fade);
		ray *= 1.0 - 0.775 * fade;
	}
}

#include "res://shaders/street_finish.gdshaderinc"

void fragment() {
	vec3 n = normalize(city_axes(mat3(INV_VIEW_MATRIX) * NORMAL));
	vec3 v = normalize(city_axes(mat3(INV_VIEW_MATRIX) * VIEW));
	if (dot(v, n) < 0.0) { n = -n; }
	vec3 paving_base = vec3(0.0);
	bool paved = kind >= 54 && kind <= 58 && n.z > 0.91;
	if (paved) {
		vec2 plane = wp.xy;
		if (kind == 55) { plane = lot_plane; }
		if (kind == 57) { plane = UV; }
		float lift;
		paving_base = pavement(plane, wp.xy, use_vertex_paint ? COLOR.rgb : pigment, kind, lift);
		if (river_walk && kind == 54) {
			paving_base = waterfront(vec2(-wp.x-100.0,321.5-wp.y),wp.xy,paving_base,lift);
		}
		n = relief_normal(wp, n, lift);
	} else if (architectural_finish && (kind == 13 || kind == 50)) {
		vec2 p = abs(n.z) > 0.69 ? wp.xy : vec2(abs(n.x) > abs(n.y) ? wp.y : wp.x, wp.z);
		float footprint = max(length(dFdx(p)),length(dFdy(p)));
		float height = grain(p*28.0)*0.0015*(1.0-smoothstep(0.013,0.039,footprint))
				+ grain(p*7.0)*0.0028*(1.0-smoothstep(0.038,0.14,footprint));
		n = relief_normal(wp, n, height);
	}
	vec3 sun = normalize(vec3(-0.616, -0.57, 1.0));
	vec3 r = reflect(-v, n);
	float rim = pow(1.0 - clamp(dot(n, v), 0.0, 1.0), 4.0);
	float up = 0.5 + 0.5 * n.z;
	float room = (1.0 - smoothstep(-0.25, 0.95, oblong(wp.xy - vec2(0.0, 0.086), vec2(20.87, 11.14))))
			* (1.0 - smoothstep(5.8, 7.1, wp.z));
	vec3 amb = mix(vec3(0.484, 0.398, 0.323), vec3(0.596, 0.718, 0.826), up);
	amb = mix(amb, mix(vec3(0.309, 0.237, 0.201), vec3(0.365, 0.476, 0.511), up), room);
	amb += vec3(0.049, 0.069, 0.074) * max(0.0, 1.0 - abs(wp.x) / 23.0) * smoothstep(4.0, 10.0, wp.y);
	amb *= mix(0.923, 1.077, 0.5 * n.x - 0.48 * n.y + 0.5);
	float oc = contact(wp, n);
	vec3 dye = (kind == 49 || use_vertex_paint) ? COLOR.rgb : pigment;
	vec3 base = pow(max(dye, vec3(0.007)), vec3(2.16));
	vec3 ray = vec3(1.65, 1.411, 1.129) * max(0.0, dot(n, sun));
	float glaze = 0.012;
	float surface_roughness = 1.0;
	float surface_specular = 0.0;
	vec2 surf = abs(n.z) > 0.69 ? wp.xy : vec2(abs(n.x) > abs(n.y) ? wp.y : wp.x, wp.z);
	haze = sea_haze(length(VERTEX));

	if (paved) {
		base = paving_base;
		surface_roughness = 0.83;
		surface_specular = 0.14;
		glaze = 0.021;
	} else if (kind == 64) {
		vec2 plan=vec2(-wp.x-100.,321.5-wp.y);
		base=hill_wood(plan,length(fwidth(plan)));
		surface_roughness=.61;
		surface_specular=.21;
	} else if (kind == 66) {
		base = vec3(.034,.211,.195);
		surface_roughness = .41;
		surface_specular = .34;
	} else if (kind == 65) {
		vec2 plan=vec2(-wp.x-100.,321.5-wp.y);
		float px=length(fwidth(plan));
		vec2 stone=vec2(abs(plan.x+.461),abs(plan.y-603.5));
		if (abs(n.z)>.55) {
			float course=city_course(stone-vec2(7.20,2.37),vec2(.737,.406),.009,px);
			base=vec3(.435,.394,.316)*(.956+.085*grain(plan*3.)-.31*course);
			base=mix(base,vec3(.072,.267,.241),ribbon(stone.y-2.51,.081,px));
			base=mix(base,vec3(.533,.334,.139),ribbon(stone.y-2.625,.024,px));
		} else {
			base=city_mineral(vec3(.402,.367,.288),surf,n,wp.z,px,true);
		}
		surface_roughness=.84;
	} else if (kind == 63) {
		vec2 q=vec2(-wp.y,wp.z+1.974);
		float px=max(.001,length(fwidth(q)));
		float mottled=grain(q*vec2(3.8,.96));
		float damp=1.-smoothstep(.14,.61,q.y+.16*(mottled-.5));
		float joint=city_course(q,vec2(1.62,.415),.009,px);
		float furrow=city_course(q,vec2(5.9,2.08),.013,px);
		base*=.98+.092*(grain(q*6.)-.5)+.124*(mottled-.5);
		base*=1.-.22*joint-.10*furrow;
		base=mix(base,vec3(.026,.083,.091),damp*.46);
		surface_roughness=mix(.81,.47,damp);
	} else if (roof_height>0. && n.z>.995 && abs(wp.z-roof_height)<.028) {
		float pixel=length(fwidth(lot_plane));
		float seam=city_course(lot_plane,vec2(1.37,.787),.009,pixel);
		base=mix(vec3(.389,.368,.313),base,.108)*(.97+.07*grain(lot_plane*2.38)-.172*seam);
	} else if (kind == 58) {
		base = city_mineral(base * 0.86, surf, n, wp.z, length(fwidth(surf)), true);
		surface_roughness = 0.82;
		surface_specular = 0.14;
	} else if (kind == 59) {
		// Bridges and mosaics already have individually cut stones.
		float detail = 1.0 - smoothstep(0.01, 0.065, length(fwidth(surf)));
		base *= 0.758 + 0.087 * (grain(surf * 3.4) - 0.5) + detail * 0.12 * (grain(surf * 31.0) - 0.5);
		surface_roughness = 0.79;
		surface_specular = 0.17;
	} else if (kind == 10 || kind == 11 || kind == 13 || kind == 49) {
		if (kind == 13 && architectural_finish) {
			base=city_mineral(base,surf,n,wp.z,length(fwidth(surf)),false);
		} else {
			base *= 0.935 + (grain(surf * 9.0) - 0.5) * 0.108 + (grain(surf * 46.0) - 0.5) * 0.106;
		}
	} else if (kind == 12) {
		base *= 0.876 + 0.195 * grain(surf * vec2(1.37, 42.0));
		if (architectural_finish) { surface_roughness = 0.62; surface_specular = 0.26; }
		glaze = 0.036;
	} else if (kind >= 30 && kind <= 32) {
		float stain = grain(surf * 0.86) * 0.56 + grain(surf * 4.1) * 0.31 + grain(surf * 17.3) * 0.13;
		float edge = 0.0;
		if (kind == 31) { edge = 0.366 * (1.0 - smoothstep(0.015, 0.192, abs(wp.z + 0.268 + 0.067 * grain(surf * 18.0)))); }
		if (kind == 30) { edge = 0.26 * smoothstep(-1.34, 0.17, oblong(wp.xy - vec2(0.0, 1.15), vec2(12.5, 6.25))); }
		float mud = clamp((stain - 0.237) * 1.17 + edge, 0.0, 1.0);
		if (kind == 32) {
			float line = length(vec2(max(0.0, abs(wp.x - 1.695) - 0.45), wp.y + 6.835));
			mud *= 0.09 + 0.91 * smoothstep(0.23, 0.352, line);
		}
		base = mix(base, vec3(0.15, 0.103, 0.061), (kind == 32 ? 0.64 : 0.56) * mud);
		base *= 1.0 + 0.09 * (grain(surf * 37.0) - 0.5);
		glaze = kind == 32 ? 0.022 : 0.086;
	} else if (kind == 8 || kind == 9) {
		base *= mix(0.442, 1.076, smoothstep(-0.114, 0.51, r.z));
		glaze = 0.37;
	} else if (kind == 38) {
		base *= 0.7 + pow(max(r.z, 0.0), 2.0) * 1.713;
		glaze = 0.36 + 0.29 * smoothstep(0.25, 0.38, r.z);
	} else if (kind == 39) {
		if (use_vertex_paint && architectural_finish) {
			vec2 uv = clamp(UV,vec2(0.),vec2(1.));
			base = street_pane(wp,n,v,r,uv,pane_id,dye,rim);
			ray *= .51;
			glaze = .118;
			surface_roughness = .18;
			surface_specular = .38;
		} else if (architectural_finish) {
			float fresnel = pow(1.0-clamp(dot(n,v),0.0,1.0),4.0);
			vec3 sky = mix(vec3(0.064,0.092,0.091),vec3(0.28,0.40,0.45),smoothstep(-0.25,0.28,r.z));
			base = mix(base*0.24,sky,0.31+0.46*fresnel);
			glaze = 0.22;
			surface_roughness = 0.21;
			surface_specular = 0.43;
		} else {
			base *= mix(0.46, 1.17, smoothstep(-0.19, 0.38, r.z));
			glaze = 0.091;
		}
	} else if (kind == 14) {
		glaze = 0.147;
	} else if (kind == 33) {
		// Pass A v4: Proximity-clearing coastal mist (crisp 0-55m near mountain foot, serene coastal mist 140m+ from city)
		// + stripe-free C1-smooth coastal granite/limestone crags & lush continuous tropical hillside turf!
		float d_hill = length(VERTEX);
		float px_h = max(length(dFdx(wp)), length(dFdy(wp)));
		float mid_f = 1.0 - smoothstep(0.16, 0.90, px_h);
		float near_f = 1.0 - smoothstep(0.025, 0.22, px_h);
		float far_soft = smoothstep(70.0, 195.0, d_hill);

		// Aperiodic domain-warped 3D coordinates (zero horizontal sin() contour rings!)
		vec2 p_rot = vec2(wp.x * 0.86 - wp.y * 0.51, wp.x * 0.51 + wp.y * 0.86);
		vec2 warp_v = vec2(
			grain(p_rot * 0.028 + vec2(4.1, -1.7)) - 0.5,
			grain(p_rot * 0.028 + vec2(-2.9, 6.3)) - 0.5
		) * 14.0;
		vec2 q_xy = p_rot + warp_v;

		// Multi-octave organic macro patches + smooth rock outcrops (0.6m..40m)
		float macro_patch = grain(q_xy * 0.036) * 0.58 + grain(q_xy * 0.088 + vec2(3.2, -5.1)) * 0.42;
		float smooth_rock = grain(vec2(q_xy.x * 0.16, wp.z * 0.22 + q_xy.y * 0.08)) * 0.56
				+ grain(vec2(q_xy.y * 0.34 - q_xy.x * 0.19, wp.z * 0.40)) * 0.44;
		float crack = 1.0 - smoothstep(0.04, 0.24, abs(grain(vec2(q_xy.x * 0.45, wp.z * 0.58 + q_xy.y * 0.22)) - 0.5));
		float fine_grit = grain(vec2(wp.x * 1.45 + wp.y * 0.95, wp.z * 1.85)) * 0.55
				+ grain(vec2(wp.x * 4.2 - wp.y * 3.6, wp.z * 5.1)) * 0.45;
		float turf_clump = grain(q_xy * 0.22 + vec2(1.7, 4.3)) * 0.52
				+ grain(wp.xy * 0.95 + vec2(-3.1, 2.4)) * 0.30
				+ fine_grit * 0.18;

		// Organic rock-vs-meadow mask: lush forested hillside dominates, weathered stone breaks out cleanly on true steep ribs!
		float slope = 1.0 - clamp(n.z, 0.0, 1.0);
		float rock_drive = slope * 1.38 + (macro_patch - 0.48) * 0.72 + (smooth_rock - 0.50) * 0.30;
		float rock_m = smoothstep(0.43, 0.70, rock_drive);

		// Deep, velvety sunlit coastal hillside meadow (harmonized with promenade_grass & softly calmed at mid-far distance)
		vec3 turf_shade = vec3(0.068, 0.166, 0.064);
		vec3 turf_mid   = vec3(0.122, 0.252, 0.084);
		vec3 turf_sun   = vec3(0.198, 0.318, 0.112);
		vec3 turf_col = mix(turf_shade, turf_mid, smoothstep(0.18, 0.62, turf_clump));
		turf_col = mix(turf_col, turf_sun, smoothstep(0.58, 0.92, turf_clump) * 0.62);
		turf_col = mix(turf_col, base * vec3(0.84, 0.98, 0.74), mix(0.14, 0.32, far_soft));
		float soil_speck = smoothstep(0.68, 0.92, grain(wp.xy * 0.55 + vec2(7.1, -2.3)));
		turf_col = mix(turf_col, vec3(0.165, 0.148, 0.102), soil_speck * 0.20 * mid_f * (1.0 - far_soft * 0.6));
		turf_col *= 0.88 + 0.26 * (fine_grit - 0.5) * near_f;

		// Weathered coastal granite / warm olive-limestone crags (rich enough never to look chalky behind ridge canopies!)
		float rock_val = clamp(smooth_rock * 0.74 + (fine_grit - 0.5) * 0.28 * near_f - crack * 0.12 * mid_f, 0.0, 1.0);
		vec3 rock_col = mix(vec3(0.145, 0.165, 0.148), vec3(0.285, 0.282, 0.244), smoothstep(0.14, 0.58, rock_val));
		rock_col = mix(rock_col, vec3(0.375, 0.365, 0.314), smoothstep(0.58, 0.94, rock_val));
		rock_col = mix(rock_col, vec3(0.32, 0.26, 0.19), smoothstep(0.62, 0.88, macro_patch) * smooth_rock * 0.18);
		rock_col = mix(rock_col, turf_shade * 1.18, smoothstep(0.72, 0.88, n.z) * 0.52);
		rock_col *= 1.0 - crack * 0.10 * mid_f;

		base = mix(turf_col, rock_col, rock_m);
		// Grounded mossy-earth contact band along the upstream plaza base (wp.z ~ 8.0)
		float foot_contact = 1.0 - smoothstep(0.0, 1.80, max(0.0, wp.z - 7.85));
		base *= mix(1.0, 0.78, foot_contact * 0.72);

		// C1-smooth multi-scale relief normals (crisp tactile turf & stone up close, smooth serene slopes afar!)
		float h_turf = turf_clump * 0.16 + (fine_grit - 0.5) * 0.075 * near_f;
		float h_rock = smooth_rock * 0.38 + (fine_grit - 0.5) * 0.11 * near_f;
		float hill_h = mix(h_turf, h_rock, rock_m) * (0.18 + 0.82 * mid_f) * (1.0 - 0.45 * far_soft);
		n = relief_normal(wp, n, hill_h * 0.64);

		// Realistic coastal sun + sky ambient bounce matching buildings & stone paving!
		up = 0.5 + 0.5 * n.z;
		amb = mix(vec3(0.39, 0.38, 0.34), vec3(0.57, 0.70, 0.81), up);
		amb *= mix(0.92, 1.08, 0.5 * n.x - 0.48 * n.y + 0.5);
		ray = vec3(1.56, 1.35, 1.09) * max(0.0, dot(n, sun));
		glaze = 0.010;
		surface_roughness = mix(0.90, 0.78, rock_m);
		surface_specular = mix(0.08, 0.16, rock_m);

		// Proximity-clearing coastal mist: crystal clear when walking close (0-55m),
		// gently returning to serene summer sea-mist when glancing from city streets (140-500m)!
		float near_clear = smoothstep(42.0, 160.0, d_hill);
		float far_mist = 0.47 + 0.31 * smoothstep(135.0, 520.0, d_hill);
		haze = min(0.798, mix(sea_haze(d_hill), far_mist, near_clear));
	} else if (kind == 34) {
		amb *= 1.026;
		ray *= 0.883;
	} else if (kind == 40) {
		glaze = 0.47;
		amb += vec3(0.15, 0.12, 0.067) * smoothstep(-0.07, 0.3, r.z);
	} else if (kind == 41) {
		glaze = 0.175;
		amb += vec3(0.098, 0.081, 0.069);
	} else if (kind == 42) {
		amb += vec3(1.85, 1.69, 1.46);
	} else if (kind == 50) {
		base=city_mineral(base,surf,n,wp.z,length(fwidth(surf)),true);
		surface_roughness = 0.82;
		surface_specular = 0.14;
	} else if (kind == 51) {
		float fibers = grain(surf*vec2(19.0,0.64));
		float keep=1.-smoothstep(.018,.07,length(fwidth(surf)));
		base *= .75+.294*fibers + keep*(.09*cos(surf.x*98.+fibers*8.)+.145*(grain(surf*vec2(77.,3.1))-.5));
		surface_roughness = 0.63;
		surface_specular = 0.25;
		glaze = 0.037;
	} else if (kind == 52) {
		base *= mix(0.68,1.13,smoothstep(-0.19,0.36,r.z));
		base *= 0.96 + 0.07*grain(surf*7.0);
		surface_roughness = 0.39;
		surface_specular = 0.42;
		glaze = 0.28;
	} else if (kind == 53) {
		// Work in the roof's own horizontal axes so courses follow the ridge.
		bool flat_roof = abs(n.z)>0.994;
		vec2 tile = lot_plane * (flat_roof ? vec2(0.78,0.48) : vec2(3.65,2.86));
		vec2 px = max(fwidth(tile),vec2(0.001));
		if (!flat_roof) { tile.y += mod(floor(tile.x),2.0)*0.5; }
		vec2 cell = fract(tile);
		vec2 seam = vec2(1.0)-smoothstep(vec2(0.006),vec2(0.042)+px,min(cell,1.0-cell));
		float keep = 1.0-smoothstep(0.065,0.46,max(px.x,px.y));
		float joint = max(seam.x,seam.y);
		float fleck = flat_roof ? 0.066 : 0.14;
		base *= mix(0.941,(0.91+grain(floor(tile))*fleck)*(1.0-joint*(flat_roof ? 0.146 : 0.24)),keep);
		surface_roughness = 0.73;
		surface_specular = 0.20;
	}

	if (festa_craft && (kind == 0 || kind == 14 || kind == 40 || kind == 41)) {
		// Show-stopping freshly lacquered carnival craft: vibrant, punchy festive chroma that cuts
		// cleanly through coastal distance haze (never paler than foreground houses!), paired with
		// real enameled sheet-metal micro-grain, painted timber relief & gleaming brushed brass.
		vec3 wp_craft = wp;
		float px_c = max(0.001, length(fwidth(surf)));
		float fine_c = 1.0 - smoothstep(0.015, 0.11, px_c);
		float macro_c = grain(wp_craft.xy * 0.44 + vec2(wp_craft.z * 0.31, -wp_craft.z * 0.24)) * 0.62
				+ grain(wp_craft.xz * 0.85 + vec2(-wp_craft.y * 0.37, 2.1)) * 0.38;
		float panel_c = grain(surf * 3.2 + vec2(1.7, -2.3)) * 0.58 + grain(surf * 12.0) * 0.42;
		float grit_c = grain(surf * 34.0) * 0.55 + grain(surf * 78.0) * 0.45;
		float craft_h = ((panel_c - 0.5) * 0.0028 + (grit_c - 0.5) * 0.0016 * fine_c);
		n = relief_normal(wp, n, craft_h);
		up = 0.5 + 0.5 * n.z;
		ray = vec3(1.65, 1.411, 1.129) * max(0.0, dot(n, sun));

		// Smart vibrance boost on colored carnival pigments (+14% chroma, zero fade!), keeping whites pure sunlit porcelain.
		float lum = dot(base, vec3(0.2126, 0.7152, 0.0722));
		float mx = max(base.r, max(base.g, base.b));
		float mn = min(base.r, min(base.g, base.b));
		float sat = (mx - mn) / max(mx, 0.001);
		float boost = (kind == 40) ? 1.08 : mix(1.0, 1.16, smoothstep(0.08, 0.42, sat));
		base = clamp(mix(vec3(lum), base, boost), vec3(0.004), vec3(1.18));

		// Crisp luminous porcelain-ivory whites (daisy petals, frosting, carousel horse) — zero dinginess.
		float white_mask = smoothstep(0.50, 0.90, lum) * (1.0 - smoothstep(0.05, 0.18, sat));
		base = mix(base, base * vec3(1.01, 1.00, 0.98), white_mask * 0.35);

		// Tactile freshly-painted lacquer grain + cheerful sculptural depth.
		float patina = 1.02 + (macro_c - 0.5) * 0.095 + (panel_c - 0.5) * 0.072 + (grit_c - 0.5) * 0.068 * fine_c;
		patina *= mix(0.945, 1.055, up);
		base *= patina;

		// Keep distant sky floats & horn towers punchy against coastal sky haze so they stay the unmistakable star!
		haze *= 0.62;

		if (kind == 40) {
			// Gleaming brushed carnival gold & warm polished brass.
			float brush = grain(vec2(surf.x * 46.0 + surf.y * 6.0, surf.y * 12.0));
			base *= mix(vec3(1.06, 0.99, 0.88), vec3(1.0), 0.30) * (0.95 + 0.14 * brush * fine_c);
			glaze = 0.42;
			surface_roughness = 0.28;
			surface_specular = 0.48;
		} else if (kind == 41) {
			// Full cheerful luminance on bow, strawberry, cake, horse, daisy & horn tubes with real satin enamel sheen.
			glaze = 0.082;
			surface_roughness = 0.42;
			surface_specular = 0.30;
		} else if (kind == 14) {
			// Crisp freshly baked carnival enamel sheen.
			glaze = 0.095;
			surface_roughness = 0.39;
			surface_specular = 0.34;
		} else {
			// Freshly painted fairground steel & timber.
			glaze = 0.040;
			surface_roughness = 0.62;
			surface_specular = 0.20;
		}
	}

	// Warm strip of light beneath the counter and the reflected sky over the quay.
	vec3 gloss = vec3(0.0);
	if (abs(wp.x + 29.0) < 26.0 && wp.y > 132.8 && wp.y < 149.0 && wp.z < 14.8 && wp.z > -0.05) {
		vec3 p = vec3(-29.0 - wp.x, 141.5 - wp.y, wp.z);
		float cove = smoothstep(-3.47, 2.59, p.y) * (1.0 - smoothstep(3.13, 3.41, p.z));
		float reach = smoothstep(-6.0, -2.81, p.y) * (1.0 - smoothstep(7.3, 8.56, p.y));
		vec3 q = vec3(0.0, p.y - 4.591, 3.148 - p.z);
		float bounce = max(0.0, dot(normalize(q + vec3(0.001, 0.0, 0.0)), n));
		amb *= 1.0 - 0.49 * cove;
		amb += vec3(0.887, 0.704, 0.395) * cove * (0.17 + 0.83 * bounce) / (1.0 + 0.479 * dot(q, q));
		amb += vec3(0.193, 0.144, 0.105) * max(n.y, 0.0) * (1.0 - cove) * reach;
		if (kind == 14 || kind == 40 || kind == 45 || kind == 39) {
			float band = smoothstep(0.06, 0.22, r.z) * (1.0 - smoothstep(0.29, 0.44, r.z)) * max(0.0, r.y);
			float bar = smoothstep(0.961, 0.998, dot(normalize(q.yz + 0.0001), normalize(r.yz + 0.0001))) * smoothstep(0.0, 0.52, r.z);
			gloss = glaze * (vec3(0.32, 0.58, 0.69) * band + vec3(0.67, 0.54, 0.30) * bar * cove) * oc;
		}
	}

	shade = base * amb * oc + gloss + glaze * (rim * 0.421 + smoothstep(0.58, 0.91, r.z) * 0.085);
	sunlight = base * ray * (0.71 + 0.29 * oc) + glaze * 1.65 * pow(max(dot(reflect(-sun, n), v), 0.0), 48.0);
	if (kind == 44 || kind == 45) {
		float scan = cos(wp.z * 728.0);
		shade = kind == 44 ? base * (1.12 + 0.118 * scan) : base * (0.62 + 0.041 * scan) + 0.007 + 0.14 * rim + 0.11 * gloss;
		sunlight = vec3(0.0);
	} else if (kind == 46) {
		shade += base * 0.49;
	} else if (kind == 48) {
		// Only the six pairs of small sockets chase. Lettering stays steady.
		if (wp.z < 5.01) {
			float bulb = floor((wp.z - 3.646) / 0.21);
			float phase = fract(TIME / 3.6 - bulb / 6.0);
			float heat = pow(0.5 + 0.5 * cos(phase * 6.283185), 3.0);
			shade = mix(vec3(0.68, 0.155, 0.049), vec3(3.95, 2.18, 0.44), heat);
			sunlight *= 0.09;
		} else {
			shade += base * 3.05;
		}
	} else if (kind >= 5 && kind <= 7) {
		shade += base * (kind == 6 ? 3.05 : 1.67);
	} else if (kind >= 20 && kind < 28) {
		shade += base * (kind < 24 ? 0.12 : 0.70);
	}
	if (architectural_finish && kind == 13) {
		surface_roughness = 0.87;
		surface_specular = 0.15;
	} else if (architectural_finish && kind == 14) {
		surface_roughness = 0.46;
		surface_specular = 0.34;
	}
	if (receives_film) {
		project_reel(wp, n, base, oc, TIME, shade, sunlight);
	}
	// Keep the diffuse fill in ALBEDO so contact shadows can reach it.
	ALBEDO = summer_color(shade, haze);
	ROUGHNESS = surface_roughness;
	SPECULAR = surface_specular;
}

// The engine supplies the moving, cascaded sun shadow. Apply it before the film curve.
void light() {
	if (LIGHT_IS_DIRECTIONAL) {
		vec3 lit = summer_color(shade + sunlight * ATTENUATION, haze);
		DIFFUSE_LIGHT += max(lit / max(ALBEDO, vec3(0.0001)) - 1.0, vec3(0.0));
		if (architectural_finish && (kind == 13 || kind == 14 || kind == 39 || (kind >= 50 && kind <= 53))) {
			float gain = kind == 14 ? 0.082 : (kind == 52 ? 0.143 : 0.014);
			float power = kind == 14 ? 54.0 : 13.0;
			vec3 half_vec = normalize(LIGHT + VIEW);
			float facing = max(dot(NORMAL, LIGHT), 0.0);
			float highlight = pow(max(dot(NORMAL, half_vec), 0.0), power);
			SPECULAR_LIGHT += LIGHT_COLOR * ATTENUATION * gain * facing * highlight;
		}
	}
}

