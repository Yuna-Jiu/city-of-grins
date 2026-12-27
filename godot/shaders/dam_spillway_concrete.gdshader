shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx, ambient_light_disabled;
uniform vec3 site_origin = vec3(0.0);

uniform sampler2D wave_field : repeat_enable, filter_linear_mipmap_anisotropic;
varying vec3 pos;

void vertex() {
	pos = (MODEL_MATRIX * vec4(VERTEX,1.)).xyz - site_origin;
}

float grain(vec2 p) {
	return texture(wave_field, p).b*2.-1.;
}

void fragment() {
	float x = abs(pos.x);
	float y = pos.y;
	float bay = x < 36.4 ? 29.325 : (x < 50.55 ? 43.475 : (x < 62.45 ? 56.5 : 68.875));
	float seed = bay*.207 + sign(pos.x)*4.788;
	vec2 p = vec2(x + seed,y);
	// Distinct aggregate, pour joints and runoff under each curved steel leaf.
	float broad = grain(p*.061) + .62*grain(p.yx*.096 + vec2(seed,0.));
	float grit = grain(p*1.84) + .39*grain(p.yx*6.77);
	float trace = grain(p * vec2(.33, .024)) + .69*grain(p * vec2(.152,.047));
	float seep = grain(p*vec2(1.08,.035))*.42+trace;
	float wet = smoothstep(-.035,1.25,seep+.19*grit)*(.22+.78*smoothstep(8.,17.2,y));
	float edge = smoothstep(3.31, 5.11,abs(x-bay));
	float shade = .032*broad + .027*grit - .165*wet - .071*edge;
	float damp = smoothstep(14.51,17.43,y+.9*seep)+.75*(1.-smoothstep(1.,3.,y+.63*seep));
	vec2 grid=vec2((x-bay)/3.39,y/3.375);
	vec2 dist=abs(fract(grid+.5)-.5);
	vec2 fw=max(fwidth(grid),vec2(.0003));
	vec2 lines=vec2(1.)-smoothstep(vec2(.003),vec2(.003)+fw,dist);
	lines*=min(vec2(1.),.006/fw);
	float joint=max(lines.x,lines.y);
	vec3 mix_color=mix(vec3(.706,.696,.635),vec3(.34,.455,.422),clamp(damp*.46+.13*wet,0.,.8));
	ALBEDO=mix_color*(1.+shade-.22*joint);
	ROUGHNESS=.83-.21*damp-.11*wet;
	SPECULAR=.26;
}
