extends RefCounted

signal packet_issued
signal book_requested

## All fittings are in the same coordinates as the shell, including the two
## sides of the counselling-room window. The club has no playable controls.
const INSERT := preload("res://assets/zones/zone_banks.glb")
const LIGHT := preload("res://assets/zones/banks_light.png")
const SURFACE := preload("res://shaders/banks.gdshader")
const FINISH := ["Enamel", "Metal", "Shell", "Floor", "Bulbs"]

var _player: TownPlayer
var _rooms: Array[Node3D] = []
var _radii: Array[float] = []
var _parts := {}
var _coatings := {}
var _stations: Array[MeshInstance3D] = []
var _focus: MeshInstance3D
var _packet_time := -1.0
var _packet_taken := false
var _pickup_time := -1.0
var _motor := AudioStreamPlayer3D.new()
var _pickup_sfx := AudioStreamPlayer3D.new()
var _lines: Array[BookLine] = []
var _run: MarbleRun


class BookLine:
	var curve := Curve3D.new()
	var book: Node3D
	var key: Node3D
	var flap: Node3D
	var elapsed := -1.0
	var duration: float

	func _init(index: int, pieces: Dictionary) -> void:
		var suffix := str(index)
		var rail: Node3D = pieces["BookLine" + suffix]
		var path: Array = rail.get_meta("extras").points
		curve.bake_interval = 0.035
		for j in range(0, path.size(), 3):
			curve.add_point(Vector3(path[j], path[j + 1], path[j + 2]))
		book = pieces["Volume" + suffix]
		key = pieces["ReadKey" + suffix]
		flap = pieces["ReturnFlap" + suffix]
		duration = curve.get_baked_length() / 2.96

	func set_travel(t: float) -> void:
		# The orientation uses the same upright reference as the channel in Blender.
		var length := curve.get_baked_length()
		var distance := clampf(t * length, 0.0, length)
		var pos := curve.sample_baked(distance)
		var back := (curve.sample_baked(maxf(0, distance - 0.08))
			- curve.sample_baked(minf(length, distance + 0.08))).normalized()
		var right := Vector3.UP.cross(back).normalized()
		book.transform = Transform3D(Basis(right, back.cross(right), back), pos)

	func reset() -> void:
		elapsed = -1.0
		key.position.y = 1.094
		flap.rotation.x = 0.0
		set_travel(0.0)
		book.show()

	func advance(delta: float) -> void:
		if elapsed < 0.0:
			return
		elapsed += delta
		key.position.y = 1.094 - 0.045 * sin(PI * clampf(elapsed / 0.31, 0.0, 1.0))
		var phase := maxf(0.0, (elapsed - 0.16) / duration)
		var arrival := elapsed - duration - 0.16
		var open := smoothstep(-0.08, 0.23, arrival) - smoothstep(0.34, 0.75, arrival)
		flap.rotation.x = -0.94 * open
		if phase < 1.0:
			# The motor hauls uphill and coasts on the descent.
			var t := phase - 0.044 * sin(phase * TAU)
			set_travel(t)
		elif elapsed < duration + 0.93:
			set_travel(1.0)
			book.position.z += 0.108 * smoothstep(0.0, 0.34, arrival)
			book.visible = elapsed < duration + 0.53
		else:
			reset()


class MarbleRun:
	# The Blender centreline is shared by the polished rails and the moving ball.
	# Precompute travel times so the rolling speed is independent of frame rate.
	const RADIUS := 0.187
	const WAIT := 0.36
	const RISE := 4.2
	var points := PackedVector3Array()
	var times := PackedFloat32Array()
	var spins: Array[Quaternion] = []
	var ball: Node3D
	var lift: Node3D
	var elapsed := 0.0

	func _init(pieces: Dictionary) -> void:
		ball = pieces.Marble
		lift = pieces.MarbleLift
		var path: Array = pieces.MarbleRun.get_meta("extras").points
		var length := 0.0
		for j in range(0, path.size(), 3):
			var p := Vector3(path[j], path[j + 1], path[j + 2])
			if points.size():
				length += p.distance_to(points[-1])
			points.append(p)
		times.append(0.0)
		spins.append(Quaternion.IDENTITY)
		var speed := 0.9
		for j in range(1, points.size()):
			var segment := points[j] - points[j - 1]
			var ds := segment.length()
			length = maxf(0.0, length - ds)
			# Rolling solid sphere with drag, then a brake at the receiving shoe.
			var v2 := speed * speed
			v2 -= 14.0 * segment.y + 0.078 * v2 * ds
			var next := sqrt(clampf(v2, 0.0, 7.8 * length))
			times.append(times[-1] + 2.0 * ds / (speed + next))
			speed = next
			var axis := Vector3.UP.cross(segment).normalized()
			spins.append((Quaternion(axis, ds / RADIUS) * spins[-1]).normalized())

	func advance(delta: float) -> void:
		elapsed = fposmod(elapsed + delta, times[-1] + WAIT + RISE)
		var top := points[0]
		var foot := points[-1]
		if elapsed < times[-1]:
			var j := clampi(times.bsearch(elapsed), 1, times.size() - 1)
			var t := inverse_lerp(times[j - 1], times[j], elapsed)
			ball.position = points[j - 1].lerp(points[j], t)
			ball.quaternion = spins[j - 1].slerp(spins[j], t)
			lift.position = top.lerp(foot, smoothstep(0.55, 3.9, elapsed))
		else:
			var t := smoothstep(0.0, RISE, elapsed - times[-1] - WAIT)
			lift.position = foot.lerp(top, t)
			ball.position = lift.position
			ball.quaternion = spins[-1].slerp(Quaternion.IDENTITY, t)


func setup(world: Node3D, player: TownPlayer) -> void:
	_player = player
	var insert := INSERT.instantiate() as Node3D
	insert.name = "两岸内装"
	world.add_child(insert)
	insert.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	for room: Node3D in insert.get_children():
		var extras: Dictionary = room.get_meta("extras", {})
		if not extras.has("reach"):
			continue
		_rooms.append(room)
		_radii.append(float(extras.reach) ** 2)
		for item: MeshInstance3D in room.find_children("*", "MeshInstance3D", true, false):
			_parts[String(item.name)] = item
			item.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			for i in item.mesh.get_surface_count():
				var source := item.mesh.surface_get_material(i) as StandardMaterial3D
				item.set_surface_override_material(i, _material(room, source))
			var info: Dictionary = item.get_meta("extras", {})
			if info.has("blocks"):
				_collisions(item, info.blocks)
			if info.has("control"):
				_stations.append(item)
		room.hide()
	_parts.Happiness.add_child(_motor)
	_motor.position = Vector3(-0.37, 1.26, 0.7)
	_motor.volume_db = -16.0
	_motor.max_distance = 5.0
	_motor.stream = _rollers()
	_parts.Happiness.add_child(_pickup_sfx)
	_pickup_sfx.position = Vector3(-0.37, 1.18, 0.86)
	_pickup_sfx.volume_db = -14.0
	_pickup_sfx.max_distance = 5.0
	_pickup_sfx.stream = _packet_grab_sound()
	_run = MarbleRun.new(_parts)
	for i in 2:
		_lines.append(BookLine.new(i, _parts))
	reset()


func _material(room: Node3D, source: StandardMaterial3D) -> Material:
	var finish := source.resource_name.trim_prefix("CB_")
	var key := String(room.name) + "/" + finish
	if _coatings.has(key):
		return _coatings[key]
	var out: Material
	if finish in FINISH:
		var mat := ShaderMaterial.new()
		mat.shader = SURFACE
		mat.set_shader_parameter("finish", FINISH.find(finish))
		mat.set_shader_parameter("world_to_room", room.global_transform.affine_inverse())
		mat.set_shader_parameter("light_map", LIGHT)
		var tint := Vector3(1.08, 1.0, 0.91)
		if room.name in [&"Club", &"Parlour"]:
			tint = Vector3(1.11, 0.83, 0.69)
		elif room.name in [&"Clinic", &"Ward"]:
			tint = Vector3(1.04, 1.10, 1.11)
		mat.set_shader_parameter("warmth", tint)
		out = mat
	else:
		var decal := StandardMaterial3D.new()
		decal.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		if finish == "Acrylic" or finish == "Frost":
			decal.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
			decal.albedo_color = Color("a4dcdf", 0.075) if finish == "Acrylic" else Color("fffae6", 0.61)
		else:
			decal.albedo_texture = source.albedo_texture
			decal.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
		out = decal
	_coatings[key] = out
	return out


func _collisions(item: Node3D, boxes: Array) -> void:
	var body := StaticBody3D.new()
	item.add_child(body)
	for i in range(0, boxes.size(), 7):
		var shape := CollisionShape3D.new()
		var box := BoxShape3D.new()
		box.size = Vector3(boxes[i+3], boxes[i+4], boxes[i+5])
		shape.shape = box
		shape.position = Vector3(boxes[i], boxes[i+1], boxes[i+2])
		shape.rotation.y = boxes[i+6]
		body.add_child(shape)


func reset() -> void:
	_focus = null
	_packet_time = -1.0
	_packet_taken = false
	_pickup_time = -1.0
	var packet := _parts.Issued as Node3D
	packet.hide()
	packet.scale = Vector3.ONE
	_parts.PacketKey.position.z = 0.565
	_motor.stop()
	_pickup_sfx.stop()
	_run.elapsed = 0.0
	_run.advance(0.0)
	for line in _lines:
		line.reset()


func _aim() -> MeshInstance3D:
	if _player.director_active:
		return null
	var target: MeshInstance3D
	var best := 0.68
	for station in _stations:
		if not station.is_visible_in_tree():
			continue
		var local := station.to_local(_player.get_eye_position())
		var info: Dictionary = station.get_meta("extras")
		var aim := Vector3(info.aim[0], info.aim[1], info.aim[2])
		var dir := station.global_basis.transposed() * _player.get_look_forward()
		if station != _parts.Happiness:
			var vector := aim - local
			var score := dir.dot(vector.normalized()) - 0.036 * vector.length()
			if local.z > 0.62 and vector.length() < 2.26 and score > best:
				best = score
				target = station
			continue
		var reach := local.z - aim.z
		# When the dispensed packet rests on the tray, also allow aiming directly down at the packet itself!
		if _packet_time >= 1.0 and not _packet_taken:
			var packet := _parts.Issued as Node3D
			var eye := _player.get_eye_position()
			var to_pkt := packet.global_position - eye
			if to_pkt.length() < 2.65 and _player.get_look_forward().dot(to_pkt.normalized()) > 0.62:
				return station
		if dir.z > -0.25 or reach < 0.03 or reach > 2.05:
			continue
		var hit := local + dir * (reach / -dir.z) - aim
		if absf(hit.x) < 1.24 and absf(hit.y) < 0.72 and local.distance_to(aim) < 2.55:
			return station
	return target


func trigger() -> bool:
	if not _focus or _focus != _aim():
		return false
	if _focus == _parts.Happiness:
		if _packet_time < 0.0:
			_packet_time = 0.0
			_motor.play()
			return true
		elif _packet_time >= 1.0 and not _packet_taken:
			_packet_taken = true
			_pickup_time = 0.0
			_pickup_sfx.play()
			packet_issued.emit()
			return true
		return false
	else:
		var line := _lines[0 if _focus == _parts.Reading0 else 1]
		if line.elapsed < 0.0:
			line.elapsed = 0.0
			book_requested.emit()
	return true


func tick(delta: float) -> String:
	for i in _rooms.size():
		var room := _rooms[i]
		var near := room.global_position.distance_squared_to(_player.view_position()) < _radii[i]
		if room.visible != near:
			room.visible = near
	if _run.ball.is_visible_in_tree():
		_run.advance(delta)
	if _packet_time >= 0.0 and _packet_time < 1.0:
		_packet_time = minf(1.0, _packet_time + delta)
		_feed_packet(_packet_time)
	if _pickup_time >= 0.0:
		_pickup_time += delta
		var p := clampf(_pickup_time / 0.18, 0.0, 1.0)
		var packet := _parts.Issued as Node3D
		if p >= 1.0:
			packet.hide()
			packet.scale = Vector3.ONE
			_pickup_time = -1.0
		else:
			var e := p * p * (3.0 - 2.0 * p)
			packet.position.y = 1.178 + 0.16 * e
			packet.position.z = 0.857 + 0.14 * e
			packet.scale = Vector3.ONE * (1.0 - 0.55 * e)
	for line in _lines:
		line.advance(delta)
	_focus = _aim()
	if _focus == _parts.Happiness:
		if _packet_time < 0.0:
			return "E  领取快乐物质"
		if _packet_time >= 1.0 and not _packet_taken:
			return "E  拾取快乐物质"
	for i in _lines.size():
		if _focus == _parts["Reading" + str(i)] and _lines[i].elapsed < 0.0:
			return "E  发书   《远航记》" if i == 0 else "E  发书   《候鸟图志》"
	return ""


func _feed_packet(t: float) -> void:
	var packet := _parts.Issued as Node3D
	packet.visible = t > 0.15
	_parts.PacketKey.position.z = 0.565 - 0.039 * sin(PI * clampf(t / 0.29, 0.0, 1.0))
	var roll := smoothstep(0.14, 0.59, t)
	var drop := clampf((t - 0.59) / 0.25, 0.0, 1.0)
	var settle := clampf((t - 0.84) / 0.16, 0.0, 1.0)
	packet.position.z = 0.497 + 0.196 * roll + 0.164 * drop
	packet.position.y = 1.427 - 0.249 * drop * drop + 0.016 * sin(PI * settle)
	packet.rotation.x = 0.25 * sin(PI * drop) - 0.08 * sin(PI * settle)


# A short paper feed and the fall onto the tray. No entry chime or idle loop.
func _rollers() -> AudioStreamWAV:
	var rate := 22050
	var samples := PackedByteArray()
	samples.resize(rate * 2)
	var noise := RandomNumberGenerator.new()
	noise.seed = 416
	for i in rate:
		var t := float(i) / rate
		var s := noise.randf_range(-1.0, 1.0)
		var roll := smoothstep(0.12, 0.18, t) * (1.0 - smoothstep(0.51, 0.61, t))
		var strike := exp(-60.0 * absf(t - 0.043)) + 0.68 * exp(-46.0 * absf(t - 0.84))
		var feed := 0.28 * s + 0.22 * sin(t * TAU * 93.0) + 0.11 * sin(t * TAU * 186.0)
		var sound := feed * roll + strike * (s * 0.50 + 0.42 * sin(t * TAU * 241.0))
		samples.encode_s16(i * 2, int(28000.0 * sound))
	var stream := AudioStreamWAV.new()
	stream.format = AudioStreamWAV.FORMAT_16_BITS
	stream.mix_rate = rate
	stream.data = samples
	return stream


# Crisp tactile foil-packet grab foley when picking up 快乐物质 from the tray.
func _packet_grab_sound() -> AudioStreamWAV:
	var rate := 22050
	var n := int(rate * 0.22)
	var samples := PackedByteArray()
	samples.resize(n * 2)
	var rng := RandomNumberGenerator.new()
	rng.seed = 819
	var prev := 0.0
	for i in n:
		var t := float(i) / rate
		var s := rng.randf_range(-1.0, 1.0)
		var hp := s - prev * 0.72
		prev = s
		var env := sin(PI * clampf(t / 0.06, 0.0, 1.0)) * exp(-t * 14.0)
		var crinkle := 0.55 + 0.45 * absf(sin(t * TAU * 42.0))
		var pop := exp(-pow((t - 0.032) / 0.012, 2.0)) * 0.45 * sin(t * TAU * 320.0)
		var out := clampf((hp * env * crinkle * 0.65 + pop), -1.0, 1.0)
		samples.encode_s16(i * 2, int(22000.0 * out))
	var stream := AudioStreamWAV.new()
	stream.format = AudioStreamWAV.FORMAT_16_BITS
	stream.mix_rate = rate
	stream.data = samples
	return stream
