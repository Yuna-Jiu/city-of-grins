extends RefCounted

signal ride_started(driving: bool)

## Local to the three-bay station. The lap, TV and next crossing use the same
## brake times and motion curve. Recordings belong to this visit to the city.
enum Phase { IDLE, READY, RACE, FINISH, REWIND, TV, ACCEPT }
const LANES := [-3.55, 0.0, 3.55]
const COLORS := [Color("19bfac"), Color("ff593f"), Color("ffbc30")]
const START := -2.91
const LINE := 2.12
const MARK := Vector3(0, 1.63, 3.56)
const ACCEL := 2.6
const BRAKING := 0.37
const LIMIT := 2.105
const NO_BRAKE := 99.0
const CREAM := Color("fff5d5")
const GOLD := Color("ffce4a")
const RED := Color("ff4934")
const GREEN := Color("39ff93")
const NIGHT := Color("153540")
const OFF := Color("493f3d")

var station: Node3D
var player: TownPlayer
var phase := Phase.IDLE
var prompt := ""
var selected := -1
var focus := -2
var clock := 0.0
var winner := -1
var brakes: Array[float] = []
var recorded: Array[float] = []
var own := [false, false, false]
var cars: Array[Node3D] = []
var pedals: Array[Node3D] = []
var sets: Array[Node3D] = []
var screens: Array[MeshInstance3D] = []
var lamps: Array[MeshInstance3D] = []
var boards: Array[Node3D] = []
var results: Array[Label3D] = []
var routes: Array[Label3D] = []
var digits: Array[Label3D] = []
var notes: Array[Label3D] = []
var booth_tickets: Array[Node3D] = []
var colors: Array[MeshInstance3D] = []
var target: Node3D
var striker: Node3D
var button: Node3D
var kiosk: Node3D
var signal_lamp: MeshInstance3D
var ticket: Node3D
var tv_view: SubViewport
var tv_cam: Camera3D
var view: Camera3D
var font: SystemFont
var confetti: MultiMeshInstance3D
var bell: AudioStreamPlayer3D
var click: AudioStreamPlayer3D
var last_count := -1
var on_camera := false


func setup(houses: Node, body: TownPlayer) -> void:
	if not houses:
		return
	station = houses.find_child("20 · 公交总站", true, false) as Node3D
	if not station or not station.has_node("T20_Coach0"):
		station = null
		return
	player = body
	font = SystemFont.new()
	font.font_names = PackedStringArray(["Microsoft YaHei", "SimHei", "PingFang SC", "Noto Sans CJK SC"])
	font.font_weight = 800
	target = station.get_node("T20_Target")
	striker = station.get_node("T20_Striker")
	button = station.get_node("T20_Button")
	kiosk = station.get_node("T20_Kiosk")
	for moving in [target, striker, button, kiosk]:
		moving.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	_text(kiosk, "按 键 过 街", Vector3(1.052, 1.54, 3.06), .755, .146, CREAM)
	_text(kiosk, "免费车票", Vector3(1.052, .696, 3.011), .443, .108, CREAM)
	_text(kiosk, "选 手 准 备", Vector3(1.052, 1.531, 2.483), .783, .15, GOLD).rotation.y = PI
	_text(kiosk, "等待行人就位", Vector3(1.052, 1.323, 2.483), .825, .117, CREAM).rotation.y = PI
	signal_lamp = _light(kiosk, Vector3(1.052, 2.209, 3.018), .223, RED)
	_text(target, "练习靶", Vector3(0, .755, 3.619), .53, .144, NIGHT)
	ticket = _ticket(Vector3(1.052, .898, 3.047))
	bell = _sound(1046, .62, -10.0)
	click = _sound(284, .077, -13.5)
	view = Camera3D.new()
	view.name = "礼让体验"
	view.near = .056
	view.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	station.add_child(view)
	view.current = false
	for i in 3:
		_setup_lane(i)
	_make_streamers()
	reset()


func _setup_lane(i: int) -> void:
	var x: float = LANES[i]
	var car := station.get_node("T20_Coach%d" % i) as Node3D
	car.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	cars.append(car)
	pedals.append(station.get_node("T20_Pedal%d" % i))
	pedals[i].position = Vector3(x + .189, 3.505, 5.73)
	sets.append(station.get_node("T20_TV%d" % i))
	sets[i].position = Vector3(x, 4.924, 5.02)
	booth_tickets.append(_ticket(Vector3(x - .69, 4.27, 5.697)))
	var d: float = [.86, .24, .02][i]
	recorded.append((sqrt(BRAKING * BRAKING + 8.0 * (LINE - START - d) / ACCEL) - BRAKING) * .5)
	routes.append(_text(car, "", Vector3(0, 2.599, .007), 1.762, .232, CREAM))
	digits.append(_text(car, "", Vector3(0, 1.235, -.022), 1.085, .268, GOLD))
	_text(car, "0%d" % (i + 1), Vector3(0, 3.239, -.526), .73, .295, NIGHT)
	for j in 3:
		lamps.append(_light(station, Vector3(x + .298 + (j - 1) * .634, 3.955, -1.081), .212, RED))
	var board := Node3D.new()
	station.add_child(board)
	boards.append(board)
	board.position = Vector3(x, 3.955, -.851)
	_block(board, Vector3.ZERO, Vector3(2.886, .883, .071), NIGHT)
	results.append(_text(board, "", Vector3(0, .045, .048), 2.46, .401, CREAM))
	for j in 16:
		colors.append(_light(board, Vector3(-1.265 + (j % 8) * .361, .37 if j < 8 else -.37, .047), .041, GOLD))
	notes.append(_text(sets[i], "", Vector3(0, .647, .113), 1.557, .131, CREAM))
	var screen := MeshInstance3D.new()
	screen.mesh = QuadMesh.new()
	(screen.mesh as QuadMesh).size = Vector2(1.157, .651)
	screen.position = Vector3(-.075, 0, .214)
	screen.layers = 2
	screen.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	sets[i].add_child(screen)
	screens.append(screen)


func _text(parent: Node3D, line: String, pos: Vector3, w: float, h: float, color: Color) -> Label3D:
	var label := Label3D.new()
	label.font = font
	label.name = "翻牌"
	label.font_size = 88
	label.outline_size = 0
	label.modulate = color
	label.position = pos
	label.double_sided = false
	label.visibility_range_end = 45.0
	label.set_meta("line_width", w)
	label.set_meta("line_height", h)
	parent.add_child(label)
	_set_text(label, line)
	return label


func _set_text(label: Label3D, line: String) -> void:
	if label.text == line:
		return
	label.text = line
	var width := 1.0
	for row in line.split("\n"):
		width = maxf(width, font.get_string_size(row, HORIZONTAL_ALIGNMENT_LEFT, -1, 88).x)
	label.pixel_size = minf(float(label.get_meta("line_width")) / width, float(label.get_meta("line_height")) / 88.0)


func _mesh(parent: Node3D, shape: Mesh, pos: Vector3, color: Color) -> MeshInstance3D:
	var obj := MeshInstance3D.new()
	obj.mesh = shape
	obj.position = pos
	obj.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var mat := StandardMaterial3D.new()
	mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	mat.albedo_color = color
	obj.material_override = mat
	parent.add_child(obj)
	obj.visibility_range_end = 48
	return obj


func _block(parent: Node3D, pos: Vector3, size: Vector3, color: Color) -> MeshInstance3D:
	var shape := BoxMesh.new()
	shape.size = size
	return _mesh(parent, shape, pos, color)


func _light(parent: Node3D, pos: Vector3, radius: float, color: Color) -> MeshInstance3D:
	var shape := CylinderMesh.new()
	shape.top_radius = radius
	shape.bottom_radius = radius
	shape.height = .026
	shape.radial_segments = 20
	var obj := _mesh(parent, shape, pos, color)
	obj.rotation.x = PI / 2.0
	return obj


func _ticket(at: Vector3) -> Node3D:
	var paper := Node3D.new()
	station.add_child(paper)
	paper.name = "免费车票"
	paper.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	paper.position = at
	paper.set_meta("slot", at)
	_block(paper, Vector3.ZERO, Vector3(.349, .194, .006), CREAM)
	for dx in [-.151, .151]:
		_block(paper, Vector3(dx, 0, .004), Vector3(.019, .194, .005), RED)
	_text(paper, "免费公交车票", Vector3(0, .049, .006), .252, .036, NIGHT)
	_text(paper, "壹 元", Vector3(0, -.032, .006), .232, .067, Color("c6372f"))
	return paper


func _issue(paper: Node3D, t: float) -> void:
	if not paper.visible:
		paper.show()
		bell.position = paper.position
		bell.play()
	var u := smoothstep(0.0, .54, t)
	var slot: Vector3 = paper.get_meta("slot")
	paper.rotation.x = lerpf(-PI * .5, -.48, u)
	paper.position = slot + Vector3(0, -.088 * u, -.108 + .286 * u)


func _sound(hz: int, seconds: float, gain: float) -> AudioStreamPlayer3D:
	var voice := AudioStreamPlayer3D.new()
	var sound := AudioStreamWAV.new()
	sound.mix_rate = 22050
	sound.format = AudioStreamWAV.FORMAT_16_BITS
	var pcm := PackedByteArray()
	pcm.resize(int(sound.mix_rate * seconds) * 2)
	for j in range(pcm.size() / 2):
		var t := j / float(sound.mix_rate)
		var a := TAU * hz * t
		var amplitude := minf(1, t * 420.0) * exp(-6.9 * t / seconds)
		pcm.encode_s16(2 * j, int((sin(a) + .39 * sin(a * 2.01) + .16 * sin(a * 3.71)) * amplitude * 16100))
	sound.data = pcm
	voice.stream = sound
	voice.bus = "SFX"
	voice.volume_db = gain
	voice.max_distance = 13.0
	voice.unit_size = 3.0
	station.add_child(voice)
	return voice


func _make_streamers() -> void:
	confetti = MultiMeshInstance3D.new()
	confetti.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	var multi := MultiMesh.new()
	multi.transform_format = MultiMesh.TRANSFORM_3D
	multi.use_colors = true
	multi.instance_count = 70
	var strip := BoxMesh.new()
	strip.size = Vector3(.063, .156, .012)
	var mat := StandardMaterial3D.new()
	mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	mat.vertex_color_use_as_albedo = true
	strip.material = mat
	multi.mesh = strip
	for i in multi.instance_count:
		multi.set_instance_color(i, [GOLD, CREAM, RED, COLORS[0], Color("ff9b94")][i % 5])
	confetti.multimesh = multi
	confetti.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	station.add_child(confetti)


func _celebrate(t: float) -> void:
	if winner < 0:
		return
	var x: float = LANES[winner]
	for j in 16:
		colors[winner * 16 + j].visible = (j + int(t * 11)) % 4 != 0
	confetti.visible = t < 1.93
	if not confetti.visible:
		return
	for j in confetti.multimesh.instance_count:
		var u := maxf(0, t - (j % 9) * .042)
		var side := -1.0 if j % 2 else 1.0
		var p := Vector3(x + side * (1.36 - u * (1.5 + sin(j * 1.93))), 3.68 + u * (2.9 + cos(j * 2.33) - 5.05 * u), -.81 + u * (2.54 + sin(j * .78)))
		var spin := Basis.from_euler(Vector3(j * .77 + 6.2 * u, j + u * 4.7, j * .61 + u * 3.82))
		confetti.multimesh.set_instance_transform(j, Transform3D(spin, p))


func _lights(count: int) -> void:
	if count == last_count:
		return
	last_count = count
	for i in lamps.size():
		var mat := lamps[i].material_override as StandardMaterial3D
		mat.albedo_color = GREEN if count == 4 else (RED if i % 3 < count else OFF)
	(signal_lamp.material_override as StandardMaterial3D).albedo_color = GREEN if count == 4 else RED


func _locate() -> int:
	var p := station.to_local(player.global_position)
	if absf(p.x) > 6.0 or absf(p.z) > 8.5 or player.director_active:
		return -2
	if p.y < .65 and Vector2(p.x, p.z - MARK.z).length() <= 1.15 and p.z > 2.82:
		return -1
	if absf(p.y - 3.44) < .33 and p.z >= 5.28 and p.z <= 7.66:
		for i in 3:
			if absf(p.x - LANES[i]) < 1.28:
				return i
	return -2


func _take_view(at: Vector3, aim: Vector3, fov: float) -> void:
	view.position = at
	view.look_at(station.to_global(aim))
	view.fov = fov
	if not on_camera:
		on_camera = true
		player.scope_active = true
		view.make_current()


func _leave_view() -> void:
	if on_camera:
		on_camera = false
		player.scope_active = false
		player.set_active_camera()


func _retract(amount: float) -> void:
	kiosk.position.y = -2.59 * amount
	button.position.y = kiosk.position.y


func reset() -> void:
	if not station:
		return
	_leave_view()
	phase = Phase.IDLE
	clock = 0.0
	winner = -1
	focus = -2
	selected = -1
	prompt = ""
	_lights(1)
	confetti.hide()
	ticket.hide()
	target.hide()
	striker.hide()
	button.position.z = 0
	_retract(0.0)
	bell.stop()
	click.stop()
	if tv_view:
		tv_view.render_target_update_mode = SubViewport.UPDATE_DISABLED
	for i in 3:
		cars[i].position = Vector3(LANES[i], 0, START)
		pedals[i].rotation.x = 0.0
		boards[i].hide()
		sets[i].hide()
		booth_tickets[i].hide()
		_set_text(routes[i], "文明礼让  ·  示范车")
		_set_text(digits[i], "等候行人")
		digits[i].rotation.x = 0
		routes[i].rotation.x = 0
		for j in 16:
			colors[i * 16 + j].hide()


func _start(which: int) -> void:
	selected = which
	brakes = recorded.duplicate()
	phase = Phase.READY
	clock = 0
	winner = -1
	if selected >= 0:
		brakes[selected] = NO_BRAKE
		target.show()
		striker.show()
	for i in 3:
		if selected == i:
			_set_text(routes[i], "您 正 在 驾 驶")
		elif own[i]:
			_set_text(routes[i], "本次礼让由您本人提供")
		_set_text(digits[i], "准 备")
	click.position = Vector3(1.052, 1.203, 3.13) if selected < 0 else Vector3(LANES[selected], 4.33, 5.7)
	click.play()
	_ready_view(0)


func _ready_view(t: float) -> void:
	if selected < 0:
		var step := smoothstep(.16, 1.09, t)
		_take_view(MARK + Vector3(-.178, .01, .655) * (1.0 - step),
			Vector3(.916, 1.472, 2.981).lerp(Vector3(.22, 1.938, -.96), step), 70.0)
		button.position.z = -.066 * (1.0 - smoothstep(.31, .55, t))
		return
	var x: float = LANES[selected]
	var u := smoothstep(0, .69, t)
	var push := smoothstep(.62, .92, t) * (1.0 - smoothstep(1.14, 1.36, t))
	target.position.y = -1.79 * (1 - u)
	striker.position = Vector3(0, target.position.y, -.142 * push)
	button.position.z = -.066 * push
	# An insert shows the target pressing the very same street button.
	if t < 1.38:
		_take_view(Vector3(-.28, 1.93, 5.01), Vector3(.48, 1.286, 3.38), 66.0)
	else:
		_take_view(Vector3(x, 5.28, 6.307), Vector3(x * .76, 2.12, -.36), 69.0)


func trigger() -> bool:
	if not station:
		return false
	if phase == Phase.IDLE:
		var f := _locate()
		if f == -2:
			return false
		_start(f)
		ride_started.emit(f >= 0)
	elif phase == Phase.RACE and selected >= 0 and brakes[selected] == NO_BRAKE:
		brakes[selected] = clock
		click.play()
	elif (phase == Phase.ACCEPT and clock >= 4.33) or (phase == Phase.FINISH and selected < 0 and clock >= 3.1):
		reset()
	return true


func _position_at(t: float, brake: float) -> float:
	# Constant acceleration followed by a short linear deceleration. A physical
	# end stop catches a missed brake beyond the white line.
	var u := minf(t, brake)
	var v := clampf(t - brake, 0.0, BRAKING)
	return minf(LINE + .425, START + ACCEL * (.5 * u * u + u * v * (1.0 - .5 * v / BRAKING)))


func _score(i: int) -> String:
	if brakes[i] == NO_BRAKE:
		return "未刹车 · 越线"
	var distance := (LINE - _position_at(LIMIT + BRAKING, brakes[i])) * 100
	if distance < -.0001:
		return "越 线"
	return ("%.1f 厘米" if own[i] or selected == i else "%.0f 厘米") % absf(distance)


func _drive(t: float) -> void:
	for i in 3:
		var b := brakes[i]
		cars[i].position.z = _position_at(t, b)
		pedals[i].rotation.x = -.56 * smoothstep(b, b + .08, t)
		var mark := minf(b + BRAKING, LIMIT)
		if t >= mark:
			_set_text(digits[i], _score(i))
			digits[i].rotation.x = 1.51 * (1.0 - smoothstep(mark, mark + .18, t))
		elif t >= b:
			_set_text(digits[i], "刹 车")
		else:
			_set_text(digits[i], "行 驶 中")


func _finish() -> void:
	phase = Phase.FINISH
	clock = 0
	if selected >= 0:
		own[selected] = true
		recorded[selected] = brakes[selected]
	var nearest := -INF
	for i in 3:
		var z := cars[i].position.z
		if z <= LINE + .000001 and z > nearest:
			winner = i
			nearest = z
		boards[i].show()
		_set_text(results[i], "%02d   " % (i + 1) + _score(i))
		results[i].modulate = CREAM if z <= LINE else RED
		digits[i].rotation.x = 0.0
	if winner >= 0:
		results[winner].modulate = GOLD
		_set_text(routes[winner], "本 轮 冠 军")
		_set_text(results[winner], "冠军  " + _score(winner))
	click.position = Vector3(0, 3.954, -.99)
	click.play()


func _prepare_tv() -> void:
	if not tv_view:
		tv_view = SubViewport.new()
		tv_view.name = "礼让效果体验"
		tv_view.size = Vector2i(672, 378)
		tv_view.render_target_update_mode = SubViewport.UPDATE_DISABLED
		tv_view.world_3d = station.get_world_3d()
		station.add_child(tv_view)
		tv_cam = Camera3D.new()
		tv_cam.near = .05
		tv_cam.far = 38.0
		tv_cam.fov = 68
		tv_cam.set_cull_mask_value(2, false)
		tv_cam.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
		tv_view.add_child(tv_cam)
		tv_cam.current = true
		var mat := StandardMaterial3D.new()
		mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		mat.albedo_texture = tv_view.get_texture()
		for screen in screens:
			screen.material_override = mat
	sets[selected].show()
	_set_text(notes[selected], "礼让效果体验  ·  行人视角")
	tv_view.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	for i in 3:
		boards[i].hide()
		_set_text(routes[i], "本次礼让由您本人提供" if own[i] else "文明礼让  ·  示范车")
		_set_text(digits[i], "准 备")
	_lights(3)
	target.hide()
	striker.hide()
	confetti.hide()
	phase = Phase.REWIND
	clock = 0.0


func _tv_pose(t: float) -> void:
	var x: float = LANES[selected]
	var u := smoothstep(0, .72, t)
	sets[selected].position = Vector3(x, lerpf(3.61, 5.056, u), 5.02)
	sets[selected].scale.y = maxf(.001, u)
	_take_view(Vector3(x, 5.28, 6.307).lerp(Vector3(x, 5.17, 6.578), u),
		Vector3(x * .76, 2.12, -.36).lerp(Vector3(x, 5.222, 5.02), u), lerpf(69, 59, u))
	# Use the marked spot as the lens. Turn to follow either outside lane.
	tv_cam.global_position = station.to_global(MARK)
	tv_cam.look_at(station.to_global(Vector3(x, 1.79, cars[selected].position.z)))


func _run(delta: float) -> void:
	clock += delta
	var t := clock
	match phase:
		Phase.READY:
			var delay := 1.43 if selected >= 0 else .32
			_ready_view(t)
			var count := clampi(int((t - delay) / .355) + 1, 0, 3)
			if t >= delay and count != last_count:
				click.play()
			_lights(count if t >= delay else 0)
			for i in 3:
				routes[i].rotation.x = 1.43 * (1.0 - smoothstep(0, .33, t))
			if t >= delay + 1.08:
				_lights(4)
				phase = Phase.RACE
				clock = 0
		Phase.RACE:
			_retract(smoothstep(.17, .76, t))
			_drive(t)
			if t >= LIMIT + BRAKING:
				_finish()
		Phase.FINISH:
			_celebrate(t)
			for board in boards:
				board.scale.y = maxf(.01, smoothstep(0, .19, t))
			if selected < 0:
				var pull := smoothstep(.13, 1.04, t)
				var look_down := smoothstep(2.11, 2.91, t)
				_retract(1.0 - smoothstep(1.94, 2.57, t))
				if t < 4.25:
					var eye := MARK.lerp(Vector3(0, 2.98, 5.012), pull)
					var aim := Vector3(.22, 1.938, -.96).lerp(Vector3(0, 1.946, 1.53), pull)
					_take_view(eye.lerp(Vector3(.461, 1.535, 4.32), look_down),
						aim.lerp(Vector3(1.052, 1.014, 3.118), look_down), lerpf(70, 84, pull) - 26.0 * look_down)
				else:
					_leave_view()
				if t >= 2.59:
					_issue(ticket, t - 2.59)
				if t >= 6.4:
					phase = Phase.REWIND
					clock = 0.0
			elif t > 1.48:
				_prepare_tv()
		Phase.REWIND:
			var u := smoothstep(0, .82, t)
			for i in 3:
				cars[i].position.z = lerpf(_position_at(LIMIT + BRAKING, brakes[i]), START, u)
				pedals[i].rotation.x = lerpf(pedals[i].rotation.x, 0.0, u)
			if selected >= 0:
				_tv_pose(t)
			if t > .85:
				if selected < 0:
					reset()
				else:
					phase = Phase.TV
					clock = 0
		Phase.TV:
			if t >= .36:
				_lights(4)
				_drive(t - .36)
			_tv_pose(1)
			if t > LIMIT + BRAKING + .94:
				tv_view.render_target_update_mode = SubViewport.UPDATE_DISABLED
				phase = Phase.ACCEPT
				clock = 0
				click.position = sets[selected].position
				click.play()
		Phase.ACCEPT:
			var label := notes[selected]
			label.rotation.x = PI * .49 * (1 - smoothstep(0, .22, t))
			if t < .78:
				_set_text(label, "您的驾驶记录已被本站录用")
			else:
				if not label.text.contains("\n"):
					click.play()
				label.rotation.x = PI * .49 * (1 - smoothstep(.78, .97, t))
				_set_text(label, "您的驾驶记录已被本站录用\n下次过街时，您将享受到自己的礼让服务。")
			var x: float = LANES[selected]
			var glance := smoothstep(3.52, 4.31, t)
			_take_view(Vector3(x, 5.17, 6.578).lerp(Vector3(x - .41, 4.886, 6.523), glance),
				Vector3(x, 5.222, 5.02).lerp(Vector3(x - .67, 4.338, 5.696), glance), 59.0)
			if t >= 3.89:
				_issue(booth_tickets[selected], t - 3.89)
			if t > 6.0:
				reset()


func tick(delta: float) -> String:
	if not station:
		return ""
	if phase != Phase.IDLE:
		_run(delta)
	prompt = ""
	match phase:
		Phase.IDLE:
			focus = _locate()
			if focus == -1:
				prompt = "E  过街领票"
			elif focus >= 0:
				prompt = "E  投币驾驶  5元"
		Phase.READY:
			if selected >= 0:
				prompt = "绿灯后按 E 刹车"
		Phase.RACE:
			if selected >= 0 and brakes[selected] == NO_BRAKE and cars[selected].position.z < LINE:
				prompt = "E  刹车"
		Phase.FINISH:
			if selected >= 0:
				prompt = "%02d 车  %s" % [selected + 1, _score(selected)]
			elif clock >= 3.1 and on_camera:
				prompt = "E  领票离开"
		Phase.ACCEPT:
			if clock >= 4.33:
				prompt = "E  领票离座"
	return prompt
