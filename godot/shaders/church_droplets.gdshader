shader_type spatial;
render_mode unshaded, blend_mix, cull_disabled, depth_draw_never, shadows_disabled;

// Each instance shares one ballistic splash path. The flight starts and
// ends at pool height so no particles bounce off invisible planes.
varying float coverage;
varying float glimmer;

void vertex() {
	float duration=INSTANCE_CUSTOM.r;
	float cycle=(TIME+INSTANCE_CUSTOM.a)*1.0/duration;
	float s=fract(cycle);
	float elapsed=duration*s;
	vec3 at=MODEL_MATRIX[3].xyz;
	float scattered=fract(sin(floor(cycle)*2.13+INSTANCE_CUSTOM.a*11.33)*316.1);
	float speed=9.81*.5*duration;
	float rise=elapsed*(speed-4.905*elapsed);
	vec3 velocity=vec3(INSTANCE_CUSTOM.g,speed-9.81*elapsed,INSTANCE_CUSTOM.b);
	at+=vec3(velocity.x*elapsed,rise,velocity.z*elapsed);
	at.z+=.042*(scattered-.5);
	float distance_to_eye=distance(CAMERA_POSITION_WORLD,at);
	coverage=(1.-smoothstep(3.,9.,distance_to_eye))*smoothstep(0.,.06,s)*(1.-smoothstep(.89,1.,s));
	vec2 dir=(mat3(VIEW_MATRIX)*velocity).xy;
	float size=.0027+.0036*scattered;
	vec2 axis=normalize(dir+vec2(.0001,0.));
	vec2 offsets=VERTEX.x*vec2(axis.y,-axis.x)*size*2.+VERTEX.y*axis*(size*2.+length(dir)*.007);
	vec4 camera_pos=VIEW_MATRIX*vec4(at,1.);
	camera_pos.xy+=offsets;
	POSITION=PROJECTION_MATRIX*camera_pos;
	glimmer=.22+.43*scattered;
}

void fragment() {
	vec2 q=UV*2.-1.;
	float r=dot(q,q);
	ALBEDO=vec3(.82,.915,.902)*glimmer;
	ALPHA=coverage*(1.-smoothstep(.14,1.,r))*.72;
}
