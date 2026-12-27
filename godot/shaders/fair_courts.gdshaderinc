// Inset terrazzo courts use the existing surface and grout. Each figure is
// aligned with a real row of booths, entrance arch or seat block (east/north).
vec2 court_axis(vec2 p, vec2 centre, vec2 tangent) {
	vec2 q = p-centre;
	return vec2(dot(q,tangent),dot(q,vec2(-tangent.y,tangent.x)));
}

vec3 fair_courts(vec2 p, vec3 base, float px) {
	if (p.y < 207.0 || p.y>486.0) { return base; }
	float border = 100.0;
	vec2 q = vec2(0.0);
	float half_w = 0.0;
	bool fan = false;
	bool record = false;
	bool blue = false;
	if (p.x < -22.0) {
		if (p.x < -50.0 && p.y>425.0) {
			q = court_axis(p,vec2(-64.2,446.91),vec2(0.997,-0.075));
			half_w=5.25;
			border=round_end(abs(q)-vec2(half_w,15.55),4.55);
		} else if (p.y>395.0 && p.x> -41.0) {
			bool north = p.y>444.0;
			q = north ? court_axis(p,vec2(-32.19,466.93),vec2(0.99756,0.06976))
			          : court_axis(p,vec2(-31.82,416.87),vec2(0.913545,0.406737));
			// The fan opens towards the river. The two posts sit on its chord.
			border = max(length(q*vec2(0.79,1.0))-6.14, -q.x-2.84);
			fan=true;
		} else if (p.x> -58.0 && p.y<242.0) {
			// Aligned parallel to the West canal & asphalt boulevard (d >= 9.95m), leaving crisp clearance
			q=court_axis(p,vec2(-44.68,225.04),vec2(0.9973,0.0735));
			border=round_end(abs(q)-vec2(2.12,9.50),1.85);
			half_w=2.12;
			blue=true;
		}
	} else if (p.x>27.0) {
		// Let the smaller blue court finish its north arc beside the long market.
		if (p.y>447.5 && p.x>50.0 && p.x<66.0) {
			q=court_axis(p,vec2(58.57,466.48),vec2(.9951,-.0983));
			half_w=5.28;
			border=round_end(abs(q)-vec2(half_w,18.4),4.87);
		} else if (p.x>64.0 && p.y>401.0) {
			q=court_axis(p,vec2(71.5,436.12),vec2(.975,.222));
			half_w=3.62;
			border=round_end(abs(q)-vec2(half_w,10.94),3.26);
			blue=true;
		} else if (p.x<50.0 && p.y>440.0) {
			q=court_axis(p,vec2(40.8,449.37),vec2(.825,-.565));
			half_w=2.67;
			border=round_end(abs(q.yx)-vec2(half_w,5.89),2.57);
			q=q.yx;
		} else if (p.y>284.0 && p.y<326.0) {
			q=court_axis(p,vec2(63.1,309.55),vec2(.983,-.183));
			half_w=4.96;
			border=round_end(abs(q)-vec2(half_w,15.33),4.49);
			blue=true;
		}
	} else if (p.y>390.0 && p.y<420.0) {
		q = p-vec2(10.21,417.95);
		border=max(length(q)-8.81,q.y+.22);
		blue=true;
		record=true;
	} else if (p.y>238.0 && p.y<276.0) {
		q=p-vec2(17.39,258.75);
		half_w=4.95;
		border=round_end(abs(q)-vec2(half_w,13.11),4.54);
		blue=true;
	}
	if (border > 0.28+px) { return base; }
	vec3 cream=vec3(0.705,0.61,0.428);
	vec3 brick=vec3(0.566,0.184,0.134);
	vec3 jade=vec3(0.051,0.287,0.258);
	vec3 brass=vec3(0.668,0.387,0.111);
	vec3 ink=blue?jade:brick;
	vec3 backing=blue?vec3(0.246,0.443,0.394):vec3(0.642,0.37,0.249);
	float inside=1.0-smoothstep(-px,px,border);
	float fade=1.0-smoothstep(0.15,0.59,px);
	vec3 tile=backing;
	if (fan) {
		float a=atan(q.y,max(q.x+2.82,0.03));
		float ray=cos(a*16.0);
		tile=mix(vec3(0.675,0.466,0.325),vec3(0.417,0.594,0.517),smoothstep(-.13,.13,ray));
		tile=mix(tile,cream,ribbon(ray,0.085,px));
		tile=mix(tile,jade,ribbon(border+0.62,.112,px));
	} else if (record) {
		float rad=length(q);
		tile=mix(vec3(.082,.23,.227),vec3(.218,.401,.363),0.5+0.5*cos(rad*13.7)*fade);
		tile=mix(tile,cream,max(ribbon(rad-4.35,.063,px),ribbon(rad-7.0,.047,px)));
		tile=mix(tile,brick,1.0-smoothstep(3.43-px,3.43+px,rad));
		tile=mix(tile,brass,ribbon(rad-3.42,.157,px));
	} else {
		// Long ribbons framing a pale centre, with alternating lozenges.
		float side=abs(q.x);
		float center=1.0-smoothstep(half_w*.44-px,half_w*.44+px,side);
		tile=mix(tile,vec3(.653,.562,.429),center);
		float lateral=abs(side-half_w*.58);
		float diamonds=abs(fract(q.y/1.55)-.5)*1.55+lateral*1.31;
		tile=mix(tile,ink,ribbon(lateral,.315,px));
		tile=mix(tile,cream,ribbon(diamonds,.327,px)*fade);
		tile=mix(tile,brass,ribbon(lateral-.388,.052,px));
		tile=mix(tile,cream,1.0-smoothstep(-.795,-.643,border));
	}
	tile=mix(tile,ink,ribbon(border+.365,.204,px));
	tile=mix(tile,brass,ribbon(border+.079,.061,px));
	tile=mix(tile,cream,ribbon(border+.664,.055,px));
	return mix(base,tile*clamp(base*vec3(2.55,2.71,3.1),vec3(.43),vec3(1.21)),inside);
}
