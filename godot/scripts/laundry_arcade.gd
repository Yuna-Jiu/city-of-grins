extends RefCounted

## Each working cabinet owns a tiny phosphor raster. Untouched and unpowered
## cabinets keep their original exported lettering and materials.
const CRT := preload("res://shaders/laundry_crt.gdshader")
const LAYERS := ["10 · screen", "10 · shadow", "10 · patina", "10 · phosphor"]
const DIGITS := [0x7b6f, 0x2492, 0x73e7, 0x73cf, 0x5bc9, 0x79cf, 0x79ef, 0x7249, 0x7bef, 0x7bcf]
const MINT := Color("8be5c5")
const HONEY := Color("ffb454")
const IVORY := Color("fff2cb")
const STRIPES := [Color("fb8467"), HONEY, MINT]
const START := Vector2(49, 119)
const PADDLE_Y := 122.0
const BREAK_ORDER := [6, 2, 7, 0, 5, 1, 8, 3, 4]
const ROW := 9
const CAPACITY := 27
const REST := 0.33

class Cabinet:
	var mesh: MeshInstance3D
	var center: Vector3
	var number: int
	var hits := 0
	var mask := 0
	var ball := START
	var paddle := START.x
	var bounce: Vector2
	var target: Vector2
	var tile: int
	var velocity: Vector2
	var time := 0.0
	var down_time: float
	var hit_time: float
	var running := false
	var canvas: Image
	var raster: ImageTexture
	var layers: Array[ShaderMaterial] = []
	var speaker: AudioStreamPlayer3D

var _cabinets: Array[Cabinet] = []
var _focused: Cabinet
var _tones: Array[AudioStreamWAV] = []


func setup(quay: Node) -> void:
	if not quay:
		return
	for node in quay.find_children("*街机 *", "MeshInstance3D", true, false):
		var cabinet := node as MeshInstance3D
		for i in cabinet.mesh.get_surface_count():
			if cabinet.get_active_material(i).resource_name != LAYERS[0]:
				continue
			var points: PackedVector3Array = cabinet.mesh.surface_get_arrays(i)[Mesh.ARRAY_VERTEX]
			var bounds := AABB(points[0], Vector3.ZERO)
			for pt in points:
				bounds = bounds.expand(pt)
			var unit := Cabinet.new()
			unit.mesh = cabinet
			unit.center = bounds.get_center()
			unit.number = int(String(node.name).get_slice("街机 ", 1).left(2))
			_cabinets.append(unit)
			break
	if not _cabinets.is_empty():
		_tones = [_tone(315.0, 0.067), _tone(740.0, 0.115), _tone(554.37, 0.17)]
	print("[CITY] Laundry CRTs online: ", _cabinets.size())


func _connect_glass(c: Cabinet) -> void:
	c.canvas = Image.create(192, 144, false, Image.FORMAT_RGBA8)
	c.raster = ImageTexture.create_from_image(c.canvas)
	for i in c.mesh.mesh.get_surface_count():
		var label := c.mesh.get_active_material(i).resource_name
		var layer := LAYERS.find(label)
		if layer < 0:
			continue
		var material := ShaderMaterial.new()
		material.shader = CRT
		material.resource_name = label
		material.set_shader_parameter("raster", c.raster)
		material.set_shader_parameter("origin", c.center)
		material.set_shader_parameter("layer", layer)
		c.layers.append(material)
		c.mesh.set_surface_override_material(i, material)
	c.speaker = AudioStreamPlayer3D.new()
	c.speaker.name = "CoinSpeaker"
	c.speaker.position = c.center
	c.speaker.bus = "SFX"
	c.speaker.max_distance = 6.8
	c.speaker.unit_size = 1.75
	c.speaker.volume_db = -14.0
	c.mesh.add_child(c.speaker)


func focus(eye: Vector3, fwd: Vector3) -> bool:
	var best_error := 0.58
	_focused = null
	if fwd.z > -0.47:
		return false
	for c in _cabinets:
		var offset := c.mesh.to_global(c.center) - eye
		if offset.z >= -0.27 or offset.length_squared() > 5.76:
			continue
		var aim := fwd * (offset.z / fwd.z) - offset
		var error := Vector2(aim.x, 0.73 * aim.y).length()
		if error < best_error:
			best_error = error
			_focused = c
	return _focused != null and not _focused.running


func resume() -> void:
	var c := _focused
	if not c or c.running:
		return
	if c.canvas == null:
		_connect_glass(c)
	if c.hits % CAPACITY == 0:
		c.mask = 0
	var column: int = BREAK_ORDER[c.hits % ROW]
	if c.number % 2 == 1:
		column = ROW - 1 - column
	var row := 2 - floori(float(c.hits % CAPACITY) / ROW)
	c.tile = row * ROW + column
	c.target = Vector2(24 + 18 * column, 35 + row * 10)
	# A single return, reflected at the paddle, then frozen on the rebound.
	var descent := PADDLE_Y - c.ball.y
	var rise := PADDLE_Y - c.target.y
	c.bounce = Vector2(lerpf(c.ball.x, c.target.x, descent / (descent + rise)), PADDLE_Y)
	c.down_time = maxf(0.18, c.ball.distance_to(c.bounce) / 126.0)
	c.hit_time = c.down_time + c.bounce.distance_to(c.target) / 105.0
	c.velocity = (c.target - c.bounce).normalized() * 105.0
	c.time = 0.0
	c.running = true
	_sound(c, 0)
	_draw(c, c.ball, c.paddle, 1.0, 0.0)


func tick(delta: float) -> void:
	for c in _cabinets:
		if not c.running:
			continue
		var prev := c.time
		c.time += delta
		var t := c.time - c.hit_time
		var pos: Vector2
		var paddle := lerpf(c.paddle, c.bounce.x, smoothstep(0.0, c.down_time, c.time))
		if c.time < c.down_time:
			pos = c.ball.lerp(c.bounce, c.time / c.down_time)
		elif t < 0.0:
			pos = c.bounce + c.velocity * (c.time - c.down_time)
		else:
			if prev < c.hit_time:
				c.hits += 1
				c.mask |= 1 << c.tile
				_sound(c, 1)
			pos = c.target + Vector2(c.velocity.x, -c.velocity.y) * minf(t, 0.21)
			if t >= REST:
				c.ball = pos
				c.paddle = paddle
				c.running = false
				_sound(c, 2)
		var hold := maxf(1.0 - smoothstep(0.0, 0.095, c.time), smoothstep(0.21, REST, t))
		_draw(c, pos, paddle, hold, t)


func _draw(c: Cabinet, ball: Vector2, paddle: float, hold: float, impact: float) -> void:
	var img := c.canvas
	img.fill(Color.TRANSPARENT)
	var score := (7250 + 130 * c.number + 10 * c.hits) % 100000
	for i in 5:
		var bits: int = DIGITS[score % 10]
		score = floori(score / 10.0)
		for bit in 15:
			if bits & (1 << bit):
				img.fill_rect(Rect2i(76 - i * 8 - (bit % 3) * 2, 20 - floori(bit / 3.0) * 2, 2, 2), MINT)
	for j in CAPACITY:
		if c.mask & (1 << j):
			continue
		var row := floori(j / 9.0)
		var x := 16 + 18 * (j % ROW)
		var y := 26 + 10 * row
		var dye: Color = STRIPES[row]
		img.fill_rect(Rect2i(x, y, 16, 7), dye)
		img.fill_rect(Rect2i(x, y, 16, 1), dye.lightened(0.45))
		img.fill_rect(Rect2i(x, y + 6, 16, 1), dye.darkened(0.26))
	if impact > 0.0 and impact < 0.19:
		for ray in [Vector2(-1,-1), Vector2(1,-1), Vector2(-1,1), Vector2(1,1)]:
			var chip: Vector2 = c.target - Vector2(0, 5) + ray * (2.0 + 54.0 * impact)
			img.fill_rect(Rect2i(Vector2i(chip), Vector2i(2, 2)), HONEY)
	img.fill_rect(Rect2i(roundi(paddle) - 13, 125, 26, 4), HONEY)
	img.fill_rect(Rect2i(roundi(paddle) - 10, 125, 20, 2), IVORY)
	var b := Vector2i(ball.round())
	img.fill_rect(Rect2i(b - Vector2i(2, 1), Vector2i(5, 3)), IVORY)
	img.fill_rect(Rect2i(b - Vector2i(1, 2), Vector2i(3, 5)), IVORY)
	c.raster.update(img)
	for mat in c.layers:
		mat.set_shader_parameter("hold", hold)


func _sound(c: Cabinet, which: int) -> void:
	c.speaker.stream = _tones[which]
	c.speaker.play()


func _tone(hz: float, seconds: float) -> AudioStreamWAV:
	var wav := AudioStreamWAV.new()
	wav.mix_rate = 22050
	wav.format = AudioStreamWAV.FORMAT_16_BITS
	var samples := int(wav.mix_rate * seconds)
	var data := PackedByteArray()
	data.resize(samples * 2)
	for i in samples:
		var t := float(i) / wav.mix_rate
		var w := TAU * t * hz
		var envelope := minf(t * 220.0, 1.0) * pow(1.0 - t / seconds, 2.0)
		data.encode_s16(2 * i, roundi((sin(w) + 0.17 * sin(3.0 * w)) * envelope * 13900.0))
	wav.data = data
	return wav
