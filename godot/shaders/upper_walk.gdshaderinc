// Metre distances to the circuit, riverside branches and venue aprons.
// Encoded on a 10 cm grid in tools/upper_walk.py. The street mesh alone
// carries the colour and normal relief, so corners never stack decals.
uniform sampler2D upper_plan : filter_linear, repeat_disable, hint_default_white;

vec3 upper_street(vec2 site, vec2 ground, vec3 base, float px, inout float lift) {
	vec2 uv=(site-vec2(-115.,475.))/vec2(230.,172.);
	vec3 dist=(textureLod(upper_plan,uv,0.).rgb*255.-128.)/44.;
	if (dist.x>.68 || abs(site.x)>114.8) {return base;}
	float water=1.-smoothstep(-.96,.64,dist.y);
	float plaza=1.-smoothstep(-.62,.44,dist.z);
	float coast=1.-smoothstep(479.,483.,site.y);
	float west=1.-step(0.,site.x);
	float blue=max(water,smoothstep(593.,601.,site.y));
	vec3 jade=vec3(.038,.268,.254);
	vec3 wine=vec3(.444,.128,.078);
	vec3 brass=vec3(.551,.309,.102);
	vec3 milk=vec3(.668,.586,.459);
	vec3 accent=mix(mix(jade,wine,smoothstep(544.,572.,site.y)),jade,blue);
	vec3 cream=mix(vec3(.887,.745,.595),vec3(.908,.815,.681),plaza);
	vec3 dye=mix(cream,vec3(.647,.779,.722),water);
	// Quarry bond in one datum. Use the same joint grid on every landing.
	float raised;
	vec3 tiles=pavement(ground,ground,dye,60,raised);
	// Tangent into the 4.24 m timber deck. The trim runs through the
	// bronze shoe and meets the original 9 cm strips on both sides.
	float end=abs(site.x+.461)-11.594;
	float bank=abs(site.y-603.5);
	float gate=(1.-smoothstep(.01,3.34,end))*(1.-smoothstep(2.53,3.82,bank));
	float edge=mix(dist.x,bank-2.373,gate);
	float outside=1.-smoothstep(-.5*px,.5*px,edge);
	float fine=1.-smoothstep(.062,.28,px);
	float light=ribbon(edge+.204,.251,px);
	float dark=ribbon(edge+.208,.123,px);
	float joint=ribbon(edge+.008,.032,px)+ribbon(edge+.442,.029,px);
	vec3 bed=mix(base,tiles,outside);
	bed=mix(bed,milk,light);
	bed=mix(bed,accent,dark*.93);
	bed=mix(bed,brass,clamp(joint,0.,1.)*fine);
	float inset=ribbon(edge+.595,.029,px)*fine;
	bed=mix(bed,mix(milk,accent,.42),inset);
	// Keep the circular fountain mosaics visible. Let the two paths
	// open into their surround, without stray stripes crossing the petals.
	vec2 fountain=site-(west>.5?vec2(-51.,487.):vec2(53.,502.));
	float basin=length(fountain)-(west>.5?16.59:17.28);
	float rim=ribbon(basin-.164,.212,px);
	bed=mix(bed,mix(milk,accent,.65*ribbon(basin-.165,.09,px)),rim);
	// Enamel compass insets at the venue thresholds, all flush with the stone.
	vec2 q=site-vec2(48.,589.41);
	float radius=1.594;
	vec3 ink=wine;
	if (site.y<526.) {
		q=site-(west>.5?vec2(-68.03,500.7):vec2(81.69,496.03));
		radius=1.37;
		ink=west>.5?jade:brass;
		if (abs(site.x)<46.) {
			q=site-vec2(sign(site.x)*40.58,512.39);
			radius=1.626;
			ink=jade;
		}
	} else if (site.y<565.) {
		q=site-(west>.5?vec2(-87.28,554.96):vec2(92.26,535.43));
		radius=west>.5?1.26:1.72;
		ink=west>.5?jade:vec3(.041,.249,.419);
	}
	float rr=length(q)/radius;
	if (rr<1.25) {
		float aa=max(px/radius,.0005);
		float fan=cos(8.*atan(q.y,q.x+.00001)+rr*1.9);
		float petal=smoothstep(-.04-aa*9.,.04+aa*9.,fan)*(1.-smoothstep(.43,.73,rr+.17*abs(fan-1.)));
		vec3 emblem=mix(milk,ink,petal);
		emblem=mix(emblem,ink,ribbon(rr-.884,.093,aa));
		emblem=mix(emblem,brass,ribbon(rr-.738,.026,aa));
		emblem=mix(emblem,brass,1.-smoothstep(.134-aa,.15+aa,rr));
		float mask=1.-smoothstep(1.-aa,1.+aa,rr);
		bed=mix(bed,emblem,mask);
		light=max(light,mask);
	}
	float k=(1.-coast)*smoothstep(-.25,.03,basin);
	lift=mix(lift,mix(lift,raised,outside)*(1.-light),k);
	return mix(base,bed*(1.+.042*(grain(ground*4.)-.5)*light),k);
}

// Bridge 06 keeps the original deck and traversable compound slope.
vec3 hill_wood(vec2 p,float px) {
	float x=p.x+.461;
	float lip=abs(x)-7.204;
	float run=lip>0.?lip/.55:x/.601+.5;
	float t=abs(fract(run+.5)-.5)*(lip>0.?.55:.601);
	float board=grain_hash(vec2(floor(run),sign(x)));
	vec2 along=vec2(p.y*.87,5.*x+14.*board);
	float wood=grain(along*.83+grain(along*.183)*.33);
	float fibre=grain(along*vec2(1.14,5.8));
	float close=1.-smoothstep(.024,.111,px);
	float stain=.917+.094*board+.076*(wood-.5)+.087*(fibre-.5)*close;
	vec3 plank=mix(vec3(.331,.164,.078),vec3(.405,.239,.127),wood);
	plank*=stain*(1.-ribbon(t,.014,px)*.72);
	float pin=length(vec2(abs(t)-.075,abs(p.y-603.5)-1.91));
	return mix(plank,vec3(.103,.079,.055),(1.-smoothstep(.013,.021+px,pin))*close);
}
