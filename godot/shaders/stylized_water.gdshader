shader_type spatial;
render_mode cull_disabled, ambient_light_disabled, specular_disabled, fog_disabled;

#include "res://shaders/city_common.gdshaderinc"

uniform int kind;
varying vec3 wp;
varying vec3 lit_color;
varying vec3 shade_color;

// Four quay contours from RiverWalk; metres east / north in the exported city.
uniform sampler2D bank_edges : filter_linear, repeat_disable;
uniform bool canal = false;

vec4 banks(float n) {
	return textureLod(bank_edges, vec2((.5+(n-170.)*.5)/float(textureSize(bank_edges,0).x),.5),0.);
}

// A wind swell, its crossing wake and shorter crests. Phase travels south;
// soften each band before it becomes smaller than a screen pixel.
vec2 ripple(vec2 p,vec2 k,float phase,float amp,float px) {
	return k * inversesqrt(dot(k,k)) * (amp*cos(dot(p,k)+phase)
			* (1.-smoothstep(1.6,4.4,length(k)*px)));
}

void canal_light(vec2 point,vec3 eye,float px,float t,out vec3 sunlit,out vec3 shade) {
	vec4 w=banks(point.y);
	float tip=max(0.,point.y-464.);
	bool west=point.x<(w.y+w.z)*.5;
	vec2 bank=vec2(point.x-w.x,w.w-point.x);
	if (west) { bank.y=min(bank.y,length(vec2(w.y-point.x,tip))); }
	else { bank.x=min(bank.x,length(vec2(point.x-w.z,tip))); }
	float shore=max(min(bank.x,bank.y),0.);
	float bounded=1.-smoothstep(491.,513.,point.y);
	// Upstream channel behind Dam (N=585..644, real stone quays at X=-11.4 and X=+4.6):
	// restore real coastal shore distance & green/quay reflections so upstream matches the main emerald-teal canal!
	float up_chan=smoothstep(575.,598.,point.y);
	float up_shore=max(min(point.x+11.4,4.6-point.x),0.);
	shore=mix(mix(12.,shore,bounded),up_shore,up_chan);
	bounded=max(bounded,up_chan*0.85);
	vec4 delta=(banks(point.y+2.)-banks(point.y-2.))*.25;
	float bend=mix(west?(delta.x+delta.y)*.5:(delta.z+delta.w)*.5,
			(delta.x+delta.w)*.5,smoothstep(448.,464.,point.y));
	vec2 p=point-vec2(west?w.x:w.w,300.);
	p.x=mix(p.x,point.x,smoothstep(444.,461.,point.y));
	float drift=grain(point*.33+vec2(-.086,.142)*t);
	vec2 q=point+vec2(.14,.21)*drift;
	q.y+=.13*sin(p.x*1.7+.61*t)+.11*sin(point.x*2.3-point.y*.74+.72*t);
	vec2 slope=ripple(q,vec2(1.08,4.5),1.76*t,.067,px)
			+ripple(q,vec2(-2.7,7.35),2.48*t+3.2*drift,.039,px)
			+ripple(q,vec2(4.17,12.1),3.03*t+1.2,.031,px)
			+ripple(q,vec2(-7.9,19.4),4.84*t+drift*5.2,.027,px)
			+ripple(q,vec2(13.7,33.5),5.83*t,.024,px)
			+ripple(q,vec2(-28.1,36.2),-4.1*t+drift*7.5,.017,px);
	slope.x+=.035*cos(12.*shore-2.15*t+drift*3.)*exp(-.57*shore)*(1.-smoothstep(.07,.23,px));
	vec3 normal=normalize(vec3(-slope,1.));
	vec3 ray=reflect(-eye,normal);
	float fres=pow(1.-clamp(dot(normal,eye),0.,1.),3.);
	// Intersect the reflected ray with the local tangent of the quay.
	float cross_river=ray.x-ray.y*bend;
	float travel=(cross_river<0.?bank.x:bank.y)/max(.024,abs(cross_river));
	// Past the island nose a ray can see right across the joined channel.
	float across=(cross_river<0.?point.x-w.x:w.w-point.x)/max(.024,abs(cross_river));
	travel=mix(travel,across,smoothstep(462.,466.,point.y));
	float y=travel*ray.z;
	float u=point.y+travel*ray.y;
	float wall=(1.-smoothstep(1.83,2.18,y))*bounded;
	float trees=grain(vec2(u*.27,1.7));
	float roofs=grain(vec2(u*.13,6.7));
	float street=(1.-smoothstep(4.2,7.9,y-4.2*roofs))*(1.-smoothstep(19.,46.,travel))*bounded;
	vec3 sky=mix(vec3(.86,.936,.966),vec3(.42,.714,.846),smoothstep(.0,.7,ray.z));
	vec3 colors=mix(vec3(.109,.39,.351),vec3(.78,.61,.443),smoothstep(.28,.71,trees));
	colors=mix(colors,vec3(.92,.84,.68),smoothstep(.61,.76,roofs));
	vec3 reflected=mix(sky,colors,street*.76);
	reflected=mix(reflected,mix(vec3(.09,.27,.28),vec3(.60,.67,.603),smoothstep(.34,.78,y)),wall);
	float shallows=exp(-.26*shore);
	float contact=exp(-1.97*shore);
	float sparkle=pow(max(dot(normal,normalize(eye+normalize(vec3(.616,.57,1.)))),0.),350.);
	float wind=grain(q*vec2(.67,2.3)+vec2(-.14,.52)*t);
	float comb=pow(clamp(.54+slope.y*2.9+(.5-wind)*.31,0.,1.),10.);
	vec3 water=mix(vec3(.075,.472,.545),vec3(.366,.786,.692),shallows);
	water+=vec3(.088,.105,.092)*(drift-.5+wind*.48+slope.y*1.48);
	float caustic=abs(sin(q.x*4.2+wind*3.5+t*.6)+sin(q.y*8.1+drift*5.2-t*.64));
	water+=vec3(.075,.085,.058)*shallows*(1.-smoothstep(.0,.38,caustic))*(1.-smoothstep(.04,.17,px));
	float wet=exp(-12.*abs(shore-.104-.094*wind))*smoothstep(.43,.82,wind);
	float mirror=.115+.74*fres;
	vec3 color=mix(water,reflected,mirror);
	color*=1.-.37*contact;
	color+=vec3(.176,.23,.195)*wet;
	sunlit=color+vec3(1.,.965,.82)*(sparkle*.83+comb*(.11+.38*smoothstep(.48,.83,wind)));
	shade=mix(color*vec3(.54,.734,.813),reflected,.075+.14*fres);
}

void vertex() {
	wp = city_position((MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz);
}

void fragment() {
	vec2 p = wp.xy;
	float t = TIME;
	float d = length(VERTEX);
	vec3 mist = vec3(0.823, 0.894, 0.948);
	vec3 shadow = vec3(0.);
	vec3 exposed = vec3(0.);
	float fade = 0.;
	vec2 point = vec2(-wp.x-100.,321.5-wp.y);
	float pixel = length(fwidth(point));
	// Only the mouth needs both the open-sea and canal shading.
	if (!canal || point.y < 185.) {
		float a = grain(p * vec2(0.919, 3.128) + vec2(t * 0.22, -t * 0.366));
		float b = grain(p * vec2(3.768, 1.39) + vec2(-t * 0.542, -t * 0.231) + a);
		float c = grain(p * vec2(5.74, 11.489) + vec2(t * 0.31, -t * 0.58) + 0.671 * b);
		float w = (a - 0.5) * 0.48 + (b - 0.5) * 0.332 + (c - 0.5) * 0.224;
		float up = clamp((mat3(INV_VIEW_MATRIX) * VIEW).y, 0.0, 1.0);
		float fres = pow(1.0 - up, 3.1);
		vec3 body = mix(vec3(0.08, 0.519, 0.55), vec3(0.36, 0.81, 0.765), clamp(0.56 + w * 0.94, 0.0, 1.0));
		vec3 horizon = mix(vec3(0.11, 0.31, 0.35), vec3(0.82, 0.935, 0.908), smoothstep(0.02, 0.16, w + up * 0.09));
		float flash = smoothstep(0.81, 0.984, 0.52 * c + 0.32 * a + 0.16 * b);
		if (kind == 36 || kind == 37) {
			float shimmer = 0.5 + 0.5 * sin(3.97 * t + p.x * 3.4 + p.y * 0.51 + a);
			flash += smoothstep(0.42, 0.972, shimmer) * (kind == 36 ? 0.81 : 0.38);
		}
		fade = smoothstep(22.0, 160.0, d) * 0.56;
		shadow = mix(body * vec3(0.68, 0.783, 0.856), horizon, 0.15 + fres * 0.53);
		exposed = mix(body, horizon, 0.15 + fres * 0.53) + vec3(0.605, 0.55, 0.392) * flash;
	}
	if (canal) {
		vec3 v=mat3(INV_VIEW_MATRIX)*VIEW;
		vec3 sunlight;
		vec3 shadowed;
		canal_light(point,vec3(v.x,-v.z,v.y),pixel,t,sunlight,shadowed);
		float blend=smoothstep(170.,185.,point.y);
		shadow=mix(shadow,shadowed,blend);
		exposed=mix(exposed,sunlight,blend);
		fade=mix(fade,smoothstep(37.,202.,d)*.51,blend);
	}
	shade_color = display_to_linear(mix(shadow, mist, fade));
	lit_color = display_to_linear(mix(exposed, mist, fade));
	ALBEDO = vec3(1.0);
	EMISSION = shade_color;
	ROUGHNESS = 1.0;
	SPECULAR = 0.0;
}

void light() {
	if (LIGHT_IS_DIRECTIONAL) {
		DIFFUSE_LIGHT += (lit_color - shade_color) * ATTENUATION;
	}
}
