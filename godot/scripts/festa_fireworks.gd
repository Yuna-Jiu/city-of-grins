extends Node3D
# Ballistic sparks sampled directly from the show clock, including on replay.
const SHOTS = [
	[86.73,Vector3(-33,65,-486),Color(1,.38,.09)],
	[87.9,Vector3(32,68,-487),Color(.06,.84,.83)],
	[89.52,Vector3(-49,82,-481),Color(1,.64,.06)],
	[89.96,Vector3(46,81,-482),Color(1,.14,.12)],
	[91.36,Vector3(0,108,-515),Color(1,.57,.11)]]
var clouds: Array[MultiMeshInstance3D] = []

func _ready() -> void:
	var program := Shader.new()
	program.code = """
shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, shadows_disabled;
uniform float age;
uniform vec3 tint;
uniform float radius;
varying float energy;
varying float seed;
void vertex(){
	vec4 d = INSTANCE_CUSTOM;
	float trail = mod(float(INSTANCE_ID),12.0);
	float a = age - trail * 0.021;
	float k=max(a,0.0);
	vec3 p = d.xyz * radius * (1.0-exp(-1.92*k));
	p.y -= 6.1*k*k;
	p.x += k*k*1.6;
	float life = 1.15+0.98*d.w;
	float size = mix(0.94,0.15,trail/12.0)*(0.65+0.65*d.w);
	energy = step(0.0,a)*(1.0-smoothstep(life*.48,life,k))*(1.0-trail/13.0);
	energy *= 0.84+0.16*sin(k*24.0+53.0*d.w);
	seed=d.w;
	if (float(INSTANCE_ID)<12.0) {
		p=vec3(0.0,126.0*a,0.0);
		energy=smoothstep(-.48,-.32,a)*(1.0-step(0.0,a));
		size*=1.6;
	}
	vec4 center=MODELVIEW_MATRIX*vec4(p,1.0);
	center.xy+=VERTEX.xy*size*(0.3+energy);
	POSITION=PROJECTION_MATRIX*center;
}
void fragment(){
	float r = length(UV*2.0-1.0);
	float core = 1.0-smoothstep(.04,.44,r);
	float halo = pow(max(1.0-r,0.0),2.0);
	vec3 c = mix(tint,vec3(1.,.79,.31),step(.76,seed));
	ALBEDO=mix(c,vec3(1.,.94,.76),core*.83);
	EMISSION=c*(.55+core*2.1)*energy;
	ALPHA=clamp(energy*(core*1.9+halo*.92),0.,1.);
}"""
	var rng := RandomNumberGenerator.new()
	rng.seed = 7134
	for cue in SHOTS:
		var cloud := MultiMeshInstance3D.new()
		var mm := MultiMesh.new()
		mm.transform_format = MultiMesh.TRANSFORM_3D
		mm.use_custom_data = true
		var quad := QuadMesh.new()
		quad.size = Vector2(2.4,2.4)
		mm.mesh = quad
		mm.instance_count = 12 * 129
		for i in 129:
			var v := Vector3(rng.randfn(),rng.randfn(),rng.randfn()).normalized()*rng.randf_range(.51,1.08)
			var data := Color(v.x,v.y,v.z,rng.randf())
			for j in 12:
				mm.set_instance_transform(i*12+j,Transform3D.IDENTITY)
				mm.set_instance_custom_data(i*12+j,data)
		var mat := ShaderMaterial.new()
		mat.shader = program
		mat.set_shader_parameter("tint",Vector3(cue[2].r,cue[2].g,cue[2].b))
		mat.set_shader_parameter("radius",32.0 if clouds.size()==4 else 21.0)
		cloud.multimesh = mm
		cloud.material_override = mat
		cloud.custom_aabb = AABB(Vector3(-48,-72,-48),Vector3(96,120,96))
		cloud.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		cloud.position = cue[1]
		cloud.visible = false
		add_child(cloud)
		clouds.append(cloud)

func sample_time(seconds: float) -> void:
	for i in clouds.size():
		var age := seconds - float(SHOTS[i][0])
		clouds[i].visible = age > -.49 and age < 2.45
		if clouds[i].visible:
			clouds[i].material_override.set_shader_parameter("age",age)
