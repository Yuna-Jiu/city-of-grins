extends SubViewport

## One movable mirror for all pools and fountain troughs. Its near plane coincides
## with the waterline, clipping submerged geometry without a second world.
var _water: ShaderMaterial
var _eye: Camera3D
var _pools: Array[Vector4] = []
var _last_eye := Vector3.INF
var _last_pool := Vector4.ZERO
var _active := false

func configure(water: ShaderMaterial, features: Array) -> void:
	_water = water
	for feature in features:
		if feature.type not in ["apse_basin", "tower_basin", "wall_film"]: continue
		var p: Array = feature.basin if feature.type == "wall_film" else feature.center
		var radius := 1.67 if feature.type == "wall_film" else 4.0 if feature.type == "apse_basin" else 5.12
		_pools.append(Vector4(p[0],p[1],p[2],radius))
	size = Vector2i(768,768)
	render_target_update_mode = UPDATE_DISABLED
	positional_shadow_atlas_size = 0
	disable_3d = false
	_eye = Camera3D.new()
	_eye.cull_mask = 1
	_eye.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	_eye.keep_aspect = Camera3D.KEEP_HEIGHT
	_eye.environment = Environment.new()
	_eye.environment.background_mode = Environment.BG_COLOR
	_eye.environment.background_color = Color(.035,.040,.038)
	_eye.environment.ambient_light_source = Environment.AMBIENT_SOURCE_DISABLED
	_eye.environment.reflected_light_source = Environment.REFLECTION_SOURCE_DISABLED
	add_child(_eye)
	_water.set_shader_parameter("pool_mirror",get_texture())
	process_priority = 10

func set_enabled(enabled: bool) -> void:
	if enabled == is_processing(): return
	set_process(enabled)
	if not enabled:
		_active = false
		_last_eye = Vector3.INF
		_water.set_shader_parameter("mirror_bounds", Vector4.ZERO)
		render_target_update_mode = UPDATE_DISABLED


func _process(_delta: float) -> void:
	var camera := get_parent().get_viewport().get_camera_3d() as Camera3D
	if not camera: return
	var eye := camera.global_position
	var nearest := INF
	var pool := Vector4.ZERO
	for p in _pools:
		var center := (get_parent() as Node3D).to_global(Vector3(p.x,p.y,p.z))
		var d := center.distance_to(eye)
		if eye.y < center.y+.05 or d > p.w*4.0 or d >= nearest: continue
		var visible := true
		for plane in camera.get_frustum():
			if plane.distance_to(center) > p.w*Vector2(plane.normal.x,plane.normal.z).length()+.07:
				visible = false
				break
		if visible:
			nearest = d
			pool = p
	if pool.w == 0:
		if _active: _water.set_shader_parameter("mirror_bounds",Vector4.ZERO)
		_active = false
		return
	if not _active or pool != _last_pool:
		_water.set_shader_parameter("mirror_bounds",pool)
	_active = true
	# The ceiling and colonnade are static. A still player turning the camera
	# can reuse the same projection. Ripples continue to distort it each frame.
	if pool == _last_pool and eye.distance_squared_to(_last_eye) < .000004: return
	_last_eye = eye
	_last_pool = pool
	var world := (get_parent() as Node3D).to_global(Vector3(pool.x,pool.y,pool.z))
	var gap := eye.y - world.y
	_eye.global_transform = Transform3D(Basis(Vector3.RIGHT,Vector3.BACK,Vector3.DOWN),Vector3(eye.x,world.y-gap,eye.z))
	_eye.set_frustum(pool.w*2.0,Vector2(world.x-eye.x,world.z-eye.z),gap,gap+105.0)
	render_target_update_mode = UPDATE_ONCE
