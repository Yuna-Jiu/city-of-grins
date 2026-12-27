extends Node
class_name FestaDirector

## Controls the 115s Sky Festa choreography, F2/F4/winch audio sync, and G-key director camera.

signal show_state_changed(running: bool, directed: bool)

var _manifest: Dictionary = {}
var _player: TownPlayer
var _audio: TownAudioManager

var _anim_player: AnimationPlayer
var _anim_name := ""
var _director_cam: Camera3D

var _fireworks := preload("res://scripts/festa_fireworks.gd").new()
var _confetti := preload("res://scripts/festa_confetti.gd").new()
var _duration := 115.0
var _f4_start := 39.2
var _shots: Array = []

var has_triggered := false
var is_running := false
var is_directed := false
var _show_clock := 0.0
var _f4_fired := false


func setup(manifest: Dictionary, player: TownPlayer, audio: TownAudioManager, world_root: Node3D, festa_node: Node) -> void:
	_manifest = manifest
	_player = player
	_audio = audio
	world_root.add_child(_fireworks)
	world_root.add_child(_confetti)

	var f: Dictionary = manifest["festa"]
	_duration = float(f["duration_s"])
	_f4_start = float(f["f4_start_s"])
	_shots = f["shots"].duplicate(true)
	# The main city now opens on the west slide and the new dam hoist.
	# Keep the exported cue times and the standalone study intact.
	_shots[1].merge({"from_pos": [-88, 60, -476], "to_pos": [-66, 58, -480],
		"from_look": [-78, 54, -494], "to_look": [-66, 54, -498],
		"from_lens": 26, "to_lens": 27}, true)
	_shots[2].merge({"from_pos": [-121, 20, -386], "to_pos": [-99, 26, -389],
		"from_look": [-97, 40, -427], "to_look": [-93, 45, -424],
		"from_lens": 21, "to_lens": 19}, true)
	_shots[30].merge({"from_pos": [6, 8, -430], "to_pos": [6, 5, -433],
		"from_look": [0, 40, -521], "to_look": [0, 28, -522],
		"from_lens": 16, "to_lens": 17}, true)
	_shots[4]["to_look"] = [62, 35, -337]
	_shots[8].merge({"from_pos": [-8, 35, -441], "to_pos": [-3, 24, -444],
		"from_look": [0, 54, -506], "to_look": [0, 41, -499],
		"from_lens": 22, "to_lens": 23}, true)

	# Pull the singer's close-ups downstream by the same throw as the platform.
	for index in [9, 15, 20, 28]:
		for field in ["from_pos", "to_pos", "from_look", "to_look"]:
			_shots[index][field][2] += 14.0
	_shots[15].merge({"from_lens": 24, "to_lens": 26}, true)
	_shots[16].merge({"from_pos": [-21, 18, -467], "to_pos": [-24, 20, -465]}, true)
	_shots[17].merge({"from_pos": [23, 19, -464], "to_pos": [21, 20, -468]}, true)

	_director_cam = Camera3D.new()
	_director_cam.name = "FestaDirectorCamera"
	_director_cam.fov = 55.0
	_director_cam.near = 0.12
	_director_cam.far = 1600.0
	world_root.add_child(_director_cam)

	if festa_node:
		_anim_player = _find_anim_player(festa_node)
		if _anim_player:
			var list := _anim_player.get_animation_list()
			if list.size() > 0:
				_anim_name = list[0]
				var anim := _anim_player.get_animation(_anim_name)
				if anim:
					anim.loop_mode = Animation.LOOP_NONE
				_anim_player.play(_anim_name)
				_anim_player.seek(0.0, true)
				_anim_player.stop()


func reset_show() -> void:
	has_triggered = false
	is_running = false
	is_directed = false
	_show_clock = 0.0
	_f4_fired = false
	_player.director_active = false
	_audio.stop_festa_audio()
	_fireworks.sample_time(0.0)
	_confetti.sample_time(0.0)
	if _anim_player and _anim_name != "":
		_anim_player.play(_anim_name)
		_anim_player.seek(0.0, true)
		_anim_player.stop()
	show_state_changed.emit(false, false)


func can_replay() -> bool:
	var p := _player.global_position
	return has_triggered and not is_running and not _player.flying and absf(p.y - 2.0) < 1.8 and Vector2(p.x-6.16,p.z+444.74).length() <= 6.15


func start_show(use_director_cam: bool) -> void:
	if is_running:
		if use_director_cam != is_directed:
			toggle_director_camera()
		return
	has_triggered = true
	is_running = true
	_show_clock = 0.0
	_f4_fired = false
	if _anim_player and _anim_name != "":
		_anim_player.play(_anim_name)
		_anim_player.seek(0.0, true)
	_audio.start_festa_audio()
	_set_directed(use_director_cam)


func toggle_director_camera() -> void:
	if not is_running:
		return
	_set_directed(not is_directed)


func _set_directed(enabled: bool) -> void:
	is_directed = enabled and is_running
	_player.director_active = is_directed
	if is_directed:
		Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
		_director_cam.current = true
		_update_director_camera()
	else:
		_player.set_active_camera()
	show_state_changed.emit(is_running, is_directed)


func update_festa(delta: float, active_play: bool) -> void:
	if not active_play:
		return

	# The first approach borrows the camera without moving the visitor.
	if not has_triggered and not _player.scope_active and not _player.in_lift:
		var p := _player.global_position
		if absf(p.x) <= 52.0 and p.z <= -421.0 and p.z >= -506.0 and p.y >= 0.0 and p.y < 90.0:
			start_show(true)

	if not is_running:
		return

	_show_clock += delta
	_fireworks.sample_time(_show_clock)
	_confetti.sample_time(_show_clock)
	if not _f4_fired and _show_clock >= _f4_start:
		_f4_fired = true
		_audio.start_festa_f4()

	if is_directed:
		_update_director_camera()

	if _show_clock >= _duration:
		is_running = false
		if is_directed:
			_set_directed(false)
		else:
			show_state_changed.emit(false, false)


func _update_director_camera() -> void:
	if _shots.is_empty():
		return
	var k := 0
	while k < _shots.size() - 1 and float(_shots[k + 1]["t"]) <= _show_clock:
		k += 1
	var shot: Dictionary = _shots[k]
	var t0 := float(shot["t"])
	var t1 := float(_shots[k + 1]["t"]) if k + 1 < _shots.size() else _duration
	var u := clampf((_show_clock - t0) / maxf(0.001, t1 - t0), 0.0, 1.0)
	var blend := 0.35 * u + 0.65 * (u * u * (3.0 - 2.0 * u))

	var pos := _v3(shot["from_pos"]).lerp(_v3(shot["to_pos"]), blend)
	var target := _v3(shot["from_look"]).lerp(_v3(shot["to_look"]), blend)
	var lens := lerpf(float(shot["from_lens"]), float(shot["to_lens"]), blend)

	_director_cam.global_position = pos
	if pos.distance_to(target) > 0.05:
		_director_cam.look_at(target, Vector3.UP)
	# Convert 36mm full-frame vertical focal length approx to Godot vertical FOV
	var vfov := rad_to_deg(2.0 * atan(12.0 / maxf(10.0, lens)))
	_director_cam.fov = clampf(vfov, 24.0, 88.0)


func _find_anim_player(node: Node) -> AnimationPlayer:
	if node is AnimationPlayer:
		return node as AnimationPlayer
	for c in node.get_children():
		var found := _find_anim_player(c)
		if found:
			return found
	return null


func _v3(a: Array) -> Vector3:
	return Vector3(float(a[0]), float(a[1]), float(a[2]))
