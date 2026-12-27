extends "res://scripts/church_site.gd"

## The same dam as the architectural study, with the town's single walker.
## All positions below are local metres. The bridge behind the apse is outdoors.
const STREET := 1
const HALL := 8
var _city: Node3D
var _hall: Node3D
var _hall_env: Environment
var _mirror: PoolReflection
var _dome: MeshInstance3D
var _dome_emissive_mats: Array[Dictionary] = []
var _directed := false
var _low_quality := false
var _outdoor_gain := 1.0


func setup(walker: TownPlayer, city: Node3D, sky_festa: Node, sky: Sky, ledger: Progress) -> void:
	player = walker
	_city = city
	joy = ledger
	study_id = "church_hall_v3"
	asset_dir = "res://assets/studies/" + study_id + "/"
	metadata = JSON.parse_string(FileAccess.get_file_as_string(asset_dir + "study.json"))
	_hall_env = _make_hall_environment()
	_hall_env.background_mode = Environment.BG_SKY
	_hall_env.sky = sky
	# A visitor looking through the doorway sees both rooms in one exposure.
	# Town paint needs its white fill. The hall uses its own baked irradiance.
	_hall_env.tonemap_mode = Environment.TONE_MAPPER_LINEAR
	_hall_env.ambient_light_color = Color.WHITE
	_hall_env.ambient_light_energy = 1.0
	_add_hall_probe()
	exterior = Node3D.new()
	exterior.name = "Exterior"
	add_child(exterior)
	_build_shell()
	# The study still uses the old gantry. Keep its roof plates shut in town.
	for mount in rail_parts:
		mount.visible = false
	rail_parts.clear()
	deck_hatches = null
	_register_rail(sky_festa)
	_build_exterior_lighting()
	_build_entrance()
	_set_rail_visible(false)

	_hall = (load(asset_dir + study_id + ".glb") as PackedScene).instantiate()
	_hall.name = "Architecture"
	add_child(_hall)
	_prepare_model(_hall)
	# Keep the facade, glass and moving leaves when culling the nave from town.
	for part in ["Exterior_Trim", "Exterior_Walls"]:
		_hall.find_child(part, true, false).reparent(exterior)
	_dome = _hall.find_child("Dome", true, false)
	_dome.reparent(self)
	door_left.reparent(self)
	door_right.reparent(self)
	_build_collisions()
	_tower_story_enabled = true
	_build_towers()
	_isolate_finishes()
	# Collect active dome glass materials AFTER _isolate_finishes() duplicated them so exterior/interior glare switching works!
	_dome_emissive_mats.clear()
	if _dome and _dome.mesh:
		for si in _dome.mesh.get_surface_count():
			var dm := _dome.get_active_material(si) as StandardMaterial3D
			if dm and dm.emission_enabled:
				_dome_emissive_mats.append({
					"mat": dm,
					"orig_col": dm.albedo_color,
					"orig_em": dm.emission,
				})
	# Disabled visuals still collide in Godot. Use separate physics layers to
	# keep the rising riverbanks and indoor floors independent at every height.
	for body: StaticBody3D in find_children("*", "StaticBody3D", true, false):
		if not exterior.is_ancestor_of(body):
			body.collision_layer = HALL
			body.collision_mask = 0

	if DisplayServer.get_name() != "headless":
		_add_splash_drops()
		_mirror = PoolReflection.new()
		add_child(_mirror)
		_mirror.configure(spill_material, metadata.water_features)
	apse_music = ApseMusic.new()
	apse_music.name = "ApseChoir"
	add_child(apse_music)
	_set_door_immediate(false)
	_sync_regions(to_local(player.global_position))


func _isolate_finishes() -> void:
	# Town paint uses white ambient as its base. Stone and copper already have
	# their own sky fill. Do not edit materials shared with other scenes.
	var finishes := {}
	for part: MeshInstance3D in find_children("*", "MeshInstance3D", true, false):
		if not part.mesh: continue
		for i in part.mesh.get_surface_count():
			var original := part.get_active_material(i) as StandardMaterial3D
			if not original or original.shading_mode == BaseMaterial3D.SHADING_MODE_UNSHADED:
				continue
			if not finishes.has(original):
				var finish := original.duplicate() as StandardMaterial3D
				finish.disable_ambient_light = true
				finishes[original] = finish
			part.set_surface_override_material(i, finishes[original])


func set_quality(low: bool) -> void:
	_low_quality = low
	_hall_env.ssr_enabled = not low
	_hall_env.ssao_enabled = not low
	var sun := exterior.get_node("ExteriorSunOnly") as DirectionalLight3D
	sun.directional_shadow_max_distance = 145 if low else 380
	_sync_regions(to_local(player.global_position))


func set_show_state(running: bool, directed: bool) -> void:
	_directed = directed
	if rail_visible != running:
		_set_rail_visible(running)
	_sync_regions(to_local(player.global_position))


func leave_site(new_visit: bool) -> void:
	for lift in towers:
		lift.reset_at(false)
	if _tower_player_station:
		_tower_player_station.stop_recording()
	if new_visit and _tower_story_enabled:
		_tower_tape_taken = false
		_tower_tape_loaded = false
		if _tower_tape_station: _tower_tape_station.set_taken(false)
		if _tower_player_station: _tower_player_station.set_loaded(false)
	entered = false
	on_tower = false
	_set_door_immediate(false)
	if new_visit:
		gate.reset()
		joy.reset()
	else:
		gate.advance(0.0, Vector3.ZERO, joy.qualified())
	_outdoor_gain = 1.0
	_sync_regions(Vector3(0, 0, 100))


func _show_door_context(_needed: bool) -> void:
	# A closed door hides the city only on the indoor side.
	_sync_regions(to_local(player.global_position))


func _inside_shell(p: Vector3) -> bool:
	var x := absf(p.x)
	if p.z < -65.0:
		return Vector2(x / 17.85, (p.z + 65.0) / 15.72).length_squared() <= 1.0
	return (x < 20.9 and p.z < 0.0) or (x < 77.9 and p.z < -3.0)


func can_land(feet: Vector3) -> bool:
	var p := to_local(feet)
	# Street and nave floors overlap. Never use a hidden floor as a shortcut
	# through the gate or strand a visitor on the other side of the lift.
	if entered:
		return _inside_shell(p) and _is_tower_point(p) == on_tower
	if _inside_shell(p):
		return false
	return gate.cleared() or not (absf(p.x) < 4.1 and p.z >= 0.0 and p.z < 12.5)


func _sync_regions(p: Vector3) -> void:
	on_tower = entered and _is_tower_point(p)
	var crossing := door_open or door_busy
	var eye := to_local(player.get_eye_position()) if player.flying else p
	# If flying (F preview) inside the main hall volume, automatically reveal the v3 interior
	# so the visitor never sees a hollow exterior shell, while keeping walking door rules intact!
	var fly_inside: bool = player.flying and _inside_shell(eye) and eye.y >= -1.0 and eye.y <= 32.0 and not _is_tower_point(eye)
	var preview_outside: bool = player.flying and (eye.y > 34.0 or not _inside_shell(eye))
	var show_hall := (entered or crossing or fly_inside) and not on_tower and not _directed and not preview_outside
	var show_city := (not entered and not fly_inside) or crossing or on_tower or _directed or preview_outside
	_city.visible = show_city
	exterior.visible = show_city
	_hall.visible = show_hall
	var dome_layer := 1 if show_hall else 2
	if _dome.layers != dome_layer: _dome.layers = dome_layer
	# Soften exterior rooftop dome glare in daylight (warm frosted sea-glass) while keeping full 1.6 glow inside nave!
	var dome_em := 1.6 if show_hall else 0.14
	for entry in _dome_emissive_mats:
		var dm: StandardMaterial3D = entry["mat"]
		if not is_equal_approx(dm.emission_energy_multiplier, dome_em):
			dm.emission_energy_multiplier = dome_em
			var oc: Color = entry["orig_col"]
			dm.albedo_color = oc if show_hall else Color(oc.r * 0.68, oc.g * 0.74, oc.b * 0.72, oc.a)
	reflection.visible = show_hall and not _low_quality
	if _mirror:
		_mirror.set_enabled(show_hall and not _low_quality)
	for tower in towers:
		if show_hall or on_tower:
			tower.update_range(p, on_tower)
		else:
			tower.visible = false
	# Reserve the overlap for the short, level route through the door.
	var doorstep := absf(p.x) < 4.2 and absf(p.y) < 1 and p.z > -5 and p.z < 7
	var mask := HALL if entered else STREET
	if doorstep: mask = STREET | HALL
	if player.collision_mask != mask or player.collision_layer != mask:
		player.collision_mask = mask
		player.collision_layer = mask
	# The interior lighting follows the visitor, independent of the door tween.
	var within := entered or fly_inside or (gate.cleared() and doorstep)
	var target := _hall_env if within and not on_tower and not preview_outside else null
	if player.camera.environment != target:
		player.camera.environment = target


func _is_tower_point(p: Vector3) -> bool:
	return p.y > 30.5 and absf(p.x) > 42.0


func _update_entry(p: Vector3) -> void:
	if not gate.cleared(): return
	var portal := absf(p.x) < 3.8 and absf(p.y) < 1
	# Latch as the visitor crosses the actual opening. Walking sideways into
	# the vestibule before the auto-close point must keep the indoor floor.
	if not entered and portal and p.z > -8 and p.z < -.45 and (door_open or door_target_open):
		entered = true
	elif entered and portal and p.z > 3.5 and p.z < 8:
		entered = false
	if entered:
		# Lead the outward run by the oak leaves' travel time. At walking
		# speed the original trigger stays in place. Stop well clear of the
		# doors on a U-turn before cancelling an already requested opening.
		var lead := maxf(3.4, player.velocity.z * 1.8 + .6)
		if portal and p.z > -lead:
			# Turning back halfway through closing reverses the same leaves.
			if door_busy and not door_target_open:
				door_tween.kill()
				door_busy = false
				door_open = false
			_request_door(true)
		elif p.z < -4.2:
			_request_door(false)
	elif portal and p.z > -8.0 and p.z < 15.6:
		_request_door(true)
	elif door_open and (p.z > 16.0 or absf(p.x) > 4.5):
		_request_door(false)


func interact() -> bool:
	if not entered:
		return false
	if interact_tower_recording():
		return true
	return _tower_key()


func _hint(p: Vector3) -> String:
	if entered:
		var recording_hint := tower_recording_prompt()
		if not recording_hint.is_empty(): return recording_hint
		for tower in towers:
			var hint := tower.prompt()
			if not hint.is_empty(): return hint
		if on_tower and p.y > 58.0: return "沿石阶返回升降厢" if p.y > 66.5 else "沿石阶上眺望层"
		if p.y > 6.9 and absf(p.x) > 39: return "沿环廊走到灯下，过短桥进升降厢"
		return ""
	if absf(p.y) > 1 or p.z < -.5 or p.z > 18.5: return ""
	if absf(p.x) > 3.2 and absf(p.x) < 23.0 and absf(p.z-14.65) < 2.4:
		return "沿汀步走到中央大石，转向瀑布"
	if absf(p.x) >= 3.2: return ""
	match gate.phase:
		WaterGate.Phase.CHECKING: return "正在检测快乐值，请稍候"
		WaterGate.Phase.REFUSED: return "快乐值 %d / %d　去城里玩玩，或到医院领取快乐物质" % [joy.points,joy.threshold]
		WaterGate.Phase.DIVERTING: return "快乐达标，等待水幕分流"
		WaterGate.Phase.CLEAR: return "穿过木门进入中殿" if p.z > 6.0 else ""
	return "走到大石前沿，等灯转向你"


func tick(delta: float, active: bool, muted: bool) -> String:
	var p := to_local(player.global_position)
	var walking := active and not _directed
	if walking and not entered and (absf(p.x)<6.0 and p.z>0.0 and p.z<20.0 or gate.phase != WaterGate.Phase.COVERED):
		gate.advance(delta, p, joy.qualified())
	elif gate.phase == WaterGate.Phase.DIVERTING:
		gate.advance(delta, Vector3.ZERO, joy.qualified())
	if walking: _update_entry(p)
	_sync_regions(p)
	var opening := clampf(absf(door_left.rotation.y) / deg_to_rad(98.0), 0.0, 1.0)
	var silent := muted or _directed or on_tower
	gate.mix_audio(delta, silent or p.length_squared() > 2500, opening, entered)
	apse_music.muted = silent or (not entered and (absf(p.x) > 8.0 or p.z < -8.0))
	apse_music.listen(player.camera, entered, opening, delta)
	var outside := 1.0
	if entered and not _directed and not on_tower:
		outside = lerpf(opening * .36, 1.0, smoothstep(-3.4, 0.0, p.z))
	_outdoor_gain = lerpf(_outdoor_gain, outside, 1.0 - exp(-delta * 5.0))
	return _hint(p) if not _directed else ""


func outdoor_gain() -> float:
	return _outdoor_gain
