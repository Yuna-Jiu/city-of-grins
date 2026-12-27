extends Node3D

## Shared architecture at a local origin. The city owns the world, camera,
## player and activity ledger. The standalone studies supply their own.
const WARM_LIMESTONE := Vector3(1.12, 1.25, 1.44)

const BakedShader = preload("res://shaders/church_hall_baked.gdshader")
const WaterShader = preload("res://shaders/church_hall_water.gdshader")
const WaterFilmShader = preload("res://shaders/church_hall_water_film.gdshader")
const SpillwayShader = preload("res://shaders/church_spillway.gdshader")
const PoolReflection = preload("res://scripts/church_pool_reflection.gd")
const DropShader = preload("res://shaders/church_droplets.gdshader")
var spill_material: ShaderMaterial
const TowerLift = preload("res://scripts/church_tower_lift.gd")
const TowerTapePlayer = preload("res://scripts/tower_tape_player.gd")
const TowerCassetteDisplay = preload("res://scripts/tower_cassette_display.gd")
const ApseMusic = preload("res://scripts/church_apse_music.gd")
var apse_music: ApseMusic
var towers: Array[TowerLift] = []
var _tower_story_enabled := false
var _tower_player_station: TowerTapePlayer
var _tower_tape_station: TowerCassetteDisplay
var _tower_tape_taken := false
var _tower_tape_loaded := false
var on_tower := false
@export var study_id := "church_hall_v1"
var asset_dir: String
var player: CharacterBody3D
var metadata: Dictionary
var exterior: Node3D
var door_left: Node3D
var door_right: Node3D
var door_blocker: CollisionShape3D
var door_tween: Tween
var door_open := true
var door_busy := false
var door_target_open := true
var door_serial := 0
var entered := false
var reflection: ReflectionProbe
var aperture_light: SpotLight3D

const CITY_ANCHOR := Vector3(0, 2.055, -514.0)
const WaterGate := preload("res://scripts/dam_curtain.gd")
const Progress := preload("res://scripts/joy_progress.gd")
var gate: WaterGate
var joy: Progress
const SKY_RAIL_LABELS := [
	"双索轨", "进山检修门", "屋脊吊臂", "主曳引轮", "塔前配重", "回索、桁梁",
	"主承索", "回转吊梁", "游车、六只包胶轮", "Céu ", "围灯车架", "绞盘顶杆",
	"伸缩支架", "立麦", "麦克风", "花托 ·", "瓣 ", "五声部 ·", "白马 ·",
	"两层蛋糕", "草莓 ·", "剥糖纸", "大蝴蝶结", "缎带轮",
]
var rail_parts: Array[GeometryInstance3D] = []
var rail_visible := false
var deck_hatches: MeshInstance3D


func _add_splash_drops() -> void:
	var beads := ShaderMaterial.new()
	beads.shader = DropShader
	beads.render_priority = 2
	var quad := QuadMesh.new()
	quad.material = beads
	var rng := RandomNumberGenerator.new()
	rng.seed = 92173
	for f in metadata.water_features:
		if f.type != "wall_film": continue
		var spray := MultiMeshInstance3D.new()
		spray.name = "SpillwayMist"
		spray.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		spray.layers = 4
		spray.visibility_range_end = 10.0
		spray.visibility_range_end_margin = .45
		var batch := MultiMesh.new()
		batch.mesh = quad
		batch.transform_format = MultiMesh.TRANSFORM_3D
		batch.use_custom_data = true
		batch.instance_count = 230
		batch.custom_aabb = AABB(Vector3(-.52,-.06,-1.35),Vector3(1.04,.40,2.70))
		for i in batch.instance_count:
			var offset := Vector3(rng.randf_range(-.025,.025),.004,rng.randf_range(-.888,.888))
			batch.set_instance_transform(i,Transform3D(Basis.IDENTITY,offset))
			var outward := -signf(f.bottom[0])*rng.randf_range(.18,1.08)
			var flight := .118+.31*pow(rng.randf(),2.9)
			batch.set_instance_custom_data(i,Color(flight,outward,rng.randf_range(-.61,.61),rng.randf_range(0.,8.)))
		spray.multimesh = batch
		spray.position = Vector3(f.bottom[0],f.basin[1],f.bottom[2])
		$Architecture.add_child(spray)


func _build_towers() -> void:
	if not metadata.has("tower_lift"):return
	for side in [-1.0,1.0]:
		var lift := TowerLift.new()
		add_child(lift)
		var tower_layout: Dictionary = metadata.tower_lift.duplicate()
		if _tower_story_enabled and side < 0.0:
			tower_layout["travel_high"] = float(metadata.tower_lift.player_platform)
		lift.configure(player,tower_layout,side)
		towers.append(lift)
		if _tower_story_enabled and side < 0.0:
			# The chamber floor sits above the dam roof and beneath the preserved
			# original lift exit and tower-top stair.
			lift.upper_access_enabled = true
			lift.upper_destination = "播放器平台"
			lift.lower_destination = "塔底环廊"
			lift.build_echo_chamber_floor(float(metadata.tower_lift.player_platform))
			_tower_player_station = TowerTapePlayer.new()
			_tower_player_station.name = "BrokenTowerTapePlayer"
			# Seated squarely on top of the central octagonal plinth (gy = +0.56m)
			# at the true WestStone tower center (axis_z = 58.175 - 49.80 = 8.375m),
			# facing local -Z straight toward the lift approach.
			_tower_player_station.position = Vector3(0.0, float(metadata.tower_lift.player_platform) + 0.56, float(metadata.tower_lift.cab_y) - 49.80)
			_tower_player_station.rotation.y = 0.0
			lift.add_child(_tower_player_station)
			_tower_player_station.build_broken_player()
		elif _tower_story_enabled:
			_tower_tape_station = TowerCassetteDisplay.new()
			_tower_tape_station.name = "TowerCassette"
			# Option 2B: tucked cleanly to the sunlit west-side edge of the 66.9m
			# lookout deck (keeping the central panorama corridor open) and angled
			# naturally toward visitors emerging from the stair.
			_tower_tape_station.position = Vector3(-3.85, float(metadata.tower_lift.lookout), 15.75)
			_tower_tape_station.rotation.y = deg_to_rad(-42.0)
			lift.add_child(_tower_tape_station)
			_tower_tape_station.build_display()
	if not exterior.has_node("ChurchTowerEnvelope"):
		var shell := (load("res://assets/studies/church_hall_v3/church_dam_shell.glb") as PackedScene).instantiate() as Node3D
		shell.name = "ChurchTowerEnvelope"
		exterior.add_child(shell)
		for node in shell.find_children("*","MeshInstance3D",true,false):
			(node as MeshInstance3D).layers = 2


func _tower_key() -> bool:
	for tower in towers:
		if tower.riding:return true
		if tower.start_ride():return true
	return false


func tower_recording_prompt() -> String:
	if not _tower_story_enabled or not entered:
		return ""
	var listener := player.global_position
	if _tower_player_station and listener.distance_to(_tower_player_station.global_position) <= 3.2:
		if not _tower_tape_taken:
			return "卡带仓空着，也许另一座塔顶留着什么"
		if not _tower_tape_loaded:
			return "E  放入录音带"
		return "E  重播录音"
	if _tower_tape_station and not _tower_tape_taken and listener.distance_to(_tower_tape_station.global_position) <= 2.6:
		return "E  拾起录音带"
	return ""


func interact_tower_recording() -> bool:
	if not _tower_story_enabled or not entered:
		return false
	var listener := player.global_position
	if _tower_tape_station and not _tower_tape_taken and listener.distance_to(_tower_tape_station.global_position) <= 2.6:
		_tower_tape_taken = true
		_tower_tape_station.set_taken(true)
		return true
	if _tower_player_station and listener.distance_to(_tower_player_station.global_position) <= 3.2:
		if not _tower_tape_taken:
			return true
		_tower_tape_loaded = true
		_tower_player_station.set_loaded(true)
		_tower_player_station.play_recording()
		return true
	return false


func _make_hall_environment() -> Environment:
	var env := Environment.new()
	env.background_mode = Environment.BG_COLOR
	env.background_color = Color(.003, .004, .004)
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color.BLACK
	env.ambient_light_energy = 0.0
	env.ambient_light_sky_contribution = 0.0
	env.tonemap_mode = Environment.TONE_MAPPER_AGX
	env.tonemap_exposure = 1.0
	env.ssao_enabled = true
	env.ssao_radius = .5
	env.ssao_intensity = .8
	env.ssr_enabled = true
	env.ssr_max_steps = 48
	env.glow_enabled = true
	env.glow_intensity = .08
	env.reflected_light_source = Environment.REFLECTION_SOURCE_DISABLED
	return env


func _add_hall_probe() -> void:
	reflection = ReflectionProbe.new()
	reflection.name = "InteriorOnlyReflections"
	reflection.position = Vector3(0, 9, -30)
	reflection.size = Vector3(28, 26, 60)
	reflection.max_distance = 95
	reflection.interior = true
	reflection.box_projection = true
	reflection.cull_mask = 1
	reflection.intensity = .85
	reflection.update_mode = ReflectionProbe.UPDATE_ONCE
	if metadata.has("camera_views"):
		reflection.position = Vector3(0, 14, -32)
		reflection.size = Vector3(30, 34, 68)
		reflection.max_distance = 105
	if metadata.has("reflection_bounds"):
		var bounds: Dictionary = metadata["reflection_bounds"]
		var p: Array = bounds["position"]
		var s: Array = bounds["size"]
		reflection.position = Vector3(p[0], p[1], p[2])
		reflection.size = Vector3(s[0], s[1], s[2])
		reflection.max_distance = maxf(s[0], s[2])
	add_child(reflection)


func _prepare_model(node: Node) -> void:
	if node is MeshInstance3D:
		var instance := node as MeshInstance3D
		instance.layers = 1
		var group := String(instance.name)
		# The outer oak panels follow the same hinges as their inner faces.
		# Keep the two lighting layers disjoint, even when the city is visible.
		if group.begins_with("Exterior_"):
			instance.layers = 2
			group = group.trim_prefix("Exterior_")
		elif group == "DoorLeft": door_left = instance
		elif group == "DoorRight": door_right = instance
		for surface in range(instance.mesh.get_surface_count()):
			var original := instance.mesh.surface_get_material(surface)
			if group == "Water":
				var water := ShaderMaterial.new()
				if metadata.has("water_features"):
					water.shader = SpillwayShader
					water.set_shader_parameter("site_origin", global_position)
					water.set_shader_parameter("wave_field", load(asset_dir+"capillary.png"))
					instance.layers = 4
					instance.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
					spill_material = water
				else:
					water.shader = WaterShader if study_id == "church_hall_v1" else WaterFilmShader
					water.set_shader_parameter("flow_normal", load(asset_dir + "capillary.png"))
				instance.set_surface_override_material(surface, water)
			elif group == "Dome":
				if original is StandardMaterial3D:
					var glass := original.duplicate() as StandardMaterial3D
					glass.cull_mode = BaseMaterial3D.CULL_DISABLED
					glass.roughness = .53
					var glass_data: Dictionary = metadata["materials"].get(String(original.resource_name), {})
					if glass_data.get("emission", 0.0) > 0.0:
						var c: Array = glass_data["color"]
						glass.emission_enabled = true
						glass.emission = Color(c[0], c[1], c[2])
						glass.emission_energy_multiplier = 1.6
					instance.set_surface_override_material(surface, glass)
			else:
				var mat_name := String(original.resource_name) if original else ""
				var data: Dictionary = metadata["materials"].get(mat_name, {})
				if data.is_empty(): push_warning("Unmapped hall material " + mat_name)
				var baked := ShaderMaterial.new()
				baked.shader = BakedShader
				baked.set_shader_parameter("site_origin", global_position)
				if group == "Floor" and study_id == "church_hall_v3":
					baked.set_shader_parameter("dressed_floor", true)
					baked.set_shader_parameter("honed_flag", mat_name in [
						"MAT_Limestone_Honed", "MAT_Limestone_Ashlar", "MAT_Paving_mist",
						"MAT_Paving_ash", "MAT_Paving_buff", "MAT_Paving_grey"])
				var color: Array = data.get("color", [.7, .68, .62])
				var base := Color(color[0], color[1], color[2])
				if data.get("linear_inlay",false):
					base = base.linear_to_srgb()
				if group == "Lamps":
					# Blender source swatches are linear. Keep the metal irradiance and
					# probe reflections on all hardware, even against the dark vault.
					base = base.linear_to_srgb()
					if data.get("emission", 0.0) > 0:
						var ec: Array = data["emission_color"]
						baked.set_shader_parameter("opal_light", Vector3(ec[0], ec[1], ec[2]) * float(data["emission"]))
				baked.set_shader_parameter("surface_color", base)
				baked.set_shader_parameter("surface_roughness", data.get("roughness", .7))
				baked.set_shader_parameter("surface_metallic", data.get("metallic", 0.0))
				baked.set_shader_parameter("normal_strength", data.get("normal", .3))
				var tint: Array = data.get("stone_tint", [1.,1.,1.])
				var mineral_tint := Vector3(tint[0], tint[1], tint[2])
				if data.has("stone_tint"):
					baked.set_shader_parameter("stone_polish", data.polish)
				if metadata.has("water_features"):
					if mat_name in ["MAT_Brass_Satin","MAT_Bronze_Dark"]:
						baked.set_shader_parameter("surface_color",base.linear_to_srgb())
						baked.set_shader_parameter("satin_hardware",true)
						if group == "Floor" and metadata.materials.has("MAT_Paving_grey"):
							baked.set_shader_parameter("sounding_metal", true)
					if group in ["Masonry","Trim"]:
						baked.set_shader_parameter("waterline",true)
				if metadata.has("gallery_routes"):
					# Keep the direct dome pool dominant while retaining the shallow
					# shadows on the stone parapet in the two distant tower bays.
					baked.set_shader_parameter("baked_energy", 1.07 if group=="Fittings" and data.get("texture")=="oak" else .68)
				if data.get("texture"):
					var prefix: String = data["texture"]
					baked.set_shader_parameter("use_textures", true)
					if study_id == "church_hall_v3" and instance.layers == 1 and prefix in ["limestone","honed_stone","lime_plaster"]:
						mineral_tint *= WARM_LIMESTONE
					baked.set_shader_parameter("stone_tint", mineral_tint)
					if metadata.has("tower_lift") and prefix=="verde":
						baked.set_shader_parameter("inlaid_verdigris",true)
					baked.set_shader_parameter("base_texture", load(asset_dir + "textures/" + prefix + "_base.png"))
					baked.set_shader_parameter("rough_texture", load(asset_dir + "textures/" + prefix + "_rough.png"))
					baked.set_shader_parameter("detail_normal", load(asset_dir + "textures/" + prefix + "_normal.png"))
				var file: String = metadata["lightmaps"].get(group, "")
				if file:
					baked.set_shader_parameter("irradiance_texture", load(asset_dir + file))
				instance.set_surface_override_material(surface, baked)
	for child in node.get_children():
		_prepare_model(child)


func _collision_box(pos: Vector3, size: Vector3, parent: Node = null, yaw := 0.0) -> CollisionShape3D:
	if parent == null: parent = self
	var body := StaticBody3D.new()
	var collision := CollisionShape3D.new()
	var shape := BoxShape3D.new()
	shape.size = size
	collision.shape = shape
	body.position = pos
	body.rotation.y = yaw
	body.add_child(collision)
	parent.add_child(body)
	return collision


func _build_collisions() -> void:
	if metadata.has("collision_boxes"):
		for item: Dictionary in metadata["collision_boxes"]:
			var p: Array = item["position"]
			var s: Array = item["size"]
			var shape := _collision_box(Vector3(p[0], p[1], p[2]), Vector3(s[0], s[1], s[2]), null, item.get("yaw", 0.0))
			if item.has("pitch"):
				(shape.get_parent() as Node3D).rotation.x = item["pitch"]
		door_blocker = _collision_box(Vector3(0, 3.5, 0), Vector3(5.65, 7, .35))
		var leaf_z: float = metadata.get("door_leaf_collision_offset_z", 0.0)
		if door_left: _collision_box(Vector3(1.4, 3.53, leaf_z), Vector3(2.77, 6.97, .36), door_left)
		if door_right: _collision_box(Vector3(-1.4, 3.53, leaf_z), Vector3(2.77, 6.97, .36), door_right)
		return
	_collision_box(Vector3(0, -.21, -25), Vector3(29, .42, 72))
	_collision_box(Vector3(-14, 10, -30), Vector3(.7, 20, 61))
	_collision_box(Vector3(14, 10, -30), Vector3(.7, 20, 61))
	_collision_box(Vector3(0, 10, -60.2), Vector3(29, 20, .7))
	for x in [-8.65, 8.65]:
		_collision_box(Vector3(x, 10, 0), Vector3(11.3, 20, .7))
	for x in [-7.2, 7.2]:
		for z in [-2, -10, -18, -26, -34, -50, -58]:
			_collision_box(Vector3(x, 5.5, z), Vector3(1.45, 11, 1.45))
	for x in [-12.98, 12.98]:
		for z in [-18, -42]:
			_collision_box(Vector3(x, .65, z), Vector3(1.6, 1.3, 2.5))
	_collision_box(Vector3(0, .35, -55.5), Vector3(5.4, .7, 3.9))
	door_blocker = _collision_box(Vector3(0, 3.5, 0), Vector3(5.65, 7, .35))


func _set_door_immediate(opened: bool) -> void:
	if door_tween and door_tween.is_running(): door_tween.kill()
	door_open = opened
	door_target_open = opened
	door_serial += 1
	door_busy = false
	if door_left: door_left.rotation.y = deg_to_rad(98 if opened else 0)
	if door_right: door_right.rotation.y = deg_to_rad(-98 if opened else 0)
	door_blocker.set_deferred("disabled", opened)
	_show_door_context(opened)
	if aperture_light:
		aperture_light.light_energy = 2.5 if opened else 0.0
		if reflection: reflection.update_mode = ReflectionProbe.UPDATE_ONCE


func _request_door(opened: bool) -> void:
	if door_busy or door_open == opened: return
	if not opened and absf(to_local(player.global_position).z) < 1.3: return
	door_busy = true
	door_target_open = opened
	door_serial += 1
	var this_serial := door_serial
	if opened:
		_show_door_context(true)
		await get_tree().process_frame
		if this_serial != door_serial: return
		door_blocker.set_deferred("disabled", true)
	door_tween = create_tween().set_parallel(true)
	door_tween.set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)
	if door_left: door_tween.tween_property(door_left, "rotation:y", deg_to_rad(98 if opened else 0), 1.8)
	if door_right: door_tween.tween_property(door_right, "rotation:y", deg_to_rad(-98 if opened else 0), 1.8)
	if aperture_light:
		door_tween.tween_property(aperture_light, "light_energy", 2.5 if opened else 0.0, 1.8)
	while door_tween.is_running():
		await get_tree().process_frame
		if this_serial != door_serial: return
	door_open = opened
	door_busy = false
	if not opened:
		door_blocker.set_deferred("disabled", false)
		_show_door_context(false)
	print("HALL_DOOR ", "open exterior restored" if opened else "closed exterior hidden")


func _show_door_context(needed: bool) -> void:
	exterior.visible = needed


func _register_rail(zone: Node) -> void:
	for part in zone.find_children("*", "MeshInstance3D", true, false):
		for token in SKY_RAIL_LABELS:
			if token in String(part.name):
				rail_parts.append(part)
				break


func _build_shell() -> void:
	gate = WaterGate.new()
	var shell_packed := load("res://assets/studies/church_hall_v3/church_dam_shell.glb") as PackedScene
	if shell_packed:
		var shell := shell_packed.instantiate()
		exterior.add_child(shell)
		shell.name = "ChurchTowerEnvelope"
		_set_exterior_layer(shell)
		_connect_spillways(shell)
		gate.bind_ford(shell, load(asset_dir+"capillary.png"), global_position)
		deck_hatches = shell.find_child("DeckHatches", true, false) as MeshInstance3D
		for part in shell.find_children("Track*", "MeshInstance3D", true, false):
			rail_parts.append(part)


func _build_exterior_lighting() -> void:
	var sun := DirectionalLight3D.new()
	sun.name = "ExteriorSunOnly"
	sun.light_color = Color(1, .91, .77)
	sun.light_energy = 1.85
	sun.light_cull_mask = 2
	sun.shadow_caster_mask = 2
	sun.shadow_enabled = true
	sun.directional_shadow_max_distance = 380
	exterior.add_child(sun)
	sun.look_at_from_position(global_position + Vector3(67, 94, 57), global_position, Vector3.UP)
	# The sky contribution is exterior-only and never becomes interior ambient fill.
	var fill := DirectionalLight3D.new()
	fill.name = "ExteriorSkyApproximation"
	fill.rotation_degrees = Vector3(-45, -139, 0)
	fill.light_color = Color(.69, .80, 1)
	fill.light_energy = .49
	fill.light_cull_mask = 2
	exterior.add_child(fill)
	# The door-side face still gets sky light when shaded by the suspended truss.
	var front_sky := DirectionalLight3D.new()
	front_sky.name = "ForecourtSkyOnly"
	front_sky.rotation_degrees = Vector3(-48, -31, 0)
	front_sky.light_color = fill.light_color
	front_sky.light_energy = .36
	front_sky.light_cull_mask = 2
	exterior.add_child(front_sky)
	# The east side of the curved intake faces away from both sky lights
	# and sits in the dam's own shadow. Keep the bounce local to that bank.
	var intake_sky := OmniLight3D.new()
	intake_sky.name = "IntakeSky"
	intake_sky.light_cull_mask = 2
	intake_sky.light_color = Color(.77, .865, 1.)
	intake_sky.light_energy = 1.7
	intake_sky.omni_attenuation = .5
	intake_sky.omni_range = 49.
	intake_sky.position = Vector3(32, 25, -94)
	exterior.add_child(intake_sky)
	# Broad diffuse return from the sunlit upper bank. Grazes the backs of the
	# towers and the recesses under their cornices, without a second sun glint.
	var bank := DirectionalLight3D.new()
	bank.name = "UpperBankBounce"
	bank.light_cull_mask = 2
	bank.light_color = Color(1.0, .935, .82)
	bank.light_energy = .59
	bank.light_specular = 0.0
	exterior.add_child(bank)
	bank.look_at_from_position(global_position + Vector3(16, -25, -100), global_position, Vector3.UP)


func _build_entrance() -> void:
	# Flush box floors for both runs, lookout and landing. Independent of stone
	# edges so the player can walk straight across joints without a step.
	_build_ford_collisions()
	# The sloped pier noses widen below eye level. The two active outlets
	# sit entirely outside the dry width of the old oak doorway.
	for side in [-1., 1.]:
		for x in [5.45, 19.26]:
			_collision_box(Vector3(x*side, 4., 4.32),Vector3(3.23,10.,8.21),exterior)
		# Protect the lamp's swept volume and the two permanent side streams.
		# Neither shape spans the central path, including during re-entry.
		_collision_box(Vector3(3.70*side,1.37,8.32),Vector3(1.08,.90,.86),exterior)
		_collision_box(Vector3(3.49*side,2.04,5.92),Vector3(1.01,4.2,1.02),exterior)
		_collision_box(Vector3(3.456*side,4.8,1.12),Vector3(.711,10.,2.06),exterior)
		_collision_box(Vector3(20.55*side,6.,-4.02),Vector3(.71,14.,8.91),exterior)
		_collision_box(Vector3(48.64*side,5.,-7.17),Vector3(56.64,12.,8.24),exterior)
		for x in [22.25,36.40,50.55,62.45,75.30]:
			_collision_box(Vector3(x*side,3.,-3.11),Vector3(3.40 if x<23. or x>74. else 3.0,8.,.85),exterior)
		_collision_box(Vector3(77.22*side,5.,-37.97),Vector3(1.28,12.,53.68),exterior)
		_collision_box(Vector3(48.5*side,5.,-64.78),Vector3(57.95,12.,1.22),exterior)
		_collision_box(Vector3(19.13*side, 6, -64.98), Vector3(3.67, 15, .88), exterior)
	# Uphill, extend the two retaining walls around the curved end of the apse.
	var previous := Vector3(17.65, 6, -65)
	for i in range(1, 33):
		var angle := i * PI / 32.0
		var point := Vector3(17.65*cos(angle), 6, -65-15.53*sin(angle))
		var run := point - previous
		_collision_box((point + previous)*.5, Vector3(run.length()+.06, 15, .42), exterior, atan2(-run.z,run.x))
		previous = point
	gate.name = "EntranceWaterworks"
	exterior.add_child(gate)
	# Hold at the waterside edge of the big rock. The invisible barrier
	# ends inside the side bounds. A sprint cannot enter the pool early.
	gate.build(load(asset_dir+"capillary.png"), _collision_box(Vector3(0,1.25,12.14), Vector3(5.21,3.1,.37),exterior))


func _build_ford_collisions() -> void:
	var ford := Node3D.new()
	ford.name = "SteppingStoneWalk"
	exterior.add_child(ford)
	# One continuous floor from the rear of the lookout to the door.
	_collision_box(Vector3(0,-.2,9.0),Vector3(6.10,.40,17.80),ford)
	for hand in [-1.,1.]:
		_collision_box(Vector3(hand*10.54,-.2,14.65),Vector3(15.27,.40,2.87),ford)
		_collision_box(Vector3(hand*3.46,-.2,3.48),Vector3(.88,.40,6.76),ford)
	# Shoulder guides stop a sideways sprint at the irregular wet margins.
	# All obstacles end within their neighbouring guides. The bank ends
	# open out as the stones meet the street, without a rail across the path.
	for side in [-1.,1.]:
		_collision_box(Vector3(side*10.16,1.12,13.32),Vector3(15.10,3.,.26),ford)
		_collision_box(Vector3(side*9.98,1.12,15.99),Vector3(14.83,3.,.26),ford)
		_collision_box(Vector3(side*2.19,1.12,16.94),Vector3(.29,3.,2.55),ford,-side*.70)
		_collision_box(Vector3(side*2.65,1.12,12.79),Vector3(.3,3.,1.47),ford,side*.58)
		_collision_box(Vector3(side*2.43,1.12,12.18),Vector3(1.05,3.,.37),ford)
		_collision_box(Vector3(side*2.08,1.12,9.39),Vector3(.25,3.,5.4),ford)
		_collision_box(Vector3(side*2.59,1.12,6.95),Vector3(1.44,3.,.29),ford)
		# Close the unused parts of the former wide quay opening against the
		# slightly curved stone coping. Keep the existing streets unobstructed.
		_collision_box(Vector3(side*17.84,1.12,11.12),Vector3(.28,3.,4.53),ford,-side*.181)
		_collision_box(Vector3(side*16.65,1.12,18.46),Vector3(.32,3.,5.10),ford,-side*.139)
	_collision_box(Vector3(0,1.12,17.92),Vector3(5.96,3.,.30),ford)


func _connect_spillways(shell: Node) -> void:
	var shader := load("res://shaders/dam_overflow.gdshader") as Shader
	var waves := load(asset_dir+"capillary.png")
	var concrete := ShaderMaterial.new()
	concrete.shader = load("res://shaders/dam_spillway_concrete.gdshader")
	concrete.set_shader_parameter("site_origin", global_position)
	concrete.set_shader_parameter("wave_field", waves)
	var pier_concrete := ShaderMaterial.new()
	pier_concrete.shader = load("res://shaders/dam_pier_concrete.gdshader")
	pier_concrete.set_shader_parameter("site_origin", global_position)
	pier_concrete.set_shader_parameter("wave_field", waves)
	for group in ["RiverGates", "EastGates", "WestGates", "EastAbutment", "WestAbutment"]:
		var wing := shell.find_child(group, true, false) as MeshInstance3D
		if not wing: continue
		for i in wing.mesh.get_surface_count():
			var mat := wing.mesh.surface_get_material(i)
			if not mat: continue
			if mat.resource_name.begins_with("MAT_Dam_Spillway_Face"):
				wing.set_surface_override_material(i, concrete)
			elif mat.resource_name == "MAT_Dam_Aggregate":
				wing.set_surface_override_material(i, pier_concrete)
	for group in ["DamFalls", "DamBoil"]:
		var stream := shell.find_child(group, true, false) as MeshInstance3D
		if not stream:
			push_error("Dam shell needs the two river outlets, missing " + group)
			continue
		var mat := ShaderMaterial.new()
		mat.shader = shader
		mat.set_shader_parameter("site_origin", global_position)
		mat.set_shader_parameter("wave_field", waves)
		mat.set_shader_parameter("boil", group == "DamBoil")
		mat.render_priority = 2 if group == "DamBoil" else 1
		stream.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		stream.extra_cull_margin = .72
		stream.material_override = mat


func _set_rail_visible(enabled: bool) -> void:
	rail_visible = enabled
	if deck_hatches: deck_hatches.visible = not enabled
	for part in rail_parts:
		part.visible = enabled


func _set_exterior_layer(node: Node) -> void:
	if node is GeometryInstance3D: (node as GeometryInstance3D).layers = 2
	for child in node.get_children(): _set_exterior_layer(child)
