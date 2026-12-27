extends RefCounted
## The local wireless sets only sound inside their rooms and at open doors.
## Coordinates are in metres east / north, matching tools/central_banks.py.
const TRACKS := {
	2: preload("res://assets/audio/f2_coast.ogg"),
	3: preload("res://assets/audio/f3.ogg"),
	5: preload("res://assets/audio/f5.ogg"),
	6: preload("res://assets/audio/f6.ogg"),
	8: preload("res://assets/audio/f8.ogg"),
	9: preload("res://assets/audio/f9.ogg"),
}
const LEVELS := {2: -16.0, 3: -8.5, 5: -11.5, 6: -9.0, 8: -12.0, 9: -9.5}
const GAP := {2: 245.0, 3: 1.6, 5: 4.0, 6: 3.0, 8: 3.5, 9: 5.0}
const DIAG := 0.70710678118
const GALLERY := [Vector2(62.5,600.85), Vector2(75.65,600.85), Vector2(87.53,596.5),
		Vector2(93.737,577.373), Vector2(86.667,570.302), Vector2(78.58,589.33)]
var _gallery := PackedVector2Array(GALLERY)
var voices := {}
var wait_time := {}
var levels := {}
var position := {}


func setup(manager: Node) -> void:
	for i: int in TRACKS:
		var p := AudioStreamPlayer.new()
		p.name = "LocalF%d" % i
		p.stream = TRACKS[i]
		p.bus = &"Ambient"
		p.volume_db = -80.0
		manager.add_child(p)
		p.finished.connect(_ended.bind(i))
		voices[i] = p
		levels[i] = 0.0
		position[i] = 0.0
		wait_time[i] = 6.0 if i == 2 else 0.0


func _ended(i: int) -> void:
	position[i] = 0.0
	wait_time[i] = GAP[i]


func _door(u: float, outside: float, half: float, reach: float) -> float:
	return (1.0 - smoothstep(0.0, reach, maxf(0.0, outside))) * (1.0 - smoothstep(half, half + 1.25, absf(u)))


func _inside(x: float, n: float, left: float, right: float, low: float, high: float) -> bool:
	return x >= left and x <= right and n >= low and n <= high


func _rooms(p: Vector3) -> Dictionary:
	var x := p.x
	var n := -p.z
	var y := p.y
	var gains := {}
	if n < 204.0 and absf(x) < 149. and y > 0.:
		# A distant PA along the seafront, quiet on the quay and silent above roofs.
		gains[2] = smoothstep(125., 152., n) * (1.0 - smoothstep(176., 202., n)) * (1.0 - smoothstep(5., 12., y))
		return gains
	if n < 478.0 or n > 619.0 or y < 1.7 or y > 22.5:
		return gains
	if x < -50.0:
		# The covered passage and both wards share the same playhead.
		if y < 11.1 and _inside(x,n,-101.,-71.,493.,509.):
			gains[9] = 1.0
		elif y < 12.8 and _inside(x,n,-117.,-90.,520.,549.):
			gains[9] = .85
		elif y < 5.66 and _inside(x,n,-98.12,-92.78,509.,520.):
			gains[9] = .65
		elif x > -71. and y < 6.:
			gains[9] = .78 * _door(n-500.7,x+71.,2.47,6.)
		# Clockwise 45-degree club, down the enclosed stairs to the one-way mirror.
		var u := ((x+93.)+(n-579.))*DIAG
		var v := ((x+93.)-(n-579.))*DIAG
		if _inside(u,v,-11.,22.,-14.,0.) and y >= 9.5 and y < 18.:
			gains[6] = 1.0
		elif _inside(u,v,-28.,-11.,-7.68,-3.12) and y >= 3.4 and y < 14.4:
			gains[6] = lerpf(.39,.96,(u+28.)/17.)
		elif _inside(x,n,-120.,-96.,549.,564.61) and (n <= 561.43 or u <= -28.) and y >= 3.4 and y < 8.81:
			gains[6] = .39
		elif v > 0. and y > 6.0 and y < 13.8:
			gains[6] = .86 * _door(u,v,2.56,9.3)
		return gains

	if x < 26.:
		return gains
	# Work in the arcade axes, also shared by the library and the two link bridges.
	var a := ((n-545.8)-(x-109.4))*DIAG
	var b := ((n-545.8)+(x-109.4))*DIAG
	var book_x := -a-15.6
	var book_z := -b-21.2
	if _inside(book_x,book_z,-8.75,8.75,0.,28.) and y < 12.:
		gains[8] = 1.0
	elif book_z > 28.0 and y < 6.25:
		gains[8] = .86 * _door(book_x,book_z-28.,2.89,6.7)
	if _inside(a,b,-11.4,11.4,-8.7,8.7) and y >= 6.75 and y < 12.1:
		gains[3] = 1.0
	elif _inside(a,b,-3.1,3.12,-8.7,6.75) and y < 6.75:
		gains[3] = lerpf(.38,1.,smoothstep(3.,6.75,y))
	elif b < -8.7 and y < 6.1:
		gains[3] = .36 * _door(a+1.5,-b-8.7,1.56,6.2)
	if _inside(x,n,30.,76.,600.85,617.45) and y >= 10.1 and y < 20.:
		gains[5] = 1.0
	elif n < 600.85 and y > 7.17 and y < 14.6:
		gains[5] = .84 * _door(x-48.,600.85-n,3.52,9.)
	# Windows along the links are open. Sound recedes in the middle.
	var d := -b-8.7
	if d > 0. and d < 12.5 and y > 6.75 and y < 10.4:
		var shift := 9. * clampf((d-1.6)/9.3,0.,1.)
		if absf(a+6.6+shift) < 2.25:
			gains[3] = 1. - smoothstep(0.,7.5,d)
			gains[8] = smoothstep(5.,12.5,d)
	var ramp := a-11.4
	if _inside(ramp,b,0.,22.,3.05,7.45):
		var floor_y := 6.8 + 8.22*clampf((ramp-1.6)/18.8,0.,1.)
		if y >= floor_y-.05 and y < floor_y+3.62:
			gains[3] = 1. - smoothstep(0.,12.,ramp)
			gains[5] = .22 * smoothstep(12.,22.,ramp)
	if y > 14.94 and y < 19.54 and n < 600.85:
		if Geometry2D.is_point_in_polygon(Vector2(x,n),_gallery):
			gains[5] = lerpf(.22,1.,smoothstep(576.,600.85,n))
	return gains


func suspend() -> void:
	# A map jump can take the player directly from the seaside into the show.
	for i: int in TRACKS:
		_stop(i)


func max_active_level() -> float:
	var best := 0.0
	for i: int in TRACKS:
		var player: AudioStreamPlayer = voices.get(i)
		if player and player.playing:
			best = maxf(best, float(levels.get(i, 0.0)))
	return best


func _stop(i: int) -> void:
	var player: AudioStreamPlayer = voices[i]
	if player.playing:
		position[i] = player.get_playback_position()
		player.stop()
	levels[i] = 0.0


func update_mix(delta: float, eye: Vector3, enabled: bool, playing_game: bool, welcome: bool) -> void:
	var scene := _rooms(eye) if enabled else {}
	for i: int in TRACKS:
		var player: AudioStreamPlayer = voices[i]
		var target: float = scene.get(i,0.0)
		if wait_time[i] > 0.0:
			if i != 2 or target > .01:
				wait_time[i] -= delta
			target = 0.0
		if welcome or (i == 3 and playing_game):
			target *= .38
		var current: float = levels[i]
		if target <= 0.0 and current == 0.0:
			continue
		var rate := 5.2 if target < current else 2.8
		current = lerpf(current,target,1.0-exp(-rate*delta))
		if target <= 0.0 and current < .002:
			_stop(i)
			continue
		levels[i] = current
		if not player.playing and target > 0.0:
			player.volume_db = -80.0
			player.play(position[i])
		if player.playing:
			var time := player.get_playback_position()
			var edge := minf(smoothstep(0.,.33,time),smoothstep(.025,1.35,player.stream.get_length()-time))
			player.volume_db = maxf(-80.,LEVELS[i]+linear_to_db(maxf(.00001,current*edge)))
