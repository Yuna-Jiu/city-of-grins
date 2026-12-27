shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled, blend_mix, depth_draw_always;
uniform vec3 site_origin = vec3(0.0);

// A moving sheet and the two turbulent footprints under it share a clock.
// Keep screen reads and the interior planar reflections out of the exterior pass.
uniform sampler2D wave_field : repeat_enable, filter_linear_mipmap_anisotropic;
uniform bool boil = false;
varying vec3 world;
varying vec2 rest;
const float lip = 19.16;
const float tail = -2.03;
const float impact = 6.94;

vec3 noise3(vec2 p) {
	return texture(wave_field, p).rgb * 2.0 - 1.0;
}

float flight(float y) {
	return sqrt(max(0.0, (lip - y) / 4.905));
}

void vertex() {
	vec3 p = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz - site_origin;
	float t = flight(p.y);
	float x = (abs(p.x) - 12.36);
	float shift = sign(p.x) * 4.173;
	if (boil) {
		rest = vec2(x, p.z - impact);
		vec3 n = textureLod(wave_field, rest * .18 + vec2(shift, -TIME*.35), 1.).rgb * 2. - 1.;
		float a = 1. - smoothstep(.0, 2.82, abs(rest.y));
		p.y += (.53 + .41*n.b + .105*n.g) * a * (1. - smoothstep(4.38, 5.6, abs(x)));
	} else {
		rest = vec2(x / (1.0 - .028*t), t);
		vec3 n = textureLod(wave_field, vec2(rest.x*.26+shift,(t-TIME)*.52), 1.).rgb * 2. - 1.;
		float amplitude = smoothstep(.07, .76, t) * (.038 + .166*t);
		p.z += n.b * amplitude;
		p.x += n.g * amplitude;
	}
	world = p;
	VERTEX = (inverse(MODEL_MATRIX) * vec4(p + site_origin,1.)).xyz;
}

void fragment() {
	float shift = sign(world.x) * 4.173;
	vec3 color;
	float opacity;
	float x = rest.x;
	vec3 spray = vec3(.90, .98, .97);
	vec3 deep = vec3(.025,.225,.215);
	vec3 aqua = vec3(.069,.424,.44);
	if (boil) {
		float d = rest.y;
		vec2 uv = vec2(x+shift,d);
		vec3 slow = noise3(uv*.26+vec2(.033,-.31)*TIME);
		vec3 ripples = noise3(uv*.74+vec2(-.12,-.62)*TIME+slow.gr*.041);
		vec3 fine = noise3(uv*2.39+vec2(.17,-.77)*TIME+ripples.gr*.045);
		float r = length(vec2(max(0.,abs(x)-4.42),d*.64));
		float edge = 1.-smoothstep(4.58,5.68,abs(x)+slow.g*.19);
		float radial = abs(d) + slow.b*.49 + ripples.g*.23;
		float crest = exp(-r*1.34);
		float ripple = .5+.5*sin(17.*r-TIME*7.5+slow.b*4.+ripples.r*1.32);
		float foam = clamp(.19+1.28*crest+slow.b*.37+ripples.g*.27+fine.b*.33+ripple*.15,0.,1.);
		color = mix(aqua*.7, spray,foam);
		opacity = edge*(1.-smoothstep(.31,3.58,radial))*(.32+.68*foam);
	} else {
		float t = rest.y;
		float phase = t - TIME;
		float fall = clamp(t*.481,0.,1.);
		vec3 folds = noise3(vec2(x*.171+shift,phase*.237));
		vec3 curl = noise3(vec2(x*.416+folds.r*.072+shift,phase*.59));
		vec3 jet = noise3(vec2(x*.91+curl.g*.062,phase*1.51+shift));
		vec3 air = noise3(vec2(x*2.97+jet.r*.12,phase*3.51+shift));
		vec3 mist = noise3(vec2(x*7.1,phase*6.4+shift)+air.rg*.059);
		vec3 eddy = noise3(vec2(x*.345 + curl.b*.065 + shift,phase*1.37 + jet.b*.083));
		float strand = .46*folds.b+.36*curl.b+.29*jet.b+.17*air.b+.11*mist.b+.35*fall*eddy.b;
		float shear = smoothstep(4.61,5.22,abs(x)+curl.r*.13+jet.b*.11);
		float impact_foam = smoothstep(.825,1.,fall+.043*air.r+.083*eddy.g);
		float froth = smoothstep(-.29,.64,strand+.51*fall-.308+.34*shear);
		float highlight = smoothstep(.22,.76,air.r*.52+jet.g*.76+mist.b*.29);
		float angle = max(0.,dot(normalize((CAMERA_POSITION_WORLD - site_origin)-world),vec3(0.,0.,1.)));
		float sky = pow(1.-angle,3.)*.44;
		float exposed = smoothstep(0.18,.57,t);
		color = mix(deep,aqua,clamp(.34+.48*fall+curl.g*.24+sky,0.,1.));
		color = mix(color,spray,clamp(.036+.157*fall+.66*froth+.47*highlight+.44*impact_foam,0.,.99));
		color *= mix(.54,1.,exposed)*(.97+.167*mist.b);
		opacity = (1.-.46*shear)*(.948+.048*froth);
	}
	ALBEDO = color;
	if (opacity < .012) discard;
	ALPHA = opacity;
}
