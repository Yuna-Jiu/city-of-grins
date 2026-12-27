shader_type spatial;
render_mode unshaded, blend_mix, cull_disabled, depth_draw_always, shadows_disabled;
uniform vec3 site_origin = vec3(0.0);

// Linear data. RG are slopes, B carries a separate band-limited scalar field.
uniform sampler2D wave_field : repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2D scene : hint_screen_texture, repeat_disable, filter_linear;
uniform sampler2D depth_map : hint_depth_texture, repeat_disable, filter_nearest;
uniform sampler2D pool_mirror : filter_linear, repeat_disable;
uniform vec4 mirror_bounds = vec4(0.0);
varying vec3 world;
varying vec3 orientation;

const vec3 ivory = vec3(.86,.88,.82);
const vec3 cool = vec3(.70,.86,.89);

float flight_time(float height) {
	// Initial velocity 0.23 m/s at the rolled header, acceleration 9.81 m/s².
	return (sqrt(.0529+19.62*max(height,0.0))-.23)/9.81;
}
vec3 field(vec2 p) {
	return texture(wave_field,p).rgb*2.0-1.0;
}
float band(float x) {
	return exp(-x*x);
}
void vertex() {
	vec3 p = (MODEL_MATRIX * vec4(VERTEX,1.0)).xyz - site_origin;
	orientation = normalize(MODEL_NORMAL_MATRIX * NORMAL);
	if (abs(p.x)>17.0 && (abs(p.x)<20.0 || abs(p.x)>73.0) && p.y<5.57 && p.y>.67 && abs(orientation.x)>.5) {
		float t = flight_time(5.556-p.y);
		float phase = t - TIME;
		float along = p.z + sign(p.x)*3.71;
		vec3 fold = textureLod(wave_field,vec2(along*.43,phase*.76),1.).rgb*2.0-1.0;
		p.x += (.011+.038*t)*smoothstep(.0,.12,t)*fold.r;
		p.z += (.012+.044*t)*smoothstep(.0,.20,t)*fold.g;
		VERTEX = (inverse(MODEL_MATRIX)*vec4(p + site_origin,1.0)).xyz;
	}
	world=p;
}

// Use the true depth discontinuity to reject foreground stone from the
// transmitted sample. Reverse Z makes a smaller depth farther away.
vec3 through_water(vec2 uv, vec2 offset, float front) {
	vec2 distorted = clamp(uv + offset,vec2(.001),vec2(.999));
	float depth = textureLod(depth_map,distorted,0.0).r;
	if (depth > front + .000004) distorted=uv;
	return textureLod(scene,distorted,0.0).rgb;
}

vec3 hall_light(vec3 p,vec3 ray) {
	// Broad vault bounce with the only daylight aperture at the real drum.
	vec3 hit = p + ray * max(0.0,27.78-p.y) / max(ray.y,.001);
	vec2 dome=(hit.xz-vec2(0.,-52.5))/vec2(11.57,10.19);
	float sky=(1.-smoothstep(.80,1.10,length(dome)))*step(.001,ray.y);
	float ribs = .75+.25*smoothstep(.12,.27,abs(sin(atan(dome.y,dome.x)*12.0)));
	float chamber = 1.0-smoothstep(18.,52.,abs(p.x));
	return mix(vec3(.047,.039,.029),vec3(.137,.134,.111),chamber)*(.58+.56*max(ray.y,0.))
		+ vec3(1.13,1.19,1.07)*sky*ribs;
}

void fragment() {
	vec3 to_eye = normalize((CAMERA_POSITION_WORLD - site_origin)-world);
	float radius_x=abs(world.x);
	float dist=max(length((CAMERA_POSITION_WORLD - site_origin)-world),.15);
	bool wall=(radius_x>17. && radius_x<20.) || radius_x>73.;
	bool apse=radius_x<5. && world.z < -64.;
	bool gallery=abs(radius_x-57.)<5.2 && abs(world.z+38.)<5.2;
	bool large=apse || gallery;
	float level=apse ? .3024 : (gallery ? .31 : .735);
	float lip = radius_x > 73. ? 75.777 : 19.454;
	float center_z=radius_x>73. ? (world.z < -38. ? -48.5 : -27.5) : -17.5;
	vec2 scale=apse ? vec2(1.42,1.25) : vec2(1.);
	vec2 center=apse ? vec2(0.,-69.4375) : vec2(sign(world.x)*57.,-38.);
	vec2 rel=(world.xz-center)/scale;
	float radial=length(rel);
	float ang=atan(-rel.y,rel.x);
	float edge=apse ? (radial<1.24 ? .857 : 1.507) : (radial<1.425 ? .876 : (radial<2.526 ? 1.976 : 3.076));
	float rel_height=world.y-level;
	bool falling = (wall && world.y>.67 && world.y<5.57 && abs(orientation.y)<.8) ||
		(large && abs(rel_height)>.0015);
	vec3 out_col=vec3(0.);
	float opacity=1.;
	if (falling) {
		float crest=wall ? 5.556 : (apse ? (radial<1.24 ? .96992 : .65632) :
			(radial<1.425 ? .93 : (radial<2.526 ? .72 : .51)));
		float height=max(0.,crest-world.y);
		float f=flight_time(height);
		float t=clamp(height/max(crest-level,.08),0.,1.);
		// Use arc length at the fixed lip so every streak travels along
		// one radius. An instantaneous radius shears the flow at the crown.
		float along=wall ? (world.z-center_z)/(.983-.099*f) : ang*(edge+(apse?.243:.224));
		float seed=wall ? sign(world.x)*.173+center_z*.074 : edge*.573 + (apse?0.:sign(world.x)*.175);
		float rolled=wall ? 0. : smoothstep(.32,.95,abs(orientation.y));
		f-=rolled*max(0.,radial-edge-(apse?.083:.114))*.73;
		float phase=f-TIME;
		float drift_phase=f-.78*TIME;
		vec3 ridges=field(vec2(along*.62+seed,phase*.31));
		vec3 drift=field(vec2(along*1.33+seed+ridges.r*.025,phase*.69+seed));
		vec3 threads=field(vec2(along*3.77+drift.b*.042,drift_phase*1.19+seed));
		vec3 lace=field(vec2(along*6.2+threads.g*.064+drift.b*.04,phase*2.16));
		float filament=ridges.b*.26+drift.b*.34+threads.b*.27+lace.r*.13;
		float contact=1.-smoothstep(.0,wall?.19:.076,abs(rel_height)+.052*filament);
		float outer_edge=wall ? smoothstep(.88,1.,abs(along)+filament*.079) : 0.;
		vec2 slope=(ridges.rg*.54+drift.rg*.45+threads.rg*.26)*(.49+.62*t);
		vec3 n=normalize(orientation);
		vec3 tangent=wall ? vec3(0.,0.,1.) : normalize(vec3(rel.y*scale.x,0.,-rel.x*scale.y));
		if (dot(n,to_eye)<0.) n=-n;
		n=normalize(n+tangent*slope.x*.82+vec3(0.,slope.y*.39,0.));
		float glance=1.-clamp(abs(dot(n,to_eye)),0.,1.);
		vec3 ray=reflect(-to_eye,n);
		vec2 screen_slope=(mat3(VIEW_MATRIX)*(tangent*slope.x+vec3(0.,slope.y*.62,0.))).xy;
		vec3 bed=through_water(SCREEN_UV,screen_slope*min(.132,.17/dist),FRAGCOORD.z);
		float air=smoothstep(.02,.60,filament+.09*t)*(.12+.66*t)*(1.-.87*rolled);
		float glint=band((slope.x+.16*ray.z)*11.)*smoothstep(.05,.49,threads.g+.5*lace.b);
		float strand=smoothstep(.145,.78,threads.b+.45*lace.b+.31*drift.b);
		float rim=smoothstep(.854,.964,abs(along)+ridges.r*.013)*(1.-smoothstep(.953,1.01,abs(along)+.025*threads.r));
		float sheen=.025+.71*pow(glance,4.)+.042*abs(slope.y);
		vec3 light=hall_light(world,ray);
		float bubbles=clamp(air*.38+contact*(.415+.48*abs(threads.g)+.16*lace.b)+strand*(.074+.22*t)+outer_edge*.043,0.,.84);
		out_col=mix(bed*vec3(.85,.97,.965),light,sheen);
		out_col+=cool*(.003+.009*abs(drift.g)+.139*glint+.061*rim*float(wall)+.021*abs(threads.r))*(1.-.66*rolled);
		out_col=mix(out_col,ivory*(.235+.107*drift.b+.041*lace.b),bubbles);
		opacity=(1.-.54*outer_edge)*(.89+.10*abs(threads.b));
		if (rel_height<0.) opacity*=smoothstep(-.017,0.,rel_height);
	} else {
		vec2 uv=world.xz;
		vec3 slow=field(uv*.31+TIME*vec2(.034,-.047));
		vec3 small=field(uv.yx*.64+TIME*vec2(-.057,.034)+slow.rg*.016);
		vec3 grain=field(uv*1.57+TIME*vec2(.14,.18)+small.rg*.032);
		vec2 waves=slow.rg*.51+small.gr*.29+grain.rg*.112;
		float impact=8.;
		vec2 normal_dir=vec2(0.);
		if (wall && abs(rel_height)<.03) {
			vec2 gap=vec2(radius_x-lip+1.018,world.z-center_z);
			gap.y-=clamp(gap.y,-.879,.879);
			impact=length(gap);
			normal_dir=normalize(gap+vec2(.00001))*vec2(sign(world.x),1.);
		} else if (large) {
			float angle=clamp(ang,.108,3.03359);
			vec2 gap=rel-edge*vec2(cos(angle),-sin(angle));
			if (ang< -1.57) gap=rel-edge*vec2(cos(3.03359),-sin(3.03359));
			impact=length(gap*scale);
			normal_dir=normalize(gap+vec2(.0001));
		}
		float turbulence=exp(-impact*(wall?4.2:4.8));
		float pulse=sin(impact*41.-TIME*11.+slow.b*1.73+small.r*.35);
		waves+=normal_dir*pulse*exp(-impact*1.8)*.42;
		waves+=grain.gr*turbulence*.79;
		vec2 slope=waves*(wall?.138:.075);
		vec3 n=normalize(vec3(slope.x,1.,slope.y));
		vec2 offset=(mat3(VIEW_MATRIX)*vec3(slope.x,0.,slope.y)).xy;
		vec3 bed=through_water(SCREEN_UV,offset*min(.105,.19/dist),FRAGCOORD.z);
		float ndv=clamp(dot(n,to_eye),0.,1.);
		float grazing=pow(1.-ndv,5.);
		vec3 reflected=hall_light(world,reflect(-to_eye,n));
		vec2 delta=world.xz-mirror_bounds.xz;
		if (mirror_bounds.w>.01 && abs(mirror_bounds.y-world.y)<.018 && length(delta)<mirror_bounds.w) {
			vec2 mirror_uv=(delta+slope*vec2(.42,1.12)*min(1.5,.49/max(ndv,.01)))/mirror_bounds.w*.5;
			mirror_uv.y=-mirror_uv.y;
			vec3 image=texture(pool_mirror,mirror_uv+.5).rgb;
			float visibility=1.-smoothstep(3.,4.,distance((CAMERA_POSITION_WORLD - site_origin),mirror_bounds.xyz)/mirror_bounds.w);
			reflected=mix(reflected,image*1.16,visibility);
		}
		float path=min(3.5,1./max(.15,ndv));
		vec3 extinction=exp(-vec3(.224,.139,.114)*path);
		float caustic=band((slow.r+.48*small.b+.28*grain.g)*9.);
		float current=sin(impact*52.-TIME*9.+1.7*small.b+.65*grain.g)*exp(-1.58*impact);
		vec3 transmitted=bed*extinction*(.79+.21*caustic+.16*current)+vec3(.003,.012,.011)*(1.-extinction);
		out_col=mix(transmitted,reflected,clamp(.043+.95*grazing+.034*turbulence,0.,1.));
		float distance_to_foam=impact+(.036*small.b+.052*grain.r+.012*slow.r);
		vec3 spume=field(uv*4.51+grain.gr*.053+TIME*vec2(.34,.24));
		float foam=1.-smoothstep(.014,wall?.176:.097,distance_to_foam+.027*spume.b);
		foam*=.55+.24*grain.b+.15*small.r+.21*spume.g;
		foam+=smoothstep(.29,.88,grain.g+.23*small.g+.51*spume.b)*turbulence*.69;
		out_col=mix(out_col,ivory*(.235+.094*grain.g),clamp(foam,0.,.96));
		opacity=.98;
	}
	ALBEDO=max(out_col,vec3(.0));
	ALPHA=opacity;
}
