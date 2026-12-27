shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled, depth_draw_always, blend_mix;

// UV.x runs from the centre seam to either jamb. UV.y is time of flight
// (or cross-stream distance for the rolling foot of the fall).
uniform sampler2D wave_field : repeat_enable, filter_linear_mipmap_anisotropic;
uniform float seconds = 0.0;
uniform float travel = 2.2;
uniform float flight = 1.43;
uniform float opening = 3.02;
uniform bool impact = false;
varying vec2 current;
varying float flow;
varying float edge;
varying float inner;
const float width = 3.91;

vec3 field(vec2 p) {
	return texture(wave_field, p).rgb * 2.0 - 1.0;
}

void vertex() {
	float side = sign(VERTEX.x);
	float u = UV.x;
	float f = impact ? 1.0 : UV.y;
	float t = f * flight;
	// Each free-falling parcel retains the position of the gate at release.
	flow = smoothstep(0.0, travel, seconds - t);
	float gap = flow * opening;
	float x = side * mix(gap, width, u);
	// The slot discharges the full width into the moving gutters. The main
	// stream peels off their ends, with a short arc to clear the outside rim.
	float lip = 10.118 - .49 * flow * (1.0 - smoothstep(0., .93, u));
	float z = 4.04 + 2.04*f;
	float y = mix(lip, .033, f*f);
	float src = side * u * width;
	inner = u * (width - gap);
	edge = (1.0 - u) * (width - gap);
	if (impact) {
		float d = UV.y * 2.0 - 1.0;
		// Leave a low wake to drain through the slots after the curtain parts.
		float remnant = smoothstep(0., travel, seconds - flight - .46*abs(d));
		x = side * mix(remnant * opening, width, u);
		z += d * 1.24;
		vec3 n = textureLod(wave_field, vec2(x*.53,d*.47-TIME*.59),1.).rgb * 2.0 - 1.0;
		float boil = 1.0-smoothstep(.0, .8, abs(d));
		y = .068 + boil * (.35 + .25*n.b + .11*n.g) * smoothstep(-.12,.4,edge);
		current = vec2(x, d);
	} else {
		// Keep the two halves coincident along the seam until flow is diverted.
		vec3 n = textureLod(wave_field, vec2(src*.36, (t - TIME)*.66),1.).rgb * 2.0 - 1.0;
		float roughness = smoothstep(.02,.72,f)*(.045 + .132*f);
		x += roughness * n.r * mix(1.,.38,flow);
		x -= side * .12 * flow * (1.-smoothstep(.0,.26,f)) * (1.-u);
		z += roughness * n.b + flow * (.043 + .072*n.g) * (1.-u);
		current = vec2(mix(src, side*(gap + u*(width-gap)), flow*.79), t);
	}
	VERTEX = vec3(x,y,z);
}

void fragment() {
	vec3 deep = vec3(.025,.225,.215);
	vec3 turquoise = vec3(.069,.424,.44);
	vec3 white = vec3(.9,.98,.97);
	float x = current.x;
	vec3 color;
	float opacity;
	if (impact) {
		float d = current.y;
		vec2 uv = vec2(x,d);
		vec3 swell = field(uv*.4 + vec2(.01,-.27)*TIME);
		vec3 foam = field(uv*1.29 + vec2(.19,-.67)*TIME+swell.rg*.085);
		vec3 fizz = field(uv*4.04 + vec2(.14,-1.26)*TIME+foam.gr*.065);
		float r = abs(d)+.14*swell.g+.104*foam.b+.06*fizz.r;
		float a = 1.-smoothstep(.1,.96,r);
		float lace = clamp(.24+.73*a+.27*foam.b+.21*fizz.g+.22*swell.b,0.,1.);
		color = mix(deep, white, lace) * (.86+.16*fizz.b);
		opacity = a * (.42+.58*lace) * smoothstep(-.04,.24,edge) *
			mix(1.,smoothstep(-.04,.21,inner),smoothstep(0.,.23,flow));
	} else {
		float t = current.y;
		float f = t / flight;
		float phase = t - TIME;
		vec3 fold = field(vec2(x*.183,phase*.25));
		vec3 curl = field(vec2(x*.468+fold.g*.091,phase*.63));
		vec3 jet = field(vec2(x*1.039+curl.r*.07,phase*1.39));
		vec3 air = field(vec2(x*2.53+jet.r*.122,phase*3.51));
		vec3 spray = field(vec2(x*6.5,phase*6.04)+air.rg*.037);
		float shear = (1.-smoothstep(.0,.37,inner+.088*jet.b)) * smoothstep(.0,.23,flow);
		float crest = smoothstep(.78,1.,f+.074*curl.b+.046*air.r);
		float strand = .47*fold.b+.37*curl.b+.29*jet.b+.19*air.b+.119*spray.b+.196*f*curl.g;
		float foam = smoothstep(-.33,.68,strand+.45*f-.25+.24*shear+.11*flow);
		float glint = smoothstep(.22,.74,.52*air.r+.76*jet.g+.29*spray.b);
		color = mix(deep,turquoise,clamp(.37+.44*f+.22*curl.g,0.,1.));
		color = mix(color,white,clamp(.035+.11*f+.69*foam+.43*glint+.43*crest+.17*shear,0.,.99));
		color *= mix(.43,.94,smoothstep(.12,.57,t)) * (.99+.13*spray.b);
		// An aerated, optically dense sheet. Only its torn *moving* edge thins.
		opacity = 1.-shear*(.25+.21*air.g+.082*spray.r);
	}
	if (opacity < .015) discard;
	ALBEDO = color;
	ALPHA = opacity;
}
