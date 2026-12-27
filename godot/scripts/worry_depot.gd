extends RefCounted
class_name WorryDepot

## 「轻装寄存处 · 烦恼托管与彩纸工坊」 (Plot 44, East Outer District):
##   - Non-destructively replaces 44 · 轮滑行 (hides legacy body + fascia + collider).
##   - Mounts high-craft Blender 5.3 Worry Depot hall + open-glass confetti conversion workshop
##     + true-3D beveled fascia sign (sign_worry_depot.glb) + exact JSON colliders.
##   - Interactive E-key deposit counter:
##       presses green daisy button -> ticks live counter -> sends worry envelope through
##       overhead clear pneumatic tube into Station 1 shredder -> spins rollers & gears ->
##       erupts 150 tumbling 3D confetti flakes inside the 5.3m transparent acrylic column
##       with chasing crown bulbs & gentle breezy mechanical/celesta audio -> awards +1 joy!

signal worry_deposited

const DEPOT_GLB      := preload("res://assets/modules/worry_depot.glb")
const SIGN_GLB       := preload("res://assets/signs/sign_worry_depot.glb")
const COLLIDERS_PATH := "res://assets/data/worry_depot_colliders.json"

const PBR_SHADER     := preload("res://shaders/promenade_pbr.gdshader")
const SATIN_SHADER   := preload("res://shaders/living_satin.gdshader")
const SIGN_SHADER    := preload("res://shaders/living_sign.gdshader")

const METAL_ALBEDO   := preload("res://assets/modules/living_tex/weathered_metal_albedo.png")
const METAL_NORMAL   := preload("res://assets/modules/living_tex/weathered_metal_normal.png")
const METAL_ROUGH    := preload("res://assets/modules/living_tex/weathered_metal_rough.png")

const WOOD_ALBEDO    := preload("res://assets/modules/living_tex/aged_wood_albedo.png")
const WOOD_NORMAL    := preload("res://assets/modules/living_tex/aged_wood_normal.png")
const WOOD_ROUGH     := preload("res://assets/modules/living_tex/aged_wood_rough.png")

const CLAY_ALBEDO    := preload("res://assets/modules/living_tex/terracotta_plaster_albedo.png")
const CLAY_NORMAL    := preload("res://assets/modules/living_tex/terracotta_plaster_normal.png")
const CLAY_ROUGH     := preload("res://assets/modules/living_tex/terracotta_plaster_rough.png")

const SIGNS_TEX      := preload("res://assets/modules/depot_tex/depot_signs_atlas.png")

const DEPOT_POS      := Vector3(80.0, 2.0, -373.0)
const DEPOT_YAW_DEG  := -84.0

# Godot local coordinates inside WorryDepot (X=Blender_lx, Y=Blender_lz, Z=-Blender_ly)
const COUNTER_INTERACT := Vector3(0.0, 1.35, 4.95)
const COLUMN_CENTER    := Vector3(0.0, 1.02, -0.40)
const CYCLE_DUR        := 5.65
const BURST_START      := 1.85
const CONFETTI_COUNT   := 150

const CONFETTI_COLORS := [
	Color(0.92, 0.34, 0.27),  # Coral red
	Color(0.98, 0.78, 0.22),  # Sunflower gold
	Color(0.24, 0.76, 0.72),  # Lagoon turquoise
	Color(0.98, 0.62, 0.56),  # Blush rose
	Color(0.38, 0.74, 0.92),  # Coastal sky blue
	Color(0.99, 0.96, 0.88),  # Warm cream
]

# Pneumatic tube path from Deposit Counter slot -> rear brass flange (Z=+4.22) -> overhead -> Station 1 Shredder Hopper (Godot local!)
const TUBE_PATH := [
	Vector3( 0.00, 1.26,  4.98),  # outside slot
	Vector3( 0.00, 1.26,  4.22),  # sucked into rear intake manifold
	Vector3( 0.00, 3.85,  4.22),  # vertical rise inside rear clear tube
	Vector3( 0.00, 4.35,  3.70),  # overhead bend
	Vector3(-2.20, 4.45,  1.80),  # sweeping above lobby
	Vector3(-4.40, 4.45, -1.50),  # approaching workshop
	Vector3(-4.80, 4.35, -4.90),  # bend over Station 1
	Vector3(-4.80, 3.55, -5.60),  # drop into hopper
	Vector3(-4.80, 2.35, -5.60),  # swallowed by shredder!
]

var _root: Node3D
var _player: TownPlayer
var _btn_node: Node3D
var _btn_base_y := 0.0
var _env_node: Node3D
var _shred_a: Node3D
var _shred_b: Node3D
var _gears: Array[Node3D] = []
var _bulbs: Array[MeshInstance3D] = []
var _bulb_mats: Array[StandardMaterial3D] = []
var _counter_label: Label3D
var _confetti: MultiMeshInstance3D
var _flakes: Array[Dictionary] = []

var _sfx_click: AudioStreamPlayer3D
var _sfx_shred: AudioStreamPlayer3D
var _sfx_burst: AudioStreamPlayer3D

var _count := 4287
var _idle_t := 0.0
var _cycle_t := -1.0
var _shred_played := false
var _burst_played := false
var _near_counter := false


func _make_pbr(albedo: Texture2D, normal: Texture2D, rough: Texture2D, tint: Color, uv_scale: float, normal_str: float, rough_sc: float, spec: float) -> ShaderMaterial:
	var mat := ShaderMaterial.new()
	mat.shader = PBR_SHADER
	mat.set_shader_parameter("albedo_tex", albedo)
	mat.set_shader_parameter("normal_tex", normal)
	mat.set_shader_parameter("rough_tex", rough)
	mat.set_shader_parameter("tint_color", Vector3(tint.r, tint.g, tint.b))
	mat.set_shader_parameter("uv_scale", uv_scale)
	mat.set_shader_parameter("normal_strength", normal_str)
	mat.set_shader_parameter("rough_scale", rough_sc)
	mat.set_shader_parameter("specular_amt", spec)
	mat.set_shader_parameter("use_vcol", true)
	return mat


func install(world_root: Node3D, city_look: RefCounted) -> void:
	_hide_plot_44(world_root)

	_root = Node3D.new()
	_root.name = "WorryDepot"
	_root.position = DEPOT_POS
	_root.rotation.y = deg_to_rad(DEPOT_YAW_DEG)
	world_root.add_child(_root)

	var hall := DEPOT_GLB.instantiate() as Node3D
	hall.name = "DepotArchitecture"
	_root.add_child(hall)

	var metal_mat := _make_pbr(METAL_ALBEDO, METAL_NORMAL, METAL_ROUGH, Color(0.99, 0.98, 0.95), 1.4, 0.68, 0.85, 0.48)
	var wood_mat  := _make_pbr(WOOD_ALBEDO,  WOOD_NORMAL,  WOOD_ROUGH,  Color(0.98, 0.96, 0.93), 1.6, 0.78, 0.92, 0.20)
	# Warm sunlit coastal stucco matching adjacent East Bank city_paint facades (eliminates cool gray concrete look!)
	var clay_mat  := _make_pbr(CLAY_ALBEDO,  CLAY_NORMAL,  CLAY_ROUGH,  Color(1.30, 1.24, 1.13), 1.0, 0.36, 0.92, 0.14)

	var satin_mat := ShaderMaterial.new()
	satin_mat.shader = SATIN_SHADER
	satin_mat.set_shader_parameter("rough_val", 0.24)
	satin_mat.set_shader_parameter("spec_val", 0.46)

	var signs_mat := ShaderMaterial.new()
	signs_mat.shader = SIGN_SHADER
	signs_mat.set_shader_parameter("sign_tex", SIGNS_TEX)
	signs_mat.set_shader_parameter("rough_val", 0.24)
	signs_mat.set_shader_parameter("spec_val", 0.42)
	signs_mat.set_shader_parameter("paper_fade", 0.98)

	var glass_mat := StandardMaterial3D.new()
	glass_mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	glass_mat.albedo_color = Color(0.88, 0.97, 0.99, 0.13)
	glass_mat.roughness = 0.05
	glass_mat.metallic = 0.08
	glass_mat.cull_mode = BaseMaterial3D.CULL_DISABLED

	var lamp_mat := StandardMaterial3D.new()
	lamp_mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	lamp_mat.albedo_color = Color(1.0, 0.95, 0.78)

	for node in hall.find_children("*", "MeshInstance3D", true, false):
		var mi := node as MeshInstance3D
		if not mi.mesh:
			continue
		var nm := String(mi.name)
		if nm == "Depot_Metal_PBR" or nm.begins_with("WD_Shredder_") or nm.begins_with("WD_Gear_"):
			mi.set_surface_override_material(0, metal_mat)
			mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON
		elif nm == "Depot_Wood_PBR":
			mi.set_surface_override_material(0, wood_mat)
			mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON
		elif nm == "Depot_PlasterClay_PBR":
			mi.set_surface_override_material(0, clay_mat)
			mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON
		elif nm == "Depot_Satin_Craft" or nm == "WD_Btn_Deposit" or nm == "WD_Envelope":
			mi.set_surface_override_material(0, satin_mat)
			mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON
		elif nm == "Depot_Glass_Clear":
			mi.set_surface_override_material(0, glass_mat)
			# Never block natural sunlight pouring through skylight & shop windows!
			mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		elif nm == "Depot_Signs_Atlas":
			mi.set_surface_override_material(0, signs_mat)
			mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		elif nm == "Depot_Emissive_Bulb":
			mi.set_surface_override_material(0, lamp_mat)
			mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		elif nm.begins_with("WD_Bulb_"):
			var bm := StandardMaterial3D.new()
			bm.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
			bm.albedo_color = Color(0.95, 0.88, 0.68)
			mi.set_surface_override_material(0, bm)
			mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			_bulbs.append(mi)
			_bulb_mats.append(bm)

	# Bind animated sub-parts
	_btn_node = hall.find_child("WD_Btn_Deposit", true, false) as Node3D
	if _btn_node:
		_btn_base_y = _btn_node.position.y
	_env_node = hall.find_child("WD_Envelope", true, false) as Node3D
	if _env_node:
		_env_node.visible = false
	_shred_a = hall.find_child("WD_Shredder_A", true, false) as Node3D
	_shred_b = hall.find_child("WD_Shredder_B", true, false) as Node3D
	for g_idx in range(1, 5):
		var g := hall.find_child("WD_Gear_%d" % g_idx, true, false) as Node3D
		if g:
			_gears.append(g)

	# Mount true-3D beveled fascia marquee sign cleanly above the West porch canopy!
	var sign_inst := SIGN_GLB.instantiate() as Node3D
	sign_inst.name = "SignWorryDepot3D"
	sign_inst.position = Vector3(0.0, 5.58, 9.28)
	_root.add_child(sign_inst)
	_apply_city_look(sign_inst, city_look)

	_build_live_counter()
	_build_confetti_column_fx()
	_build_colliders()
	_build_audio()
	print("[DEPOT] Mounted 「轻装寄存处 · 烦恼托管与彩纸工坊」 on Plot 44 (bulbs=%d, gears=%d)" % [_bulbs.size(), _gears.size()])


func bind_player(player: TownPlayer) -> void:
	_player = player


func reset() -> void:
	_cycle_t = -1.0
	_shred_played = false
	_burst_played = false
	_near_counter = false
	if _btn_node:
		_btn_node.position.y = _btn_base_y
	if _env_node:
		_env_node.visible = false
	_update_confetti(0.0, false)


func trigger() -> bool:
	if not _near_counter or _cycle_t >= 0.0:
		return false
	_cycle_t = 0.0
	_shred_played = false
	_burst_played = false
	_count += 1
	if _counter_label:
		_counter_label.text = _fmt_count(_count)
	if _sfx_click:
		_sfx_click.play()
	worry_deposited.emit()
	return true


func tick(delta: float, active_play: bool) -> String:
	_idle_t += delta

	# Gentle idle motion so the open workshop feels quietly alive before & after interaction
	var gear_speed := 0.35
	if _cycle_t >= 0.0:
		_cycle_t += delta
		# Button press & smooth rebound (0..0.42s)
		if _btn_node:
			var press := sin(PI * clampf(_cycle_t / 0.38, 0.0, 1.0))
			_btn_node.position.y = _btn_base_y - 0.036 * press

		# Worry envelope traveling through overhead clear pneumatic tube (0.08..1.65s)
		if _env_node:
			if _cycle_t >= 0.05 and _cycle_t <= 1.68:
				_env_node.visible = true
				var u := clampf((_cycle_t - 0.05) / 1.60, 0.0, 1.0)
				_env_node.position = _sample_tube(u)
				_env_node.rotation = Vector3(u * 4.5, u * 6.2, sin(u * 12.0) * 0.4)
			else:
				_env_node.visible = false

		# Spin up shredder & workshop gears vigorously (1.05..2.55s)
		if _cycle_t >= 1.05 and _cycle_t <= 2.65:
			gear_speed = 6.8
			if not _shred_played:
				_shred_played = true
				if _sfx_shred:
					_sfx_shred.play()

		# Trigger confetti column pneumatic burst (1.85..5.65s)
		if _cycle_t >= BURST_START:
			if not _burst_played:
				_burst_played = true
				if _sfx_burst:
					_sfx_burst.play()
			_update_confetti(_cycle_t - BURST_START, true)
			_update_bulbs(_cycle_t - BURST_START, true)
		else:
			_update_confetti(_idle_t, false)
			_update_bulbs(_idle_t, false)

		if _cycle_t >= CYCLE_DUR:
			_cycle_t = -1.0
			if _btn_node:
				_btn_node.position.y = _btn_base_y
			if _env_node:
				_env_node.visible = false
	else:
		_update_confetti(_idle_t, false)
		_update_bulbs(_idle_t, false)

	# Spin twin shredder cutter rollers (around local X) & brass spur gears (around local Z)
	if _shred_a:
		_shred_a.rotation.x += delta * gear_speed * 1.4
	if _shred_b:
		_shred_b.rotation.x -= delta * gear_speed * 1.4
	for i in _gears.size():
		var dir := 1.0 if (i % 2 == 0) else -1.0
		_gears[i].rotation.z += delta * gear_speed * dir

	if not active_play or _player == null or _root == null:
		_near_counter = false
		return ""

	var p_loc := _root.to_local(_player.get_eye_position())
	var horiz := Vector2(p_loc.x - COUNTER_INTERACT.x, p_loc.z - COUNTER_INTERACT.z).length()
	var near := false
	if horiz <= 2.85 and absf(p_loc.y - 1.6) < 1.5:
		var target_w := _root.to_global(Vector3(0.0, 1.32, 4.52))
		var to_t := (target_w - _player.get_eye_position()).normalized()
		if _player.get_look_forward().dot(to_t) > 0.28:
			near = true
	_near_counter = near
	if _near_counter and _cycle_t < 0.0:
		return "E  寄存今日烦恼"
	return ""


func _sample_tube(u: float) -> Vector3:
	var n := TUBE_PATH.size() - 1
	var s := clampf(u, 0.0, 1.0) * n
	var idx := mini(int(floor(s)), n - 1)
	var f := s - float(idx)
	return TUBE_PATH[idx].lerp(TUBE_PATH[idx + 1], f)


func _build_live_counter() -> void:
	_counter_label = Label3D.new()
	_counter_label.name = "DepotLiveCounter"
	var sf := SystemFont.new()
	sf.font_names = PackedStringArray(["Consolas", "Microsoft YaHei", "SimHei"])
	sf.font_weight = 800
	_counter_label.font = sf
	_counter_label.font_size = 96
	_counter_label.pixel_size = 0.0022
	_counter_label.text = _fmt_count(_count)
	_counter_label.modulate = Color(1.0, 0.87, 0.42)
	_counter_label.outline_size = 4
	_counter_label.outline_modulate = Color(0.08, 0.14, 0.18)
	# Positioned cleanly 2.4cm proud of Panel 7C recessed display screen (ZERO Z-fighting at any distance!)
	_counter_label.position = Vector3(1.78, 1.355, 4.636)
	_counter_label.double_sided = false
	_root.add_child(_counter_label)


func _fmt_count(v: int) -> String:
	var s := str(v)
	if s.length() > 3:
		return s.substr(0, s.length() - 3) + "," + s.substr(s.length() - 3)
	return s


func _build_confetti_column_fx() -> void:
	_confetti = MultiMeshInstance3D.new()
	_confetti.name = "ColumnConfetti3D"
	_confetti.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	_confetti.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF

	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.use_colors = true
	mm.instance_count = CONFETTI_COUNT

	var chip := BoxMesh.new()
	chip.size = Vector3(0.085, 0.012, 0.058)
	var mat := StandardMaterial3D.new()
	mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	mat.vertex_color_use_as_albedo = true
	chip.material = mat
	mm.mesh = chip

	var rng := RandomNumberGenerator.new()
	rng.seed = 442026
	_flakes.clear()
	for i in CONFETTI_COUNT:
		mm.set_instance_color(i, CONFETTI_COLORS[i % CONFETTI_COLORS.size()])
		_flakes.append({
			"ang0": rng.randf_range(0.0, TAU),
			"r_target": rng.randf_range(0.18, 0.94),
			"peak_y": rng.randf_range(3.35, 5.18),
			"delay": rng.randf_range(0.0, 0.42),
			"swirl": rng.randf_range(1.6, 3.8) * (1.0 if i % 2 == 0 else -1.0),
			"spin": Vector3(rng.randf_range(3.2, 8.0), rng.randf_range(2.5, 6.5), rng.randf_range(3.0, 7.2)),
			"scale": rng.randf_range(0.75, 1.35),
			"rest_y": rng.randf_range(1.16, 1.44),
			"idle_float": i < 20,
		})

	_confetti.multimesh = mm
	_confetti.custom_aabb = AABB(Vector3(-2.0, 0.8, -2.5), Vector3(4.0, 5.2, 4.2))
	_root.add_child(_confetti)
	_update_confetti(0.0, false)


func _update_confetti(t: float, bursting: bool) -> void:
	if _confetti == null:
		return
	var mm := _confetti.multimesh
	for i in CONFETTI_COUNT:
		var f: Dictionary = _flakes[i]
		var ang0: float = f["ang0"]
		var rt: float = f["r_target"]
		var sc: float = f["scale"]
		var sp: Vector3 = f["spin"]
		var pos := Vector3.ZERO
		var rot := Vector3.ZERO

		if bursting:
			var u := maxf(0.0, t - float(f["delay"]))
			# Fast upward pneumatic fountain (0..0.72s) followed by slow fluttering vortex descent (0.72..3.6s)!
			var rise_t := 0.68
			var fall_t := 2.95
			var y: float
			var rad: float
			if u <= 0.0:
				y = float(f["rest_y"])
				rad = rt * 0.45
			elif u < rise_t:
				var p := u / rise_t
				var ease_out := 1.0 - pow(1.0 - p, 2.4)
				y = lerpf(1.25, float(f["peak_y"]), ease_out)
				rad = lerpf(0.16, rt, ease_out)
			else:
				var q := clampf((u - rise_t) / fall_t, 0.0, 1.0)
				# Gentle aerodynamic flutter descent (sinusoidal air pockets!)
				var drift := q * q * 0.35 + q * 0.65
				y = lerpf(float(f["peak_y"]), float(f["rest_y"]), drift) + sin(u * 4.2 + ang0) * 0.08 * (1.0 - q)
				rad = rt * (0.86 + 0.14 * sin(u * 2.8 + ang0 * 2.0))
			var ang := ang0 + float(f["swirl"]) * minf(u, rise_t + fall_t) * 0.72
			pos = Vector3(COLUMN_CENTER.x + rad * cos(ang), y, COLUMN_CENTER.z + rad * sin(ang))
			var spin_mul := 1.0 if u < (rise_t + fall_t) else 0.0
			rot = Vector3(ang0 + sp.x * u * spin_mul, ang + sp.y * u * spin_mul, sp.z * u * spin_mul)
		else:
			if bool(f["idle_float"]):
				# 20 gentle airborne flakes bobbing softly in the column's residual breeze!
				var cyc := fposmod(t * 0.24 + float(i) * 0.17, 1.0)
				var y := lerpf(1.38, 4.15, sin(cyc * PI))
				var ang := ang0 + t * 0.48 * (1.0 if i % 2 == 0 else -1.0)
				var rad := rt * (0.65 + 0.25 * sin(t * 1.1 + ang0))
				pos = Vector3(COLUMN_CENTER.x + rad * cos(ang), y, COLUMN_CENTER.z + rad * sin(ang))
				rot = Vector3(t * 1.6 + ang0, t * 1.2, t * 1.9 + float(i))
			else:
				# Hide non-floating idle flakes safely inside the opaque brass nozzle/pedestal core (zero Z-fighting with static mound chips!)
				pos = Vector3(COLUMN_CENTER.x, 0.55, COLUMN_CENTER.z)
				rot = Vector3.ZERO
				sc = 0.001

		var basis := Basis.from_euler(rot).scaled(Vector3(sc, 1.0, sc))
		mm.set_instance_transform(i, Transform3D(basis, pos))


func _update_bulbs(t: float, bursting: bool) -> void:
	for i in _bulb_mats.size():
		var bright: float
		if bursting:
			var chase := 0.5 + 0.5 * sin(t * 10.5 - float(i) * (TAU / 8.0))
			bright = lerpf(0.75, 1.28, chase)
		else:
			bright = 0.88 + 0.08 * sin(t * 1.8 + float(i) * 0.8)
		_bulb_mats[i].albedo_color = Color(1.0 * bright, 0.93 * bright, 0.72 * bright)


func _build_colliders() -> void:
	if not FileAccess.file_exists(COLLIDERS_PATH):
		return
	var parsed: Variant = JSON.parse_string(FileAccess.get_file_as_string(COLLIDERS_PATH))
	if not (parsed is Array):
		return
	var body := StaticBody3D.new()
	body.name = "WorryDepotColliders"
	_root.add_child(body)
	var idx := 0
	for item in parsed as Array:
		if not (item is Dictionary):
			continue
		var d: Dictionary = item
		var p: Array = d.get("pos", [0.0, 0.0, 0.0])
		var cs := CollisionShape3D.new()
		cs.name = "%s_%d" % [String(d.get("kind", "col")), idx]
		if d.has("size"):
			var sz: Array = d["size"]
			var bx := BoxShape3D.new()
			bx.size = Vector3(float(sz[0]), float(sz[1]), float(sz[2]))
			cs.shape = bx
			cs.position = Vector3(float(p[0]), float(p[1]) + float(sz[1]) * 0.5, float(p[2]))
		else:
			var cyl := CylinderShape3D.new()
			var h := float(d.get("height", 3.0))
			cyl.radius = float(d.get("radius", 0.5))
			cyl.height = h
			cs.shape = cyl
			cs.position = Vector3(float(p[0]), float(p[1]) + h * 0.5, float(p[2]))
		body.add_child(cs)
		idx += 1


func _build_audio() -> void:
	# 1. Crisp vintage mechanical postal click / stamp sound at counter
	_sfx_click = _make_synth_3d(Vector3(0.0, 1.35, 4.52), -5.0, 16.0, func(t: float, _dur: float) -> float:
		var env1 := exp(-48.0 * t)
		var env2 := exp(-24.0 * maxf(0.0, t - 0.055)) * (1.0 if t > 0.055 else 0.0)
		return (sin(TAU * 620.0 * t) * 0.55 + sin(TAU * 1280.0 * t) * 0.35) * env1 \
			+ (sin(TAU * 880.0 * t) * 0.45 + sin(TAU * 1760.0 * t) * 0.25) * env2
	, 0.28)

	# 2. Gentle rhythmic paper-shredder mechanical whir at Workshop Station 1 (soft, zero harsh buzz!)
	_sfx_shred = _make_synth_3d(Vector3(-4.8, 1.45, -5.60), -8.5, 22.0, func(t: float, dur: float) -> float:
		var env := minf(1.0, t * 8.0) * smoothstep(dur, dur - 0.25, t)
		var pulse := 0.65 + 0.35 * sin(TAU * 13.0 * t)
		var hum := sin(TAU * 165.0 * t) * 0.35 + sin(TAU * 330.0 * t) * 0.20 + sin(TAU * 495.0 * t) * 0.12
		var tick := sin(TAU * 920.0 * t) * pow(maxf(0.0, sin(TAU * 9.5 * t)), 8.0) * 0.22
		return (hum * pulse + tick) * env
	, 1.35)

	# 3. Breezy soft pneumatic "poof" + cheerful sunlit 4-note celesta arpeggio at Central Confetti Column!
	#    (Strictly gentle & pleasant — zero firecracker startle bang per DESIGN.md!)
	var notes := [523.25, 659.25, 783.99, 1046.50]  # C5 - E5 - G5 - C6 warm major chord
	_sfx_burst = _make_synth_3d(Vector3(0.0, 2.8, -0.40), -4.5, 28.0, func(t: float, _dur: float) -> float:
		# Soft breezy air puff (0..0.38s)
		var puff_env := minf(1.0, t * 28.0) * exp(-7.5 * t)
		var puff := (sin(TAU * 190.0 * t) * 0.24 + sin(TAU * 287.0 * t) * 0.18 + sin(TAU * 412.0 * t) * 0.10) * puff_env
		var chime := 0.0
		for k in notes.size():
			var dt := t - (0.06 + float(k) * 0.095)
			if dt > 0.0:
				var e := minf(1.0, dt * 120.0) * exp(-4.8 * dt)
				var hz: float = notes[k]
				chime += (sin(TAU * hz * dt) * 0.30 + sin(TAU * hz * 2.0 * dt) * 0.11) * e
		return clampf(puff + chime, -0.95, 0.95)
	, 1.45)


func _make_synth_3d(local_pos: Vector3, vol_db: float, max_dist: float, fn: Callable, dur_s: float) -> AudioStreamPlayer3D:
	var p := AudioStreamPlayer3D.new()
	var wav := AudioStreamWAV.new()
	wav.mix_rate = 22050
	wav.format = AudioStreamWAV.FORMAT_16_BITS
	var samples := int(wav.mix_rate * dur_s)
	var pcm := PackedByteArray()
	pcm.resize(samples * 2)
	for i in samples:
		var t := float(i) / float(wav.mix_rate)
		var s := clampf(float(fn.call(t, dur_s)), -1.0, 1.0)
		pcm.encode_s16(i * 2, int(s * 16500.0))
	wav.data = pcm
	p.stream = wav
	p.bus = "SFX"
	p.volume_db = vol_db
	p.max_distance = max_dist
	p.unit_size = 4.5
	p.position = local_pos
	_root.add_child(p)
	return p


func _hide_plot_44(world_root: Node3D) -> void:
	var houses := world_root.get_node_or_null("Zone_houses")
	if houses == null:
		return
	var old_44 := houses.find_child("44 · 轮滑行", true, false) as Node3D
	if old_44 == null:
		return
	old_44.visible = false
	for cs in old_44.find_children("*", "CollisionShape3D", true, false):
		(cs as CollisionShape3D).disabled = true
	for sb in old_44.find_children("*", "StaticBody3D", true, false):
		(sb as StaticBody3D).collision_layer = 0
		(sb as StaticBody3D).collision_mask = 0


static func _apply_city_look(node: Node, city_look: RefCounted) -> void:
	if node is MeshInstance3D:
		var mi := node as MeshInstance3D
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON
		if city_look and mi.mesh:
			city_look.call("apply_to", mi, false, "")
	for child in node.get_children():
		_apply_city_look(child, city_look)
