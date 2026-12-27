extends RefCounted

signal game_started(kind: StringName)

## The arcade floor is a separate Blender insert. Its cameras, render lights,
## and presentation settings stay in the .blend, outside the city environment.
const HALL := preload("res://assets/zones/zone_arcade22.glb")
const LIGHT := preload("res://shaders/arcade_hall.gdshader")
const POOL := preload("res://assets/zones/arcade22_pool.png")
const ROOM := preload("res://assets/zones/arcade22_room.png")
const FINISH := ["Enamel", "Metal", "Shell", "Floor", "Bulbs"]

var _hall: Node3D
var _player: TownPlayer
var _materials := {}
var _machines := {}
var _games: Array[Station] = []
var _focus: Station
var _parts := {}
var _sounds := {}
var _cabinet
var _playing: Station

# The six freestanding games continue their mechanical cycles when you walk
# away. The smaller video machines share one active in-world playfield.
class Station:
	var node: MeshInstance3D
	var game: String
	var front: float
	var width: float
	var phase := 0.0
	var elapsed := -1.0
	var locked := 0.0
	var hit := false
	var streak := 0
	var response := ""
	var speaker: AudioStreamPlayer3D

	func _init(item: MeshInstance3D, kind: String, size: Array) -> void:
		node = item
		game = kind
		front = float(size[2]) + float(size[1]) * 0.5
		width = float(size[0]) * 0.5
		speaker = AudioStreamPlayer3D.new()
		speaker.name = "喇叭"
		speaker.position = Vector3(0.0, 1.36, front)
		speaker.max_distance = 6.0
		speaker.unit_size = 1.25
		speaker.volume_db = -14.5
		speaker.max_polyphony = 3
		item.add_child(speaker)


func setup(houses: Node, player: TownPlayer) -> void:
	if not houses:
		return
	var building := houses.find_child("22 · 街屋", true, false) as Node3D
	if not building:
		return
	_player = player
	_hall = HALL.instantiate() as Node3D
	_hall.name = "游戏厅"
	_hall.position.y = 4.8
	building.add_child(_hall)
	_hall.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	for part in _hall.find_children("*", "MeshInstance3D", true, false):
		var item := part as MeshInstance3D
		_parts[String(item.name)] = item
		item.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		for i in item.mesh.get_surface_count():
			var source := item.mesh.surface_get_material(i) as StandardMaterial3D
			item.set_surface_override_material(i, _material(source))
		var info: Dictionary = item.get_meta("extras", {})
		if info.has("box"):
			var size: Array = info.box
			_solid(item, Vector3(0, 1.04, size[2]), Vector3(size[0], 2.08, size[1]))
			_machines[String(item.name)] = item
			var game := String(info.get("cartridge", item.name))
			if game in ["PrizePort", "Dial", "Lane0", "Lane1", "Flash", "TwinBeat", "comet", "surf", "bounce"]:
				_games.append(Station.new(item, game, size))
		elif info.has("portal"):
			for side in [-1.0, 1.0]:
				_solid(item, Vector3(2.161 * side, 1.27, 0.704), Vector3(0.896, 2.54, 1.52))
	_hall.hide()


func _material(source: StandardMaterial3D) -> Material:
	var coating := source.resource_name.trim_prefix("A22_")
	if _materials.has(coating):
		return _materials[coating]
	var result: Material
	if coating in FINISH:
		var mat := ShaderMaterial.new()
		mat.shader = LIGHT
		mat.set_shader_parameter("pool", POOL)
		mat.set_shader_parameter("room", ROOM)
		mat.set_shader_parameter("world_to_hall", _hall.global_transform.affine_inverse())
		mat.set_shader_parameter("finish", FINISH.find(coating))
		result = mat
	else:
		var decal := StandardMaterial3D.new()
		decal.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		if coating == "Acrylic" or coating == "Frost":
			decal.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
			decal.albedo_color = Color("9edcff", 0.085) if coating == "Acrylic" else Color("e2f8ff", 0.70)
		else:
			decal.albedo_texture = source.albedo_texture
			decal.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
		result = decal
	_materials[coating] = result
	return result


func _solid(item: Node3D, center: Vector3, size: Vector3) -> void:
	var body := StaticBody3D.new()
	var shape := CollisionShape3D.new()
	var bounds := BoxShape3D.new()
	bounds.size = size
	shape.shape = bounds
	shape.position = center
	item.add_child(body)
	body.add_child(shape)



func reset() -> void:
	if not _hall:
		return
	_focus = null
	_hall.hide()
	_stop_screen()
	for s in _games:
		s.elapsed = -1.0
		s.phase = 0.0
		s.streak = 0
		s.response = ""
		s.speaker.stop()
		_animate(s, 0.0)


func tick(delta: float) -> String:
	if not _hall:
		return ""
	var p := _hall.to_local(_player.view_position())
	var nearby := absf(p.x) < 38.0 and absf(p.z) < 33.0
	if _hall.visible != nearby:
		_hall.visible = nearby
	if absf(p.x) > 15.0 or absf(p.z) > 12.0:
		_focus = null
		_stop_screen()
		return ""
	for s in _games:
		_animate(s, delta)
	_focus = _aim() if absf(p.y) < 0.45 and not _player.director_active else null
	if _playing:
		if _playing != _focus and _playing.node.global_position.distance_squared_to(_player.global_position) > 9.0:
			_stop_screen()
		else:
			_cabinet.advance(delta)
	return _prompt(_focus) if _focus else ""


func _aim() -> Station:
	# Test the ray against the face of each cabinet, never its back or the
	# ceiling sign. This also disambiguates the close-spaced row at the landing.
	var eye := _player.get_eye_position()
	var direction := _player.get_look_forward()
	var best := 2.1
	var chosen: Station
	for s in _games:
		var local := s.node.to_local(eye)
		var distance := local.z - s.front
		if distance < 0.08 or distance > 1.59 or absf(local.x) > s.width + 0.38:
			continue
		var ray := s.node.global_basis.transposed() * direction
		if ray.z > -0.40:
			continue
		var at := local + ray * ((distance + 0.28) / -ray.z)
		if absf(at.x) > s.width + 0.045 or at.y < 0.18 or at.y > 2.62:
			continue
		var weight := absf(at.x) + absf(local.x) * 0.22 + distance * 0.22
		if weight < best:
			best = weight
			chosen = s
	return chosen


func _prompt(s: Station) -> String:
	if not s.response.is_empty():
		return s.response
	match s.game:
		"PrizePort": return "E  落爪"
		"Dial": return "E  停在绿区"
		"Lane0", "Lane1": return "E  瞄准金环发球"
		"Flash": return "E  金星亮时按下"
		"TwinBeat": return "E  白条压线击鼓" if s.streak < 2 else "E  击鼓  ×%d" % s.streak
		_: return _cabinet.prompt() if s == _playing else "E  开始游戏"


func trigger() -> bool:
	if not _focus or _player.director_active or _focus != _aim():
		return false
	var s := _focus
	if s.elapsed >= 0.0:
		return true
	game_started.emit(s.game)
	match s.game:
		"PrizePort":
			s.locked = _parts.CraneCart.position.x
			s.elapsed = 0.0
			s.response = "落爪中"
			_ring(s, "key")
		"Dial":
			s.hit = absf(wrapf(s.phase, -PI, PI)) <= 0.377
			s.elapsed = 0.0
			_award(s, "正中绿区", "差一点")
		"Lane0", "Lane1":
			s.locked = _parts["RollPointer" + s.game.right(1)].position.x
			s.hit = absf(s.locked) < 0.122
			s.elapsed = 0.0
			s.response = "滚珠出发"
			_ring(s, "roll")
		"Flash":
			s.hit = _flash_index(s.phase) == 4
			s.elapsed = 0.0
			_award(s, "正中金星", "错过了")
		"TwinBeat":
			var beat := fmod(s.phase, 1.0)
			s.hit = absf(beat - 0.785) < 0.141
			s.elapsed = 0.0
			s.locked = float(int(s.phase) % 2)
			s.streak = mini(s.streak + 1, 999) if s.hit else 0
			s.response = "合拍  ×%d" % s.streak if s.hit else ("早了" if beat < 0.785 else "晚了")
			_ring(s, "drum" if s.hit else "rim")
		_:
			_start_or_play(s)
	return true


func _award(s: Station, success: String, miss: String) -> void:
	s.response = success if s.hit else miss
	_ring(s, "win" if s.hit else "miss")


func _animate(s: Station, delta: float) -> void:
	var old := s.elapsed
	if old >= 0.0:
		s.elapsed += delta
	match s.game:
		"PrizePort":
			_crane(s, delta, old)
		"Dial":
			if s.elapsed < 0.0:
				s.phase = fmod(s.phase + delta * 2.91, TAU)
			elif s.elapsed >= 1.10:
				_ready_again(s)
			_parts.DialNeedle.rotation.z = -s.phase
		"Lane0", "Lane1":
			_roll(s, delta, old)
		"Flash":
			if s.elapsed < 0.0:
				s.phase = fmod(s.phase + delta / 0.43, 6.0)
			elif s.elapsed >= 0.76:
				s.phase = fmod(floorf(s.phase) + 1.0, 6.0)
				_ready_again(s)
			var i := _flash_index(s.phase)
			_parts.FlashLamp.position = Vector3((i % 3 - 1) * 0.434, 1.202 + floorf(i / 3.0) * 0.455, 0.566)
		"TwinBeat":
			_beat(s, delta)


func _ready_again(s: Station) -> void:
	s.response = ""
	s.elapsed = -1.0


func _crane(s: Station, delta: float, previous: float) -> void:
	var t := s.elapsed
	var cart: Node3D = _parts.CraneCart
	var rail: Node3D = _parts.CraneRail
	var head: Node3D = _parts.CraneHead
	var gap := 0.363
	var grip := 0.0
	rail.position.z = 0.0
	if t < 0.0:
		s.phase = fmod(s.phase + 1.48 * delta, TAU)
		cart.position.x = 0.451 * sin(s.phase)
	else:
		# The full cycle runs even though the shelf and delivery hatch are empty.
		var down := smoothstep(0.0, 0.72, t) - smoothstep(1.02, 1.76, t)
		var move := smoothstep(1.76, 2.57, t) - smoothstep(2.99, 3.93, t)
		gap += 0.484 * down
		grip = smoothstep(0.70, 1.01, t) - smoothstep(2.61, 2.86, t)
		cart.position.x = lerpf(s.locked, -0.456, move)
		# Clear the chute lip on the way down and the front pane when opening.
		rail.position.z = 0.335 * move - 0.085 * down
		if previous < 0.72 and t >= 0.72:
			_ring(s, "key")
		if previous < 1.02 and t >= 1.02:
			s.response = "回程中"
		if previous < 2.61 and t >= 2.61:
			_ring(s, "key")
		if t >= 3.94:
			_ready_again(s)
	head.position.y = -gap
	_parts.CraneCord.scale.y = gap - 0.057
	for i in 3:
		_parts["Tine" + str(i)].rotation.x = lerpf(-0.186, 0.36, grip)


func _roll(s: Station, delta: float, previous: float) -> void:
	var index := s.game.right(1)
	var ball: Node3D = _parts["RollBall" + index]
	var pointer: Node3D = _parts["RollPointer" + index]
	var t := s.elapsed
	var start := Vector3(0, 0.697, 1.515)
	if t < 0.0:
		s.phase = fmod(s.phase + delta * (1.76 if index == "0" else 2.18), TAU)
		pointer.position.x = 0.525 * sin(s.phase)
		ball.position = start
		ball.rotation.x = 0.0
		return
	var side := absf(absf(s.locked) - 0.39) <= 0.081
	var target := Vector3(0, 1.55, -1.196)
	if side:
		target = Vector3(signf(s.locked) * 0.39, 1.62, -1.318)
	elif not s.hit:
		target = Vector3(s.locked, 1.46, -1.093)
	var launch := Vector3(s.locked * 0.54, 0.949, -0.223)
	if t < 0.43:
		var u := t / 0.43
		ball.position = start.lerp(Vector3(0.37 * s.locked, 0.787, 0.245), u)
	elif t < 0.593:
		var u := (t - 0.43) / 0.163
		ball.position = Vector3(0.37 * s.locked, 0.787, 0.245).lerp(launch, u)
		ball.position.y -= 0.146 * u * (1.0 - u)
	elif t < 1.043:
		var u := (t - 0.593) / 0.45
		ball.position = launch.lerp(target, u) + Vector3.UP * (4.905 * 0.45 * 0.45 * u * (1.0 - u))
	elif side or s.hit:
		ball.position = target + Vector3.DOWN * minf(0.49, 1.02 * (t - 1.043) + 4.905 * pow(t - 1.043, 2.0))
	else:
		var u := clampf((t - 1.043) / 0.56, 0.0, 1.0)
		ball.position = target.lerp(Vector3(s.locked, 0.725, 0.001), u * u)
		ball.position.y += 0.117 * absf(sin(u * TAU)) * (1.0 - u)
	ball.rotation.x = -(start.z - ball.position.z) / 0.089
	if previous < 1.043 and t >= 1.043:
		if side:
			s.response = "落进红环"
			_ring(s, "key")
		else:
			_award(s, "正中金环", "擦边了")
	if t >= 1.61:
		ball.position = start + Vector3.DOWN * 0.426 * (1.0 - smoothstep(1.64, 1.97, t))
	if t >= 2.04:
		_ready_again(s)


func _flash_index(phase: float) -> int:
	return [0, 5, 1, 3, 4, 2][int(phase) % 6]


func _beat(s: Station, delta: float) -> void:
	s.phase = fmod(s.phase + delta * 1.60, 10.0)
	var frac := fmod(s.phase, 1.0)
	var x := (int(s.phase) % 5 - 2) * 0.272
	var height := lerpf(0.382, -0.425, frac)
	_parts.BeatCursor.position = Vector3(x, 1.644 + height * cos(0.134) + 0.011, 0.397 - height * sin(0.134))
	for i in 2:
		var pad: Node3D = _parts["DrumPad" + str(i)]
		var dip := 0.0
		if s.elapsed >= 0.0 and int(s.locked) == i:
			dip = 0.054 * sin(PI * clampf(s.elapsed / 0.17, 0.0, 1.0))
		pad.position.y = 0.824 - dip
	if s.elapsed > 0.27:
		_ready_again(s)


# Only a pressed button or a physical result plays. There is no room loop.
func _ring(s: Station, cue: String) -> void:
	if not _sounds.has(cue):
		var steps: Array = {
			"key": [624.0], "roll": [196.0], "win": [659.25, 987.77, 1318.51],
			"miss": [369.99, 293.66], "drum": [119.0], "rim": [247.0],
		}[cue]
		var samples := PackedByteArray()
		var rate := 22050
		var length := 0.108 if steps.size() > 1 else (0.065 if cue == "key" else 0.172)
		var frames := int(rate * length)
		samples.resize(frames * steps.size() * 2)
		for i in steps.size():
			for j in frames:
				var t := float(j) / rate
				var f := t / length
				var tone := t * TAU * float(steps[i])
				if cue == "drum" or cue == "rim":
					tone += 6.1 * (1.0 - exp(-t * 64.0))
				var envelope := (1.0 - exp(-t * 1080.0)) * exp(-4.3 * f) * (1.0 - f)
				var sample := (sin(tone) + 0.184 * sin(tone * 2.01)) * envelope
				samples.encode_s16((i * frames + j) * 2, int(sample * 23100.0))
		var wave := AudioStreamWAV.new()
		wave.format = AudioStreamWAV.FORMAT_16_BITS
		wave.mix_rate = rate
		wave.data = samples
		_sounds[cue] = wave
	s.speaker.stream = _sounds[cue]
	s.speaker.play()

func _start_or_play(s: Station) -> void:
	if _playing and _playing != s:
		_stop_screen()
	if not _playing:
		_playing = s
		_cabinet = preload("res://scripts/arcade_screen.gd").new()
		_cabinet.open(s.node, s.game)
		_cabinet.sound.connect(_screen_sound)
		_ring(s, "key")
	else:
		_cabinet.press()


func _screen_sound(cue: String) -> void:
	if _playing:
		_ring(_playing, cue)


func game_active() -> bool:
	return _playing != null


func _stop_screen() -> void:
	if _playing:
		_cabinet.close()
		_playing = null
		_cabinet = null
