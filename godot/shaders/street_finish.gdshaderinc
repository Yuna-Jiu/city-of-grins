// The window plane has its own UVs from the building generator. UV2 stores each
// pane's blind arrangement and palette, shared by both triangles and all LODs.
vec3 street_pane(vec3 p, vec3 n, vec3 v, vec3 r, vec2 uv, vec3 pane_spec, vec3 pigment_srgb, float rim) {
	vec3 tangent = normalize(vec3(-n.y,n.x,0.00001));
	vec2 q = vec2(dot(tangent,p),p.z);
	vec2 fw = max(fwidth(uv),vec2(.00001));
	vec2 pixel = max(fwidth(q),vec2(.0001));
	vec2 size = clamp(pixel/fw,vec2(.32,.45),vec2(6.,5.));
	// Window interiors are fixed to the frame, while the sky reflection moves.
	vec2 tc = uv;
	float along = dot(tangent,v);
	vec2 sight=vec2(along,v.z)/max(dot(n,v),.26);
	vec2 room = tc - sight*vec2(.155,.132);
	float edge = min(min(tc.x,1.-tc.x),min(tc.y,1.-tc.y));
	float detail = 1.-smoothstep(.022,.079,max(fw.x,fw.y));
	float relief = smoothstep(-.006,.079,edge);
	float shop = 1.-smoothstep(3.2,4.0,p.z-tc.y*size.y);
	vec3 pane_color = pow(max(pigment_srgb,vec3(.01)),vec3(2.16));
	float unit_key = pane_spec.x;
	float tone = pane_spec.y;
	float sidewall = 1.-smoothstep(.015,.028+fw.x,min(room.x,1.-room.x));
	float ceiling = smoothstep(.79,.81+fw.y,room.y);
	vec3 interior = mix(vec3(.028,.046,.046),vec3(.106,.066,.038),tone)*(.59+.69*unit_key);
	interior += pane_color*(.18+.18*tc.y);
	interior *= (1.-.50*sidewall)*(1.-.45*ceiling);
	// Warm linen shades, occasional Venetian blinds and the frames of shop displays.
	float reach = mix(.23,.87,tone);
	float lowered = smoothstep(reach-.016-fw.y,reach+fw.y,room.y);
	float hem = 1.-smoothstep(.004,.018+fw.y,abs(room.y-reach));
	float flutes = .72+.19*cos(room.x*47.+tone*6.)+.087*cos(room.x*94.+1.5);
	float slats = .79+.18*cos(room.y*123.1)*detail;
	vec3 linen = mix(vec3(.49,.351,.195),vec3(.426,.497,.439),unit_key);
	float panel = smoothstep(.17,.49,unit_key)*(.85-.32*shop);
	float drape = smoothstep(.285,.41,abs(room.x-.51+tone*.113))*step(.6,tone);
	float blind = max(lowered*panel,drape*.54)*(1.-.65*sidewall);
	interior = mix(interior,linen*(mix(flutes,slats,step(.48,unit_key))-.31*hem),blind);
	float drop = step(.4,unit_key)*(1.-smoothstep(.042,.052+fw.y,abs(room.y-.765)));
	float strip = (1.-smoothstep(.23,.25+fw.x,abs(room.x-.56)))*drop;
	interior += shop*vec3(.34,.204,.078)*strip*(1.-blind)*detail;
	float y = r.z+.015*grain(r.xy*18.+tone*.2);
	float elevation = smoothstep(-.08,.48,y);
	vec3 sky = mix(vec3(.116,.21,.213),vec3(.275,.54,.704),elevation);
	sky += .128*smoothstep(.48,.82,grain(r.xy*4.+r.z*2.3))*elevation;
	// Pale cornices and dark tracery in the reflected street, softer at distance.
	float u = dot(r.xy,tangent.xy)*6.7+.014*q.x;
	float roof = .10+.23*grain(vec2(u*.44,1.3))+.018*sin(u*6.2);
	float edge_width = .019+max(fwidth(y),.001);
	float above = smoothstep(roof-edge_width,roof+edge_width,y);
	vec2 lattice=abs(fract(vec2(u*1.35,y*6.7))-.5);
	float panes = (1.-smoothstep(.32,.426,lattice.x))*(1.-smoothstep(.24,.39,lattice.y));
	vec3 block = mix(vec3(.116,.16,.154),vec3(.029,.079,.096),panes*detail);
	block += vec3(.243,.171,.1)*(1.-smoothstep(.002,.024+edge_width,abs(y-roof+.029)));
	float shade_tree = smoothstep(.43,.68,grain(vec2(u*1.8,y*14.2))*.49+grain(vec2(u*.74,y*5.42))*.51);
	block = mix(block,vec3(.036,.096,.073),shade_tree);
	vec3 reflection = mix(block,sky,above);
	float gloss = clamp(.25+.46*rim+.165*elevation+.07*unit_key,.23,.82);
	vec3 glass=mix(interior,reflection,gloss);
	glass *= mix(vec3(.86,.94,.99),clamp(pigment_srgb*1.74,vec3(.50),vec3(1.14)),.39);
	glass *= .52+.48*relief;
	glass *= 1.-.29*smoothstep(.85,.995,tc.y);
	glass += vec3(.031,.027,.021)*(1.-smoothstep(.008,.019+fw.x,abs(edge-.028)))*detail;
	return glass;
}
// Materials sit on the original surfaces. Mortar, mineral aggregate and
// weathering are filtered in metres so fine joints fade as the player flies.
float city_course(vec2 p, vec2 cell, float seam, float px) {
	vec2 t=p/cell;
	t.x+=.5*mod(floor(t.y),2.);
	vec2 dist=cell*abs(fract(t-.5)-.5);
	return (1.-smoothstep(seam,seam+px,min(dist.x,dist.y)))*(1.-smoothstep(.029,.165,px));
}

vec3 city_mineral(vec3 base,vec2 p,vec3 n,float elevation_m,float px,bool stone) {
	float grainy=grain(p*16.6)*.62+grain(p*52.)*.38;
	float fine=1.-smoothstep(.023,.102,px);
	float cloud=grain(p*1.26)*.66+grain(p*3.2)*.34;
	float drip=grain(p*vec2(7.7,.77));
	float foot=1.-smoothstep(.04,.86,elevation_m+.23*(cloud-.5));
	float vertical=1.-smoothstep(.37,.72,abs(n.z));
	float texture_gain=stone?.22:.166;
	float kiln=.967+(cloud-.5)*.112+fine*(grainy-.5)*texture_gain+(drip-.48)*.048*vertical;
	kiln*=1.-.245*foot*vertical;
	if (stone) {
		float joint=city_course(p,vec2(1.03,.385),.006,px);
		kiln*=1.-.144*joint*vertical;
	} else if (elevation_m<1.11 && vertical>.95) {
		float curb=1.-smoothstep(.69,.7+px,elevation_m);
		float join=city_course(p,vec2(.438,.186),.005,px);
		kiln*=1.-(.107+join*.23)*curb;
	}
	return base*kiln;
}
