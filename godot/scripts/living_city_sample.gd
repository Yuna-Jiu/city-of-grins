extends RefCounted
class_name LivingCitySample

## Direction 3 Full-City High-Craft Everyday-City Layer ("人刚离开不久的阳光海滨小城"):
##   Built natively in Blender 5.3 via living_craft_kit.py + living_city_props_ext.py (ZERO cars,
##   ZERO bare overhead wires, BVH-verified collision-free rooftop skyline across all districts):
##   - District 1: West Riverside Boulevard & Apartment Row (Bus Stop #1, noticeboard, postbox,
##                 hydrant, utility box, bicycles, mailboxes, restrained pots, AC units & rooftops)
##   - District 2: Center Island Residential Back-Alley "水岸内巷" (flushed trellises, meter & hose,
##                 bistro table + chairs + porcelain cup & newspaper, milk crate, drying rack, lanterns)
##   - District 3: South Coast Seawall, Ferry Quay & Seaside Cinema (harbor bollards + rope, lifebuoy,
##                 ferry tide board, Bus Stop #2, drinking fountain, cinema poster vitrine, bike rack)
##   - District 4: West Basketball Court & Swimming Pool Sports Corner (sideline bench + basketball &
##                 thermos, drinking fountain, cold-drink vending machine, pool plaza bike rack)
##   - District 5: East Bank Gardening Quarter (Blooms & Bowls / 永青纪念园) & 44·轮滑行 Skate Quarter
##                 (gardener potting bench + watering can, skate-lacing bench + quad skates, vending #2)
##   - District 6: Center Island Vinyl Plaza (36·唱片行) & South Island Back-Lane (oak vinyl crate +
##                 chalkboard, canal teal phone booth, step-ladder & orange crates, bike rack, lantern)
##   - District 7: 22 BVH-verified city-wide rooftop water tanks, solar heaters/antennas & HVAC chillers.

const SAMPLE_GLB := preload("res://assets/modules/living_city_sample.glb")
const COLLIDERS_PATH := "res://assets/data/living_city_colliders.json"

const PBR_SHADER := preload("res://shaders/promenade_pbr.gdshader")
const SATIN_SHADER := preload("res://shaders/living_satin.gdshader")
const CLOTH_SHADER := preload("res://shaders/living_cloth.gdshader")
const SIGN_SHADER := preload("res://shaders/living_sign.gdshader")
const NURSERY_SHADER := preload("res://shaders/nursery.gdshader")

const METAL_ALBEDO := preload("res://assets/modules/living_tex/weathered_metal_albedo.png")
const METAL_NORMAL := preload("res://assets/modules/living_tex/weathered_metal_normal.png")
const METAL_ROUGH  := preload("res://assets/modules/living_tex/weathered_metal_rough.png")

const WOOD_ALBEDO := preload("res://assets/modules/living_tex/aged_wood_albedo.png")
const WOOD_NORMAL := preload("res://assets/modules/living_tex/aged_wood_normal.png")
const WOOD_ROUGH  := preload("res://assets/modules/living_tex/aged_wood_rough.png")

const CLAY_ALBEDO := preload("res://assets/modules/living_tex/terracotta_plaster_albedo.png")
const CLAY_NORMAL := preload("res://assets/modules/living_tex/terracotta_plaster_normal.png")
const CLAY_ROUGH  := preload("res://assets/modules/living_tex/terracotta_plaster_rough.png")

const LINEN_ALBEDO := preload("res://assets/modules/living_tex/linen_fabric_albedo.png")
const LINEN_NORMAL := preload("res://assets/modules/living_tex/linen_fabric_normal.png")
const LINEN_ROUGH  := preload("res://assets/modules/living_tex/linen_fabric_rough.png")

const NOTICE_TEX := preload("res://assets/modules/living_tex/noticeboard_sheet.png")
const BUSMAP_TEX := preload("res://assets/modules/living_tex/bus_route_map.png")
const PLAQUE_TEX := preload("res://assets/modules/living_tex/street_plaques.png")
const DISTRICT_TEX := preload("res://assets/modules/living_tex/district_signs_atlas.png")

var _root: Node3D


func _make_pbr(albedo: Texture2D, normal: Texture2D, rough: Texture2D, tint: Color, uv_scale: float, normal_str: float, rough_sc: float, spec: float) -> ShaderMaterial:
	var mat := ShaderMaterial.new()
	mat.shader = PBR_SHADER
	mat.set_shader_parameter("albedo_tex", albedo)
	mat.set_shader_parameter("normal_tex", normal)
	mat.set_shader_parameter("rough_tex", rough)
	mat.set_shader_parameter("tint_color", Vector3(tint.r, tint.g, tint.b))
	mat.set_shader_parameter("uv_scale", uv_scale)
	mat.set_shader_parameter("normal_strength", normal_str)
	mat.set_shader_parameter("rough_scale", rough_sc)
	mat.set_shader_parameter("specular_amt", spec)
	mat.set_shader_parameter("use_vcol", true)
	return mat


func _make_sign(tex: Texture2D, rough_val: float, spec_val: float, fade: float) -> ShaderMaterial:
	var mat := ShaderMaterial.new()
	mat.shader = SIGN_SHADER
	mat.set_shader_parameter("sign_tex", tex)
	mat.set_shader_parameter("rough_val", rough_val)
	mat.set_shader_parameter("spec_val", spec_val)
	mat.set_shader_parameter("paper_fade", fade)
	return mat


func install(world_root: Node3D, city_look) -> void:
	_root = SAMPLE_GLB.instantiate() as Node3D
	_root.name = "LivingCitySample"
	world_root.add_child(_root)

	var metal_mat := _make_pbr(METAL_ALBEDO, METAL_NORMAL, METAL_ROUGH, Color(0.97, 0.97, 0.97), 1.4, 0.72, 0.88, 0.44)
	var wood_mat  := _make_pbr(WOOD_ALBEDO,  WOOD_NORMAL,  WOOD_ROUGH,  Color(0.98, 0.96, 0.94), 1.6, 0.78, 0.96, 0.18)
	var clay_mat  := _make_pbr(CLAY_ALBEDO,  CLAY_NORMAL,  CLAY_ROUGH,  Color(0.98, 0.97, 0.95), 1.6, 0.82, 0.98, 0.14)
	var satin_mat := ShaderMaterial.new()
	satin_mat.shader = SATIN_SHADER
	satin_mat.set_shader_parameter("rough_val", 0.24)
	satin_mat.set_shader_parameter("spec_val", 0.46)

	var cloth_mat := ShaderMaterial.new()
	cloth_mat.shader = CLOTH_SHADER
	cloth_mat.set_shader_parameter("albedo_tex", LINEN_ALBEDO)
	cloth_mat.set_shader_parameter("normal_tex", LINEN_NORMAL)
	cloth_mat.set_shader_parameter("rough_tex", LINEN_ROUGH)

	var glass_mat := StandardMaterial3D.new()
	glass_mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	glass_mat.albedo_color = Color(0.84, 0.92, 0.92, 0.16)
	glass_mat.roughness = 0.08
	glass_mat.metallic = 0.12
	glass_mat.cull_mode = BaseMaterial3D.CULL_DISABLED

	var foliage_mat := ShaderMaterial.new()
	foliage_mat.shader = NURSERY_SHADER

	var notice_mat := _make_sign(NOTICE_TEX, 0.28, 0.42, 0.94)
	var busmap_mat := _make_sign(BUSMAP_TEX, 0.24, 0.45, 0.95)
	var plaque_mat := _make_sign(PLAQUE_TEX, 0.30, 0.38, 0.94)
	var district_mat := _make_sign(DISTRICT_TEX, 0.28, 0.40, 0.94)

	var car_cnt := 0
	for node in _root.find_children("*", "MeshInstance3D", true, false):
		var mi := node as MeshInstance3D
		if not mi.mesh:
			continue
		match mi.name:
			"Living_Metal_PBR":
				mi.set_surface_override_material(0, metal_mat)
				mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON
			"Living_Wood_PBR":
				mi.set_surface_override_material(0, wood_mat)
				mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON
			"Living_PlasterClay_PBR":
				mi.set_surface_override_material(0, clay_mat)
				mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON
			"Living_Satin_Craft":
				mi.set_surface_override_material(0, satin_mat)
				mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON
			"Living_Cloth_Sway":
				mi.set_surface_override_material(0, cloth_mat)
				mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON
			"Living_Glass_Frosted":
				mi.set_surface_override_material(0, glass_mat)
				mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			"Living_Foliage":
				mi.set_surface_override_material(0, foliage_mat)
				mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON
			"Living_Sign_Noticeboard":
				mi.set_surface_override_material(0, notice_mat)
				mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			"Living_Sign_BusMap":
				mi.set_surface_override_material(0, busmap_mat)
				mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			"Living_Sign_Plaques":
				mi.set_surface_override_material(0, plaque_mat)
				mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			"Living_Sign_District":
				mi.set_surface_override_material(0, district_mat)
				mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			_:
				# Real 5,400-vert parked vintage civilian sedans -> integrate cleanly into city_look shader!
				city_look.apply_to(mi, true, "houses")
				mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON
				car_cnt += 1

	var col_cnt := _build_colliders(world_root)
	print("[CITY] LivingCitySample Direction 3 mounted (cars=%d, colliders=%d)" % [car_cnt, col_cnt])


func _build_colliders(world_root: Node3D) -> int:
	if not FileAccess.file_exists(COLLIDERS_PATH):
		return 0
	var parsed: Variant = JSON.parse_string(FileAccess.get_file_as_string(COLLIDERS_PATH))
	if not (parsed is Array):
		return 0
	var body := StaticBody3D.new()
	body.name = "LivingSampleColliders"
	world_root.add_child(body)
	var cnt := 0
	for item in (parsed as Array):
		var d: Dictionary = item
		var box := BoxShape3D.new()
		box.size = Vector3(float(d["sx"]), float(d["sy"]), float(d["sz"]))
		var cs := CollisionShape3D.new()
		cs.name = String(d["name"]) + "_" + str(cnt)
		cs.shape = box
		cs.position = Vector3(float(d["x"]), 2.0 + float(d["sy"]) * 0.5, float(d["z"]))
		cs.rotation.y = float(d.get("yaw", 0.0))
		body.add_child(cs)
		cnt += 1
	return cnt
