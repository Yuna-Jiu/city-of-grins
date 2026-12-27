extends Node3D
class_name TowerTapePlayer

## Fixed, damaged vintage broadcast tape player anchored on the West Tower
## 33m octagonal plinth. Front faces local -Z (toward the lift approach).
const RECORDING_PATH := "res://assets/audio/tower_tape_laugh.wav"
const ECHO_BUS := &"TowerStoneEcho"
const PLAYER_MODEL := preload("res://assets/audio_props/tower_tape_player.glb")
const CASSETTE_MODEL := preload("res://assets/audio_props/tower_cassette.glb")
const CASSETTE_LABEL_TEX := preload("res://assets/audio_props/cassette_label.png")
const VU_METER_TEX := preload("res://assets/audio_props/vu_meter.png")

## Exact slot transform matching tools/build_tower_story_assets.py
const CASSETTE_SLOT_POS := Vector3(-0.125, 0.285, -0.178)
const CASSETTE_SLOT_ROT_DEG := Vector3(18.0, 0.0, 0.0)

var _voice: AudioStreamPlayer3D
var _loaded_cassette: Node3D
var _prop_model: Node3D
var _reel_l: Node3D
var _reel_r: Node3D
var _lamp: OmniLight3D
var _mat_cache: Dictionary = {}


func _make_prop_material(mat_name: String, original: Material) -> Material:
	if _mat_cache.has(mat_name):
		return _mat_cache[mat_name]
	var tex_dir := "res://assets/studies/church_hall_v3/textures/"
	var mat := StandardMaterial3D.new()
	mat.disable_ambient_light = true
	match mat_name:
		"MAT_Oak":
			mat.albedo_color = Color(.58, .36, .22)
			mat.albedo_texture = load(tex_dir + "lift_oak_base.png")
			mat.normal_enabled = true
			mat.normal_texture = load(tex_dir + "lift_oak_normal.png")
			mat.normal_scale = .55
			mat.roughness = .88
			mat.roughness_texture = load(tex_dir + "lift_oak_rough.png")
			mat.roughness_texture_channel = BaseMaterial3D.TEXTURE_CHANNEL_RED
		"MAT_Brass":
			mat.albedo_color = Color(.82, .62, .30)
			mat.metallic = .82
			mat.roughness = .28
		"MAT_Bronze":
			mat.albedo_color = Color(.30, .23, .16)
			mat.metallic = .72
			mat.roughness = .40
		"MAT_Iron":
			mat.albedo_color = Color(.26, .27, .28)
			mat.metallic = .78
			mat.roughness = .38
		"MAT_Gunmetal":
			mat.albedo_color = Color(.16, .17, .19)
			mat.metallic = .65
			mat.roughness = .34
		"MAT_Rubber":
			mat.albedo_color = Color(.07, .07, .075)
			mat.metallic = .04
			mat.roughness = .74
		"MAT_DarkCore":
			mat.albedo_color = Color(.04, .04, .045)
			mat.metallic = .12
			mat.roughness = .68
		"MAT_FabricGrille":
			mat.albedo_color = Color(.11, .10, .09)
			mat.roughness = .92
		"MAT_AmberLED":
			mat.albedo_color = Color(.95, .56, .18)
			mat.roughness = .22
			mat.emission_enabled = true
			mat.emission = Color(1.0, .58, .20)
			mat.emission_energy_multiplier = 1.6
		"MAT_CrackedGlass":
			mat.albedo_color = Color(.78, .82, .84, .16)
			mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
			mat.roughness = .14
			mat.metallic = .04
			mat.cull_mode = BaseMaterial3D.CULL_DISABLED
		"MAT_MeterFace":
			mat.albedo_color = Color(1.0, .96, .88)
			mat.albedo_texture = VU_METER_TEX
			mat.roughness = .36
			mat.emission_enabled = true
			mat.emission_texture = VU_METER_TEX
			mat.emission = Color(1.0, .86, .58)
			mat.emission_energy_multiplier = .55
		"MAT_CassetteShell":
			mat.albedo_color = Color(.09, .095, .10)
			mat.metallic = .08
			mat.roughness = .36
		"MAT_CassetteLabel":
			mat.albedo_color = Color(1.0, .98, .95)
			mat.albedo_texture = CASSETTE_LABEL_TEX
			mat.roughness = .74
		"MAT_CassettePaper":
			mat.albedo_color = Color(.88, .82, .68)
			mat.roughness = .78
		"MAT_CassetteWindow":
			mat.albedo_color = Color(.68, .73, .75, .14)
			mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
			mat.roughness = .12
			mat.cull_mode = BaseMaterial3D.CULL_DISABLED
		"MAT_CassetteTape":
			mat.albedo_color = Color(.16, .085, .05)
			mat.metallic = .16
			mat.roughness = .35
		"MAT_CassetteHub":
			mat.albedo_color = Color(.90, .85, .74)
			mat.roughness = .42
		_:
			if original is StandardMaterial3D:
				var dup := original.duplicate() as StandardMaterial3D
				dup.disable_ambient_light = true
				_mat_cache[mat_name] = dup
				return dup
			mat.albedo_color = Color(.35, .34, .32)
			mat.roughness = .65
	mat.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
	_mat_cache[mat_name] = mat
	return mat


func _apply_materials(root_node: Node3D) -> void:
	for node in root_node.find_children("*", "MeshInstance3D", true, false):
		var mi := node as MeshInstance3D
		if not mi.mesh:
			continue
		mi.layers = 4
		mi.material_override = null
		for surf in mi.mesh.get_surface_count():
			var src := mi.mesh.surface_get_material(surf)
			var mname := String(src.resource_name) if src else ""
			mi.set_surface_override_material(surf, _make_prop_material(mname, src))


func build_broken_player() -> void:
	_prop_model = PLAYER_MODEL.instantiate() as Node3D
	_prop_model.name = "BlenderTapePlayerModel"
	add_child(_prop_model)
	_apply_materials(_prop_model)

	_loaded_cassette = CASSETTE_MODEL.instantiate() as Node3D
	_loaded_cassette.name = "LoadedCassette"
	_loaded_cassette.position = CASSETTE_SLOT_POS
	_loaded_cassette.rotation_degrees = CASSETTE_SLOT_ROT_DEG
	add_child(_loaded_cassette)
	_apply_materials(_loaded_cassette)
	_reel_l = _loaded_cassette.find_child("ReelL", true, false) as Node3D
	_reel_r = _loaded_cassette.find_child("ReelR", true, false) as Node3D
	_loaded_cassette.visible = false

	# Dedicated warm inspection light aimed softly onto the tilted faceplate
	_lamp = OmniLight3D.new()
	_lamp.name = "PlayerLampGlow"
	_lamp.position = Vector3(0.0, 1.18, -0.78)
	_lamp.light_color = Color(1.0, .82, .56)
	_lamp.light_energy = .78
	_lamp.omni_range = 3.6
	_lamp.omni_attenuation = 1.45
	_lamp.light_cull_mask = 4
	_lamp.shadow_enabled = false
	add_child(_lamp)
	_create_voice()


func _process(delta: float) -> void:
	if _voice and _voice.playing and _loaded_cassette and _loaded_cassette.visible:
		# Stop spinning right as the mechanical auto-stop clicks (~9.1s) while the shaft tail fades out
		if _voice.get_playback_position() < 9.10:
			if _reel_l:
				_reel_l.rotation.z += delta * 2.1
			if _reel_r:
				_reel_r.rotation.z += delta * 2.6


func _create_voice() -> void:
	var bus_index := AudioServer.get_bus_index(String(ECHO_BUS))
	if bus_index < 0:
		AudioServer.add_bus()
		bus_index = AudioServer.bus_count - 1
		AudioServer.set_bus_name(bus_index, String(ECHO_BUS))
		AudioServer.set_bus_send(bus_index, "SFX")
		# The mastered tape asset already embeds the 27m stone-shaft convolution IR;
		# keep real-time bus reverb subtle so it blends cleanly without double-muddying.
		var reverb := AudioEffectReverb.new()
		reverb.room_size = .72
		reverb.damping = .42
		reverb.spread = .80
		reverb.predelay_msec = 24.0
		reverb.predelay_feedback = .10
		reverb.wet = .08
		reverb.dry = 1.0
		AudioServer.add_bus_effect(bus_index, reverb)
	_voice = AudioStreamPlayer3D.new()
	_voice.name = "TowerTapeVoice"
	_voice.position = Vector3(0.0, 0.72, 0.08)
	_voice.bus = ECHO_BUS
	_voice.unit_size = 10.0
	_voice.max_distance = 74.0
	_voice.volume_db = -1.5
	add_child(_voice)
	if ResourceLoader.exists(RECORDING_PATH):
		_voice.stream = load(RECORDING_PATH) as AudioStream
		if _voice.stream:
			print("[DAM] Tower tape recording loaded: %.2fs" % _voice.stream.get_length())
		else:
			push_warning("Tower tape recording could not be loaded")
	else:
		push_warning("Tower tape recording is missing at %s" % RECORDING_PATH)


func set_loaded(value: bool) -> void:
	if _loaded_cassette:
		_loaded_cassette.visible = value


func play_recording() -> void:
	if not _voice or not _voice.stream:
		return
	_voice.stop()
	_voice.play()


func stop_recording() -> void:
	if _voice and _voice.playing:
		_voice.stop()
