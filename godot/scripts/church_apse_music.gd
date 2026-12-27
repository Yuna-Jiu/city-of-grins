extends AudioStreamPlayer

## A single uninterrupted stereo performance. The nave hears the apse directly,
## the side halls hear it through one of the two open transverse passages.
const APSE := Vector3(0.0, 4.2, -71.65)
const TRACK := "res://assets/audio/f7.ogg"
var _room := AudioEffectReverb.new()
var _tone := AudioEffectLowPassFilter.new()
var _direction := AudioEffectPanner.new()
var _room_bus: StringName
var _gain := 0.0
var muted := false


func _ready() -> void:
	_room_bus = StringName("Apse_%s" % get_instance_id())
	var index := AudioServer.bus_count
	AudioServer.add_bus()
	AudioServer.set_bus_name(index, _room_bus)
	AudioServer.set_bus_send(index, &"Master")
	bus = _room_bus
	_tone.resonance = .5
	_tone.cutoff_hz = 12000.0
	_room.room_size = .88
	_room.damping = .54
	_room.spread = 1.0
	_room.predelay_msec = 37.0
	_room.predelay_feedback = .13
	_room.wet = .25
	_room.dry = .9
	AudioServer.add_bus_effect(index, _tone)
	AudioServer.add_bus_effect(index, _direction)
	AudioServer.add_bus_effect(index, _room)
	stream = load(TRACK)
	volume_db = -80.0
	play()


func _exit_tree() -> void:
	stop()
	var index := AudioServer.get_bus_index(_room_bus)
	if index > 0:
		AudioServer.remove_bus(index)


func listen(camera: Camera3D, inside: bool, opening: float, delta: float) -> void:
	var eye := (get_parent() as Node3D).to_local(camera.global_position)
	var lateral := absf(eye.x)
	var wing := smoothstep(15.0, 29.0, lateral)
	# The side walls expose a broad crossing behind the nave and a lower
	# opening at the gap in the pews. Blend the two bearings at their midpoint.
	var door_z := lerpf(-27.5, -52.5, smoothstep(28.5, 45.5, -eye.z))
	var portal := Vector3(signf(eye.x) * 19.88, 4.6, door_z)
	var distance := lerpf(eye.distance_to(APSE), eye.distance_to(portal) + portal.distance_to(APSE), wing)
	var indirect := smoothstep(7.5, 76.0, distance)
	var elevation := smoothstep(9.5, 32.0, eye.y)
	var db := -5.2 - 17.0 * log(1.0 + maxf(distance - 7.5, 0.0) / 13.0) / log(10.0)
	db -= wing * 3.6 + smoothstep(4.0, 9.0, eye.y) * 1.7
	var doorway := 1.0 - smoothstep(-1.0, 9.0, eye.z)
	if not inside:
		doorway *= (1.0 - smoothstep(3.4, 8.0, lateral)) * opening
	var target := 0.0 if muted else db_to_linear(db) * doorway * (1.0 - elevation)
	var blend := 1.0 - exp(-delta * 4.8)
	_gain = lerpf(_gain, target, blend)
	volume_db = linear_to_db(maxf(.0001, _gain)) if _gain > .0001 else -80.0
	var across := camera.global_basis.x
	var apparent := APSE.lerp(portal, wing)
	var pan := across.dot((apparent - eye).normalized()) * lerpf(.52, .32, wing)
	_direction.pan = lerpf(_direction.pan, pan, 1.0 - exp(-delta * 9.0))
	var distance_mix := clampf(.69 * indirect + .28 * wing + .35 * elevation, 0.0, 1.0)
	var cutoff := 17200.0 * pow(.185, distance_mix)
	_tone.cutoff_hz = lerpf(_tone.cutoff_hz, cutoff, blend)
	_room.wet = lerpf(_room.wet, .22 + .39 * distance_mix, blend)
	_room.dry = lerpf(_room.dry, .94 - .27 * distance_mix, blend)
