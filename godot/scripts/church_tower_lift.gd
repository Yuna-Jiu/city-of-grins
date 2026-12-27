extends Node3D

## A lift in each rear buttress, independent of the oak doors and city clock.
## All coordinates are local to the study. The front of a car faces the river.
var actor: CharacterBody3D
var center_x: float
var front: float
var back: float
var cab_y: float
var low: float
var high: float
var travel_high: float
var deck: float
var upper_destination := "眺望层"
var lower_destination := "二层环廊"
var car: Node3D
var lower_gates: Array[Node3D] = []
var upper_gates: Array[Node3D] = []
var original_exit_gates: Array[Node3D] = []
var car_gates: Array[Node3D] = []
var gate_blocks: Array[CollisionShape3D] = []
var ride_time := 0.0
var riding := false
var at_top := false
var upper_access_enabled := true
var _was_simulating := false
var _arrived := false
var _delta_feet := 0.0
var _joinery: Dictionary = {}
var _pointer: Node3D
var _wheels: Array[Node3D] = []
var _lamps: Array[Light3D] = []
var _mats: Dictionary = {}
var _meshes: Dictionary = {}
const SEAL := .88
const TRAVEL := 12.0
const TOTAL := TRAVEL + SEAL*2.0


func _finish(code: String, tint: Color, metal: float, rough: float, glowing := 0.0, texture := "") -> void:
	var mat := StandardMaterial3D.new()
	mat.albedo_color = tint
	mat.metallic = metal
	mat.roughness = rough
	if glowing > 0.0:
		mat.emission_enabled = true
		mat.emission = tint
		mat.emission_energy_multiplier = glowing
	if not texture.is_empty():
		var path := "res://assets/studies/church_hall_v3/textures/" + texture
		mat.albedo_texture = load(path + "_base.png")
		mat.normal_enabled = true
		mat.normal_texture = load(path + "_normal.png")
		mat.normal_scale = .60 if texture == "lift_oak" else .42
		mat.roughness_texture = load(path + "_rough.png")
		mat.roughness_texture_channel = BaseMaterial3D.TEXTURE_CHANNEL_RED
		mat.metallic_specular = .32 if texture == "lift_oak" else .45
		mat.uv1_triplanar = code == "wall"
		if mat.uv1_triplanar: mat.uv1_scale = Vector3(.68,.68,.68)
		mat.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
	_mats[code] = mat


func _part(parent: Node3D, pos: Vector3, dims: Vector3, code: String, round_part := false) -> MeshInstance3D:
	var item := MeshInstance3D.new()
	var key := str(dims) + code + str(round_part)
	if not _meshes.has(key):
		var m: PrimitiveMesh
		if round_part:
			var cyl := CylinderMesh.new()
			cyl.radial_segments = 24
			cyl.rings = 1
			cyl.top_radius = dims.x*.5
			cyl.bottom_radius = dims.x*.5
			cyl.height = dims.y
			m = cyl
		else:
			var cube := BoxMesh.new()
			cube.size = dims
			m = cube
		m.material = _mats[code]
		_meshes[key] = m
	item.mesh = _meshes[key]
	item.position = pos
	item.layers = 4
	parent.add_child(item)
	return item


func _node(parent: Node3D, pos: Vector3) -> Node3D:
	var item := Node3D.new()
	item.position = pos
	parent.add_child(item)
	return item


func _block(parent: Node3D, pos: Vector3, dims: Vector3, pitch := 0.0) -> CollisionShape3D:
	var body := StaticBody3D.new()
	body.position = pos
	body.rotation.x = pitch
	var proxy := CollisionShape3D.new()
	var shape := BoxShape3D.new()
	shape.size = dims
	proxy.shape = shape
	body.add_child(proxy)
	parent.add_child(body)
	return proxy


func _light(parent: Node3D, pos: Vector3, radius: float, power: float, tint: Color, mask: int, specular := .48) -> void:
	var lamp := OmniLight3D.new()
	lamp.position = pos
	lamp.omni_range = radius
	lamp.light_color = tint
	lamp.light_energy = power
	lamp.light_cull_mask = mask
	lamp.omni_attenuation = 1.62
	lamp.light_size = .112
	lamp.light_specular = specular
	lamp.shadow_enabled = false
	parent.add_child(lamp)
	_lamps.append(lamp)


func _load_craft() -> void:
	# Store one mesh per moving assembly. The two landings and all six leaves
	# reuse the same geometry and the same in-project oak and stone textures.
	var kit := (load("res://assets/studies/church_hall_v3/church_lift.glb") as PackedScene).instantiate()
	for part in kit.find_children("*", "MeshInstance3D", true, false):
		var source := part as MeshInstance3D
		_joinery[String(source.name)] = source.mesh
	kit.free()


func _craft(parent: Node3D, key: String) -> MeshInstance3D:
	var model := MeshInstance3D.new()
	model.mesh = _joinery[key]
	model.name = key
	model.layers = 4
	for i in model.mesh.get_surface_count():
		var source := model.mesh.surface_get_material(i)
		var code := String(source.resource_name).trim_prefix("MAT_Lift")
		model.set_surface_override_material(i, _mats[code])
	parent.add_child(model)
	return model


func _gate(parent: Node3D, z: float, doors: Array[Node3D], face_out: bool) -> void:
	for hand in [-1.0, 1.0]:
		var leaf := _craft(parent, "OakLeaf")
		leaf.position = Vector3(hand * .676, 0, z)
		if not face_out: leaf.rotation.y = PI
		doors.append(leaf)


func _move_gate(doors: Array[Node3D], openness: float) -> void:
	for i in doors.size():
		doors[i].position.x = (-1.0 if i == 0 else 1.0)*(.676+openness*1.40)


func _housing() -> void:
	var depth := back-front
	var z := cab_y-front
	var top := high+5.4
	var mid := (22.92+top)/2.0
	for hand in [-1.0,1.0]:
		_part(self,Vector3(hand*2.427,mid,0),Vector3(.35,top-22.92,depth),"wall")
		for offset in [-1.51,1.51]:
			_part(self,Vector3(hand*2.05,(low+top)/2,offset),Vector3(.159,top-low,.19),"steel")
			_part(self,Vector3(hand*1.925,(low+top)/2,offset),Vector3(.069,top-low,.12),"brass")
		_part(self,Vector3(hand*1.995,(low+top)/2,-.63),Vector3(.155,top-low,.155),"green",true)
		for i in range(12):
			var y := low+1.13+i*4.8
			_part(self,Vector3(hand*2.12,y,0),Vector3(.22,.19,3.64),"green")
			_part(self,Vector3(hand*1.98,y+.2,.43),Vector3(.30,.48,.13),"bronze")
			_part(self,Vector3(hand*1.81,y+.2,.43),Vector3(.04,.28,.095),"opal")
			var spool := _node(self,Vector3(hand*1.997,y+1.30,.37))
			_wheels.append(spool)
			_craft(spool, "GuideWheel").rotation.y = hand*PI/2
	_part(self,Vector3(0,mid,-depth*.5+.171),Vector3(4.52,top-22.92,.34),"wall")
	if travel_high < high-.01:
		# The landing doorway spans [travel_high, travel_high + 3.04] above the floor.
		var lower_span := travel_high - 22.92
		var upper_span := high - (travel_high + 3.04)
		if lower_span > 0.0:
			_part(self,Vector3(0,22.92+lower_span*.5,z-.176),Vector3(4.52,lower_span,.35),"wall")
		if upper_span > 0.0:
			_part(self,Vector3(0,travel_high+3.04+upper_span*.5,z-.176),Vector3(4.52,upper_span,.35),"wall")
	else:
		_part(self,Vector3(0,(22.92+high)*.5,z-.176),Vector3(4.52,high-22.92,.35),"wall")
	_part(self,Vector3(0,high+4.22,z-.176),Vector3(4.52,2.36,.35),"wall")
	_part(self,Vector3(0,top,0),Vector3(5.31,.26,depth+.13),"green")
	for level in [low,high]:
		var landing := _node(self,Vector3(0,level,z))
		landing.name = "LowerLanding" if level==low else "OriginalUpperLanding"
		var car_stop := is_equal_approx(level,travel_high)
		_gate(landing,-.213,lower_gates if level==low else (upper_gates if car_stop else original_exit_gates),true)
		var gate_block := _block(landing,Vector3(0,1.51,-.16),Vector3(2.73,3.02,.29))
		if is_equal_approx(level,high) and not car_stop:
			# Keep the old exit open as an ordinary tower passage above the new stop.
			gate_block.disabled = true
			_move_gate(original_exit_gates,1.0)
		elif level==low or car_stop:
			gate_blocks.append(gate_block)
		if is_equal_approx(level,high):
			_craft(landing, "StonePortal")
			for hand in [-1.0,1.0]:
				_part(landing,Vector3(hand*1.82,1.52,-.175),Vector3(.94,3.04,.35),"wall")
				_block(landing,Vector3(hand*2.55,1.52,-.005),Vector3(2.60,3.04,.50))
		_craft(landing, "Landing")
		for hand in [-1.0,1.0]:
			_block(landing, Vector3(hand*1.31,1.49,.095), Vector3(.21,2.98,.27))
		for hand in [-1.0, 1.0]:
			_light(landing, Vector3(hand*1.57, 2.01, .91), 3.9, .44, Color(1,.814,.61), 5 if level == low else 6)
	if travel_high < high-.01:
		var landing := _node(self,Vector3(0,travel_high,z))
		landing.name = "RecorderLanding"
		_gate(landing,-.213,upper_gates,true)
		gate_blocks.append(_block(landing,Vector3(0,1.51,-.16),Vector3(2.73,3.02,.29)))
		_craft(landing,"StonePortal")
		for hand in [-1.0,1.0]:
			_part(landing,Vector3(hand*1.82,1.52,-.175),Vector3(.94,3.04,.35),"wall")
			_block(landing,Vector3(hand*2.55,1.52,-.005),Vector3(2.60,3.04,.50))
		_craft(landing,"Landing")
		for hand in [-1.0,1.0]:
			_block(landing,Vector3(hand*1.31,1.49,.095),Vector3(.21,2.98,.27))
		for hand in [-1.0,1.0]:
			_light(landing,Vector3(hand*1.57,2.01,.91),3.9,.44,Color(1,.814,.61),6)


func _cabin() -> void:
	car = _node(self, Vector3(0,low,0))
	car.name = "CounterweightedCar"
	_craft(car, "Joinery")
	_block(car, Vector3(0,-.12,0), Vector3(3.57,.24,4.12))
	for hand in [-1.0, 1.0]:
		_block(car, Vector3(hand*1.633,1.55,0), Vector3(.17,3.15,3.97))
		_block(car, Vector3(hand*1.524,1.55,1.873), Vector3(.36,3.11,.128))
		_light(car, Vector3(0,2.52,hand*.91), 4.46, 1.04, Color(1.0,.862,.713), 4)
	_block(car, Vector3(0,1.55,-1.81), Vector3(3.4,3.2,.23))
	_pointer = _node(car,Vector3(1.544,1.20,-1.614))
	_part(_pointer, Vector3.ZERO, Vector3(.119,.073,.065), "brass", true)
	_part(_pointer, Vector3(-.038,.0,.036), Vector3(.063,.063,.022), "opal").rotation.z = PI*.25
	_light(car, Vector3(0,.53,.07), 4.8, .245, Color(.826,.865,.953), 4, 0.0)
	_gate(car,1.924,car_gates,false)


func _upper_proxies() -> void:
	var delta := deck-high
	var angle := -atan2(delta,8.40)
	var length := sqrt(8.40*8.40+delta*delta)
	_block(self,Vector3(0,high-.20,cab_y-54.68),Vector3(7.61,.40,2.95))
	# Only the part behind the stair lip is a ramp. The deck and its guards
	# follow the inner faces of the octagon, including both oblique windows.
	var wall := 10.02
	var axis := 49.80
	var half := wall * tan(PI / 8.0)
	var front_y := axis - wall
	var deck_end := 44.80
	var width_at_end := half + deck_end - front_y
	var shape := ConvexPolygonShape3D.new()
	var points := PackedVector3Array()
	for y in [deck-.45,deck]:
		for hand in [-1.0,1.0]:
			points.append(Vector3(hand*half,y,cab_y-front_y))
			points.append(Vector3(hand*width_at_end,y,cab_y-deck_end+.22))
	var deck_body := StaticBody3D.new()
	var deck_col := CollisionShape3D.new()
	shape.points = points
	deck_col.shape = shape
	deck_body.add_child(deck_col)
	add_child(deck_body)
	_block(self,Vector3(0,deck-.016,cab_y-44.674),Vector3(2*width_at_end-.35,.032,.245))
	_block(self,Vector3(0,(high+deck)/2-.12*cos(angle),cab_y-49.0-.12*sin(angle)),Vector3(4.52,.24,length+.020),angle)
	for side in [-2,-1,0,1,2]:
		var azimuth: float = side*PI*.25
		var normal := Vector3(sin(azimuth),0,cos(azimuth))
		var guard := _block(self,Vector3(0,deck+1.46,cab_y-axis)+normal*(wall-.09),Vector3(2*half+.34,3.0,.48))
		guard.get_parent().rotation.y = azimuth
		# The projecting shafts occupy the transitions between clear views.
		for hand in [-1.0,1.0]:
			var post: Vector3 = Vector3(0,deck+1.50,cab_y-axis)+normal*(wall-.15)+Vector3(normal.z,0,-normal.x)*hand*3.47
			var jamb := _block(self,post,Vector3(1.17,3,.76))
			jamb.get_parent().rotation.y = azimuth
	for hand in [-1.0,1.0]:
		_block(self,Vector3(hand*3.71,high+.54,cab_y-54.72),Vector3(.23,1.12,3.10))
		_block(self,Vector3(hand*2.97,high+.54,cab_y-53.25),Vector3(1.57,1.10,.26))
		_block(self,Vector3(hand*2.22,(high+deck)*.5+.55,cab_y-49.0),Vector3(.29,1.17,length+.32),angle)
		_block(self,Vector3(hand*4.12,deck+.55,cab_y-44.61),Vector3(3.86,1.11,.37))
		_block(self,Vector3(hand*7.95,deck-.225,cab_y-49.19),Vector3(4.10,.45,8.88))
		_block(self,Vector3(hand*6.04,deck+.56,cab_y-49.03),Vector3(.40,1.14,9.26))
		_block(self,Vector3(hand*8.01,deck+.56,cab_y-53.47),Vector3(4.04,1.14,.39))
		_light(self,Vector3(hand*3.04,high+3.55,cab_y-52.12),9.7,2.23,Color(1,.82,.61),6)
		_light(self,Vector3(hand*6.20,deck+4.13,cab_y-41.18),13.42,2.15,Color(.81,.88,1.0),6)
	# Diffuse return from the open arcades, culled below the upper landing.
	_light(self,Vector3(0,deck+9.6,cab_y-axis),19.2,6.7,Color(.99,.927,.836),2)


func configure(who: CharacterBody3D, layout: Dictionary, side: float) -> void:
	actor=who
	center_x=side*float(layout.x)
	front=layout.front
	back=layout.back
	cab_y=layout.cab_y
	low=layout.gallery
	high=layout.upper
	travel_high=float(layout.get("travel_high",high))
	deck=layout.lookout
	position=Vector3(center_x,0,-cab_y)
	name="EastTower" if side>0 else "WestTower"
	_finish("wall",Color(.79,.77,.71),.0,1.,.0,"limestone")
	_finish("green",Color(.063,.227,.215),.30,.37)
	_finish("steel",Color(.22,.29,.295),.49,.38)
	_finish("brass",Color(.776,.586,.32),.56,.31)
	_finish("bronze",Color(.224,.179,.125),.48,.42)
	_finish("opal",Color(1,.831,.593),.0,.44,1.1)
	_finish("Oak",Color(.96,.97,.99),.0,1.,.0,"lift_oak")
	_finish("Moulding",Color(1.09,1.055,1.04),.0,.89,.0,"lift_oak")
	_finish("Stone",Color(.922,.912,.892),.0,1.,.0,"limestone")
	_finish("Trim",Color(.948,.927,.905),.0,1.,.0,"honed_stone")
	_finish("Verde",Color(1.53,1.43,1.37),.0,1.,.0,"verde")
	_finish("Bronze",Color(.865,.675,.395),.77,.325)
	_finish("Iron",Color(.31,.31,.307),.67,.47)
	# The moving assemblies use the second UV set. Shaft primitives have no atlas.
	var contacts := preload("res://assets/studies/church_hall_v3/textures/lift_contacts.png")
	for code in ["Oak", "Moulding", "Stone", "Trim", "Verde", "Bronze", "Iron"]:
		var mat: StandardMaterial3D = _mats[code]
		mat.vertex_color_use_as_albedo = true
		mat.ao_enabled = true
		mat.ao_texture = contacts
		mat.ao_texture_channel = BaseMaterial3D.TEXTURE_CHANNEL_RED
		mat.ao_on_uv2 = true
		mat.ao_light_affect = .60
	_mats["Opal"] = _mats["opal"]
	_load_craft()
	_housing()
	_cabin()
	if deck > high + .5:
		_upper_proxies()
	reset_at(false)


func _chamber_material(source_name: String) -> StandardMaterial3D:
	var key := "chamber_" + source_name
	if _mats.has(key):
		return _mats[key]
	var mat := StandardMaterial3D.new()
	mat.disable_ambient_light = true
	var tex_dir := "res://assets/studies/church_hall_v3/textures/"
	match source_name:
		"MAT_Limestone":
			mat.albedo_color = Color(.84, .82, .76)
			mat.albedo_texture = load(tex_dir + "limestone_base.png")
			mat.normal_enabled = true
			mat.normal_texture = load(tex_dir + "limestone_normal.png")
			mat.normal_scale = .46
			mat.roughness = 1.0
			mat.roughness_texture = load(tex_dir + "limestone_rough.png")
			mat.roughness_texture_channel = BaseMaterial3D.TEXTURE_CHANNEL_RED
			mat.uv1_triplanar = true
			mat.uv1_scale = Vector3(.42, .42, .42)
		"MAT_HonedStone":
			mat.albedo_color = Color(.91, .88, .83)
			mat.albedo_texture = load(tex_dir + "honed_stone_base.png")
			mat.normal_enabled = true
			mat.normal_texture = load(tex_dir + "honed_stone_normal.png")
			mat.normal_scale = .36
			mat.roughness = .86
			mat.roughness_texture = load(tex_dir + "honed_stone_rough.png")
			mat.roughness_texture_channel = BaseMaterial3D.TEXTURE_CHANNEL_RED
			mat.uv1_triplanar = true
			mat.uv1_scale = Vector3(.50, .50, .50)
		"MAT_DarkStone":
			mat.albedo_color = Color(.44, .43, .40)
			mat.albedo_texture = load(tex_dir + "limestone_base.png")
			mat.normal_enabled = true
			mat.normal_texture = load(tex_dir + "limestone_normal.png")
			mat.normal_scale = .42
			mat.roughness = 1.0
			mat.roughness_texture = load(tex_dir + "limestone_rough.png")
			mat.roughness_texture_channel = BaseMaterial3D.TEXTURE_CHANNEL_RED
			mat.uv1_triplanar = true
			mat.uv1_scale = Vector3(.38, .38, .38)
		"MAT_Verde":
			mat.albedo_color = Color(1.18, 1.12, 1.08)
			mat.albedo_texture = load(tex_dir + "verde_base.png")
			mat.normal_enabled = true
			mat.normal_texture = load(tex_dir + "verde_normal.png")
			mat.normal_scale = .38
			mat.roughness = .88
			mat.roughness_texture = load(tex_dir + "verde_rough.png")
			mat.roughness_texture_channel = BaseMaterial3D.TEXTURE_CHANNEL_RED
			mat.uv1_triplanar = true
			mat.uv1_scale = Vector3(.65, .65, .65)
		"MAT_Brass":
			mat.albedo_color = Color(.82, .63, .34)
			mat.metallic = .78
			mat.roughness = .30
		"MAT_SkyShaftGlow":
			mat.albedo_color = Color(.62, .72, .82)
			mat.roughness = .85
			mat.emission_enabled = true
			mat.emission = Color(.58, .70, .86)
			mat.emission_energy_multiplier = .55
		_:
			mat.albedo_color = Color(.78, .76, .71)
			mat.roughness = .82
	mat.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
	_mats[key] = mat
	return mat


func build_echo_chamber_floor(level: float) -> void:
	# Hollow octagonal stone resonance shaft built in Blender (Option 1A):
	# connects the 33m lift portal across a short stone bridge to a central
	# octagonal deck inside a 27m-tall octagonal stone shaft rising beneath
	# the upper lookout, with no exterior void leaks.
	var axis_z := cab_y - 49.80  # 8.375m (exact WestStone tower center)
	var chamber_scene := load("res://assets/audio_props/west_tower_chamber.glb") as PackedScene
	if chamber_scene:
		var chamber := chamber_scene.instantiate() as Node3D
		chamber.name = "WestTowerChamber"
		chamber.position = Vector3(0.0, level, 0.0)
		add_child(chamber)
		for node in chamber.find_children("*", "MeshInstance3D", true, false):
			var mi := node as MeshInstance3D
			if not mi.mesh:
				continue
			mi.layers = 4
			for surf in mi.mesh.get_surface_count():
				var src := mi.mesh.surface_get_material(surf)
				var mat_name := String(src.resource_name) if src else ""
				mi.set_surface_override_material(surf, _chamber_material(mat_name))

	# Walkable collision: continuous bridge slab + octagonal central deck
	var marker := Node3D.new()
	marker.name = "RecorderPlatformFloor"
	add_child(marker)
	var landing_z := cab_y - front  # 2.375m
	var deck_apothem := 4.30
	var bridge_end := axis_z - deck_apothem + 0.20
	var bridge_col := _block(
		marker,
		Vector3(0.0, level - .17, (landing_z + bridge_end) * .5),
		Vector3(3.72, .34, (bridge_end - landing_z) + .24)
	)
	bridge_col.get_parent().name = "RecorderPlatformCollision"
	bridge_col.name = "CollisionShape"

	var deck_shape := ConvexPolygonShape3D.new()
	var deck_pts := PackedVector3Array()
	var deck_r := deck_apothem / cos(PI / 8.0)
	for y_off in [-.34, 0.0]:
		for i in range(8):
			var a := PI / 8.0 + i * PI / 4.0
			deck_pts.append(Vector3(deck_r * cos(a), level + y_off, axis_z - deck_r * sin(a)))
	deck_shape.points = deck_pts
	var deck_body := StaticBody3D.new()
	deck_body.name = "RecorderOctagonFloor"
	var deck_col := CollisionShape3D.new()
	deck_col.shape = deck_shape
	deck_body.add_child(deck_col)
	marker.add_child(deck_body)

	# Continuous physical side parapets on the bridge + lift-mouth return guards
	var parapet_apothem := deck_apothem - .12  # 4.18m
	var bridge_rail_x := parapet_apothem * tan(PI / 8.0)  # 1.7314m
	var north_corner_z := axis_z - parapet_apothem        # 4.195m
	var guard_h := 1.56
	for hand in [-1.0, 1.0]:
		var side_name := "L" if hand < 0.0 else "R"
		var z_mid := (landing_z + north_corner_z) * .5
		var z_len := (north_corner_z - landing_z) + .16
		var guard := _block(self, Vector3(hand * bridge_rail_x, level + guard_h * .5, z_mid), Vector3(.26, guard_h, z_len))
		guard.get_parent().name = "RecorderPlatformGuard_%s" % side_name
		var mouth_return := _block(self, Vector3(hand * (bridge_rail_x + .06), level + .75, landing_z - .14), Vector3(.34, 1.50, .72))
		mouth_return.get_parent().name = "RecorderPlatformMouthGuard_%s" % side_name

	# Physical parapets on the 7 closed octagonal deck edges
	var side_len := 2.0 * parapet_apothem * tan(PI / 8.0) + .24
	for face_i in [0, 1, 3, 4, 5, 6, 7]:
		var ang := float(face_i) * PI / 4.0
		var gx := parapet_apothem * cos(ang)
		var gz := axis_z - parapet_apothem * sin(ang)
		var wall_col := _block(self, Vector3(gx, level + guard_h * .5, gz), Vector3(side_len, guard_h, .26))
		wall_col.get_parent().rotation.y = ang + PI / 2.0
		wall_col.get_parent().name = "RecorderPlatformThreshold" if face_i == 6 else ("RecorderDeckGuard_%d" % face_i)

	# Central player plinth collision (prevents walking inside the plinth/player)
	var plinth_col := _block(self, Vector3(0.0, level + .65, axis_z), Vector3(1.24, 1.30, 1.24))
	plinth_col.get_parent().name = "RecorderPlinthCollision"

	# Atmospheric lighting inside the hollow stone tower (layer 4 only):
	# 1) Warm hero key above the player plinth
	_light(self, Vector3(0.0, level + 3.45, axis_z - .55), 12.0, 1.75, Color(1.0, .83, .61), 4, .55)
	# 2) Warm fill along the bridge threshold
	_light(self, Vector3(0.0, level + 2.85, 3.80), 8.5, .78, Color(1.0, .81, .59), 4, .40)
	# 3) Subtle vertical shaft bounce lights to reveal the 24m octagonal ribs, lancets & cornices
	_light(self, Vector3(0.0, level + 8.80, axis_z), 18.0, 1.38, Color(.93, .86, .76), 4, .22)
	_light(self, Vector3(0.0, level + 15.80, axis_z), 19.5, 1.32, Color(.80, .85, .93), 4, .18)
	# 4) Cool zenith skylight spill from the high oculus at the top of the hollow shaft
	_light(self, Vector3(0.0, level + 22.60, axis_z), 22.0, 1.95, Color(.68, .80, .96), 4, .15)
	# 5) Dim deep-well under-glow so looking over the parapet reveals the piers below
	_light(self, Vector3(0.0, level - 1.75, axis_z), 13.0, .55, Color(.74, .78, .84), 4, .15)


func reset_at(upper: bool) -> void:
	if riding:
		actor.in_lift = false
		actor.set_physics_process(_was_simulating)
	_arrived = false
	at_top=upper
	riding=false
	ride_time=0
	car.position.y=travel_high if upper else low
	_move_gate(lower_gates,0.0 if upper else 1.0)
	_move_gate(upper_gates,1.0 if upper else 0.0)
	_move_gate(car_gates,1.0)
	gate_blocks[0].disabled=not upper
	gate_blocks[1].disabled=upper
	_pointer.position.y = 2.40 if upper else 1.20
	car.reset_physics_interpolation()
	for gate in lower_gates + upper_gates: gate.reset_physics_interpolation()
	for wheel in _wheels:
		wheel.rotation.x = (travel_high-low)/.43 if upper else 0.0
		wheel.reset_physics_interpolation()


func inside() -> bool:
	var p := to_local(actor.global_position)
	return absf(p.y - car.position.y) < .23 and absf(p.x) < 1.34 and p.z < 1.42 and p.z > -1.49


func prompt() -> String:
	var p := to_local(actor.global_position)
	if not upper_access_enabled and not at_top:
		if absf(p.y-car.position.y)>.46 or absf(p.x)>3.3 or p.z>7.2 or p.z< -2.0:
			return ""
		return "塔内升降厢暂不可用"
	if riding:
		if ride_time > TOTAL - 1.6: return "即将到站，出口在木门一侧"
		return "上行至%s    可转头看两侧导轮" % upper_destination if not at_top else "下行至%s    可转头看两侧导轮" % lower_destination
	if absf(p.y-car.position.y)>.46 or absf(p.x)>3.3 or p.z>7.2 or p.z< -2.0:
		_arrived = false
		return ""
	if _arrived:
		if p.z > 2.51:
			return "前方石阶通往眺望层" if deck > high + .5 and is_equal_approx(travel_high,high) else ""
		return "从滑门出厢，走向塔内平台    E 返回%s" % lower_destination if at_top else "从滑门出厢，返回环廊    E 重新上塔"
	if inside():
		return "E  返回%s" % lower_destination if at_top else "E  乘升降厢上%s" % upper_destination
	return "走进升降厢，按 E 返回%s" % lower_destination if at_top else "沿短桥走进升降厢，按 E 上%s" % upper_destination


func start_ride() -> bool:
	if riding or not inside():return false
	if not upper_access_enabled and not at_top:return false
	_was_simulating=actor.is_physics_processing()
	actor.set_physics_process(false)
	actor.in_lift = true
	actor.velocity = Vector3.ZERO
	actor.foot_bob_speed = 0
	_delta_feet = clampf(actor.global_position.y-car.global_position.y,.003,.039)
	_arrived = false
	ride_time=0
	riding=true
	gate_blocks[0].disabled=false
	gate_blocks[1].disabled=false
	return true


func advance(delta: float) -> void:
	if not riding:return
	ride_time=minf(TOTAL,ride_time+delta)
	var u:=clampf((ride_time-SEAL)/TRAVEL,0,1)
	var phase:=smoothstep(0.0,1.0,u)
	if at_top:phase=1-phase
	car.position.y=lerpf(low,travel_high,phase)
	actor.global_position.y=car.global_position.y+_delta_feet
	_pointer.position.y = lerpf(1.20,2.40,phase)
	for wheel in _wheels:wheel.rotation.x=phase*(travel_high-low)/.43
	var departed:=1.0-smoothstep(0.0,SEAL,ride_time)
	var arrived:=smoothstep(TOTAL-SEAL,TOTAL,ride_time)
	_move_gate(car_gates,departed+arrived)
	_move_gate(lower_gates,arrived if at_top else departed)
	_move_gate(upper_gates,departed if at_top else arrived)
	if ride_time>=TOTAL:
		at_top=not at_top
		riding=false
		gate_blocks[1 if at_top else 0].disabled=true
		_arrived=true
		actor.in_lift = false
		actor.set_physics_process(_was_simulating)


func _physics_process(delta: float) -> void:
	advance(delta)

func update_range(feet: Vector3, upper_zone: bool) -> void:
	var dist := absf(feet.x-center_x)
	visible = dist < 88.0
	var near_car := dist<26.0 and absf(feet.z+cab_y)<27.0
	for lamp in _lamps:
		var y_limit := 28.0 if lamp.light_cull_mask == 4 else (17.5 if lamp.light_cull_mask == 2 else 15.0)
		var at_height := absf(lamp.global_position.y - global_position.y - feet.y) < y_limit
		lamp.visible = at_height and (near_car or (lamp.light_cull_mask == 5 and dist < 70))
	for item in _wheels:
		item.visible = near_car and absf(item.global_position.y-global_position.y-feet.y)<6.5
	car.visible = (at_top==upper_zone or riding) and dist<58
