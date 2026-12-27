shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled, depth_draw_always, blend_mix;
uniform vec3 site_origin = vec3(0.0);

// Shallow distributor over the open river. The stones are fixed. Only the
// standing sheet from the central fall retreats, from the downstream toe
// back to the gate. The two bank approaches retain their level.
uniform sampler2D wave_field : repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2D bed_depth : hint_depth_texture, repeat_disable, filter_nearest;
uniform float seconds = 0.;
uniform float flight = 1.43;
uniform float travel = 2.20;
uniform bool overflow = false;
varying vec3 pos;
varying float cover;
varying float rush;
varying float spill;
varying float apron;

vec3 noise3(vec2 p) {
	return texture(wave_field,p).rgb*2.-1.;
}

float crest(float a) {
	if(a < 3.72) return mix(18.96,18.43,a/3.72);
	if(a < 4.24) return mix(18.43,18.19,(a-3.72)/.52);
	if(a < 5.86) return mix(18.19,17.55,(a-4.24)/1.62);
	if(a < 8.2) return mix(17.55,17.38,(a-5.86)/2.34);
	if(a < 11.59) return mix(17.38,17.73,(a-8.2)/3.39);
	if(a < 15.75) return mix(17.73,17.57,(a-11.59)/4.16);
	return mix(17.57,17.18,(a-15.75)/2.19);
}

void vertex() {
	vec3 p=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz - site_origin;
	float x=abs(p.x);
	spill=p.z-crest(x);
	cover=0.;
	rush=0.;
	apron=0.;
	if (overflow) {
		float t=sqrt(max(0.,-.112-p.y)/4.905);
		vec3 n=textureLod(wave_field,vec2(p.x*.38,(t-TIME)*.68),1.0).rgb*2.-1.;
		apron=smoothstep(.6,.76,spill);
		p.z+=.086*t*n.r;
		p.y+=n.g*.074*apron;
	} else {
		float d=clamp((p.z-6.68)/5.75,0.,1.);
		float clock=(seconds-flight)/travel;
		vec3 n=textureLod(wave_field,p.xz*vec2(.29,.22)-vec2(0.,TIME*.25),1.).rgb*2.-1.;
		float falloff=(1.-smoothstep(2.06,3.22,x))*(1.-smoothstep(12.19,12.56,p.z));
		float start=.094+.684*(1.-d)+.036*n.r-.038*x;
		float veil=1.-smoothstep(start,start+.272,clock);
		cover=veil*falloff;
		float outflow=smoothstep(2.46,3.28,x)*(1.-smoothstep(3.59,4.25,x));
		rush=clamp(cover*(1.-d*.55)+outflow*(1.-smoothstep(6.88,10.18,p.z))+
			(1.-smoothstep(.0,.38,abs(veil-.5)))*falloff*.66,0.,1.);
		p.y+=cover*(.311-.094*d)+(.017+.048*rush)*n.b*(1.-smoothstep(-.64,-.03,spill));
	}
	pos=p;
	VERTEX=(inverse(MODEL_MATRIX)*vec4(p + site_origin,1.)).xyz;
}

void fragment() {
	vec3 milk=vec3(.86,.96,.92);
	vec3 aqua=vec3(.046,.34,.335);
	vec3 deep=vec3(.016,.121,.138);
	vec3 color;
	float opacity;
	if (overflow) {
		float t=sqrt(max(0.,-.112-pos.y)/4.905);
		vec2 uv=vec2(pos.x,t-TIME);
		vec3 fold=noise3(uv*vec2(.36,.67));
		vec3 fine=noise3(uv*vec2(1.33,2.44)+.041*fold.rg);
		float air=smoothstep(-.18,.64,fold.b+.57*fine.b+.39*t);
		vec3 foam=noise3(pos.xz*.72-vec2(.0,TIME*.65));
		float plume=(1.-smoothstep(.73,1.68,spill+.19*foam.g))*(.62+.35*foam.b+.28*fine.g);
		color=mix(mix(deep,aqua,.73+fold.r*.31),milk,mix(.12+.65*air,plume,apron));
		opacity=mix(.59+.36*air,plume,apron)*smoothstep(-.09,.015,spill);
	} else {
		vec3 eye=normalize((CAMERA_POSITION_WORLD - site_origin)-pos);
		vec2 p=pos.xz;
		float f=TIME;
		vec2 dir=normalize(vec2(.44*sin(pos.x*.5),1.));
		vec3 eddy=noise3(p*.228-dir*f*.106);
		vec3 lift=noise3(p*.56-dir*f*.205+eddy.rg*.061);
		vec3 ripple=noise3(p*1.36+vec2(-.088,-.31)*f+.073*lift.gr);
		vec3 sparkle=noise3(p*3.98+vec2(.21,-.82)*f+.055*ripple.bg);
		float raw=textureLod(bed_depth,SCREEN_UV,0.).r;
		vec4 floor_v=INV_PROJECTION_MATRIX*vec4(SCREEN_UV*2.-1.,raw,1.);
		float depth=max(0.,(VERTEX.z-floor_v.z/floor_v.w)*max(.06,eye.y));
		float contact=1.-smoothstep(.0,.156,depth);
		float rim=1.-smoothstep(.01,.054,depth);
		float flow=rush+.17*contact;
		vec2 slope=(.16*eddy.rg+.109*lift.gr+.082*ripple.rg+.051*sparkle.rg)*(.73+1.58*flow);
		vec3 norm=normalize(vec3(slope.x,1.,slope.y));
		vec3 ray=reflect(-eye,norm);
		float fresnel=pow(1.-max(0.,dot(norm,eye)),3.8);
		// A blurred reflection of the *local* spillways, bent by the normal.
		// No second city viewport is drawn. These rays never enter the nave.
		float dist=(6.8-pos.z)/min(ray.z,-.008);
		vec2 hit=pos.xy+ray.xy*dist;
		float hx=abs(hit.x);
		float bank=smoothstep(-.01,.25,-ray.z)*(1.-smoothstep(16.,27.,hit.y));
		float trough=(1.-smoothstep(4.8,5.66,abs(hx-12.36)))*(1.-smoothstep(16.,20.,hit.y));
		float open=smoothstep(0.,travel,seconds-flight*clamp(1.-hit.y*.10,0.,1.));
		float veil=(1.-smoothstep(3.45,4.09,hx))*(1.-smoothstep(9.,10.4,hit.y));
		float oak=veil*open*(1.-smoothstep(2.45,3.21,hx));
		vec3 sky=mix(vec3(.30,.50,.62),vec3(.58,.71,.78),fresnel);
		vec3 stone=mix(vec3(.49,.443,.364),vec3(.234,.23,.199),smoothstep(13.,24.,hit.y));
		stone=mix(stone,mix(aqua,milk,.62+.23*lift.r),trough+veil);
		stone=mix(stone,vec3(.08,.048,.025),oak);
		vec3 image=mix(sky,stone,bank);
		float shadow=clamp(.18+.45*contact+.29*smoothstep(1.,5.,abs(pos.x))*(1.-smoothstep(7.,12.,pos.z)),0.,1.);
		vec3 bed=mix(deep,aqua,clamp(.68+.21*eddy.b+.15*lift.b-shadow,.0,1.));
		float net=pow(1.-abs(ripple.g),10.)*pow(.68+.27*lift.r,2.);
		bed+=vec3(.046,.081,.054)*net;
		color=mix(bed,image,.19+.56*fresnel);
		vec3 sun=normalize(vec3(.66,.94,.57));
		float highlight=pow(max(dot(ray,sun),0.),165.);
		color+=vec3(1.,.91,.73)*highlight*.86;
		float fizz=ripple.b*.62+sparkle.g*.56+lift.r*.37+eddy.b*.26;
		float foam=smoothstep(.28,.87,.67*flow+.63*rim+fizz);
		float streak=smoothstep(.24,.66,noise3(vec2(p.x*1.43,p.y*.31-.65*f)+lift.gr*.085).b+.25*eddy.r);
		color=mix(color,milk,clamp(foam*(.65*flow+.47*contact)+.25*streak*flow+.12*rim,.0,.88));
		opacity=mix(.675,.938,fresnel);
		opacity=mix(opacity,1.,smoothstep(.06,.40,cover));
		opacity=max(opacity,smoothstep(-.35,-.04,spill));
	}
	if (opacity<.012) discard;
	ALBEDO=color;
	ALPHA=opacity;
}
