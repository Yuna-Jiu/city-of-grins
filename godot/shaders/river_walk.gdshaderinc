// East / north metres. Four channels follow the actual coping at 2 m
// intervals: mainland, island west, island east, mainland. No extra floor.
uniform sampler2D bank_edges : filter_linear, repeat_disable;
uniform bool river_walk = false;

float soft_min(float a, float b, float radius) {
	float h = max(radius - abs(a-b), 0.0) / radius;
	return min(a,b) - h*h*radius*0.25;
}

float ribbon(float d, float half_width, float pixel) {
	return clamp((half_width - abs(d)) / pixel + 0.5, 0.0, 1.0)
			* min(1.0, 2.0*half_width / pixel);
}

float round_end(vec2 q, float radius) {
	q += radius;
	return length(max(q,vec2(0.0))) + min(0.0,max(q.x,q.y)) - radius;
}

#include "res://shaders/fair_courts.gdshaderinc"
#include "res://shaders/upper_walk.gdshaderinc"
#include "res://shaders/coastal_surfaces.gdshaderinc"

const vec2 ALLEYS[] = {vec2(-66.94,337.96),
	vec2(-65.85,337.54),
	vec2(-64.80,337.03),
	vec2(-63.79,336.36),
	vec2(-60.61,333.85),
	vec2(-59.55,333.14),
	vec2(-57.48,332.00),
	vec2(-55.41,331.12),
	vec2(-54.35,330.79),
	vec2(-53.27,330.57),
	vec2(-52.17,330.46),
	vec2(-42.52,329.98),
	vec2(-40.69,329.95),
	vec2(-39.18,329.65),
	vec2(-37.32,329.10),
	vec2(-36.48,328.79),
	vec2(-35.83,328.50),
	vec2(-35.41,328.21),
	vec2(-35.18,327.88)};

// The inlay follows the former alley centreline. The original stack of
// separate white, green and brass planes is now one detail on the paving.
vec2 inlay_segment(vec2 p, vec2 a, vec2 b, float start) {
	vec2 e=b-a;
	float t=clamp(dot(p-a,e)/dot(e,e),0.,1.);
	return vec2(length(p-a-e*t),start+length(e)*t);
}

vec3 alley_mosaic(vec2 p,vec3 stone,float px,inout float relief) {
	if (p.x< -71. || p.x> -34. || p.y<326. || p.y>340.) { return stone; }
	vec2 best=vec2(100.,0.);
	vec2 a=vec2(-69.48,338.77);
	float start=0.;
	// Fewer, larger stone insets follow the curve into both rounded end caps.
	for (int i=0;i<ALLEYS.length();i++) {
		vec2 b=ALLEYS[i];
		vec2 here=inlay_segment(p,a,b,start);
		if(here.x<best.x) { best=here; }
		start+=length(b-a);
		a=b;
	}
	float u=best.x;
	float reach=1.-smoothstep(.47-px*.5,.47+px*.5,u);
	float axis=min(length(p-vec2(-69.48,338.77)),length(p-a));
	float medallion=min(axis,length(vec2(u,mod(best.y+.87,1.74)-.87)));
	if (best.y>start-.83) { medallion=axis; }
	vec3 inlay=vec3(.57,.506,.385);
	inlay=mix(inlay,vec3(.067,.286,.261),ribbon(u-.31,.085,px));
	inlay=mix(inlay,vec3(.328,.193,.076),ribbon(u-.435,.015,px));
	inlay=mix(inlay,vec3(.579,.264,.063),1.-smoothstep(.113-px*.5,.113+px*.5,medallion));
	inlay=mix(inlay,vec3(.781,.494,.123),1.-smoothstep(.081-px*.5,.081+px*.5,medallion));
	relief*=1.-reach;
	return mix(stone,inlay*(.94+.11*grain(p*2.)),reach);
}


// Pale aprons at the arcades. The arcade follows its own column line;
// the opposite side of the apron runs parallel to the river.
float arcade_apron(vec2 local, float d) {
	float side = abs(local.x) - 11.55;
	float front = round_end(vec2(side, max(10.2-d,8.39-local.y)), 1.52);
	float entry = round_end(vec2(abs(local.x)-2.17, max(8.18-d,d-14.0)),0.32);
	return soft_min(front,entry,1.68);
}

vec3 waterfront(vec2 site, vec2 ground, vec3 base, inout float height) {
	float x = site.x;
	float n = site.y;
	vec4 wall = textureLod(bank_edges, vec2((0.5 + (n - 170.0) * 0.5) / float(textureSize(bank_edges,0).x), 0.5), 0.0);
	bool west = x < (wall.x + wall.y) * 0.5;
	bool east = x > (wall.z + wall.w) * 0.5;
	bool island = !east && !west;
	float left = island ? x-wall.y : wall.x-x;
	float right = island ? wall.z-x : x-wall.w;
	bool near_west = west || (island && left < right);
	float d = near_west ? left : right;
	// Distant inland streets, hills and the dam keep the city stone.
	float px = max(0.001, length(fwidth(site)));
	base = coastal_ground_inland(site, ground, west, d, base, px, height);
	if (d > 5.4) { base = fair_courts(site,base,px); }
	base = alley_mosaic(site,base,px,height);
	if (n >= 483.0) { return upper_street(site,ground,base,px,height); }
	if ((n > 178.0 && n < 431.5 && d > 11.0 &&
			!(west && n > 376.0 && n < 406.0 && d < 25.0))) {
		return base;
	}
	float edge = d-3.55;
	// Oak 006 relocated cleanly to canal-side d=2.15m -> keep West turquoise ribbon 100% straight!
	// A tangent from each bank to the replay circle. No S-turn on the
	// tapering east side. Keep the old flower as the only target in the plaza.
	if (island && n > 423.0) {
		vec2 q = site - vec2(6.16,444.74);
		if (n < 444.74) {
			float t = clamp((n-424.0)/20.74,0.0,1.0);
			// Hermite join: follow the river, then arrive vertically at the ring.
			float east_line = mix(24.02,13.58,t*t*(3.0-2.0*t))-8.79*t*(1.0-t)*(1.0-t);
			float west_line = mix(-0.78,-1.26,t*t*(3.0-2.0*t))-0.9*t*(1.0-t)*(1.0-t);
			edge = mix(edge,min(x-west_line,east_line-x),smoothstep(423.0,427.0,n));
		} else {
			edge = 7.42-length(q);
		}
	}
	// On West Bank (n in [179, 474]), the continuous zero-guardrail coastal asphalt boulevard
	// replaces the old terracotta brick lane (d in [4.65, 9.25]). Keep the waterside turquoise
	// mosaic ribbon sleek along the canal, opening cleanly at Bridge 1 (n=238) & Bridge 2 (n=316)
	// straight onto the road's zebra crosswalks!
	float cross_st = near_west ? min(abs(n-238.0)-3.2,abs(n-316.0)-2.4)
	                           : min(abs(n-286.0)-3.0,abs(n-390.0)-2.8);
	float landing_d = west ? 3.55 : (island ? 7.39 : 10.1);
	float landing = round_end(vec2(cross_st, d - landing_d), west ? 0.65 : 1.92);
	float bridge = west ? max(edge, -cross_st - 0.55) : soft_min(edge, landing, 1.86);
	if (!island) {
		bridge = soft_min(bridge,484.37-n,2.3);
	}
	float apron = soft_min(bridge,n-176.6,1.6);
	float reach = 1.0-smoothstep(485.2,488.0,n);
	float row = island ? 5.51 : 8.56;
	float clay = (island || west) ? 0.0 : smoothstep(5.5,5.56,d);
	// Lot 17: local X follows five bays, Y points out of the shopfront.
	vec2 local = mat2(vec2(0.104528,0.994522),vec2(0.994522,-0.104528))*(site-vec2(-46.0,392.0));
	float terrace = west ? arcade_apron(local,d) : 100.0;
	float px_apron = max(0.001, fwidth(apron));
	float px_d = max(0.001, fwidth(d));
	float px_terrace = max(0.001, fwidth(terrace));
	float fine = 1.0 - smoothstep(0.08, 0.42, px_apron * 1.8 + px * 0.28);
	float court = (1.0-smoothstep(-0.06,0.06+px_terrace,terrace))*smoothstep(9.72,9.82,d);
	float threshold = 1.0-smoothstep(0.24,0.24+px_apron,apron);
	float field = max(max(1.0-smoothstep(row+0.06,row+0.15+px_d,d),threshold),court);
	// One stone bond continues under the bridge fan, seating and inland street.
	// Only the actual clay lane and the arcade change the paving coordinates.
	vec3 dye = mix(vec3(0.902,0.682,0.561),vec3(0.873,0.835,0.744),court);
	vec2 plane = vec2(d,n);
	if (court > 0.5) { plane = local; }
	float rise;
	vec3 special = pavement(plane,ground,dye,60,rise);
	float accent = max(clay * smoothstep(-.04,.04+px_apron,apron),court);
	vec3 paving = mix(base,special,accent);
	rise = mix(height,rise,accent);
	vec3 milk = vec3(0.646,0.57,0.428);
	vec3 teal = vec3(0.055,0.302,0.28);
	vec3 jade = vec3(0.146,0.45,0.404);
	vec3 bronze = vec3(0.455,0.268,0.096);
	// Small ivory lozenges in a jade ribbon. Use directional fwidth(apron) & fwidth(d)
	// so receding ribbons and borders stay crisp instead of smearing at grazing angles.
	float hem = ribbon(apron,0.266,px_apron);
	float band = ribbon(apron,0.188,px_apron);
	float straight = 1.0-smoothstep(0.005,0.038,abs(apron-(d-3.55)));
	float horizontal = 1.0-smoothstep(0.005,0.038,abs(apron-min(cross_st,n-176.6)));
	float tangent = abs(fract((horizontal>0.50 ? x : n) / 0.82)-0.5);
	float tessera = ribbon(tangent*0.82+abs(apron)*1.35,0.138,max(px_apron, px*0.45))*fine*max(straight,horizontal);
	float rail = ribbon(abs(apron)-0.205,0.018,px_apron);
	vec3 trim = mix(jade,teal,0.46+0.12*sin(n*2.4));
	paving = mix(paving,milk,hem);
	paving = mix(paving,mix(trim,milk,tessera),band);
	paving = mix(paving,bronze,rail);
	float inside = ribbon(d-5.53,0.143,px_d);
	float outside = ribbon(d-row,0.154,px_d);
	float side_trim = west ? 0.0 : max(inside,outside)*smoothstep(0.25,0.30,apron);
	if (island) { side_trim *= 1.0-smoothstep(422.0,430.0,n); }
	paving = mix(paving,milk,side_trim);
	paving = mix(paving,vec3(0.236,0.166,0.104),
				 max(ribbon(d-5.49,0.035,px_d),ribbon(d-row-0.05,0.035,px_d))*side_trim);
	paving = mix(paving,vec3(0.455,0.41,0.339),ribbon(d-0.33,0.156,px_d));
	paving = mix(paving,teal,ribbon(d-0.54,0.042,px_d));
	// Carry only the centre arch through to the street. Let the two seating
	// areas read as a pair, without outlining individual bays.
	float bay = abs(local.x);
	float gate = 1.0-smoothstep(2.04,2.18,bay);
	float frame_mask = court*smoothstep(8.7,8.85,d)*(1.0-gate*(1.0-smoothstep(8.94,9.22,local.y)));
	float frame = ribbon(terrace+0.16,0.17,px)*frame_mask;
	float axes = abs(bay-2.445);
	float bays = court*(1.0-smoothstep(-0.65,-0.42,terrace));
	paving = mix(paving,paving*vec3(0.883,0.936,0.955),smoothstep(2.40,2.49,bay)*court);
	paving = mix(paving,vec3(0.546,0.494,0.381),ribbon(axes,0.077,px)*bays);
	paving = mix(paving,vec3(0.218,0.26,0.211),ribbon(axes,0.016,px)*bays);
	paving = mix(paving,milk,frame);
	paving = mix(paving,vec3(0.135,0.269,0.237),ribbon(terrace+0.14,0.069,px)*frame_mask);
	paving = mix(paving,bronze,ribbon(terrace+0.36,0.026,px)*frame_mask);
	// Two quiet record grooves finish the flower independently of the bank
	// approach. Both sides now end at the same circle, including the shop side.
	if (island && n>436.0) {
		float radius = length(site - vec2(6.16,444.74));
		float ring = ribbon(radius-7.42,0.264,px);
		float rim = max(ribbon(radius-6.48,0.047,px),ribbon(radius-6.79,0.034,px));
		paving = mix(paving,milk,ring);
		paving = mix(paving,mix(jade,teal,0.47),ribbon(radius-7.42,0.188,px));
		paving = mix(paving,bronze,ribbon(abs(radius-7.42)-0.205,0.018,px));
		paving = mix(paving,vec3(0.235,0.345,0.31),rim);
		hem = max(hem,max(rim,ring));
	}
	field = max(field,max(hem,side_trim))*reach;
	height = mix(height,rise*(1.0-max(hem,max(side_trim,frame))),field);
	vec3 street=mix(base,paving,field);
	if (n>479.) { street=upper_street(site,ground,street,px,height); }
	return street;
}
