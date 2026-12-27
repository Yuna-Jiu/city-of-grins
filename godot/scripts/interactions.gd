extends Node
class_name TownInteractions

## Handles all interactive landmarks:
## 1) Island coin-operated telescopes (7 scopes peering into apartments)
## 2) Evergreen Memorial Lanes one-shot 16s bowling strike (idle = zero cost)
## 3) Sunwave Pool sliding glass doors + welcome greeting + robot loop
## 4) The interrupted games in the laundry
## 5) The courtesy terminal and the upstairs machines in hall 22
## 6) The clinic packet and the library's two book lines

signal prompt_changed(visible_flag: bool, text: String)
signal scope_state_changed(active: bool, room_label: String)

var joy := preload("res://scripts/joy_progress.gd").new(5)
var _dam_prompt := ""
var _manifest: Dictionary = {}
var _player: TownPlayer
var _audio: TownAudioManager
var _arcade := preload("res://scripts/laundry_arcade.gd").new()
var _near_arcade := false
var _terminal := preload("res://scripts/courtesy_terminal.gd").new()
var _terminal_prompt := ""
var _hall := preload("res://scripts/arcade_hall.gd").new()
var _hall_prompt := ""
var _banks := preload("res://scripts/bank_interiors.gd").new()
var _bank_prompt := ""
var _depot: RefCounted
var _depot_prompt := ""

# Scopes
var _scopes: Array = []
var _near_scope: Dictionary = {}
var _active_scope: Dictionary = {}
var _scope_cam: Camera3D

# Bowl event
var _bowl_launch := Vector3.ZERO
var _bowl_axis := Vector3.RIGHT
var _bowl_duration := 16.0
var _bowl_anim: AnimationPlayer
var _bowl_anim_name := ""
var _bowl_playing := false
var _bowl_timer := 0.0
var _near_bowl := false

# Pool door
var _pool_door_center := Vector3.ZERO
var _pool_center := Vector3.ZERO
var _door_left: Node3D
var _door_right: Node3D
var _door_left_base := Vector3.ZERO
var _door_right_base := Vector3.ZERO
var _door_left_col: CollisionObject3D
var _door_right_col: CollisionObject3D
var _door_ratio := 0.0
var _door_latched := false
var _door_close_timer := 0.0
var _greet_cooldown := 0.0


func setup(
	manifest: Dictionary,
	player: TownPlayer,
	audio: TownAudioManager,
	world_root: Node3D,
	memorial_node: Node,
	pool_node: Node,
	quay_node: Node,
	houses: Node,
	worry_depot: RefCounted = null
) -> void:
	_manifest = manifest
	_player = player
	_audio = audio
	_arcade.setup(quay_node)
	_terminal.setup(houses, player)
	_hall.setup(houses, player)
	_banks.setup(world_root, player)
	_banks.packet_issued.connect(joy.take_packet)
	_banks.book_requested.connect(joy.record.bind(&"library", &"book"))
	_hall.game_started.connect(func(kind: StringName):
		joy.record(&"arcade", &"Lane" if kind in [&"Lane0", &"Lane1"] else kind))
	_terminal.ride_started.connect(func(driving: bool):
		joy.record(&"terminal", &"drive" if driving else &"cross"))
	_depot = worry_depot
	if _depot:
		_depot.call("bind_player", player)
		_depot.connect("worry_deposited", joy.record.bind(&"worry_depot", &"deposit"))

	_scopes = manifest["scopes"]
	_scope_cam = Camera3D.new()
	_scope_cam.name = "ScopeCamera"
	_scope_cam.fov = 16.5
	_scope_cam.near = 0.25
	_scope_cam.far = 500.0
	world_root.add_child(_scope_cam)

	_bowl_launch = _v3(manifest["bowl"]["launch"])
	_bowl_axis = _v3(manifest["bowl"]["axis"]).normalized()
	_bowl_duration = float(manifest["bowl"]["duration_s"])
	if memorial_node:
		_bowl_anim = _find_anim_player(memorial_node)
		if _bowl_anim:
			var list := _bowl_anim.get_animation_list()
			if list.size() > 0:
				_bowl_anim_name = list[0]
				var anim := _bowl_anim.get_animation(_bowl_anim_name)
				if anim:
					anim.loop_mode = Animation.LOOP_NONE
				_bowl_anim.play(_bowl_anim_name)
				_bowl_anim.seek(0.0, true)
				_bowl_anim.stop()

	_pool_center = _v3(manifest["pool"]["center"])
	_pool_door_center = _v3(manifest["pool"]["door_center"])
	if pool_node:
		_bind_pool_nodes(pool_node)
		var pool_anim := _find_anim_player(pool_node)
		if pool_anim:
			for aname in pool_anim.get_animation_list():
				var a := pool_anim.get_animation(aname)
				if a:
					a.loop_mode = Animation.LOOP_LINEAR
				pool_anim.play(aname)
				break


func _bind_pool_nodes(root: Node) -> void:
	if root is Node3D:
		var n := root as Node3D
		if "感应玻璃门" in n.name:
			if "左" in n.name:
				_door_left = n
				_door_left_base = n.position
				_door_left_col = _find_collision_body(n)
			elif "右" in n.name:
				_door_right = n
				_door_right_base = n.position
				_door_right_col = _find_collision_body(n)
	for c in root.get_children():
		_bind_pool_nodes(c)


func playing_cabinet() -> bool:
	return _hall.game_active()


func is_inside_pool(pos: Vector3) -> bool:
	var dx := absf(pos.x - _pool_center.x)
	var dz := pos.z - _pool_center.z
	return dx < 20.9 and dz > -11.3 and dz < 11.19


func get_door_ratio() -> float:
	return _smoothstep(_door_ratio)


func is_scope_active() -> bool:
	return not _active_scope.is_empty()


func reset_terminal() -> void:
	_terminal.reset()
	_hall.reset()
	_banks.reset()
	if _depot:
		_depot.call("reset")
	_bank_prompt = ""
	_hall_prompt = ""
	_terminal_prompt = ""
	_depot_prompt = ""
	_emit_prompt()


func reset_for_home() -> void:
	reset_terminal()
	exit_scope()
	reset_bowl()


func exit_scope() -> void:
	if _active_scope.is_empty():
		return
	_active_scope = {}
	_player.scope_active = false
	_player.set_active_camera()
	scope_state_changed.emit(false, "")
	_emit_prompt()


func reset_bowl() -> void:
	_bowl_playing = false
	_bowl_timer = 0.0
	_audio.stop_bowl_audio()
	if _bowl_anim and _bowl_anim_name != "":
		_bowl_anim.play(_bowl_anim_name)
		_bowl_anim.seek(0.0, true)
		_bowl_anim.stop()


func trigger_interact() -> void:
	if not _active_scope.is_empty():
		exit_scope()
		return
	if _banks.trigger():
		_bank_prompt = _banks.tick(0.0)
		_emit_prompt()
		return
	if _hall.trigger():
		_hall_prompt = _hall.tick(0.0)
		_emit_prompt()
		return
	if _terminal.trigger():
		_terminal_prompt = _terminal.tick(0.0)
		_emit_prompt()
		return
	if _depot and bool(_depot.call("trigger")):
		_depot_prompt = String(_depot.call("tick", 0.0, true))
		_emit_prompt()
		return
	if _near_arcade and _arcade.focus(_player.get_eye_position(), _player.get_look_forward()):
		_arcade.resume()
		joy.record(&"laundry", &"breakout")
		_near_arcade = false
		_emit_prompt()
		return
	if _near_bowl and not _bowl_playing:
		_start_bowl()
		return
	if not _near_scope.is_empty():
		_enter_scope(_near_scope)


func _start_bowl() -> void:
	_bowl_playing = true
	_bowl_timer = 0.0
	if _bowl_anim and _bowl_anim_name != "":
		_bowl_anim.play(_bowl_anim_name)
		_bowl_anim.seek(0.0, true)
	_audio.trigger_bowl_audio()
	joy.record(&"memorial", &"bowl")
	_emit_prompt()


func _enter_scope(scope: Dictionary) -> void:
	_active_scope = scope
	_player.scope_active = true
	var pivot := _v3(scope["pivot"])
	var target := _v3(scope["target"])
	var axis := (target - pivot).normalized()
	_scope_cam.global_position = pivot + axis * 0.42
	_scope_cam.look_at(target, Vector3.UP)
	_scope_cam.current = true
	joy.record(&"island", &"scope")
	scope_state_changed.emit(true, String(scope.get("room", "")))
	_emit_prompt()


func update_interactions(delta: float, active_play: bool) -> void:
	_greet_cooldown = maxf(0.0, _greet_cooldown - delta)

	# Bowl event timer
	if _bowl_playing:
		_bowl_timer += delta
		if _bowl_timer >= _bowl_duration:
			reset_bowl()

	if not active_play:
		return

	_arcade.tick(delta)
	_update_pool_door(delta)

	if not _active_scope.is_empty():
		return

	var bank_text := _banks.tick(delta)
	if bank_text != _bank_prompt:
		_bank_prompt = bank_text
		_emit_prompt()
	var hall_text := _hall.tick(delta)
	if hall_text != _hall_prompt:
		_hall_prompt = hall_text
		_emit_prompt()
	var terminal_text := _terminal.tick(delta)
	if terminal_text != _terminal_prompt:
		_terminal_prompt = terminal_text
		_emit_prompt()
	if _depot:
		var depot_text := String(_depot.call("tick", delta, active_play))
		if depot_text != _depot_prompt:
			_depot_prompt = depot_text
			_emit_prompt()
	var eye := _player.get_eye_position()
	var fwd := _player.get_look_forward()

	# Check scopes
	var found_scope: Dictionary = {}
	var best_d := 99.0
	for s in _scopes:
		var pivot := _v3(s["pivot"])
		var diff := pivot - eye
		var horiz := Vector2(diff.x, diff.z).length()
		var max_r := 2.45 if bool(s.get("low", false)) else 2.10
		if horiz < 0.35 or horiz > max_r:
			continue
		var dir := diff.normalized()
		if fwd.dot(dir) > 0.55 and horiz < best_d:
			best_d = horiz
			found_scope = s

	# Check Memorial Lanes daisy bowl button
	var found_bowl := false
	if not _bowl_playing:
		var diff_b := _bowl_launch - eye
		var horiz_b := Vector2(diff_b.x, diff_b.z).length()
		if horiz_b <= 3.5 and fwd.dot(diff_b.normalized()) > 0.42:
			found_bowl = true

	var arcade_ready := _arcade.focus(eye, fwd)
	var changed: bool = (arcade_ready != _near_arcade) or (found_bowl != _near_bowl) or (int(found_scope.get("id", -1)) != int(_near_scope.get("id", -1)))
	_near_arcade = arcade_ready
	_near_bowl = found_bowl
	_near_scope = found_scope
	if changed:
		_emit_prompt()


func _update_pool_door(delta: float) -> void:
	var p := _player.global_position
	var dx := absf(p.x - _pool_door_center.x)
	var dz := p.z - _pool_door_center.z
	# Pool center is at Z = -321.5, door is at Z = -332.69 (north side).
	# Therefore Z > -332.69 (dz > 0) is INSIDE the pool hall; Z < -332.69 (dz < 0) is OUTSIDE courtyard.
	var inside := dz >= 0.0
	var sensed := (dx < 2.3 and dz > -3.65 and dz < 1.95) or (dx < 4.2 and absf(dz) < 0.65)

	if sensed:
		_door_close_timer = 0.93
		if not _door_latched:
			if _door_ratio < 0.95:
				_audio.play_door_sfx(true)
			if not inside and _door_ratio < 0.25 and _greet_cooldown <= 0.0:
				_audio.play_welcome()
				_greet_cooldown = 6.8
			_door_latched = true
	else:
		if _door_latched:
			_door_close_timer -= delta
			if _door_close_timer <= 0.0:
				_door_latched = false
				if _door_ratio > 0.05:
					_audio.play_door_sfx(false)

	var open_s := float(_manifest["pool"]["door_open_s"])
	var close_s := float(_manifest["pool"]["door_close_s"])
	if _door_latched:
		_door_ratio = minf(1.0, _door_ratio + delta / open_s)
	else:
		_door_ratio = maxf(0.0, _door_ratio - delta / close_s)

	var slide := _smoothstep(_door_ratio) * float(_manifest["pool"]["door_slide_dist"])
	if _door_left:
		_door_left.position = _door_left_base + Vector3(-slide, 0.0, 0.0)
	if _door_right:
		_door_right.position = _door_right_base + Vector3(slide, 0.0, 0.0)

	# Disable door collision once partially opened so player walks smoothly inside
	var col_disabled := _door_ratio > 0.35
	if _door_left_col:
		_set_col_disabled(_door_left_col, col_disabled)
	if _door_right_col:
		_set_col_disabled(_door_right_col, col_disabled)


func set_dam_prompt(message: String) -> void:
	if message != _dam_prompt:
		_dam_prompt = message
		_emit_prompt()


func _emit_prompt() -> void:
	if not _active_scope.is_empty():
		prompt_changed.emit(true, "E  离开目镜")
	elif not _dam_prompt.is_empty():
		prompt_changed.emit(true, _dam_prompt)
	elif not _bank_prompt.is_empty():
		prompt_changed.emit(true, _bank_prompt)
	elif not _hall_prompt.is_empty():
		prompt_changed.emit(true, _hall_prompt)
	elif not _terminal_prompt.is_empty():
		prompt_changed.emit(true, _terminal_prompt)
	elif not _depot_prompt.is_empty():
		prompt_changed.emit(true, _depot_prompt)
	elif _near_arcade:
		prompt_changed.emit(true, "E  续玩")
	elif _near_bowl:
		prompt_changed.emit(true, "E  投球")
	elif not _near_scope.is_empty():
		prompt_changed.emit(true, "E  看一眼")
	else:
		prompt_changed.emit(false, "")


func _find_anim_player(node: Node) -> AnimationPlayer:
	if node is AnimationPlayer:
		return node as AnimationPlayer
	for c in node.get_children():
		var found := _find_anim_player(c)
		if found:
			return found
	return null


func _find_collision_body(node: Node) -> CollisionObject3D:
	if node is CollisionObject3D:
		return node as CollisionObject3D
	for c in node.get_children():
		var found := _find_collision_body(c)
		if found:
			return found
	return null


func _set_col_disabled(body: CollisionObject3D, disabled: bool) -> void:
	for c in body.get_children():
		if c is CollisionShape3D:
			(c as CollisionShape3D).disabled = disabled


func _smoothstep(u: float) -> float:
	u = clampf(u, 0.0, 1.0)
	return u * u * (3.0 - 2.0 * u)


func _v3(a: Array) -> Vector3:
	return Vector3(float(a[0]), float(a[1]), float(a[2]))
