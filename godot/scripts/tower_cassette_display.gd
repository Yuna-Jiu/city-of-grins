extends Node3D
class_name TowerCassetteDisplay

## Carved warm-limestone octagonal pedestal (Option 2B) holding the single
## vintage cassette on the East Tower 66.9m open lookout deck.
## Uses layer 2 so it shares the exterior sun, shadows, and sky bounce with EastStone.
const PEDESTAL_MODEL := preload("res://assets/audio_props/east_cassette_pedestal.glb")
const CASSETTE_MODEL := preload("res://assets/audio_props/tower_cassette.glb")
const CASSETTE_LABEL_TEX := preload("res://assets/audio_props/cassette_label.png")

## Exact cradle transform matching tools/build_tower_story_assets.py
const CRADLE_CASSETTE_POS := Vector3(0.0, 1.032, -0.005)
const CRADLE_CASSETTE_ROT_DEG := Vector3(18.0, 0.0, 0.0)

var _display_cassette: Node3D
var _pedestal_model: Node3D
var _mat_cache: Dictionary = {}


func _make_material(mat_name: String, original: Material) -> Material:
	if _mat_cache.has(mat_name):
		return _mat_cache[mat_name]
	var tex_dir := "res://assets/studies/church_hall_v3/textures/"
	var mat := StandardMaterial3D.new()
	mat.disable_ambient_light = true
	match mat_name:
		"MAT_Limestone":
			mat.albedo_color = Color(.90, .88, .82)
			mat.albedo_texture = load(tex_dir + "limestone_base.png")
			mat.normal_enabled = true
			mat.normal_texture = load(tex_dir + "limestone_normal.png")
			mat.normal_scale = .42
			mat.roughness = 1.0
			mat.roughness_texture = load(tex_dir + "limestone_rough.png")
			mat.roughness_texture_channel = BaseMaterial3D.TEXTURE_CHANNEL_RED
			mat.uv1_triplanar = true
			mat.uv1_scale = Vector3(.75, .75, .75)
		"MAT_HonedStone":
			mat.albedo_color = Color(.94, .92, .87)
			mat.albedo_texture = load(tex_dir + "honed_stone_base.png")
			mat.normal_enabled = true
			mat.normal_texture = load(tex_dir + "honed_stone_normal.png")
			mat.normal_scale = .34
			mat.roughness = .84
			mat.roughness_texture = load(tex_dir + "honed_stone_rough.png")
			mat.roughness_texture_channel = BaseMaterial3D.TEXTURE_CHANNEL_RED
			mat.uv1_triplanar = true
			mat.uv1_scale = Vector3(.85, .85, .85)
		"MAT_Verde":
			mat.albedo_color = Color(1.22, 1.16, 1.12)
			mat.albedo_texture = load(tex_dir + "verde_base.png")
			mat.normal_enabled = true
			mat.normal_texture = load(tex_dir + "verde_normal.png")
			mat.normal_scale = .36
			mat.roughness = .85
			mat.roughness_texture = load(tex_dir + "verde_rough.png")
			mat.roughness_texture_channel = BaseMaterial3D.TEXTURE_CHANNEL_RED
			mat.uv1_triplanar = true
			mat.uv1_scale = Vector3(.95, .95, .95)
		"MAT_Oak":
			mat.albedo_color = Color(.62, .40, .25)
			mat.albedo_texture = load(tex_dir + "lift_oak_base.png")
			mat.normal_enabled = true
			mat.normal_texture = load(tex_dir + "lift_oak_normal.png")
			mat.normal_scale = .48
			mat.roughness = .86
			mat.roughness_texture = load(tex_dir + "lift_oak_rough.png")
			mat.roughness_texture_channel = BaseMaterial3D.TEXTURE_CHANNEL_RED
		"MAT_Brass":
			mat.albedo_color = Color(.84, .64, .32)
			mat.metallic = .82
			mat.roughness = .28
		"MAT_Iron":
			mat.albedo_color = Color(.28, .29, .30)
			mat.metallic = .76
			mat.roughness = .38
		"MAT_DarkCore":
			mat.albedo_color = Color(.04, .04, .045)
			mat.roughness = .68
		"MAT_CrackedGlass":
			mat.albedo_color = Color(.84, .88, .90, .32)
			mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
			mat.roughness = .12
			mat.metallic = .05
			mat.cull_mode = BaseMaterial3D.CULL_DISABLED
		"MAT_CassetteShell":
			mat.albedo_color = Color(.10, .105, .112)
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
			mat.albedo_color = Color(.74, .79, .82, .14)
			mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
			mat.roughness = .12
			mat.cull_mode = BaseMaterial3D.CULL_DISABLED
		"MAT_CassetteTape":
			mat.albedo_color = Color(.18, .095, .055)
			mat.metallic = .16
			mat.roughness = .35
		"MAT_CassetteHub":
			mat.albedo_color = Color(.92, .87, .76)
			mat.roughness = .42
		_:
			if original is StandardMaterial3D:
				var dup := original.duplicate() as StandardMaterial3D
				dup.disable_ambient_light = true
				_mat_cache[mat_name] = dup
				return dup
			mat.albedo_color = Color(.75, .73, .68)
			mat.roughness = .75
	mat.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
	_mat_cache[mat_name] = mat
	return mat


func _apply_exterior_materials(root_node: Node3D) -> void:
	for node in root_node.find_children("*", "MeshInstance3D", true, false):
		var mi := node as MeshInstance3D
		if not mi.mesh:
			continue
		mi.layers = 2
		mi.material_override = null
		for surf in mi.mesh.get_surface_count():
			var src := mi.mesh.surface_get_material(surf)
			var mname := String(src.resource_name) if src else ""
			mi.set_surface_override_material(surf, _make_material(mname, src))


func build_display() -> void:
	_pedestal_model = PEDESTAL_MODEL.instantiate() as Node3D
	_pedestal_model.name = "EastCassettePedestal"
	add_child(_pedestal_model)
	_apply_exterior_materials(_pedestal_model)

	_display_cassette = CASSETTE_MODEL.instantiate() as Node3D
	_display_cassette.name = "TowerCassetteModel"
	_display_cassette.position = CRADLE_CASSETTE_POS
	_display_cassette.rotation_degrees = CRADLE_CASSETTE_ROT_DEG
	add_child(_display_cassette)
	_apply_exterior_materials(_display_cassette)

	# Solid pedestal collider so the player cannot walk through the stone column
	var body := StaticBody3D.new()
	body.name = "PedestalCollision"
	var col := CollisionShape3D.new()
	var shape := CylinderShape3D.new()
	shape.radius = 0.34
	shape.height = 1.06
	col.shape = shape
	body.position = Vector3(0.0, 0.53, 0.0)
	body.add_child(col)
	add_child(body)


func set_taken(value: bool) -> void:
	if _display_cassette:
		_display_cassette.visible = not value
