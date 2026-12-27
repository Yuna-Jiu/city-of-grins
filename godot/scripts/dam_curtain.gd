extends Node3D

## Exterior waterworks in the local coordinates of the oak threshold.
## The gate stays latched after acceptance, even while the hall hides the city.
enum Phase { COVERED, CHECKING, REFUSED, DIVERTING, CLEAR }
const TRAVEL := 2.20
const FLIGHT := 1.43
const CLEAR_TIME := TRAVEL + FLIGHT + .32
const HALF_OPEN := 3.02
const SCAN_TIME := 1.18
const Curtain := preload("res://shaders/dam_curtain.gdshader")
var phase := Phase.COVERED
var elapsed := 0.0
var barrier: CollisionShape3D
var _flows: Array[ShaderMaterial] = []
var _trays: Array[Node3D] = []
var _heads: Array[Node3D] = []
var _river: AudioStreamPlayer3D
var _drive: AudioStreamPlayer3D
var _water_level := 0.
var _spots: Array[SpotLight3D] = []
var _glass := StandardMaterial3D.new()
var _teal := _alloy("286461", .44)
var _brass := _alloy("bc9255", .53)
var _iron := _alloy("283c40", .33)


func bind_ford(shell: Node, waves: Texture2D, site_origin: Vector3) -> void:
	# The basin shares the falling water's clock, including retries, teleports
	# and time spent watching from either bank. No per-stone updates.
	for group in ["FordPool","FordOverflow","FordStones","FordReef"]:
		var part := shell.find_child(group,true,false) as MeshInstance3D
		if not part:
			push_error("Missing dam forebay mesh " + group)
			continue
		var mat := ShaderMaterial.new()
		if group in ["FordStones","FordReef"]:
			mat.shader = preload("res://shaders/dam_stone.gdshader")
			mat.set_shader_parameter("reef",group == "FordReef")
		else:
			mat.shader = preload("res://shaders/dam_ford.gdshader")
			mat.set_shader_parameter("overflow",group == "FordOverflow")
			mat.set_shader_parameter("travel",TRAVEL)
			mat.set_shader_parameter("flight",FLIGHT)
			part.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			part.extra_cull_margin = .55
			if group == "FordPool":
				_flows.append(mat)
		mat.set_shader_parameter("wave_field",waves)
		mat.set_shader_parameter("site_origin", site_origin)
		part.material_override = mat


func build(waves: Texture2D, blocker: CollisionShape3D) -> void:
	barrier = blocker
	_water(waves, false)
	_water(waves, true)
	_drain()
	_glass.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	_box(self, Vector3(0,10.56,3.805), Vector3(7.76,.91,.48), _teal)
	_box(self, Vector3(0,10.27,4.08), Vector3(7.74,.085,.15), _brass)
	_box(self, Vector3(0,10.107,3.91), Vector3(7.74,.14,.49), _iron)
	for side in [-1.,1.]:
		_tray(side)
		_searchlight(side)
	if DisplayServer.get_name() != "headless":
		_river = _sound("current",Vector3(0,1.12,6.12),true)
		_drive = _sound("winch",Vector3(0,9.57,4.12),false)
	reset()


func _sound(track: String, at: Vector3, looped: bool) -> AudioStreamPlayer3D:
	var out := AudioStreamPlayer3D.new()
	var sample := load("res://assets/audio/"+track+".mp3").duplicate() as AudioStreamMP3
	sample.loop = looped
	out.stream = sample
	out.max_distance = 39.
	out.unit_size = 8.
	out.max_db = 1.
	out.volume_db = -80.
	out.position = at
	add_child(out)
	return out


func mix_audio(delta: float, muted: bool, aperture: float, indoor: bool) -> void:
	if not _river: return
	var audible := not muted and is_visible_in_tree()
	var open_air := aperture if indoor else 1.
	var level := .28 if cleared() else 1.
	if phase == Phase.DIVERTING:
		level = 1. - .72 * smoothstep(FLIGHT, FLIGHT+TRAVEL, elapsed)
	var target := level * open_air if audible else 0.
	_water_level = lerpf(_water_level,target,1.-exp(-delta*7.0))
	if _water_level < .001 or not audible:
		if _river.playing: _river.stop()
	else:
		if not _river.playing: _river.play()
		_river.volume_db = linear_to_db(_water_level)
	if phase == Phase.DIVERTING and elapsed < TRAVEL and audible:
		if not _drive.playing: _drive.play(elapsed)
		_drive.volume_db = -7. + linear_to_db(maxf(.001,1.-smoothstep(TRAVEL-.35,TRAVEL,elapsed)))
	elif _drive.playing:
		_drive.stop()


func reset() -> void:
	phase = Phase.COVERED
	elapsed = 0.
	barrier.set_deferred("disabled", false)
	_set_flow(0.)
	_aim(Vector3.ZERO, 1.0)


func cleared() -> bool:
	return phase == Phase.CLEAR


func _set_flow(seconds: float) -> void:
	for flow in _flows:
		flow.set_shader_parameter("seconds", seconds)
	var travel := smoothstep(0.,TRAVEL,seconds)
	for tray in _trays:
		tray.visible = travel > .003
		tray.scale.x = maxf(travel, .003)
		tray.scale.y = maxf(travel, .003)


func advance(delta: float, feet: Vector3, eligible: bool) -> void:
	var near := absf(feet.x) < 2.17 and absf(feet.y) < .65 and feet.z > 12.24 and feet.z < 14.44
	var left := absf(feet.x) > 2.65 or absf(feet.y) > 1. or feet.z < 11.97 or feet.z > 14.94
	elapsed += delta
	match phase:
		Phase.COVERED:
			if near:
				phase = Phase.CHECKING
				elapsed = 0.
		Phase.CHECKING:
			if left:
				phase = Phase.COVERED
				elapsed = 0.
			elif elapsed >= SCAN_TIME:
				phase = Phase.DIVERTING if eligible else Phase.REFUSED
				elapsed = 0.
		Phase.REFUSED:
			if left:
				phase = Phase.COVERED
				elapsed = 0.
			elif eligible:
				phase = Phase.CHECKING
				elapsed = 0.
		Phase.DIVERTING:
			_set_flow(elapsed)
			if elapsed >= CLEAR_TIME:
				phase = Phase.CLEAR
				elapsed = 0.
				barrier.set_deferred("disabled", true)
	if phase in [Phase.CHECKING,Phase.REFUSED] or elapsed < 4.0:
		_aim(feet, delta)


func _aim(feet: Vector3, delta: float) -> void:
	var tracking := phase == Phase.CHECKING or (phase == Phase.REFUSED and elapsed < 2.4)
	var tint := Color("ffe1ad")
	if tracking:
		tint = Color("fff2cb") if phase == Phase.CHECKING else Color("ff522c")
	elif phase == Phase.DIVERTING or cleared():
		tint = Color("77efd5")
	var weight := 1. - exp(-5.8*delta)
	_glass.albedo_color = _glass.albedo_color.lerp(tint * (1.58 if tracking else 1.21), weight)
	for i in _heads.size():
		var head := _heads[i]
		var spot := _spots[i]
		var side := signf(head.position.x)
		var target := Vector3(side*2.65, .22, 6.1)
		if tracking: target = feet + Vector3(0,.91,0)
		elif cleared() or phase == Phase.DIVERTING: target = Vector3(side*1.9,.12,2.1)
		var direction := target - head.position
		if Vector2(direction.x,direction.z).length_squared() < .011:
			direction.z = .105
		var aim := Basis.looking_at(direction.normalized(), Vector3.UP)
		head.basis = head.basis.slerp(aim, weight).orthonormalized()
		spot.light_color = spot.light_color.lerp(tint, weight)
		spot.light_energy = lerpf(spot.light_energy, 19. if tracking else 6.5, weight)


func _alloy(hex: String, metal: float) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.albedo_color = Color(hex)
	m.metallic = metal
	m.roughness = .38
	return m


func _part(parent: Node3D, mesh: Mesh, at: Vector3, finish: Material) -> MeshInstance3D:
	var part := MeshInstance3D.new()
	part.mesh = mesh
	part.material_override = finish
	part.layers = 2
	part.position = at
	parent.add_child(part)
	return part


func _box(parent: Node3D, at: Vector3, size: Vector3, finish: Material) -> MeshInstance3D:
	var mesh := BoxMesh.new()
	mesh.size = size
	return _part(parent, mesh, at, finish)


func _drum(parent: Node3D, at: Vector3, r: float, length: float, finish: Material) -> void:
	var mesh := CylinderMesh.new()
	mesh.height = length
	mesh.top_radius = r
	mesh.bottom_radius = r
	mesh.radial_segments = 32
	_part(parent,mesh,at,finish).rotation.x = PI*.5


func _searchlight(side: float) -> void:
	var head := Node3D.new()
	head.position = Vector3(3.54*side,1.38,8.37)
	add_child(head)
	_heads.append(head)
	_box(self,Vector3(4.14*side,1.38,8.045),Vector3(.45,.74,.58),_iron)
	_box(self,head.position + Vector3(.39*side,-.31,-.04),Vector3(.9,.14,.31),_brass)
	_box(self,head.position + Vector3(0,-.25,0),Vector3(.18,.28,.16),_teal)
	_drum(head,Vector3.ZERO,.28,.54,_teal)
	_drum(head,Vector3(0,0,.235),.292,.088,_iron)
	_drum(head,Vector3(0,0,.276),.252,.044,_teal)
	_drum(head,Vector3(0,0,.303),.198,.028,_brass)
	_drum(head,Vector3(0,0,.324),.173,.026,_iron)
	for row in [-1.,0.,1.]:
		_box(head,Vector3(0,.071*row,.346),Vector3(.204 if row else .264,.023,.038),_teal)
	_drum(head,Vector3(0,0,-.09),.29,.046,_brass)
	_drum(head,Vector3(0,0,-.26),.307,.11,_brass)
	_drum(head,Vector3(0,0,-.32),.255,.028,_iron)
	_drum(head,Vector3(0,0,-.342),.209,.021,_glass)
	var spot := SpotLight3D.new()
	spot.position.z = -.364
	spot.light_cull_mask = 2
	spot.shadow_caster_mask = 2
	spot.spot_range = 9.0
	spot.spot_angle = 21.
	spot.spot_attenuation = .82
	head.add_child(spot)
	_spots.append(spot)


func _tray(side: float) -> void:
	# The inclined collectors telescope out from a common central bearing.
	var tray := Node3D.new()
	tray.position = Vector3(0,10.065,3.95)
	add_child(tray)
	_trays.append(tray)
	var slope := -side*atan2(.61, HALF_OPEN)
	var center := Vector3(side * HALF_OPEN*.5, -.305, 0.)
	var span := Vector2(HALF_OPEN, .61).length()
	_box(tray,center,Vector3(span,.12,.84),_iron).rotation.z = slope
	# Back flange rises into the continuous feed slot above both chutes.
	_box(tray,Vector3(1.5*side,-.068,-.215),Vector3(3.02,.61,.154),_teal).rotation.z = slope
	_box(tray,Vector3(2.943*side,-.481,.126),Vector3(.211,.168,.607),_iron).rotation.z = slope
	_box(tray,center+Vector3(0,.045,.398),Vector3(span,.21,.104),_teal).rotation.z = slope
	_box(tray,center+Vector3(0,.15,.446),Vector3(span,.043,.046),_brass).rotation.z = slope
	_box(tray,Vector3(side*HALF_OPEN,-.59,.41),Vector3(.12,.245,.143),_brass).rotation.z = slope
	if side > 0.:
		_drum(self,Vector3(0,10.09,4.41),.19,.21,_teal)
		_drum(self,Vector3(0,10.09,4.548),.113,.071,_brass)


func _drain() -> void:
	# A dark trough and raised slots above the 6 mm paving. One draw for
	# all grate bars. The player keeps the level walking surface below.
	var well := _alloy("102126", .09)
	_box(self,Vector3(0,.012,6.12),Vector3(7.77,.01,1.39),well)
	for edge in [-1.,1.]:
		_box(self,Vector3(0,.023,6.12+edge*.69),Vector3(7.78,.033,.082),_iron)
		_box(self,Vector3(0,.025,6.12+edge*.748),Vector3(7.78,.026,.025),_brass)
	for x in [-2.78,-1.39,0.,1.39,2.78]:
		_box(self,Vector3(x,.029,6.12),Vector3(.083,.032,1.302),_teal)
	var mesh := BoxMesh.new()
	mesh.size = Vector3(.043,.024,1.295)
	mesh.material = _iron
	var grate := MultiMesh.new()
	grate.transform_format = MultiMesh.TRANSFORM_3D
	grate.mesh = mesh
	grate.instance_count = 78
	for i in grate.instance_count:
		grate.set_instance_transform(i, Transform3D(Basis.IDENTITY,Vector3((i-38.5)*.099,.025,6.12)))
	var ribs := MultiMeshInstance3D.new()
	ribs.multimesh = grate
	ribs.layers = 2
	add_child(ribs)


func _water(waves: Texture2D, boil: bool) -> void:
	var mat := ShaderMaterial.new()
	mat.shader = Curtain
	mat.set_shader_parameter("wave_field", waves)
	mat.set_shader_parameter("impact", boil)
	mat.set_shader_parameter("travel", TRAVEL)
	mat.set_shader_parameter("flight", FLIGHT)
	mat.set_shader_parameter("opening", HALF_OPEN)
	mat.render_priority = 4 if boil else 3
	_flows.append(mat)
	var vertices := PackedVector3Array()
	var coords := PackedVector2Array()
	var indices := PackedInt32Array()
	var rows := 25 if boil else 84
	const COLS := 48
	for side in [-1.,1.]:
		for j in rows+1:
			for i in COLS+1:
				var k := vertices.size()
				var uv := Vector2(float(i)/COLS, float(j)/rows)
				coords.append(uv)
				vertices.append(Vector3(side*(.001+3.91*uv.x),10.*(1.-uv.y),4.+2.*uv.y))
				if j == rows or i == COLS: continue
				var next := k + COLS + 1
				indices.append_array(PackedInt32Array([k,k+1,next,next,k+1,next+1]))
	var data := []
	data.resize(Mesh.ARRAY_MAX)
	data[Mesh.ARRAY_VERTEX] = vertices
	data[Mesh.ARRAY_TEX_UV] = coords
	data[Mesh.ARRAY_INDEX] = indices
	var mesh := ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,data)
	var water := _part(self,mesh,Vector3.ZERO,mat)
	water.name = "SumpFoam" if boil else "Veil"
	water.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	water.custom_aabb = AABB(Vector3(-4.3,-.25,3.45),Vector3(8.6,10.7,4.1))
