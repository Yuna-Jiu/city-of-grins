shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx, ambient_light_disabled;
uniform vec3 site_origin = vec3(0.0);

// UV2 carries two values baked before export, not a light map. The mineral
// bedding is local to each slab; the wet margin follows its actual contour.
uniform sampler2D wave_field : repeat_enable, filter_linear_mipmap_anisotropic;
uniform bool reef = false;
varying vec3 world;
varying vec2 bedding;

void vertex() {
	world = (MODEL_MATRIX * vec4(VERTEX, 1.)).xyz - site_origin;
	bedding = UV2;
}

vec3 field(vec2 p) {
	return texture(wave_field,p).rgb*2.-1.;
}

void fragment() {
	float key = bedding.y;
	float theta = key*4.1 - 2.05;
	float c=cos(theta);
	float s=sin(theta);
	vec2 plan=world.xz+world.y*vec2(.47,1.23);
	vec2 p=mat2(vec2(c,-s),vec2(s,c))*plan+key*12.27;
	vec3 swell=field(p*.131);
	vec3 strat=field(p*vec2(.33,.86)+swell.rg*.026);
	vec3 rind=field(p*vec2(.88,2.4)+swell.bg*.09);
	vec3 grit=field(p*vec2(4.55,7.26));
	vec3 pit=field(p*22.);
	vec3 fine=field(p*53.);
	float fleck=grit.b*.38+pit.b*.59+fine.b*.48;
	float flecks=smoothstep(.33,.78,fleck)-smoothstep(.31,.74,-fleck);
	float stone=.41*swell.b+.32*strat.b+.20*rind.b+.16*grit.b+.22*fleck;
	// Broken, branching seams across the cleft face; stop them in the
	// finer sediment and fade with pixel footprint at shallow viewing angles.
	float seam=p.y*1.34+.28*swell.b+.092*strat.g+.037*rind.b+.011*grit.b;
	float aa=clamp(fwidth(seam),.002,.45);
	float band=abs(fract(seam+.5)-.5);
	float parting=(1.-smoothstep(.004,.014+aa,band))*min(1.,.021/aa)*smoothstep(-.34,.28,swell.g+.32*strat.r);
	float lamina=(1.-smoothstep(.022,.093+aa,band))*smoothstep(-.50,.24,strat.b);
	float vein=(1.-smoothstep(.003,.025+aa,abs(fract(seam*.69+.17*swell.r+.24)-.5)))*min(1.,.031/aa)*smoothstep(-.26,.47,swell.b+strat.r*.31);
	float outcrop=(1.-smoothstep(.014,.065,abs(strat.b*.6+rind.g*.18+.3*swell.r)))*smoothstep(-.1,.51,swell.g);
	float dry = smoothstep(.03,.235,bedding.x+.083*strat.b+.045*rind.b+.017*grit.r);
	float spray = 1.-smoothstep(7.4,13.3,world.z+.77*swell.g+.19*strat.b);
	float wet = max(1.-dry,.62*spray+.33*smoothstep(.095,.48,.64*swell.r+.39*strat.g+.27*grit.g));
	wet=max(wet,1.-smoothstep(-.078,-.016,world.y));
	float mossroot = (.67*swell.r+.62*strat.b+.36*rind.g+.32*grit.r+.12*pit.g);
	float moss = smoothstep(.18,.47,mossroot+(reef?.17:-.13))*(reef?1.:1.-dry);
	float warmth = clamp(.17+key*.76+swell.b*.256,.0,1.);
	vec3 stone_color = mix(vec3(.259,.274,.263),vec3(.462,.423,.346),warmth);
	if (reef) stone_color=mix(vec3(.16,.178,.162),vec3(.277,.243,.205),warmth);
	stone_color*=1.+.37*stone+.22*flecks-.57*parting-.132*lamina+.48*vein+.071*outcrop;
	stone_color*=mix(vec3(1.),vec3(.46,.49,.49),wet);
	stone_color=mix(stone_color,vec3(.105,.128,.043)*(1.+.65*fleck+.26*swell.b),moss*.82);
	// Fine surface relief is in metres. Keep the chipped facets of the mesh.
	vec2 slope = .076*strat.rg+.051*rind.rg+.084*grit.rg+.121*pit.rg+.114*fine.rg;
	slope.y+= .17*parting*sign(fract(seam+.5)-.5)+.07*lamina;
	slope=mat2(vec2(c,s),vec2(-s,c))*slope;
	vec3 bump=(VIEW_MATRIX*vec4(slope.x,0.,slope.y,0.)).xyz;
	NORMAL=normalize(NORMAL+bump);
	ALBEDO=max(stone_color,vec3(.02));
	ROUGHNESS=clamp(.79-.49*wet+.135*grit.g+.065*fleck+.14*moss,.21,.94);
	SPECULAR=.31+.19*wet;
}
