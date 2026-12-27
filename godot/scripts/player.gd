extends CharacterBody3D
class_name TownPlayer

## Zero-jitter high-refresh-rate first-person controller for Godot 4.8.
## Body stays unrotated and moves in 60Hz physics; top-level CameraRig follows
## get_global_transform_interpolated() every render frame (165Hz+ butter smooth).

signal step_taken(in_pool: bool, crouching: bool)
signal flight_changed
signal landing_refused

const EYE_STAND := 1.627
const EYE_CROUCH := 1.047
const GRAVITY := 22.0
const STEP_DIST := 0.817
const FLIGHT_SPEEDS := [4.0, 8.0, 16.0, 32.0, 64.0]
const FLIGHT_BOOST := 3.0

var pace_fast := 2.05
var pace_slow := 1.86
var current_pace := 2.05
var sprint_speed := 7.2
var crouch_speed := 0.962

var controls_enabled := false
var scope_active := false
var in_lift := false
var director_active := false
var flying := false
var _flight_gear := 2
var _custom_flight_speed := -1.0
var _launch_angles := Vector2.ZERO
var _landing_requested := false
var _body_shape: CollisionShape3D
var landing_allowed: Callable

var yaw := 0.0
var pitch := 0.0
var crouch_blend := 0.0
var total_walk_dist := 0.0
var last_step_dist := 0.0
var foot_bob_speed := 0.0
var elapsed_time := 0.0
var dragging_look := false
var _smoothed_feet_y := 2.0
var _interpolate_after := -1
var _last_safe_pos := Vector3(-71.09, 1.08, -158.7)

var _lens_mm := 22.5
var camera_rig: Node3D
var camera: Camera3D
var pool_bounds_fn: Callable


func _ready() -> void:
	floor_max_angle = deg_to_rad(46.0)
	floor_snap_length = 0.25
	floor_constant_speed = true
	floor_stop_on_slope = true
	safe_margin = 0.02

	var col := CollisionShape3D.new()
	var cap := CapsuleShape3D.new()
	cap.radius = 0.34
	cap.height = 1.65
	col.shape = cap
	col.position = Vector3(0.0, 0.84, 0.0)
	add_child(col)
	_body_shape = col

	# Decoupled render-frame CameraRig avoids 60Hz/165Hz jitter completely
	camera_rig = Node3D.new()
	camera_rig.name = "CameraRig"
	camera_rig.top_level = true
	camera_rig.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	add_child(camera_rig)

	camera = Camera3D.new()
	camera.name = "Camera3D"
	camera.near = 0.092
	camera.far = 1600.0
	camera_rig.add_child(camera)
	get_viewport().size_changed.connect(_frame_view)
	_frame_view()


func _frame_view() -> void:
	var size := get_viewport().get_visible_rect().size
	var aspect := maxf(size.x, 1.0) / maxf(size.y, 1.0)
	var adapt := clampf(sqrt(aspect / 1.545), 0.706, 1.24)
	camera.fov = rad_to_deg(2.0 * atan(18.0 * adapt / (_lens_mm * aspect)))


func teleport_to(feet_pos: Vector3, look_target: Vector3, lens_mm := 22.5) -> void:
	if flying:
		end_flight()
	_lens_mm = lens_mm
	_frame_view()
	global_position = feet_pos + Vector3(0.0, 0.08, 0.0)
	_last_safe_pos = global_position
	velocity = Vector3.ZERO
	crouch_blend = 0.0
	foot_bob_speed = 0.0
	_smoothed_feet_y = global_position.y
	reset_physics_interpolation()

	var eye := feet_pos + Vector3(0.0, EYE_STAND, 0.0)
	var dir := (look_target - eye).normalized()
	if dir.length() > 0.001:
		yaw = atan2(-dir.x, -dir.z)
		pitch = clampf(asin(clampf(dir.y, -0.98, 0.98)), -1.42, 1.42)
	# Travel invalidates both samples used by render-frame interpolation.
	_interpolate_after = Engine.get_physics_frames() + 1
	_sync_camera_transform(1.0)


func set_active_camera() -> void:
	camera.current = true


func toggle_pace() -> float:
	if flying:
		_custom_flight_speed = -1.0
		_flight_gear = 0 if _flight_gear >= 2 else 2
		return flight_speed()
	current_pace = pace_slow if is_equal_approx(current_pace, pace_fast) else pace_fast
	return current_pace


func set_walk_pace(speed: float) -> void:
	current_pace = clampf(speed, 1.0, 10.0)


func set_flight_speed(speed: float) -> void:
	_custom_flight_speed = clampf(speed, 4.0, 64.0)


func flight_speed() -> float:
	return _custom_flight_speed if _custom_flight_speed > 0.0 else FLIGHT_SPEEDS[_flight_gear]


func start_flight() -> void:
	if flying or not controls_enabled or scope_active or director_active or in_lift:
		return
	# Only detach the eye. The body stays at the launch point so a flyover
	# cannot consume a one-shot event, move a lift or unlock the waterfall.
	_launch_angles = Vector2(yaw, pitch)
	velocity = Vector3.ZERO
	foot_bob_speed = 0.0
	flying = true
	flight_changed.emit()


func end_flight(land_here := false) -> void:
	_landing_requested = false
	if not flying:
		return
	if not land_here:
		yaw = _launch_angles.x
		pitch = _launch_angles.y
	flying = false
	velocity = Vector3.ZERO
	_smoothed_feet_y = global_position.y
	reset_physics_interpolation()
	_interpolate_after = Engine.get_physics_frames() + 1
	_sync_camera_transform(1.0)
	flight_changed.emit()


func request_landing() -> void:
	_landing_requested = flying and controls_enabled and not director_active


func _try_land() -> bool:
	# Query in physics time, ignoring the body still standing at take-off.
	var space := get_world_3d().direct_space_state
	var eye := get_eye_position()
	var ray := PhysicsRayQueryParameters3D.create(eye, eye + Vector3.DOWN * 600.0, collision_mask, [get_rid()])
	ray.hit_back_faces = false
	var hit := space.intersect_ray(ray)
	if hit.is_empty() or hit.normal.y < cos(floor_max_angle):
		return false
	var feet: Vector3 = hit.position
	if feet.y < 0 or (landing_allowed.is_valid() and not landing_allowed.call(feet)):
		return false
	# Require a boot-width patch of support, not just the tip of a railing.
	for offset in [Vector3.RIGHT, Vector3.LEFT, Vector3.FORWARD, Vector3.BACK]:
		var test: Vector3 = feet + offset * .29
		ray.from = test + Vector3.UP * .32
		ray.to = test - Vector3.UP * .32
		var floor_hit := space.intersect_ray(ray)
		if floor_hit.is_empty() or floor_hit.normal.y < cos(floor_max_angle):
			return false
	var pos := feet + Vector3.UP * .15
	var room := PhysicsShapeQueryParameters3D.new()
	room.shape = _body_shape.shape
	room.transform = Transform3D(Basis.IDENTITY, pos) * _body_shape.transform
	room.collision_mask = collision_mask
	room.exclude = [get_rid()]
	if not space.intersect_shape(room, 1).is_empty():
		return false
	global_position = pos
	_last_safe_pos = pos
	end_flight(true)
	return true


func get_eye_position() -> Vector3:
	return camera.global_position


func view_position() -> Vector3:
	return get_eye_position() if flying else global_position


func get_look_forward() -> Vector3:
	return -camera.global_transform.basis.z.normalized()


func _unhandled_input(event: InputEvent) -> void:
	if not controls_enabled or scope_active or director_active:
		dragging_look = false
		return

	if event is InputEventMouseButton:
		var mb := event as InputEventMouseButton
		if flying and mb.pressed and mb.button_index in [MOUSE_BUTTON_WHEEL_UP, MOUSE_BUTTON_WHEEL_DOWN]:
			_custom_flight_speed = -1.0
			var step := 1 if mb.button_index == MOUSE_BUTTON_WHEEL_UP else -1
			_flight_gear = clampi(_flight_gear + step, 0, FLIGHT_SPEEDS.size() - 1)
			flight_changed.emit()
		elif mb.button_index == MOUSE_BUTTON_LEFT:
			if mb.double_click:
				Input.mouse_mode = Input.MOUSE_MODE_CAPTURED
				dragging_look = false
			else:
				dragging_look = mb.pressed
		elif mb.button_index == MOUSE_BUTTON_RIGHT and mb.pressed:
			if Input.mouse_mode == Input.MOUSE_MODE_CAPTURED:
				Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
			else:
				Input.mouse_mode = Input.MOUSE_MODE_CAPTURED
	elif event is InputEventMouseMotion:
		var mm := event as InputEventMouseMotion
		if Input.mouse_mode == Input.MOUSE_MODE_CAPTURED or dragging_look:
			yaw -= mm.relative.x * 0.0030
			pitch = clampf(pitch - mm.relative.y * 0.0030, -1.42, 1.42)


func _process(delta: float) -> void:
	elapsed_time += delta
	if controls_enabled and not scope_active and not director_active:
		var turn_in := Input.get_axis("ui_right", "ui_left")
		if absf(turn_in) > 0.01:
			yaw += turn_in * delta * 1.55

	if flying:
		if controls_enabled and not director_active and not scope_active:
			_fly(delta)
		return
	var crouching := controls_enabled and not scope_active and not director_active and Input.is_key_pressed(KEY_C)
	crouch_blend = lerpf(crouch_blend, 1.0 if crouching else 0.0, 1.0 - exp(-delta * 8.0))
	_sync_camera_transform(delta)


func _move_axes() -> Vector2:
	var forward := int(Input.is_key_pressed(KEY_W) or Input.is_key_pressed(KEY_UP)) - int(Input.is_key_pressed(KEY_S) or Input.is_key_pressed(KEY_DOWN))
	return Vector2(int(Input.is_key_pressed(KEY_D)) - int(Input.is_key_pressed(KEY_A)), forward)


func _fly(delta: float) -> void:
	camera_rig.rotation.y = yaw
	camera.rotation.x = pitch
	var axes := _move_axes()
	var vertical := int(Input.is_key_pressed(KEY_SPACE)) - int(Input.is_key_pressed(KEY_C) or Input.is_key_pressed(KEY_CTRL))
	var direction := camera.global_basis.x * axes.x + get_look_forward() * axes.y + Vector3.UP * vertical
	var speed := flight_speed() * (FLIGHT_BOOST if Input.is_key_pressed(KEY_SHIFT) else 1.0)
	camera_rig.global_position += direction.limit_length() * speed * minf(delta, .1)


func _sync_camera_transform(delta: float) -> void:
	if not camera_rig:
		return
	var interp_pos := global_position
	if Engine.get_physics_frames() > _interpolate_after:
		interp_pos = get_global_transform_interpolated().origin
	# Smooth vertical step/seam transitions so slopes & bridge joints feel like a dolly track
	if in_lift or absf(interp_pos.y - _smoothed_feet_y) > 1.2:
		_smoothed_feet_y = interp_pos.y
	else:
		_smoothed_feet_y = lerpf(_smoothed_feet_y, interp_pos.y, 1.0 - exp(-delta * 18.0))

	var base_eye := lerpf(EYE_STAND, EYE_CROUCH, crouch_blend)
	var bob := sin(total_walk_dist * TAU / STEP_DIST) * 0.009 * foot_bob_speed + sin(elapsed_time * 2.4) * 0.002
	camera_rig.global_position = Vector3(interp_pos.x, _smoothed_feet_y + base_eye + bob, interp_pos.z)
	camera_rig.rotation = Vector3(0.0, yaw, 0.0)
	camera.rotation = Vector3(pitch, 0.0, 0.0)


func _physics_process(delta: float) -> void:
	if flying:
		if _landing_requested:
			_landing_requested = false
			if controls_enabled and not director_active and not _try_land():
				landing_refused.emit()
		return
	if not controls_enabled or scope_active or director_active:
		velocity = Vector3.ZERO
		foot_bob_speed = lerpf(foot_bob_speed, 0.0, 1.0 - exp(-delta * 10.0))
		return

	var axes := _move_axes()
	var crouching := Input.is_key_pressed(KEY_C)
	var sprinting := Input.is_key_pressed(KEY_SHIFT)
	var speed := crouch_speed if crouching else (sprint_speed if sprinting else current_pace)

	# Compute movement axes directly from render yaw (body node itself stays unrotated!)
	var forward := Vector3(-sin(yaw), 0.0, -cos(yaw))
	var right := Vector3(cos(yaw), 0.0, -sin(yaw))
	var wish := forward * axes.y + right * axes.x
	if wish.length() > 1.0:
		wish = wish.normalized()
	wish *= speed

	# Crisp stopping deceleration prevents slippery coasting near harbor/pier edges while keeping start smooth.
	var accel_rate := 26.0 if wish.length_squared() < 0.01 else 15.0
	var smooth := 1.0 - exp(-delta * accel_rate)
	velocity.x = lerpf(velocity.x, wish.x, smooth)
	velocity.z = lerpf(velocity.z, wish.z, smooth)

	if not is_on_floor():
		velocity.y -= GRAVITY * delta
	else:
		velocity.y = minf(velocity.y, 0.0)

	var prev_xz := Vector2(global_position.x, global_position.z)
	move_and_slide()

	var inside_pool := false
	if pool_bounds_fn.is_valid():
		inside_pool = bool(pool_bounds_fn.call(global_position))

	# Track last solid grounded safe spot (with 0.32m 4-point footing margin) so any fall recovers onto dry land!
	if is_on_floor() and global_position.y >= 0.85 and not inside_pool:
		var sp := get_world_3d().direct_space_state
		var ok := true
		for off in [Vector3(0.32, 0.0, 0.0), Vector3(-0.32, 0.0, 0.0), Vector3(0.0, 0.0, 0.32), Vector3(0.0, 0.0, -0.32)]:
			var rq := PhysicsRayQueryParameters3D.create(global_position + off + Vector3(0.0, 0.4, 0.0), global_position + off + Vector3(0.0, -0.6, 0.0), collision_mask, [get_rid()])
			var hr := sp.intersect_ray(rq)
			if hr.is_empty() or float(hr.normal.y) < 0.7:
				ok = false
				break
		if ok:
			_last_safe_pos = global_position

	# Bulletproof fall-out-of-world recovery: return cleanly to last verified solid ground instead of bouncing over ocean!
	var min_y := -0.8 if inside_pool else 0.15
	if global_position.y < min_y:
		global_position = _last_safe_pos + Vector3(0.0, 0.12, 0.0)
		velocity = Vector3.ZERO
		_smoothed_feet_y = global_position.y
		reset_physics_interpolation()
		_interpolate_after = Engine.get_physics_frames() + 1

	var moved := Vector2(global_position.x, global_position.z).distance_to(prev_xz)
	# Lengthen the stride when running. Footfalls and bob share the same phase.
	total_walk_dist += minf(moved, 3.16 * delta)
	if total_walk_dist - last_step_dist >= STEP_DIST:
		last_step_dist += STEP_DIST
		step_taken.emit(inside_pool, crouching)

	var rate := clampf(moved / maxf(delta, 0.001) / maxf(current_pace, 0.5), 0.0, 1.2)
	foot_bob_speed = lerpf(foot_bob_speed, rate, smooth)
