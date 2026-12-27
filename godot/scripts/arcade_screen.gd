extends Node2D

## One small offscreen canvas shared by the three original one-button games.
## It sits on top of the tilted screen glass. Nothing takes over the camera.

signal sound(cue: String)

const INK := Color("081537")
const CYAN := Color("5df5fc")
const PINK := Color("ff4773")
const GOLD := Color("ffda44")
const CREAM := Color("fff6dd")
const MINT := Color("41ffb1")
const BLUE := Color("1166c7")
const VIOLET := Color("6126b5")
const NAMES := {"surf": "WAKE RUN", "comet": "STAR RELAY", "bounce": "SKY HOP"}
const GATES := [342.0, 207.0, 125.0, 341.0, 444.0, 293.0, 177.0, 346.0]

var _screen: MeshInstance3D
var _canvas: SubViewport
var _kind := ""
var _time := 0.0
var _score := 0
var _stopped := false
var _round := -1.0
var _x := 288.0
var _dx := 154.0
var _shot := 0.0
var _impact := Vector2.ZERO
var _spark := -1.0


func open(machine: Node3D, game: String) -> void:
	_kind = game
	_canvas = SubViewport.new()
	_canvas.size = Vector2i(576, 432)
	_canvas.disable_3d = true
	_canvas.render_target_update_mode = SubViewport.UPDATE_WHEN_VISIBLE
	machine.add_child(_canvas)
	_canvas.add_child(self)
	_screen = MeshInstance3D.new()
	_screen.name = "正在游戏"
	var panel := QuadMesh.new()
	panel.size = Vector2(0.874, 0.650)
	var surface := StandardMaterial3D.new()
	surface.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	surface.albedo_texture = _canvas.get_texture()
	panel.material = surface
	_screen.mesh = panel
	_screen.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_screen.rotation.x = -0.207
	_screen.position = Vector3(0, 1.488 + 0.064 * sin(0.207), 0.317 + 0.064 * cos(0.207))
	machine.add_child(_screen)
	_reset()


func close() -> void:
	_screen.hide()
	_screen.queue_free()
	_canvas.queue_free()


func _reset() -> void:
	_canvas.render_target_update_mode = SubViewport.UPDATE_WHEN_VISIBLE
	_time = 0.0
	_x = 288.0
	_dx = 154.0
	_round = -1.0
	_score = 0
	_stopped = false
	_spark = -1.0
	queue_redraw()


func prompt() -> String:
	if _stopped:
		return "E  再来一局"
	match _kind:
		"comet": return "E  发射追星"
		"bounce": return "E  起跳落台"
		_: return "E  变向穿门"


func press() -> void:
	if _stopped:
		_reset()
		sound.emit("key")
	elif _kind == "surf":
		_dx = -_dx
		sound.emit("key")
	elif _round < 0.0:
		_shot = _x
		_round = 0.0
		sound.emit("key")


func _result(success: bool, spot: Vector2) -> void:
	_impact = spot
	_spark = 0.0
	if success:
		_score += 1
		_round = -1.0
		sound.emit("win")
	else:
		_stopped = true
		sound.emit("miss")


func _star_x() -> float:
	return 288.0 + 156.0 * sin(_time * 1.18 + float(_score) * 2.2 + 0.82)


func _pad_x() -> float:
	return 288.0 + 168.0 * sin(_time * 1.43 - 0.915 + _score * 1.64)


func advance(delta: float) -> void:
	if _stopped and _spark < 0.0:
		return
	if _spark >= 0.0:
		_spark += delta
		if _spark > 0.38:
			_spark = -1.0
	if _stopped:
		queue_redraw()
		if _spark < 0.0:
			_canvas.render_target_update_mode = SubViewport.UPDATE_ONCE
		return
	_time += delta
	if _round >= 0.0:
		_round += delta
	match _kind:
		"comet":
			_x = 288.0 + 225.0 * sin(_time * minf(1.74 + _score * 0.106, 3.20))
			if _round >= 0.43:
				_result(absf(_shot - _star_x()) <= 55.0, Vector2(_shot, 151.0))
		"bounce":
			_x = 288.0 + 189.0 * sin(1.22 * _time)
			if _round >= 0.58:
				_result(absf(_shot - _pad_x()) <= 75.0, Vector2(_shot, 206.0))
		"surf":
			_x += _dx * delta
			# The banks bounce the boat back inwards, leaving only the gates to time.
			if _x < 46.0 or _x > 530.0:
				_x = clampf(_x, 46.0, 530.0)
				_dx = -_dx
			if _time >= 1.62 + _score * 1.39:
				_result(absf(_x - GATES[_score % GATES.size()]) <= 91.0, Vector2(_x, 350.0))
	queue_redraw()


func _star(pos: Vector2, r: float, hue: Color, points := 5) -> void:
	var verts := PackedVector2Array()
	for i in points * 2:
		var a := i * PI / points
		verts.append(pos + Vector2(sin(a), -cos(a)) * r * (1.0 if i % 2 == 0 else 0.46))
	draw_colored_polygon(verts, hue)


func _text(s: String, point: Vector2, size: int, color: Color) -> void:
	draw_string(ThemeDB.fallback_font, point + Vector2(1, 1), s, HORIZONTAL_ALIGNMENT_LEFT, -1, size, INK)
	draw_string(ThemeDB.fallback_font, point, s, HORIZONTAL_ALIGNMENT_LEFT, -1, size, color)


func _draw() -> void:
	draw_rect(Rect2(0, 0, 576, 432), INK)
	match _kind:
		"surf": _river()
		"comet": _sky()
		"bounce": _jump()
	if _spark >= 0.0:
		for i in 10:
			var pos := _impact + Vector2.from_angle(i*TAU/10.0) * (32.0 + 152.0*_spark)
			_star(pos, 15.0 * (1.0 - _spark/0.38), GOLD if not _stopped else PINK, 4)
	draw_rect(Rect2(0, 0, 576, 55), INK)
	draw_line(Vector2(0, 54), Vector2(576, 54), CYAN, 3)
	_text(NAMES[_kind], Vector2(22, 39), 30, CREAM)
	_star(Vector2(433, 28), 18, GOLD)
	_text("%03d" % _score, Vector2(473, 41), 36, GOLD)
	if _stopped:
		draw_rect(Rect2(89, 164, 398, 108), INK)
		draw_rect(Rect2(89, 164, 398, 108), PINK, false, 6)
		_text("REPLAY  /  E", Vector2(158, 235), 44, CREAM)
	for y in range(1, 432, 5):
		draw_line(Vector2(0, y), Vector2(576, y), Color(0.02, 0.02, 0.14, 0.17), 1.0)


func _sky() -> void:
	for j in 9:
		draw_rect(Rect2(0, 55 + 42*j, 576, 42), VIOLET.lerp(INK, 0.34 + j*.079))
	for i in 41:
		_star(Vector2(10 + (i * 97) % 553, fmod(i * 47.0 + _time*34.0, 432.0)), 3.0 + i % 5, CYAN if i%2 else CREAM, 4)
	var target := Vector2(_star_x(), 151.0)
	draw_line(Vector2(0,151), Vector2(576,151), Color("9957df"), 2)
	draw_arc(target, 54.0, 0, TAU, 36, GOLD, 5.0)
	_star(target, 44.0, GOLD)
	_star(target, 25.0, CREAM)
	var ship := Vector2(_x, 355)
	for j in 6:
		draw_line(ship-Vector2(0, 51+23*j),ship-Vector2(0, 63+23*j),BLUE,3)
	_star(ship, 50, CYAN, 4)
	_star(ship, 32, CREAM, 4)
	draw_circle(ship, 12, PINK)
	if _round >= 0.0:
		var shot := Vector2(_shot, 333.0 - 182.0 * _round / 0.43)
		draw_line(shot, shot + Vector2(0, 39.0), PINK, 12)
		draw_circle(shot, 10, CREAM)


func _jump() -> void:
	for j in 10:
		draw_rect(Rect2(0, 55 + j*38, 576, 38), BLUE.lerp(INK, j*0.083))
	for i in 18:
		_star(Vector2(i*109%550, 75+i*67%304), 6 + i%4, CYAN, 4)
	var pad := _pad_x()
	draw_line(Vector2(0,233), Vector2(576,233), Color("328ad1"), 3.0)
	for p in [Vector2(pad, 236), Vector2(_x, 386)]:
		draw_line(p - Vector2(75,0), p + Vector2(75,0), INK, 24)
		draw_line(p - Vector2(75,0), p + Vector2(75,0), MINT if p.y < 300 else PINK, 15)
		for j in range(-1,2):
			_star(p+Vector2(j*43,0), 10, CREAM, 4)
	var t := clampf(_round / 0.58, 0, 1)
	var ball := Vector2(_x if _round < 0 else _shot, 356.0 - 150.0 * t - 532.0 * t * (1.0 - t))
	draw_circle(ball, 25, INK)
	draw_circle(ball, 21, GOLD)
	draw_circle(ball - Vector2(6,6), 8, CREAM)


func _river() -> void:
	draw_rect(Rect2(0,55,576,377), BLUE)
	for i in 18:
		var y := fmod(_time * 188 + i * 27, 434.0)
		draw_line(Vector2(0,y), Vector2(576,y), Color("238ad4"), 6)
		var x := float((i * 133) % 508)
		draw_line(Vector2(x,y), Vector2(x+54,y), CYAN, 4)
	for i in range(_score, _score+2):
		var center := float(GATES[i % GATES.size()])
		var y := 350.0 - (1.62 + 1.39*i - _time) * 188.0
		if y < 18:
			continue
		for side in [-1.0, 1.0]:
			var tip := Vector2(center + side*91.0, y)
			draw_line(tip, tip + Vector2(side*576,0), INK, 24)
			draw_line(tip, tip + Vector2(side*576,0), PINK, 15)
			draw_circle(tip, 20.0, CREAM)
			draw_circle(tip, 13.0, PINK)
		_star(Vector2(center,y), 18, GOLD, 4)
	var boat := Vector2(_x, 350)
	draw_set_transform(boat, signf(_dx)*0.29)
	for side in [-1.0,1.0]:
		draw_line(Vector2(side*9,19),Vector2(side*43,95),CYAN,10)
	draw_colored_polygon(PackedVector2Array([Vector2(-23,25),Vector2(-19,-4),Vector2(0,-44),Vector2(19,-4),Vector2(23,25)]),CREAM)
	draw_colored_polygon(PackedVector2Array([Vector2(-13,12),Vector2(0,-28),Vector2(13,12)]),PINK)
	draw_set_transform(Vector2.ZERO)
