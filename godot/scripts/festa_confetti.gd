extends Node3D

## Lightweight single-draw-call 3D Sky Festa Climax Confetti Rain!
## Echoes the East Bank 「轻装寄存处 · 彩纸工坊」 supply crates ("空中庆典花车 · 专用彩纸礼花弹"):
##   - Completely hidden & zero cost outside the Sky Festa finale (show_clock 87.2s..113.0s).
##   - Deterministically sampled from show_clock so replay & director camera cuts stay 100% synced.

const START_S := 87.2
const END_S   := 113.5
const COUNT   := 520

const PALETTE := [
	Color(0.96, 0.34, 0.26),  # Coral red
	Color(1.00, 0.80, 0.24),  # Sunflower gold
	Color(0.18, 0.80, 0.76),  # Lagoon turquoise
	Color(1.00, 0.62, 0.58),  # Festive rose
	Color(0.42, 0.78, 0.96),  # Sky blue
	Color(1.00, 0.96, 0.88),  # Warm cream
]

var _mm_node: MultiMeshInstance3D
var _specs: Array[Dictionary] = []


func _ready() -> void:
	_mm_node = MultiMeshInstance3D.new()
	_mm_node.name = "SkyFestaConfettiRain"
	_mm_node.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	_mm_node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_mm_node.visible = false

	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.use_colors = true
	mm.instance_count = COUNT

	var chip := BoxMesh.new()
	chip.size = Vector3(0.42, 0.04, 0.26)
	var mat := StandardMaterial3D.new()
	mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	mat.vertex_color_use_as_albedo = true
	chip.material = mat
	mm.mesh = chip

	var rng := RandomNumberGenerator.new()
	rng.seed = 9087
	_specs.clear()
	for i in COUNT:
		mm.set_instance_color(i, PALETTE[i % PALETTE.size()])
		_specs.append({
			"x0": rng.randf_range(-56.0, 56.0),
			"y0": rng.randf_range(58.0, 96.0),
			"z0": rng.randf_range(-518.0, -424.0),
			"delay": rng.randf_range(0.0, 6.2),
			"vy": rng.randf_range(2.6, 5.1),
			"drift_x": rng.randf_range(-1.4, 1.8),
			"drift_z": rng.randf_range(-0.9, 1.1),
			"phase": rng.randf_range(0.0, TAU),
			"spin": Vector3(rng.randf_range(2.2, 5.4), rng.randf_range(1.6, 4.2), rng.randf_range(2.0, 5.0)),
			"scale": rng.randf_range(0.75, 1.45),
		})

	_mm_node.multimesh = mm
	_mm_node.custom_aabb = AABB(Vector3(-85.0, 0.0, -550.0), Vector3(170.0, 115.0, 160.0))
	add_child(_mm_node)


func sample_time(seconds: float) -> void:
	if _mm_node == null:
		return
	var active := seconds >= START_S and seconds <= END_S
	_mm_node.visible = active
	if not active:
		return

	var mm := _mm_node.multimesh
	var elapsed := seconds - START_S
	for i in COUNT:
		var s: Dictionary = _specs[i]
		var u := elapsed - float(s["delay"])
		if u <= 0.0:
			mm.set_instance_transform(i, Transform3D(Basis.IDENTITY.scaled(Vector3.ZERO), Vector3(0, -100, 0)))
			continue
		var y := float(s["y0"]) - float(s["vy"]) * u
		if y < 2.2:
			mm.set_instance_transform(i, Transform3D(Basis.IDENTITY.scaled(Vector3.ZERO), Vector3(0, -100, 0)))
			continue
		var ph: float = s["phase"]
		var x := float(s["x0"]) + float(s["drift_x"]) * u + sin(u * 1.8 + ph) * 1.45
		var z := float(s["z0"]) + float(s["drift_z"]) * u + cos(u * 1.5 + ph * 1.3) * 1.25
		var sp: Vector3 = s["spin"]
		var fade_sc := float(s["scale"]) * smoothstep(2.2, 6.5, y) * smoothstep(END_S, END_S - 2.0, seconds)
		var rot := Vector3(ph + sp.x * u, ph * 0.7 + sp.y * u, sp.z * u)
		var basis := Basis.from_euler(rot).scaled(Vector3(fade_sc, 1.0, fade_sc))
		mm.set_instance_transform(i, Transform3D(basis, Vector3(x, y, z)))
