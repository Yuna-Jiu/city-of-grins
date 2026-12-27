extends Node3D

## Main orchestrator for 嗤笑之城 (City of Grins) in Godot 4.8.
## Loads decoupled .glb zones, wires clean collisions/water/loops/interactions/audio/rendering.

const MANIFEST_PATH := "res://assets/data/city_manifest.json"

const ZONE_CONFIGS := [
	{"key": "terrain",   "path": "res://assets/zones/zone_terrain_river.glb",  "collide": true,  "loops": false},
	{"key": "foliage",   "path": "res://assets/zones/zone_foliage_props.glb",  "collide": false, "loops": false},
	{"key": "apartments","path": "res://assets/zones/zone_apartments.glb",     "collide": true,  "loops": false},
	{"key": "houses",    "path": "res://assets/zones/zone_city_blocks.glb",    "collide": false,  "loops": false},
	{"key": "scopes",    "path": "res://assets/zones/zone_island_scopes.glb",  "collide": true,  "loops": false},
	{"key": "pool",      "path": "res://assets/zones/zone_sunwave_pool.glb",   "collide": true,  "loops": false},
	{"key": "quay",      "path": "res://assets/zones/zone_quay.glb",           "collide": true,  "loops": true},
	{"key": "memorial",  "path": "res://assets/zones/zone_memorial_lanes.glb", "collide": true,  "loops": false},
	{"key": "blast_lot", "path": "res://assets/zones/zone_blast_lot.glb",      "collide": true,  "loops": true},
	{"key": "countdown", "path": "res://assets/zones/zone_countdown.glb",      "collide": false, "loops": false},
	{"key": "sky_festa", "path": "res://assets/zones/zone_festa_banks.glb",      "collide": false, "loops": false},
]

# Keywords for non-structural overlays, decals, moving props & decorative meshes
# that must NEVER create trimesh collisions (prevents overlapping-floor stutter!).
# Tightened from broad substrings ("保龄球"/"滚筒"/"放映") so solid buildings stay solid (C-01).
const NO_COLLIDE_KEYWORDS := [
	"河面", "海岸", "碎光", "瀑布", "潮水边", "花砖", "水纹小巷", "嵌花", "铺花",
	"彩旗", "旗绳", "灯泡", "转身旗", "棕榈", "树荫", "树冠", "行道树", "外摆", "Frond-",
	"泳道线", "花签", "单次投球", "橘子汽水纹的保龄球", "球瓶", "花瓶", "翻牌", "计分灯", "按钮",
	"滚筒 1", "滚筒 2", "餐车 •", "带轮", "扫地机器人", "转盘", "放映机 · ", "放映光束", "帘", "浴巾", "吊灯",
	"纸屑", "气球", "标线", "落叶", "涂鸦", "光束", "余光"
]

# Static grounded structures inside sky_festa that must remain physically solid (C-02).
const FESTA_SOLID_KEYWORDS := ["甲座 · 水上看台"]
const FOLIAGE_COLLIDERS_PATH := "res://assets/data/foliage_colliders.json"

var _manifest: Dictionary = {}
var _zones: Dictionary = {}

var _world_root: Node3D
var _sun: DirectionalLight3D
var _env: WorldEnvironment
var _player: TownPlayer
var _audio: TownAudioManager
var _interactions: TownInteractions
var _festa: FestaDirector
var _countdown: CountdownController
var _chimes := preload("res://scripts/festival_chimes.gd").new()
var _decor: DistrictDecorPopulator
const CityDam := preload("res://scripts/city_dam.gd")
var _core: CityDam
var _hud: TownHUD
var _cover_cam: Camera3D
var _cover_time := 0.0

var _nursery := preload("res://scripts/street_nursery.gd").new()
var _promenade := preload("res://scripts/promenade_gardens.gd").new()
var _living := preload("res://scripts/living_city_sample.gd").new()
var _private_grove := preload("res://scripts/private_grove.gd").new()
var _worry_depot := preload("res://scripts/worry_depot.gd").new()
var _legacy_upgrade := preload("res://scripts/legacy_craft_upgrade.gd").new()
var _mountain_forest := preload("res://scripts/mountain_forest.gd").new()
var _city_look := preload("res://scripts/city_look.gd").new()
var _active_play := false
var _low_quality := false


func _ready() -> void:
	_load_manifest()
	_setup_lighting_and_sky()

	_world_root = Node3D.new()
	_world_root.name = "CityWorld"
	add_child(_world_root)

	_load_all_zones()
	_nursery.plant(_world_root)
	_build_foliage_colliders()
	_promenade.install(_world_root, _zones.get("foliage"), _city_look)
	_living.install(_world_root, _city_look)
	preload("res://scripts/quay_inlays.gd").new().build(_world_root)
	# Defer exact raycast-verified ocean/pier/canal water-edge guards one physics frame so all terrain trimeshes are active.
	call_deferred("_install_water_edge_guard")

	# Register the original daisy plaque before sharing its seconds with the street.
	_countdown = CountdownController.new()
	_countdown.name = "CountdownController"
	add_child(_countdown)
	if _zones.has("countdown"):
		_countdown.register_sign_root(_zones["countdown"])
		_chimes.install(_world_root, _zones["countdown"], _city_look)

	# Fitted terraces, roof lights and garden rooms (B).
	_decor = DistrictDecorPopulator.new()
	_decor.name = "DistrictDecor"
	_world_root.add_child(_decor)
	var decor_count := _decor.populate(_city_look)
	print("[CITY] Fitted rooftops (toggle B): %d" % decor_count)
	_private_grove.install(_world_root)
	VenueSigns.mount_grove_signs(_world_root, _city_look)
	_worry_depot.install(_world_root, _city_look)
	_legacy_upgrade.install(_world_root, _zones.get("memorial"))
	_mountain_forest.install(_world_root)

	# Player
	_player = TownPlayer.new()
	_player.name = "Player"
	add_child(_player)

	# Audio
	_audio = TownAudioManager.new()
	_audio.name = "AudioManager"
	add_child(_audio)
	_audio.setup(_manifest, _world_root)

	# Interactions
	_interactions = TownInteractions.new()
	_interactions.name = "Interactions"
	add_child(_interactions)
	_interactions.setup(_manifest, _player, _audio, _world_root, _zones.get("memorial"), _zones.get("pool"), _zones.get("quay"), _zones.get("houses"), _worry_depot)
	_player.pool_bounds_fn = Callable(_interactions, "is_inside_pool")
	_player.step_taken.connect(_audio.play_footstep)

	# Sky Festa director
	_festa = FestaDirector.new()
	_festa.name = "FestaDirector"
	add_child(_festa)
	_festa.setup(_manifest, _player, _audio, _world_root, _zones.get("sky_festa"))

	# Keep summer lighting, the TV feed and hall reflections on distinct layers.
	for part: GeometryInstance3D in _world_root.find_children("*", "GeometryInstance3D", true, false):
		if part.layers == 1: part.layers = 8
	_sun.light_cull_mask = 8
	_sun.shadow_caster_mask = 8 | 2
	_core = CityDam.new()
	_core.name = "ChurchDam"
	_core.position = CityDam.CITY_ANCHOR
	add_child(_core)
	_core.setup(_player, _world_root, _zones["sky_festa"], _env.environment.sky, _interactions.joy)
	_player.landing_allowed = _core.can_land

	# Live 3D sunlit coastal camera for the title cover (leaves _player cleanly untouched at pier)
	_cover_cam = Camera3D.new()
	_cover_cam.name = "CoverCamera"
	_cover_cam.fov = 48.0
	_cover_cam.near = 0.12
	_cover_cam.far = 1600.0
	_cover_cam.cull_mask = 1 | 2 | 4 | 8
	_world_root.add_child(_cover_cam)
	_update_cover_camera(0.0)

	# HUD
	_hud = TownHUD.new()
	_hud.name = "HUD"
	add_child(_hud)
	_hud.setup(_manifest["spawns"])
	_connect_signals()
	_sync_hud_labels()

	_teleport_spawn("pier", false)
	_set_play_active(false)
	_hud.show_cover()
	_cover_cam.current = true
	print("[CITY] Godot 4.8 City of Grins ready! Zones loaded: %d" % _zones.size())

	var args := OS.get_cmdline_user_args()
	var v_idx := args.find("--verify-shots")
	if v_idx >= 0 and v_idx + 1 < args.size():
		_run_verify_shots(args[v_idx + 1])


func _run_verify_shots(out_dir: String) -> void:
	DirAccess.make_dir_recursive_absolute(out_dir)
	# 1. Sprint smoothness test from pier up ramp onto road (measures render-frame camera delta jitter)
	_on_spawn_requested("pier", false)
	for _f in 5:
		await get_tree().process_frame
	var prev_cam := _player.camera_rig.global_position
	var max_dy := 0.0
	var zero_move_frames := 0
	var sprint_frames := 0
	var ev_w := InputEventKey.new()
	ev_w.keycode = KEY_W
	ev_w.pressed = true
	Input.parse_input_event(ev_w)
	var ev_sh := InputEventKey.new()
	ev_sh.keycode = KEY_SHIFT
	ev_sh.pressed = true
	Input.parse_input_event(ev_sh)
	var t0 := Time.get_ticks_msec()
	while Time.get_ticks_msec() - t0 < 1200:
		await get_tree().process_frame
		var cur := _player.camera_rig.global_position
		var step := cur.distance_to(prev_cam)
		var dy := absf(cur.y - prev_cam.y)
		if sprint_frames > 8:
			if step < 0.0001:
				zero_move_frames += 1
			max_dy = maxf(max_dy, dy)
		prev_cam = cur
		sprint_frames += 1
	ev_w.pressed = false
	Input.parse_input_event(ev_w)
	ev_sh.pressed = false
	Input.parse_input_event(ev_sh)
	print("[VERIFY] Sprint test: frames=%d, zero_move_frames=%d, max_frame_dy=%.4fm, end_pos=%s" % [sprint_frames, zero_move_frames, max_dy, str(_player.global_position)])

	# 2. Pool door outside approach test
	_on_spawn_requested("pool", false)
	_player.teleport_to(Vector3(-99.35, 2.0, -334.5), Vector3(-99.35, 3.2, -328.0))
	for _f in 40:
		await get_tree().process_frame
	print("[VERIFY] Pool door outside approach: door_ratio=%.2f (expected > 0.3)" % _interactions.get_door_ratio())

	# 3. Visual verification shots
	for item in [
		{"name": "01_pier_bright.png", "spawn": "pier"},
		{"name": "02_blast_lot_bright.png", "spawn": "blast_lot"},
	]:
		_on_spawn_requested(String(item["spawn"]), false)
		for _f in 6:
			await get_tree().process_frame
		var img := get_viewport().get_texture().get_image()
		img.save_png(out_dir.path_join(String(item["name"])))
	get_tree().quit(0)


func _load_manifest() -> void:
	var txt := FileAccess.get_file_as_string(MANIFEST_PATH)
	var parsed: Variant = JSON.parse_string(txt)
	if parsed is Dictionary:
		_manifest = parsed
	else:
		push_error("Failed to parse city_manifest.json")


func _setup_lighting_and_sky() -> void:
	# Keep the directional shadow and the paint shader on the same sun vector.
	_sun = DirectionalLight3D.new()
	_sun.name = "SummerSun"
	_sun.light_color = Color(1.0, 0.91, 0.77)
	_sun.light_energy = 1.68
	_sun.shadow_enabled = true
	_sun.directional_shadow_mode = DirectionalLight3D.SHADOW_PARALLEL_4_SPLITS
	_sun.directional_shadow_max_distance = 360.0
	_sun.directional_shadow_blend_splits = true
	_sun.shadow_bias = 0.04
	_sun.shadow_normal_bias = 1.2
	add_child(_sun)
	_sun.look_at_from_position(Vector3(61.6, 100.0, -57.0), Vector3.ZERO, Vector3.UP)

	var sky_mat := ShaderMaterial.new()
	sky_mat.shader = preload("res://shaders/city_sky.gdshader")
	var sky := Sky.new()
	sky.sky_material = sky_mat

	var env := Environment.new()
	env.background_mode = Environment.BG_SKY
	env.sky = sky
	# The city shaders include the summer film curve and distance haze.
	# Neutral light also keeps subsequently imported standard materials usable.
	env.tonemap_mode = Environment.TONE_MAPPER_LINEAR
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color.WHITE
	env.ambient_light_sky_contribution = 0.0
	env.ambient_light_energy = 1.0
	env.ssao_enabled = true
	env.ssao_radius = 1.12
	env.ssao_intensity = 2.15
	env.ssao_power = 1.65
	env.ssao_light_affect = 0.36

	_env = WorldEnvironment.new()
	_env.name = "WorldEnvironment"
	_env.environment = env
	add_child(_env)


func _load_all_zones() -> void:
	for cfg in ZONE_CONFIGS:
		var path: String = cfg["path"]
		if not ResourceLoader.exists(path):
			push_warning("Missing zone asset: " + path)
			continue
		var packed := load(path) as PackedScene
		if not packed:
			continue
		var inst := packed.instantiate()
		inst.name = "Zone_" + String(cfg["key"])
		_world_root.add_child(inst)
		_zones[cfg["key"]] = inst

		if cfg["key"] == "houses":
			inst.add_child(preload("res://assets/modules/festival_streets.glb").instantiate())
			var arcade := inst.find_child("17 · 街屋", true, false)
			if arcade:
				arcade.add_child(preload("res://assets/modules/river_terrace.glb").instantiate())
		# The pool's trees include original walkable planter collision. Build it
		# from the original mesh before substituting any of its display parts.
		if cfg["key"] in ["terrain", "foliage"]:
			_nursery.remove_legacy(inst)
		if cfg["key"] == "apartments":
			DistrictDecorPopulator.clean_apartment_roofs(inst)
		if cfg["key"] == "quay":
			VenueSigns.strip_quay_legacy_sign(inst)
		_postprocess_zone(inst, bool(cfg["collide"]), String(cfg["key"]))
		if cfg["key"] == "quay":
			VenueSigns.mount_quay_signs(inst, _city_look)
		if cfg["key"] == "pool":
			_nursery.remove_legacy(inst)
		if cfg["key"] == "terrain":
			preload("res://scripts/river_walk.gd").new().apply(inst, _city_look)
		if cfg["key"] == "houses":
			_fit_building_names(inst)
			var mirror := inst.find_child("辅导室 · 镜面", true, false) as MeshInstance3D
			if mirror:
				mirror.add_child(preload("res://scripts/consultation_mirror.gd").new())
			var rink := inst.find_child("29 · 双人旱冰场", true, false) as Node3D
			if rink:
				rink.add_child(preload("res://scripts/rink_camera.gd").new())
		if bool(cfg["loops"]):
			_start_all_nla_loops(inst)


# Fascia positions and sizes are authored with the buildings in build_city_blocks.py.
func _fit_building_names(blocks: Node) -> void:
	var font := SystemFont.new()
	font.font_names = PackedStringArray(["Microsoft YaHei", "SimHei", "PingFang SC", "Noto Sans CJK SC"])
	font.font_weight = 800
	for holder in blocks.find_children("Fascia *", "Node3D", true, false):
		var info: Dictionary = holder.get_meta("extras", {})
		if not info.has("caption"):
			continue
		if VenueSigns.try_mount(holder, info, _city_look):
			continue
		var letters := Label3D.new()
		letters.name = "馆名"
		letters.text = info["caption"]
		letters.font = font
		letters.font_size = 128
		letters.outline_size = 0
		letters.modulate = Color(String(info["ink"]))
		letters.pixel_size = minf(float(info["height"]) / 128.0,
			float(info["width"]) / maxf(1.0, font.get_string_size(letters.text, HORIZONTAL_ALIGNMENT_LEFT, -1, 128).x))
		letters.visibility_range_end = 90.0
		letters.double_sided = false
		holder.add_child(letters)


func _postprocess_zone(node: Node, make_collide: bool, zone_key: String = "") -> void:
	if node is MeshInstance3D:
		var mi := node as MeshInstance3D
		var n := mi.name
		if mi.mesh:
			_city_look.apply_to(mi, zone_key in ["houses", "apartments", "quay"], zone_key)

		var want_collide := make_collide
		if not want_collide and zone_key == "sky_festa":
			for kw in FESTA_SOLID_KEYWORDS:
				if kw in n:
					want_collide = true
					break

		if want_collide and mi.mesh:
			var skip := false
			for kw in NO_COLLIDE_KEYWORDS:
				if kw in n:
					skip = true
					break
			if not skip:
				mi.create_trimesh_collision()

	for c in node.get_children():
		_postprocess_zone(c, make_collide, zone_key)


func _build_foliage_colliders() -> void:
	## Lightweight primitive colliders for surviving tree trunks, planters, benches, lamps & cafe tables (C-03).
	if not FileAccess.file_exists(FOLIAGE_COLLIDERS_PATH):
		return
	var parsed: Variant = JSON.parse_string(FileAccess.get_file_as_string(FOLIAGE_COLLIDERS_PATH))
	if not (parsed is Array):
		return
	var body := StaticBody3D.new()
	body.name = "FoliageColliders"
	_world_root.add_child(body)
	var count := 0
	for item in parsed as Array:
		if not (item is Dictionary):
			continue
		var d: Dictionary = item
		var kind := String(d.get("kind", ""))
		var p: Array = d.get("pos", [0.0, 0.0, 0.0])
		var cs := CollisionShape3D.new()
		cs.name = "%s_%d" % [kind if kind != "" else "fol", count]
		cs.set_meta("kind", kind)
		if d.has("size"):
			var sz: Array = d["size"]
			var bx := BoxShape3D.new()
			bx.size = Vector3(float(sz[0]), float(sz[1]), float(sz[2]))
			cs.shape = bx
			cs.position = Vector3(float(p[0]), float(p[1]) + float(sz[1]) * 0.5, float(p[2]))
		else:
			var cyl := CylinderShape3D.new()
			var h := float(d.get("height", 2.6))
			cyl.radius = float(d.get("radius", 0.8))
			cyl.height = h
			cs.shape = cyl
			cs.position = Vector3(float(p[0]), float(p[1]) + h * 0.5, float(p[2]))
		body.add_child(cs)
		count += 1
	print("[CITY] Lightweight foliage/prop colliders added: %d" % count)


func _install_water_edge_guard() -> void:
	await get_tree().physics_frame
	preload("res://scripts/city_boundaries.gd").new().install(_world_root)


func _start_all_nla_loops(zone_root: Node) -> void:
	## Strip static tracks from each Blender-exported NLA clip so different loop_s tracks
	## (e.g. 22.75s diner trolley, 12.625s ball, 8.75s/10.125s dryers) run concurrently without overriding each other!
	var ap := _find_anim_player(zone_root)
	if not ap:
		return
	var anims := ap.get_animation_list()
	if anims.is_empty():
		return

	var parent := ap.get_parent()
	var root_path := ap.root_node
	var active_count := 0

	for i in anims.size():
		var aname := anims[i]
		var src_anim := ap.get_animation(aname)
		if not src_anim:
			continue
		var pruned := _strip_static_tracks(src_anim)
		if pruned.get_track_count() == 0:
			continue
		pruned.loop_mode = Animation.LOOP_LINEAR

		var lib := AnimationLibrary.new()
		lib.add_animation(&"run", pruned)
		var player := AnimationPlayer.new()
		player.name = "Loop_" + aname
		player.root_node = root_path
		player.add_animation_library(&"", lib)
		parent.add_child(player)
		player.play(&"run")
		active_count += 1

	# Stop original monolithic AnimationPlayer so its static tracks never override our split loop players
	ap.stop()
	print("[CITY] Started %d independent loop players for %s" % [active_count, zone_root.name])


func _strip_static_tracks(src: Animation) -> Animation:
	var dst := Animation.new()
	dst.length = src.length
	dst.step = src.step
	for t in src.get_track_count():
		var keys := src.track_get_key_count(t)
		if keys <= 1:
			continue
		var v0: Variant = src.track_get_key_value(t, 0)
		var changed := false
		for k in range(1, keys):
			var vk: Variant = src.track_get_key_value(t, k)
			if v0 is Vector3 and vk is Vector3:
				if (v0 as Vector3).distance_to(vk as Vector3) > 0.0005:
					changed = true
					break
			elif v0 is Quaternion and vk is Quaternion:
				if absf((v0 as Quaternion).dot(vk as Quaternion)) < 0.99999:
					changed = true
					break
			elif v0 != vk:
				changed = true
				break
		if changed:
			src.copy_track(t, dst)
	return dst


func _connect_signals() -> void:
	_hud.cover_prepare_spawn.connect(_on_cover_prepare_spawn)
	_hud.spawn_requested.connect(_on_spawn_requested)
	_hud.resume_requested.connect(_on_toggle_map)
	_hud.home_requested.connect(_on_home_requested)
	_hud.toggle_sound_requested.connect(_on_toggle_sound)
	_hud.toggle_pace_requested.connect(_on_toggle_pace)
	_hud.toggle_flight_requested.connect(_on_toggle_flight)
	_player.flight_changed.connect(_sync_hud_labels)
	_player.landing_refused.connect(func(): _hud.show_toast("下方不适合落脚，移到开阔路面或按 F 返回"))
	_hud.toggle_quality_requested.connect(_on_toggle_quality)
	_hud.toggle_camera_requested.connect(func(): _festa.toggle_director_camera())
	_hud.toggle_decor_requested.connect(_on_toggle_decor)
	_hud.walk_pace_changed.connect(_on_walk_pace_changed)
	_hud.flight_speed_changed.connect(_on_flight_speed_changed)
	_hud.dev_mode_changed.connect(_on_dev_mode_changed)

	_interactions.prompt_changed.connect(_hud.set_prompt)
	_interactions.scope_state_changed.connect(_hud.set_scope_overlay)
	_festa.show_state_changed.connect(_hud.set_festa_controls)
	_festa.show_state_changed.connect(_core.set_show_state)
	_interactions.joy.changed.connect(_hud.show_joy)
	_hud.show_joy(_interactions.joy.points, _interactions.joy.threshold)


func _on_cover_prepare_spawn(spawn_key: String, watch_festa: bool) -> void:
	## Pre-stage the live 3D sunlit pier / landmark behind the tearing boarding pass so zero flash occurs!
	_audio.start_ambience()
	if _festa.is_directed and not watch_festa:
		_festa.toggle_director_camera()
	_core.leave_site(false)
	_interactions.set_dam_prompt("")
	_interactions.exit_scope()
	_interactions.reset_terminal()
	_teleport_spawn(spawn_key, watch_festa)
	_interactions.update_interactions(0.0, true)
	if watch_festa:
		_festa.start_show(true)


func _on_spawn_requested(spawn_key: String, watch_festa: bool) -> void:
	_audio.start_ambience()
	if _festa.is_directed and not watch_festa:
		_festa.toggle_director_camera()
	_core.leave_site(false)
	_interactions.set_dam_prompt("")
	_interactions.exit_scope()
	_interactions.reset_terminal()
	_teleport_spawn(spawn_key, watch_festa)
	_set_play_active(true)
	_hud.show_play()
	_interactions.update_interactions(0.0, true)
	if watch_festa:
		_festa.start_show(true)


func _teleport_spawn(spawn_key: String, watch_festa: bool) -> void:
	var sp: Dictionary = _manifest["spawns"].get(spawn_key, _manifest["spawns"]["pier"])
	var pos := Vector3(float(sp["pos"][0]), float(sp["pos"][1]), float(sp["pos"][2]))
	var look := Vector3(float(sp["look"][0]), float(sp["look"][1]), float(sp["look"][2]))
	_player.teleport_to(pos, look, float(sp.get("lens_mm", 22.5)))
	if not watch_festa or not _festa.is_running:
		_player.set_active_camera()


func _set_play_active(active: bool) -> void:
	_active_play = active
	_player.controls_enabled = active
	if not active:
		Input.mouse_mode = Input.MOUSE_MODE_VISIBLE


func _on_toggle_map() -> void:
	if _hud.is_cover_open():
		return
	if _hud.is_map_open():
		_set_play_active(true)
		_hud.show_play()
	else:
		_interactions.exit_scope()
		_set_play_active(false)
		_hud.show_map(_player.view_position(), _player.yaw)


func _on_home_requested() -> void:
	_interactions.reset_for_home()
	_festa.reset_show()
	_core.leave_site(true)
	_interactions.set_dam_prompt("")
	_teleport_spawn("pier", false)
	_set_play_active(false)
	_hud.show_cover()
	if _cover_cam:
		_update_cover_camera(0.0)
		_cover_cam.current = true


func _on_toggle_sound() -> void:
	_audio.set_muted(not _audio.muted)
	_sync_hud_labels()


func _on_toggle_pace() -> void:
	var p := _player.toggle_pace()
	_sync_hud_labels()
	_hud.show_toast("飞行速度  %d m/s" % p if _player.flying else "步速已切换为 %.2f m/s" % p)


func _on_walk_pace_changed(speed: float) -> void:
	_player.set_walk_pace(speed)
	_sync_hud_labels()


func _on_flight_speed_changed(speed: float) -> void:
	_player.set_flight_speed(speed)
	_sync_hud_labels()


func _on_dev_mode_changed(enabled: bool) -> void:
	if not enabled and _player.flying:
		_player.end_flight()
		_sync_hud_labels()


func _on_toggle_flight() -> void:
	if not _hud.is_dev_mode_enabled() and not _player.flying:
		return
	if _hud.is_map_open():
		_set_play_active(true)
		_hud.show_play()
	if not _active_play:
		return
	if _player.scope_active or _player.director_active or _player.in_lift:
		_hud.show_toast("回到自由视角后可以起飞")
		return
	if _player.flying:
		_player.end_flight()
		_hud.show_toast("已返回起飞点")
	else:
		_player.start_flight()
		_hud.show_toast("空格上升   C 下降   Shift 加速   滚轮调速   E 落地   F 返回")


func _on_toggle_quality() -> void:
	_low_quality = not _low_quality
	_core.set_quality(_low_quality)
	_nursery.set_quality(_low_quality)
	var vp := get_viewport()
	if _low_quality:
		vp.scaling_3d_scale = 0.72
		vp.msaa_3d = Viewport.MSAA_DISABLED
		_sun.directional_shadow_max_distance = 160.0
		_env.environment.ssao_enabled = false
		_hud.show_toast("已切换：轻量画质")
	else:
		vp.scaling_3d_scale = 1.0
		vp.msaa_3d = Viewport.MSAA_4X
		_sun.directional_shadow_max_distance = 360.0
		_env.environment.ssao_enabled = true
		_hud.show_toast("已切换：标准画质")
	_sync_hud_labels()


func _on_toggle_decor() -> void:
	var on := _decor.toggle_visible()
	_sync_hud_labels()
	_hud.show_toast("屋顶可选模块：%s" % ("开启" if on else "关闭"))


func _sync_hud_labels() -> void:
	var pace := _player.flight_speed() if _player.flying else _player.current_pace
	_hud.update_status_labels(_audio.muted, pace, _low_quality, _decor.decor_visible, _player.flying)
	_hud.sync_speed_controls(_player.current_pace, _player.flight_speed())


func _update_cover_camera(delta: float) -> void:
	if not _cover_cam:
		return
	_cover_time += delta
	var sway := sin(_cover_time * 0.22) * 4.0
	var bob := sin(_cover_time * 0.17 + 0.6) * 0.45
	# Elevated sunny coastal vista clearing foreground roofs, framing canal, avenues & twin dam spires
	var cam_pos := Vector3(-14.0 + sway, 20.5 + bob, -176.0)
	var look_at_pt := Vector3(4.0 + sway * 0.35, 16.5, -485.0)
	_cover_cam.look_at_from_position(cam_pos, look_at_pt, Vector3.UP)


func _unhandled_key_input(event: InputEvent) -> void:
	if not (event is InputEventKey):
		return
	var ek := event as InputEventKey
	if not ek.pressed or ek.echo:
		return
	if _hud.is_cover_open():
		return

	match ek.keycode:
		KEY_TAB:
			_on_toggle_map()
		KEY_ESCAPE:
			if Input.mouse_mode == Input.MOUSE_MODE_CAPTURED:
				Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
			elif _interactions.is_scope_active():
				_interactions.exit_scope()
			else:
				_on_toggle_map()
		KEY_F:
			_on_toggle_flight()
		KEY_E, KEY_SPACE:
			if _active_play and ek.keycode == KEY_E and _festa.can_replay():
				_festa.start_show(true)
			elif _player.flying:
				if ek.keycode == KEY_E: _player.request_landing()
			elif _active_play and not _festa.is_directed and not _core.interact():
				_interactions.trigger_interact()
		KEY_G:
			if _active_play:
				_festa.toggle_director_camera()
		KEY_M:
			_on_toggle_sound()
		KEY_V:
			_on_toggle_pace()
		KEY_Q:
			_on_toggle_quality()
		KEY_B:
			_on_toggle_decor()


func _process(delta: float) -> void:
	if _hud.is_cover_open():
		_update_cover_camera(delta)
	elif _hud.is_dev_mode_enabled():
		_hud.update_dev_coords(_player.view_position())
	_interactions.update_interactions(delta, _active_play)
	# The map blocks the first approach. A running show still advances with its music and animation.
	var walking := _active_play and not _player.flying
	_festa.update_festa(delta, _active_play or _festa.is_running)
	var site_prompt := _core.tick(delta, walking, _audio.muted or _hud.is_cover_open())
	_interactions.set_dam_prompt("E  重看空中庆典" if walking and _festa.can_replay() else site_prompt)
	var in_pool := _interactions.is_inside_pool(_player.view_position())
	var ui_paused := _hud.is_cover_open() or _hud.is_map_open()
	_chimes.update(delta, _player.view_position(), walking and not _player.scope_active,
		_audio.muted or _festa.is_running or _core.entered or ui_paused or in_pool)
	_audio.update_mix(
		delta,
		_player.get_eye_position(),
		_interactions.get_door_ratio(),
		in_pool,
		_festa.is_running,
		_festa.is_directed,
		_core.outdoor_gain(),
		not _hud.is_cover_open() and not _core.entered,
		_interactions.playing_cabinet(),
		_core.entered or _core.on_tower or _hud.is_map_open()
	)


func _find_anim_player(node: Node) -> AnimationPlayer:
	if node is AnimationPlayer:
		return node as AnimationPlayer
	for c in node.get_children():
		var f := _find_anim_player(c)
		if f:
			return f
	return null
