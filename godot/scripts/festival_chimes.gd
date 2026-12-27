extends RefCounted
## Chimes built into the rose beds. One approach gives one short musical call.
const STANDS := preload("res://assets/modules/festival_chimes.glb")
const CALLS := {
	"Riverside": preload("res://assets/audio/chime_west.wav"),
	"Rollers": preload("res://assets/audio/chime_east.wav"),
	"Records": preload("res://assets/audio/chime_island.wav"),
	"WestWalk": preload("res://assets/audio/chime_west.wav"),
	"EastQuay": preload("res://assets/audio/chime_island.wav"),
}
const STRIKES := {"Riverside": [0., .34], "Rollers": [0., .21, .52], "Records": []}
const EXTRA_STRIKES := {"WestWalk": [0., .34], "EastQuay": []}
const PLAQUES := {"Riverside": true, "Rollers": true, "Records": true}
const HORNS := {"Records": true, "EastQuay": true}
const APPROACH := 5.7
const LEAVE := 9.0
const REST := 38.0

class Stand:
	var base: Node3D
	var voice: AudioStreamPlayer3D
	var bells: Array[Node3D] = []
	var beats: Array
	var front_only := true
	var ready := true
	var rest := 0.0
	var ring_time := -1.0

	func animate(delta: float) -> void:
		if ring_time < 0.0:
			return
		ring_time += delta
		for i in bells.size():
			var t := maxf(0.0, ring_time - beats[i])
			bells[i].rotation.z = (1.0 if i % 2 == 0 else -1.0) * .29 * sin(17.*t) * exp(-3.4*t)
		if ring_time > 2.55:
			for bell in bells:
				bell.rotation.z = 0.0
			ring_time = -1.0


var stands: Array[Stand] = []


func install(world: Node3D, countdown: Node3D, paint) -> void:
	# The table plaque is baked in world coordinates. Its existing overrides
	# include all fourteen driven bars. Sharing them keeps every clock in sync.
	var original := countdown.find_child("*雏菊花池*",true,false) as MeshInstance3D
	if not original:
		push_warning("Missing source for the festival plaques")
		return
	var kit := STANDS.instantiate()
	world.add_child(kit)
	for mesh: MeshInstance3D in kit.find_children("*","MeshInstance3D",true,false):
		paint.apply_to(mesh, true, "houses")
		mesh.visibility_range_end = 82.0
	for key: String in CALLS:
		var s := Stand.new()
		s.base = kit.get_node(key)
		s.beats = STRIKES.get(key, EXTRA_STRIKES.get(key, []))
		for i in s.beats.size():
			var bell := s.base.get_node_or_null("%sBell%d" % [key, i]) as Node3D
			if not bell:
				push_warning("Missing bell in %s" % key)
				s.bells.clear()
				break
			s.bells.append(bell)
		# Only the three established celebration sites get a countdown plaque
		# and directional bench-front triggering; standalone outer posts ring from any approach.
		s.front_only = PLAQUES.has(key)
		if s.front_only:
			var plaque := MeshInstance3D.new()
			plaque.name = "Countdown"
			plaque.mesh = original.mesh
			for i in original.mesh.get_surface_count():
				plaque.set_surface_override_material(i, original.get_surface_override_material(i))
			plaque.scale = Vector3.ONE * 1.46
			plaque.position = Vector3(0, .849, .174) - Vector3(-70.18, 2.598, -176.564) * 1.46
			plaque.visibility_range_end = 52.0
			s.base.add_child(plaque)
		s.voice = AudioStreamPlayer3D.new()
		s.voice.name = "StreetCall"
		s.voice.stream = CALLS[key]
		s.voice.bus = &"SFX"
		s.voice.position = Vector3(0,2.3,0)
		s.voice.max_distance = 14.
		s.voice.unit_size = 4.8
		s.voice.max_db = -8.0
		s.voice.volume_db = -13.0 if HORNS.has(key) else -9.5
		s.base.add_child(s.voice)
		stands.append(s)


func update(delta: float, feet: Vector3, walking: bool, quiet: bool) -> void:
	for s in stands:
		s.animate(delta)
		s.rest = maxf(0., s.rest-delta)
		var local := s.base.to_local(feet)
		var distance_sq := local.x*local.x + local.z*local.z
		if quiet and s.voice.playing:
			s.voice.stop()
		if distance_sq > LEAVE*LEAVE:
			s.ready = true
			continue
		# Plaque stands only trigger on the open bench side; standalone outer posts trigger from any side.
		if not s.ready or distance_sq > APPROACH*APPROACH or (s.front_only and local.z < .35):
			continue
		s.ready = false
		if quiet or not walking or absf(local.y) > .85 or s.rest > 0.:
			continue
		s.rest = REST
		s.voice.play()
		if not s.bells.is_empty():
			s.ring_time = 0.
