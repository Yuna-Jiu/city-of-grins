extends Node
class_name TownAudioManager

## Manages localized town audio with Godot 4 native audio buses + low-pass occlusion filters.

var muted := false
var _streams: Dictionary = {}

var _amb_breeze: AudioStreamPlayer
var _amb_current: AudioStreamPlayer
var _amb_quay: AudioStreamPlayer
var _amb_deck: AudioStreamPlayer
var _amb_cloth: AudioStreamPlayer
var _amb_cleaner: AudioStreamPlayer

var _pool_f1: AudioStreamPlayer
var _festa_f2: AudioStreamPlayer
var _festa_f4: AudioStreamPlayer
var _festa_winch: AudioStreamPlayer
var _avenue_bgm: AudioStreamPlayer
var _avenue_playlist: Array[AudioStream] = []
var _avenue_idx := -1
var _avenue_level := 0.0
var _avenue_pos := 0.0
var _avenue_wait := 1.5
const AVENUE_BASE_DB := -17.5

var _sfx_greet: AudioStreamPlayer
var _sfx_door: AudioStreamPlayer
var _sfx_foot: AudioStreamPlayer
var _sfx_bowl_ball: AudioStreamPlayer3D
var _sfx_bowl_stones: AudioStreamPlayer3D
var _gull_voices: Array[AudioStreamPlayer3D] = []
var _gull_streams: Array[AudioStream] = []
var _gull_next := 36.0
var _gull_last_clip := -1

var _spatial_loops: Dictionary = {}

var _venue_music := preload("res://scripts/venue_music.gd").new()
var _manifest: Dictionary = {}
var _pool_center := Vector3.ZERO
var _pool_door := Vector3.ZERO
var _festa_center := Vector3.ZERO
var _greet_elapsed := 99.0
var _f1_clock := 0.0
var _f1_period := 300.0
var _f1_length := 90.0
var _f1_started_cycle := -1
var _foot_parity := 0

var _bus_pool_idx := -1
var _bus_festa_idx := -1

# Overhead outer-bay gull emitters (y = 21-24m so calls come naturally from the
# open sky above the coast & outer avenues, never from ground bushes or the center).
const GULL_POINTS := [
	Vector3(-92.0, 21.0, -155.0),
	Vector3(-52.0, 22.0, -238.0),
	Vector3(8.0, 24.0, -162.0),
	Vector3(86.0, 21.0, -172.0),
	Vector3(64.0, 22.0, -248.0),
]


func setup(manifest: Dictionary, world_root: Node3D) -> void:
	_manifest = manifest
	_pool_center = _v3(manifest["pool"]["center"])
	_pool_door = _v3(manifest["pool"]["door_center"])
	_festa_center = _v3(manifest["festa"]["trigger_center"])
	_f1_length = float(manifest["pool"]["song_length"])
	_f1_period = _f1_length + float(manifest["pool"]["song_quiet"])
	_f1_clock = float(manifest["pool"]["song_offset"])

	_bus_pool_idx = AudioServer.get_bus_index("PoolPA")
	_bus_festa_idx = AudioServer.get_bus_index("Festa")

	var files := {
		"greet": "res://assets/audio/greet.mp3",
		"open": "res://assets/audio/open.mp3",
		"close": "res://assets/audio/close.mp3",
		"foot0": "res://assets/audio/foot0.mp3",
		"foot1": "res://assets/audio/foot1.mp3",
		"foot2": "res://assets/audio/foot2.mp3",
		"foot3": "res://assets/audio/foot3.mp3",
		"breeze": "res://assets/audio/breeze.mp3",
		"current": "res://assets/audio/current.mp3",
		"quay": "res://assets/audio/quay.mp3",
		"cloth": "res://assets/audio/cloth.mp3",
		"deck": "res://assets/audio/deck.mp3",
		"cleaner": "res://assets/audio/cleaner.mp3",
		"f1": "res://assets/audio/f1.mp3",
		"f2": "res://assets/audio/f2.mp3",
		"f4": "res://assets/audio/f4.ogg",
		"winch": "res://assets/audio/winch.mp3",
		"trolley": "res://assets/audio/trolley.ogg",
		"tumble0": "res://assets/audio/tumble0.ogg",
		"tumble1": "res://assets/audio/tumble1.ogg",
		"returnball": "res://assets/audio/returnball.ogg",
		"everball": "res://assets/audio/everball.ogg",
		"stones": "res://assets/audio/stones.ogg",
		"reel": "res://assets/audio/reel.ogg",
		"gull0": "res://assets/audio/gull_call_01.mp3",
		"gull1": "res://assets/audio/gull_call_02.mp3",
		"gull2": "res://assets/audio/gull_call_03.mp3",
		"avenue0": "res://assets/audio/avenue_stroll.ogg",
		"avenue1": "res://assets/audio/avenue_sunlit.ogg",
		"avenue2": "res://assets/audio/avenue_promenade.ogg",
	}

	for key in files:
		var path: String = files[key]
		if ResourceLoader.exists(path):
			var st := load(path) as AudioStream
			if st:
				_streams[key] = st

	_amb_breeze = _make_loop_2d("breeze", "Ambient", -10.0)
	_amb_current = _make_loop_2d("current", "Ambient", -30.0)
	_amb_quay = _make_loop_2d("quay", "Ambient", -30.0)
	_amb_cloth = _make_loop_2d("cloth", "Ambient", -40.0)
	_amb_deck = _make_loop_2d("deck", "Ambient", -50.0)
	_amb_cleaner = _make_loop_2d("cleaner", "Ambient", -50.0)

	_pool_f1 = _make_2d("f1", "PoolPA", -40.0)
	_festa_f2 = _make_2d("f2", "Festa", -3.0)
	_festa_f4 = _make_2d("f4", "Festa", -1.0)
	_festa_winch = _make_2d("winch", "Festa", -3.0)
	_avenue_playlist.clear()
	for key in ["avenue0", "avenue1", "avenue2"]:
		if _streams.has(key):
			var st: AudioStream = _streams[key]
			if st is AudioStreamOggVorbis:
				(st as AudioStreamOggVorbis).loop = false
			_avenue_playlist.append(st)
	_avenue_bgm = AudioStreamPlayer.new()
	_avenue_bgm.name = "AvenueBroadcastBGM"
	_avenue_bgm.bus = "Ambient"
	_avenue_bgm.volume_db = -80.0
	add_child(_avenue_bgm)
	if not _avenue_playlist.is_empty():
		_avenue_idx = randi_range(0, _avenue_playlist.size() - 1)
		_avenue_bgm.stream = _avenue_playlist[_avenue_idx]
	_avenue_bgm.finished.connect(_on_avenue_finished)
	print("[CITY] Avenue BGM playlist loaded: %d tracks" % _avenue_playlist.size())

	_sfx_greet = _make_2d("greet", "SFX", -5.0)
	_sfx_door = _make_2d("open", "SFX", -4.0)
	_sfx_foot = _make_2d("foot0", "SFX", -10.0)

	_venue_music.setup(self)
	_bind_machines(world_root)

	# On-demand 3D bowl audio (idle = stopped, zero cost)
	var bowl_pos := _v3(manifest["bowl"]["launch"])
	_sfx_bowl_ball = _make_3d_oneshot(world_root, "everball", bowl_pos + Vector3(8.0, 0.0, 0.0), 38.0, -3.0)
	_sfx_bowl_stones = _make_3d_oneshot(world_root, "stones", bowl_pos + Vector3(22.0, 0.0, 0.0), 45.0, -1.5)
	for key in ["gull0", "gull1", "gull2"]:
		if _streams.has(key):
			_gull_streams.append(_streams[key])
	if not _gull_streams.is_empty():
		_gull_next = randf_range(28.0, 68.0)
		for i in GULL_POINTS.size():
			var gull := AudioStreamPlayer3D.new()
			gull.name = "OuterCoastGull%d" % i
			gull.bus = "Ambient"
			gull.position = GULL_POINTS[i]
			gull.unit_size = 24.0
			gull.max_distance = 108.0
			gull.volume_db = -11.5
			world_root.add_child(gull)
			_gull_voices.append(gull)
	print("[CITY] Outer-coast gull takes loaded: %d" % _gull_streams.size())


func start_ambience() -> void:
	for p in [_amb_breeze, _amb_current, _amb_quay, _amb_cloth, _amb_deck, _amb_cleaner]:
		if p and p.stream and not p.playing:
			p.play()
	for pair in _spatial_loops.values():
		var voice: AudioStreamPlayer3D = pair[0]
		var clock: AnimationPlayer = pair[1]
		if not voice.playing:
			voice.play(clock.current_animation_position * voice.pitch_scale)


func set_muted(value: bool) -> void:
	muted = value
	AudioServer.set_bus_mute(0, muted)


func play_footstep(in_pool: bool, crouching: bool) -> void:
	_foot_parity = 1 - _foot_parity
	var key := "foot%d" % (_foot_parity + (2 if in_pool else 0))
	if not _streams.has(key):
		return
	_sfx_foot.stream = _streams[key]
	var base_db := -9.0 if in_pool else -7.5
	if crouching:
		base_db -= 4.5
	_sfx_foot.volume_db = base_db
	_sfx_foot.pitch_scale = randf_range(0.95, 1.05)
	_sfx_foot.play()


func play_door_sfx(opening: bool) -> void:
	var key := "open" if opening else "close"
	if _streams.has(key):
		_sfx_door.stream = _streams[key]
		_sfx_door.play()


func play_welcome() -> void:
	if _streams.has("greet"):
		_greet_elapsed = 0.0
		_sfx_greet.stream = _streams["greet"]
		_sfx_greet.play()


func trigger_bowl_audio() -> void:
	if _sfx_bowl_ball and _sfx_bowl_ball.stream:
		_sfx_bowl_ball.play()
	if _sfx_bowl_stones and _sfx_bowl_stones.stream:
		_sfx_bowl_stones.play()


func stop_bowl_audio() -> void:
	if _sfx_bowl_ball:
		_sfx_bowl_ball.stop()
	if _sfx_bowl_stones:
		_sfx_bowl_stones.stop()


func start_festa_audio() -> void:
	_venue_music.suspend()
	_pause_avenue_bgm()
	stop_festa_audio()
	if _festa_f2 and _festa_f2.stream:
		_festa_f2.play()
	if _festa_winch and _festa_winch.stream:
		_festa_winch.play()


func start_festa_f4() -> void:
	if _festa_f4 and _festa_f4.stream and not _festa_f4.playing:
		_festa_f4.play()


func stop_festa_audio() -> void:
	for p in [_festa_f2, _festa_f4, _festa_winch]:
		if p:
			p.stop()


func update_mix(delta: float, listener_pos: Vector3, door_open_ratio: float, in_pool: bool, festa_active: bool, director_cam: bool, outdoor_gain := 1.0, in_city := true, playing_game := false, core_quiet := false) -> void:
	_greet_elapsed += delta
	_f1_clock += delta
	_venue_music.update_mix(delta, listener_pos, in_city and not in_pool and not festa_active, playing_game, _greet_elapsed < 6.4)
	_update_gulls(delta, listener_pos, core_quiet or not in_city or muted or festa_active or director_cam or in_pool)

	# Schedule independent pool radio F1 cycle
	var cycle := int(floor(_f1_clock / _f1_period))
	var phase := fposmod(_f1_clock, _f1_period)
	if cycle != _f1_started_cycle and phase < _f1_length and _pool_f1 and _pool_f1.stream:
		_f1_started_cycle = cycle
		_pool_f1.play(phase)

	# Pool PA low-pass + distance leak through closed glass (~12m outside)
	var dist_door := listener_pos.distance_to(_pool_door)
	var near := clampf(1.0 - (dist_door - 3.0) / 10.0, 0.0, 1.0)
	var hall := 1.0 if in_pool else 0.0
	var aperture := door_open_ratio * near
	var clear := clampf(hall + (1.0 - hall) * aperture, 0.0, 1.0)
	var glass_leak := (1.0 - hall) * (1.0 - door_open_ratio) * near * 0.14
	var duck := 1.0
	if _greet_elapsed < 6.4:
		duck = 0.24

	var f1_gain := clampf((0.88 * hall + 0.50 * (1.0 - hall) * aperture + glass_leak) * duck, 0.0001, 1.0)
	if _pool_f1:
		_pool_f1.volume_db = linear_to_db(f1_gain)
	var pool_audible := f1_gain if (_pool_f1 and _pool_f1.playing) else 0.0
	_update_avenue_bgm(
		delta,
		listener_pos,
		in_city and not in_pool and not festa_active and not core_quiet and not director_cam,
		outdoor_gain,
		playing_game,
		_greet_elapsed < 6.4,
		pool_audible
	)
	if _bus_pool_idx >= 0:
		var lpf := AudioServer.get_bus_effect(_bus_pool_idx, 0) as AudioEffectLowPassFilter
		if lpf:
			lpf.cutoff_hz = lerpf(810.0, 13000.0, clear)

	# Interior pool ambience & cleaner robot
	var outside := clampf(1.0 - hall + 0.24 * aperture * hall, 0.0, 1.0)
	_set_gain(_amb_deck, clampf(0.85 * hall + 0.20 * aperture * (1.0 - hall), 0.0001, 1.0))
	_set_gain(_amb_cleaner, clampf((0.75 * hall + 0.25 * aperture * (1.0 - hall)) * clampf(4.0 / maxf(dist_door, 1.5), 0.1, 1.0), 0.0001, 1.0))

	# River & bay ambience based on distance to Y-shaped canals / coastline
	var sea_dist := maxf(0.0, -listener_pos.z - 165.0)
	var canal_dist := minf(absf(listener_pos.x + 28.0), absf(listener_pos.x - 28.0))
	if -listener_pos.z > 460.0:
		canal_dist = absf(listener_pos.x)
	var shore_dist := minf(sea_dist, canal_dist)
	var wet := outside * clampf(1.0 - (shore_dist - 4.0) / 24.0, 0.0, 1.0)
	var room_scale := 0.42 if (festa_active and director_cam) else outdoor_gain

	_set_gain(_amb_breeze, clampf((0.55 - 0.22 * wet) * outside * room_scale, 0.0001, 1.0))
	_set_gain(_amb_current, clampf(0.55 * wet * room_scale, 0.0001, 1.0))
	_set_gain(_amb_quay, clampf(0.55 * clampf(1.0 - sea_dist / 35.0, 0.0, 1.0) * outside * room_scale, 0.0001, 1.0))
	# The low pennants sag between the two double banners along the quay.
	var bank_flags := Geometry3D.get_closest_point_to_segment(listener_pos,
		Vector3(-33.4, 6.18, -188.5), Vector3(-37.1, 6.18, -227.6))
	var cloth_gain := 0.40 * (1.0 - smoothstep(3.5, 11.5, listener_pos.distance_to(bank_flags)))
	var pool_gain := 0.32 * clampf(1.0 - dist_door / 35.0, 0.0, 1.0)
	_set_gain(_amb_cloth, outside * maxf(pool_gain, cloth_gain))

	# Sky Festa distance attenuation & filter
	if festa_active:
		var range_f := listener_pos.distance_to(_festa_center)
		var f_gain := 1.0 if director_cam else clampf(1.0 / (1.0 + pow(range_f / 118.0, 2.0)), 0.02, 1.0)
		var wall_att := (1.0 - 0.85 * hall) * (1.0 if director_cam else outdoor_gain)
		if _bus_festa_idx >= 0:
			AudioServer.set_bus_volume_db(_bus_festa_idx, linear_to_db(maxf(0.001, f_gain * wall_att)))
			var flpf := AudioServer.get_bus_effect(_bus_festa_idx, 0) as AudioEffectLowPassFilter
			if flpf:
				flpf.cutoff_hz = 20500.0 if director_cam else clampf(780.0 + 18000.0 * wall_att / (1.0 + pow(range_f / 90.0, 2.0)), 750.0, 20500.0)


func _on_avenue_finished() -> void:
	_avenue_pos = 0.0
	_avenue_level = 0.0
	_avenue_wait = randf_range(20.0, 30.0)
	var count := _avenue_playlist.size()
	if count > 1:
		_avenue_idx = (_avenue_idx + randi_range(1, count - 1)) % count
		_avenue_bgm.stream = _avenue_playlist[_avenue_idx]
	elif count == 1:
		_avenue_idx = 0
		_avenue_bgm.stream = _avenue_playlist[0]


func _pause_avenue_bgm() -> void:
	if _avenue_bgm and _avenue_bgm.playing:
		_avenue_pos = _avenue_bgm.get_playback_position()
		_avenue_bgm.stop()
	_avenue_level = 0.0


func _update_avenue_bgm(delta: float, listener_pos: Vector3, enabled: bool, outdoor_gain: float, playing_game: bool, welcome: bool, pool_audible: float) -> void:
	if not _avenue_bgm or not _avenue_bgm.stream:
		return
	var n := -listener_pos.z
	var y := listener_pos.y
	# Pure sea waves & gulls on the outer pier tip; smoothly enters as you step onto the quay & avenues.
	var zone_gain := smoothstep(162.0, 188.0, n)
	# Naturally steps down ~2.6 dB in the central district waterfront so the 5 venues & dam feel spacious.
	var central_gain := lerpf(1.0, 0.74, smoothstep(455.0, 505.0, n))
	# Softens gently when flying high above rooftops so flight feels airy.
	var alt_gain := lerpf(1.0, 0.22, smoothstep(14.0, 36.0, y))
	# Yield cleanly to all 5 indoor venues (F3/F5/F6/F8/F9), coastal F2, pool PA F1, cabinets, and welcome voice.
	var venue_lvl: float = _venue_music.max_active_level()
	var venue_duck := 1.0 - smoothstep(0.04, 0.48, venue_lvl)
	var pool_duck := 1.0 - clampf(pool_audible * 1.8, 0.0, 1.0)
	var soft_duck := 0.28 if (playing_game or welcome) else 1.0
	var target := (zone_gain * central_gain * alt_gain * clampf(outdoor_gain, 0.0, 1.0) * venue_duck * pool_duck * soft_duck) if enabled else 0.0

	if _avenue_wait > 0.0:
		if target > 0.05:
			_avenue_wait = maxf(0.0, _avenue_wait - delta)
		target = 0.0

	if target <= 0.002 and _avenue_level <= 0.002:
		if _avenue_bgm.playing:
			_pause_avenue_bgm()
		return

	var rate := 3.8 if target < _avenue_level else 1.4
	_avenue_level = lerpf(_avenue_level, target, 1.0 - exp(-rate * delta))
	if target <= 0.002 and _avenue_level < 0.003:
		_pause_avenue_bgm()
		return

	if not _avenue_bgm.playing and target > 0.005:
		_avenue_bgm.volume_db = -80.0
		_avenue_bgm.play(_avenue_pos)
	if _avenue_bgm.playing:
		_avenue_bgm.volume_db = maxf(-80.0, AVENUE_BASE_DB + linear_to_db(maxf(0.00001, _avenue_level)))


func _set_gain(player: AudioStreamPlayer, g: float) -> void:
	if player:
		player.volume_db = linear_to_db(maxf(0.0001, g))


func _make_2d(key: String, bus_name: String, vol_db: float) -> AudioStreamPlayer:
	var p := AudioStreamPlayer.new()
	p.bus = bus_name
	p.volume_db = vol_db
	if _streams.has(key):
		p.stream = _streams[key]
	add_child(p)
	return p


func _make_loop_2d(key: String, bus_name: String, vol_db: float) -> AudioStreamPlayer:
	var p := _make_2d(key, bus_name, vol_db)
	_enable_loop(p.stream)
	return p


# Bind each voice to the mesh and the independent clock that moves it.
const MACHINES := {
	"转向架与水平托盘座": ["trolley", 3.85, 24.0, -3.0],
	"橘子汽水纹的保龄球": ["returnball", 6.1, 26.0, -3.5],
	"滚筒 1 • 有孔转笼": ["tumble0", 5.24, 19.0, -5.0],
	"滚筒 2 • 有孔转笼": ["tumble1", 5.24, 19.0, -5.5],
	"放映机 · 供片盘": ["reel", 3.95, 16.0, -10.5]
}


func _bind_machines(world: Node3D) -> void:
	for node in world.find_children("Loop_*", "AnimationPlayer", true, false):
		var clock := node as AnimationPlayer
		var animation := clock.get_animation(&"run")
		var base := clock.get_node(clock.root_node)
		if not animation or animation.length <= 0.0:
			continue
		for i in animation.get_track_count():
			var path := String(animation.track_get_path(i)).get_slice(":", 0)
			var anchor := base.get_node_or_null(NodePath(path)) as Node3D
			if not anchor:
				continue
			for marker: String in MACHINES:
				if not String(anchor.name).contains(marker):
					continue
				var config: Array = MACHINES[marker]
				var key: String = config[0]
				if not _streams.has(key) or _spatial_loops.has(key):
					continue
				var voice := AudioStreamPlayer3D.new()
				voice.name = "Loop3D_" + key
				voice.stream = _streams[key]
				_enable_loop(voice.stream)
				voice.bus = "Quay"
				voice.unit_size = config[1]
				voice.max_distance = config[2]
				voice.volume_db = config[3]
				# The GLB clip ends on a film frame, the Ogg ends on a sample.
				voice.pitch_scale = voice.stream.get_length() / animation.length
				anchor.add_child(voice)
				_spatial_loops[key] = [voice, clock]
	print("[CITY] Mechanical voices attached: ", _spatial_loops.keys())


func _make_3d_oneshot(parent: Node3D, key: String, pos: Vector3, max_dist: float, vol_db: float) -> AudioStreamPlayer3D:
	var p := AudioStreamPlayer3D.new()
	p.name = "OneShot3D_" + key
	if _streams.has(key):
		p.stream = _streams[key]
	p.bus = "SFX"
	p.volume_db = vol_db
	p.unit_size = 9.0
	p.max_distance = max_dist
	p.position = pos
	parent.add_child(p)
	return p


func _update_gulls(delta: float, listener_pos: Vector3, blocked: bool) -> void:
	if _gull_voices.is_empty() or _gull_streams.is_empty():
		return
	# Strictly limited to the outer coastal & riverside belt; silenced well before
	# the central district, Sky Festa zone, dam, towers, or map overlay.
	var outer_band := listener_pos.z > -375.0
	if blocked or not outer_band:
		for voice in _gull_voices:
			if voice.playing:
				voice.stop()
		_gull_next = maxf(_gull_next, 18.0)
		return
	for voice in _gull_voices:
		if voice.playing:
			return
	_gull_next = maxf(0.0, _gull_next - delta)
	if _gull_next > 0.0:
		return
	var nearby: Array[int] = []
	for i in _gull_voices.size():
		if listener_pos.distance_to(_gull_voices[i].global_position) <= 98.0:
			nearby.append(i)
	if nearby.is_empty():
		_gull_next = 12.0
		return
	var source_index: int = nearby[randi_range(0, nearby.size() - 1)]
	var clip_index := randi_range(0, _gull_streams.size() - 1)
	if _gull_streams.size() > 1 and clip_index == _gull_last_clip:
		clip_index = (clip_index + randi_range(1, _gull_streams.size() - 1)) % _gull_streams.size()
	_gull_last_clip = clip_index
	var voice := _gull_voices[source_index]
	voice.stream = _gull_streams[clip_index]
	voice.pitch_scale = randf_range(.96, 1.04)
	voice.volume_db = randf_range(-13.5, -10.5)
	voice.play()
	_gull_next = randf_range(28.0, 68.0)


func _enable_loop(stream: AudioStream) -> void:
	if stream is AudioStreamMP3:
		(stream as AudioStreamMP3).loop = true
	elif stream is AudioStreamOggVorbis:
		(stream as AudioStreamOggVorbis).loop = true


func _v3(a: Array) -> Vector3:
	return Vector3(float(a[0]), float(a[1]), float(a[2]))
