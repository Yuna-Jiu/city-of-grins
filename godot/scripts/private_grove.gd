extends RefCounted
class_name PrivateGrove

## Direction A 「翠岭私享 · 山林包场处」 & Artificial Mountain Grove Controller:
##   - Cleanly removes 58 · 街屋 (body + collision + DistrictDecor rooftop greenhouse) and opens
##     the mountain-foot gateway (Grove 124..127) at the upstream river pass (N=622..665).
##   - Mounts the high-craft Blender 5.3 coastal resort reservation pavilion, open check-in archway,
##     walkable stepped mountain path + mid-slope overlook deck, and 7 hero artificial-tree &
##     varnished real-wood stump setpieces (G-07 servicing tree, G-12/G-15 empty flange stumps,
##     and 5 lush hillside artificial trees climbing the open exposed slope).

const GROVE_GLB := preload("res://assets/modules/private_grove.glb")
const COLLIDERS_PATH := "res://assets/data/private_grove_colliders.json"
const TRAIL_WALK_PATH := "res://assets/data/private_grove_trail_walk.json"

const PBR_SHADER     := preload("res://shaders/promenade_pbr.gdshader")
const SATIN_SHADER   := preload("res://shaders/living_satin.gdshader")
const SIGN_SHADER    := preload("res://shaders/living_sign.gdshader")
const NURSERY_SHADER := preload("res://shaders/nursery.gdshader")
const COASTAL_ROCK_SHADER := preload("res://shaders/coastal_rock.gdshader")
const CULVERT_WATER_SHADER := preload("res://shaders/grove_culvert_water.gdshader")

const METAL_ALBEDO := preload("res://assets/modules/living_tex/weathered_metal_albedo.png")
const METAL_NORMAL := preload("res://assets/modules/living_tex/weathered_metal_normal.png")
const METAL_ROUGH  := preload("res://assets/modules/living_tex/weathered_metal_rough.png")

const WOOD_ALBEDO := preload("res://assets/modules/living_tex/aged_wood_albedo.png")
const WOOD_NORMAL := preload("res://assets/modules/living_tex/aged_wood_normal.png")
const WOOD_ROUGH  := preload("res://assets/modules/living_tex/aged_wood_rough.png")

const CLAY_ALBEDO := preload("res://assets/modules/living_tex/terracotta_plaster_albedo.png")
const CLAY_NORMAL := preload("res://assets/modules/living_tex/terracotta_plaster_normal.png")
const CLAY_ROUGH  := preload("res://assets/modules/living_tex/terracotta_plaster_rough.png")

const SIGNS_TEX   := preload("res://assets/modules/grove_tex/grove_signs_atlas.png")
const CULVERT_SIGNS_TEX := preload("res://assets/modules/grove_tex/culvert_signs_atlas.png")
const RINGS_TEX   := preload("res://assets/modules/grove_tex/stump_rings_albedo.png")
const RINGS_NRM   := preload("res://assets/modules/grove_tex/stump_rings_normal.png")

const CLEARED_GROVE_TREES := {
	"Grove 120": true, "SprayGrove 120": true,
	"Grove 125": true, "Grove 126": true, "Grove 127": true, "Grove 128": true,
	"SprayGrove 125": true, "SprayGrove 126": true, "SprayGrove 127": true, "SprayGrove 128": true,
}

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


func install(world_root: Node3D) -> void:
	# 1. Cleanly remove 58 · 街屋 (body + collision + Roof · 58 · 街屋) & the obstructing front double-shutter house (X=17..26.6, N=608.5..619.2)!
	var cleared := _clear_plot_58(world_root)
	cleared += _clear_front_obstructing_house(world_root)

	# 2. Instantiate Private Grove Blender 5.3 high-craft module
	_root = GROVE_GLB.instantiate() as Node3D
	_root.name = "PrivateGrove"
	world_root.add_child(_root)

	var metal_mat := _make_pbr(METAL_ALBEDO, METAL_NORMAL, METAL_ROUGH, Color(0.97, 0.97, 0.97), 1.4, 0.72, 0.88, 0.46)
	var wood_mat  := _make_pbr(WOOD_ALBEDO,  WOOD_NORMAL,  WOOD_ROUGH,  Color(0.98, 0.96, 0.94), 1.6, 0.80, 0.94, 0.18)
	var clay_mat  := _make_pbr(CLAY_ALBEDO,  CLAY_NORMAL,  CLAY_ROUGH,  Color(0.98, 0.97, 0.95), 1.2, 0.76, 0.96, 0.14)

	var satin_mat := ShaderMaterial.new()
	satin_mat.shader = SATIN_SHADER
	satin_mat.set_shader_parameter("rough_val", 0.24)
	satin_mat.set_shader_parameter("spec_val", 0.48)

	var glass_mat := StandardMaterial3D.new()
	glass_mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	glass_mat.albedo_color = Color(0.86, 0.96, 0.96, 0.07)
	glass_mat.roughness = 0.05
	glass_mat.metallic = 0.06
	glass_mat.cull_mode = BaseMaterial3D.CULL_DISABLED

	var foliage_mat := ShaderMaterial.new()
	foliage_mat.shader = NURSERY_SHADER

	# Hillside fake-tree materials sharing the exact Pass A proximity-clearing coastal mist!
	var hill_metal_mat := metal_mat.duplicate() as ShaderMaterial
	hill_metal_mat.set_shader_parameter("mountain_mist", true)
	var hill_wood_mat := wood_mat.duplicate() as ShaderMaterial
	hill_wood_mat.set_shader_parameter("mountain_mist", true)
	var hill_clay_mat := clay_mat.duplicate() as ShaderMaterial
	hill_clay_mat.set_shader_parameter("mountain_mist", true)
	var hill_satin_mat := satin_mat.duplicate() as ShaderMaterial
	hill_satin_mat.set_shader_parameter("mountain_mist", true)
	var hill_foliage_mat := ShaderMaterial.new()
	hill_foliage_mat.shader = NURSERY_SHADER
	hill_foliage_mat.set_shader_parameter("mountain", true)

	var rock_mat := ShaderMaterial.new()
	rock_mat.shader = COASTAL_ROCK_SHADER

	var signs_mat := ShaderMaterial.new()
	signs_mat.shader = SIGN_SHADER
	signs_mat.set_shader_parameter("sign_tex", SIGNS_TEX)
	signs_mat.set_shader_parameter("rough_val", 0.26)
	signs_mat.set_shader_parameter("spec_val", 0.42)
	signs_mat.set_shader_parameter("paper_fade", 0.96)

	var culvert_signs_mat := ShaderMaterial.new()
	culvert_signs_mat.shader = SIGN_SHADER
	culvert_signs_mat.set_shader_parameter("sign_tex", CULVERT_SIGNS_TEX)
	culvert_signs_mat.set_shader_parameter("rough_val", 0.24)
	culvert_signs_mat.set_shader_parameter("spec_val", 0.46)
	culvert_signs_mat.set_shader_parameter("paper_fade", 0.98)

	var culvert_water_mat := ShaderMaterial.new()
	culvert_water_mat.shader = CULVERT_WATER_SHADER

	# Glossy moisture-varnished sawn old-growth wood rings top surface!
	var rings_mat := StandardMaterial3D.new()
	rings_mat.albedo_texture = RINGS_TEX
	rings_mat.normal_enabled = true
	rings_mat.normal_texture = RINGS_NRM
	rings_mat.normal_scale = 0.75
	rings_mat.roughness = 0.26
	rings_mat.metallic = 0.02
	rings_mat.clearcoat_enabled = true
	rings_mat.clearcoat = 0.65
	rings_mat.clearcoat_roughness = 0.18

	for node in _root.find_children("*", "MeshInstance3D", true, false):
		var mi := node as MeshInstance3D
		if not mi.mesh:
			continue
		match mi.name:
			"Grove_Metal_PBR":
				mi.set_surface_override_material(0, metal_mat)
				mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON
			"Grove_Wood_PBR":
				mi.set_surface_override_material(0, wood_mat)
				mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON
			"Grove_PlasterClay_PBR":
				mi.set_surface_override_material(0, clay_mat)
				mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON
			"Grove_Satin_Craft":
				mi.set_surface_override_material(0, satin_mat)
				mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON
			"Grove_Glass_Frosted":
				mi.set_surface_override_material(0, glass_mat)
				mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			"Grove_Foliage":
				mi.set_surface_override_material(0, foliage_mat)
				mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON
			"Grove_Hill_Metal":
				mi.set_surface_override_material(0, hill_metal_mat)
				mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON
			"Grove_Hill_Wood":
				mi.set_surface_override_material(0, hill_wood_mat)
				mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON
			"Grove_Hill_Clay":
				mi.set_surface_override_material(0, hill_clay_mat)
				mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON
			"Grove_Hill_Satin":
				mi.set_surface_override_material(0, hill_satin_mat)
				mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON
			"Grove_Hill_Foliage":
				mi.set_surface_override_material(0, hill_foliage_mat)
				mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON
			"Grove_CoastalRock":
				mi.set_surface_override_material(0, rock_mat)
				mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON
			"Grove_Signs_Atlas":
				mi.set_surface_override_material(0, signs_mat)
				mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			"Grove_Culvert_Signs":
				mi.set_surface_override_material(0, culvert_signs_mat)
				mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			"Grove_Culvert_Water":
				mi.set_surface_override_material(0, culvert_water_mat)
				mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			"Grove_Stump_Rings":
				mi.set_surface_override_material(0, rings_mat)
				mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON

	var col_cnt := _build_colliders(world_root)
	print("[CITY] PrivateGrove 「翠岭私享」 mounted (cleared %d nodes on plot 58, colliders=%d)" % [cleared, col_cnt])


func _clear_plot_58(world_root: Node3D) -> int:
	var count := 0
	var houses := world_root.get_node_or_null("Zone_houses")
	if houses:
		var b58 := houses.find_child("58 · 街屋", true, false) as Node3D
		if b58:
			b58.visible = false
			_disable_colliders_recursive(b58)
			count += 1
		# Also disable any detached StaticBody3D from 58 · 街屋's footprint (X in [19..38], Z in [-640..-622])
		for sb in houses.find_children("*", "StaticBody3D", true, false):
			var b := sb as StaticBody3D
			var gp := b.global_position
			if gp.x >= 18.0 and gp.x <= 39.0 and gp.z <= -621.0 and gp.z >= -641.0 and gp.y >= 9.0:
				_disable_colliders_recursive(b)
				count += 1

	var decor := world_root.get_node_or_null("DistrictDecor")
	if decor:
		for n in decor.find_children("*58*", "Node3D", true, false):
			var n3 := n as Node3D
			n3.visible = false
			_disable_colliders_recursive(n3)
			n3.queue_free()
			count += 1

	# Clear the 4 mountain-foot grove trees directly in front of the new mountain gateway (Grove 124..127)
	for n in world_root.find_children("*", "Node3D", true, false):
		var raw := String(n.name)
		if CLEARED_GROVE_TREES.has(raw):
			(n as Node3D).visible = false
			_disable_colliders_recursive(n)
			count += 1

	# Strip floating legacy teal trunk collars across the ENTIRE upstream mountain-foot perimeter
	# (Full North belt X=[-74..+69], West diagonal flank X=[-94..-68], and East diagonal flank X=[+62..+102])!
	var foliage := world_root.get_node_or_null("Zone_foliage")
	if foliage:
		count += _strip_legacy_collars(foliage, -74.0, 69.0, -646.5, -639.5, 9.5, 13.5)
		count += _strip_legacy_collars(foliage, -94.0, -67.5, -645.0, -604.0, 8.6, 13.5)
		count += _strip_legacy_collars(foliage,  62.5, 102.0, -645.0, -596.0, 8.0, 13.5)
	# Also disable any lightweight FoliageColliders shapes sitting where Grove 120 / 125..128 were cleared!
	var fcols := world_root.get_node_or_null("FoliageColliders")
	if fcols:
		for ch in fcols.get_children():
			if ch is CollisionShape3D:
				var p := (ch as CollisionShape3D).position
				if p.z <= -640.5 and p.z >= -646.5 and ((p.x >= 3.5 and p.x <= 8.5) or (p.x >= 23.0 and p.x <= 41.0)):
					(ch as CollisionShape3D).disabled = true
					count += 1
	return count


func _clear_front_obstructing_house(world_root: Node3D) -> int:
	# Surgically remove the small 2-story double-rolling-shutter street house directly blocking the sightline
	# between 06 · 山涧桥 / 21 · 弹珠博物馆 and 「翠岭私享 · 山林包场处」:
	#   - House body in `52 · 东岸街屋 · 主体` + collider (`footprint-colonly.046`): X=[17.07..26.59], N=[609.45..619.20]
	#   - Front bench & red-striped planter glued to its shutters in `54 · 东岸步道 · 主体` + collider (`footprint-colonly.048`):
	#     X=[18.86..26.47], N=[608.48..610.00]
	# Strictly preserves the red-and-cream street lamp (X <= 14.31) and Marble Museum + signboard (X >= 27.83)!
	var houses := world_root.get_node_or_null("Zone_houses")
	if houses == null:
		return 0
	var boxes := [
		# Front obstructing 2-story shutter house + glued bench/planter
		[16.50, 26.95, -619.80, -608.15, 8.80, 99.0],
		# Awkward mid-slope level bench half-buried beside Marble Museum red steps (54 · 东岸步道)
		[58.85, 62.15, -597.85, -596.55, 7.60, 9.65],
	]
	var in_any_box := func(p: Vector3) -> bool:
		for b in boxes:
			if p.x >= b[0] and p.x <= b[1] and p.z >= b[2] and p.z <= b[3] and p.y >= b[4] and p.y <= b[5]:
				return true
		return false
	var removed := 0

	# 1. Strip visual triangles from 52 · 东岸街屋 and 54 · 东岸步道 inside the exact house+bench+planter box
	for node in houses.find_children("*", "MeshInstance3D", true, false):
		var mi := node as MeshInstance3D
		var nm := String(mi.name)
		if not ("52 ·" in nm or "54 ·" in nm or "东岸街屋" in nm or "东岸步道" in nm):
			continue
		var source := mi.mesh as ArrayMesh
		if source == null:
			continue
		var xf := mi.global_transform
		var rebuilt := ArrayMesh.new()
		var overrides: Array[Material] = []
		var any_cut := false
		for s_idx in source.get_surface_count():
			var ov := mi.get_surface_override_material(s_idx)
			var orig_m := source.surface_get_material(s_idx)
			var arrays := source.surface_get_arrays(s_idx)
			var verts: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
			var indices: PackedInt32Array = arrays[Mesh.ARRAY_INDEX]
			if indices.is_empty():
				rebuilt.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
				if orig_m: rebuilt.surface_set_material(rebuilt.get_surface_count() - 1, orig_m)
				overrides.append(ov)
				continue
			var kill_v := PackedByteArray()
			kill_v.resize(verts.size())
			var surf_cut := false
			for vi in verts.size():
				var wp := xf * verts[vi]
				if in_any_box.call(wp):
					kill_v[vi] = 1
					surf_cut = true
			if not surf_cut:
				rebuilt.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
				if orig_m: rebuilt.surface_set_material(rebuilt.get_surface_count() - 1, orig_m)
				overrides.append(ov)
				continue
			any_cut = true
			var kept := PackedInt32Array()
			for j in range(0, indices.size(), 3):
				var i0 := indices[j]; var i1 := indices[j + 1]; var i2 := indices[j + 2]
				if kill_v[i0] == 1 and kill_v[i1] == 1 and kill_v[i2] == 1:
					continue
				kept.append(i0); kept.append(i1); kept.append(i2)
			if kept.is_empty():
				continue
			arrays[Mesh.ARRAY_INDEX] = kept
			rebuilt.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
			if orig_m: rebuilt.surface_set_material(rebuilt.get_surface_count() - 1, orig_m)
			overrides.append(ov)
		if any_cut:
			removed += 1
			rebuilt.shadow_mesh = null
			mi.mesh = rebuilt
			for s_idx in overrides.size():
				if overrides[s_idx]:
					mi.set_surface_override_material(s_idx, overrides[s_idx])

	# 2. Strip matching ConcavePolygonShape3D collision faces from footprint-colonly.046 & .048 -> ZERO ghost walls!
	for node in houses.find_children("*", "CollisionShape3D", true, false):
		var cs := node as CollisionShape3D
		if not (cs.shape is ConcavePolygonShape3D):
			continue
		var conc := cs.shape as ConcavePolygonShape3D
		var faces := conc.get_faces()
		if faces.is_empty():
			continue
		var xf := cs.global_transform
		var kept := PackedVector3Array()
		var cut_tris := 0
		for j in range(0, faces.size(), 3):
			var p0 := xf * faces[j]
			var p1 := xf * faces[j + 1]
			var p2 := xf * faces[j + 2]
			var c := (p0 + p1 + p2) * (1.0 / 3.0)
			if in_any_box.call(c):
				cut_tris += 1
				continue
			kept.append(faces[j]); kept.append(faces[j + 1]); kept.append(faces[j + 2])
		if cut_tris > 0:
			var new_conc := ConcavePolygonShape3D.new()
			new_conc.backface_collision = conc.backface_collision
			new_conc.set_faces(kept)
			cs.shape = new_conc
			removed += 1
	return removed


func _strip_legacy_collars(foliage_zone: Node, x0: float, x1: float, z0: float, z1: float, y0: float = 9.8, y1: float = 13.5) -> int:
	var cut_meshes := 0
	for node in foliage_zone.find_children("*", "MeshInstance3D", true, false):
		var mi := node as MeshInstance3D
		var source := mi.mesh as ArrayMesh
		if source == null:
			continue
		var xf := mi.global_transform
		var ab := mi.get_aabb()
		var p0 := xf * ab.position
		var p1 := xf * (ab.position + ab.size)
		if maxf(p0.x, p1.x) < x0 or minf(p0.x, p1.x) > x1 or maxf(p0.z, p1.z) < z0 or minf(p0.z, p1.z) > z1:
			continue
		var rebuilt := ArrayMesh.new()
		var overrides: Array[Material] = []
		var any_cut := false
		for s_idx in source.get_surface_count():
			var ov := mi.get_surface_override_material(s_idx)
			var orig_m := source.surface_get_material(s_idx)
			var arrays := source.surface_get_arrays(s_idx)
			var verts: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
			var indices: PackedInt32Array = arrays[Mesh.ARRAY_INDEX]
			if indices.is_empty():
				rebuilt.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
				if orig_m: rebuilt.surface_set_material(rebuilt.get_surface_count() - 1, orig_m)
				overrides.append(ov)
				continue
			var kill_v := PackedByteArray()
			kill_v.resize(verts.size())
			var surf_cut := false
			for vi in verts.size():
				var wp := xf * verts[vi]
				if wp.x >= x0 and wp.x <= x1 and wp.z >= z0 and wp.z <= z1 and wp.y >= y0 and wp.y <= y1:
					kill_v[vi] = 1
					surf_cut = true
			if not surf_cut:
				rebuilt.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
				if orig_m: rebuilt.surface_set_material(rebuilt.get_surface_count() - 1, orig_m)
				overrides.append(ov)
				continue
			any_cut = true
			var kept := PackedInt32Array()
			for j in range(0, indices.size(), 3):
				var i0 := indices[j]; var i1 := indices[j + 1]; var i2 := indices[j + 2]
				if kill_v[i0] == 1 and kill_v[i1] == 1 and kill_v[i2] == 1:
					continue
				kept.append(i0); kept.append(i1); kept.append(i2)
			if kept.is_empty():
				continue
			arrays[Mesh.ARRAY_INDEX] = kept
			rebuilt.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
			if orig_m: rebuilt.surface_set_material(rebuilt.get_surface_count() - 1, orig_m)
			overrides.append(ov)
		if any_cut:
			cut_meshes += 1
			if rebuilt.get_surface_count() == 0:
				mi.visible = false
			else:
				rebuilt.shadow_mesh = null
				mi.mesh = rebuilt
				for s_idx in overrides.size():
					if overrides[s_idx]:
						mi.set_surface_override_material(s_idx, overrides[s_idx])
	return cut_meshes


func _disable_colliders_recursive(root_node: Node) -> void:
	if root_node is CollisionShape3D:
		(root_node as CollisionShape3D).disabled = true
	elif root_node is CollisionObject3D:
		(root_node as CollisionObject3D).collision_layer = 0
		(root_node as CollisionObject3D).collision_mask = 0
	for ch in root_node.get_children():
		_disable_colliders_recursive(ch)


func _build_colliders(world_root: Node3D) -> int:
	if not FileAccess.file_exists(COLLIDERS_PATH):
		return 0
	var parsed: Variant = JSON.parse_string(FileAccess.get_file_as_string(COLLIDERS_PATH))
	if not (parsed is Array):
		return 0
	var body := StaticBody3D.new()
	body.name = "PrivateGroveColliders"
	world_root.add_child(body)
	var cnt := 0
	for item in (parsed as Array):
		var d: Dictionary = item
		var nm := String(d["name"])
		# Stair ramp + overlook deck are built below as ONE seamless vertical-seam-free ConcavePolygonShape3D!
		if nm in ["GroveStairRamp", "GroveStairCrest", "GroveOverlookDeck", "GroveOverlookWingW", "GroveOverlookWingE"]:
			continue
		var box := BoxShape3D.new()
		box.size = Vector3(float(d["sx"]), float(d["sy"]), float(d["sz"]))
		var cs := CollisionShape3D.new()
		cs.name = nm + "_" + str(cnt)
		cs.shape = box
		var base_y := float(d.get("y", 10.0))
		cs.position = Vector3(float(d["x"]), base_y + float(d["sy"]) * 0.5, float(d["z"]))
		cs.rotation = Vector3(float(d.get("pitch", 0.0)), float(d.get("yaw", 0.0)), 0.0)
		body.add_child(cs)
		cnt += 1

	# Single continuous 29.5-deg walkable surface sheet on East Flank (X=31.2: stair ramp -> Z=15.00 U-wrap overlook deck)!
	# Verified <=30 deg so untouched TownPlayer glides seamlessly over the crest with ZERO snag!
	var faces := PackedVector3Array()
	var add_quad := func(a: Vector3, b: Vector3, c: Vector3, d_pt: Vector3) -> void:
		# Godot CW front-face pointing UP (+Y): a(SW) -> d(NW) -> c(NE), a(SW) -> c(NE) -> b(SE)
		faces.append(a); faces.append(d_pt); faces.append(c)
		faces.append(a); faces.append(c); faces.append(b)
	# 1. Effortless 29.5° Stair Ramp (X=[29.60..32.80], N=640.30, Y=10.00 -> N=649.10, Y=15.00) + central top landing (N=649.10..650.35)
	add_quad.call(
		Vector3(29.60, 10.00, -640.30), Vector3(32.80, 10.00, -640.30),
		Vector3(32.80, 15.00, -649.10), Vector3(29.60, 15.00, -649.10)
	)
	add_quad.call(
		Vector3(29.60, 15.00, -649.10), Vector3(32.80, 15.00, -649.10),
		Vector3(32.80, 15.00, -650.35), Vector3(29.60, 15.00, -650.35)
	)
	# 2. West & East Cantilevered Viewing Wings (X=[28.00..29.60] & X=[32.80..33.75], N=[648.00..650.35], Y=15.00)
	add_quad.call(
		Vector3(28.00, 15.00, -648.00), Vector3(29.60, 15.00, -648.00),
		Vector3(29.60, 15.00, -650.35), Vector3(28.00, 15.00, -650.35)
	)
	add_quad.call(
		Vector3(32.80, 15.00, -648.00), Vector3(33.75, 15.00, -648.00),
		Vector3(33.75, 15.00, -650.35), Vector3(32.80, 15.00, -650.35)
	)
	var tri_shape := ConcavePolygonShape3D.new()
	tri_shape.backface_collision = false
	tri_shape.set_faces(faces)
	var walk_cs := CollisionShape3D.new()
	walk_cs.name = "GroveWalkSurface"
	walk_cs.shape = tri_shape
	body.add_child(walk_cs)
	cnt += 1

	# 3. Direction 2 Winding Half-Hill Promenade walkable ribbon & perimeter safety guard walls!
	if FileAccess.file_exists(TRAIL_WALK_PATH):
		var t_parsed: Variant = JSON.parse_string(FileAccess.get_file_as_string(TRAIL_WALK_PATH))
		if t_parsed is Dictionary:
			var t_dict: Dictionary = t_parsed
			var w_faces := PackedVector3Array()
			for q in (t_dict.get("walk_quads", []) as Array):
				var qa: Array = q
				var p0 := Vector3(float(qa[0][0]), float(qa[0][1]), float(qa[0][2]))
				var p1 := Vector3(float(qa[1][0]), float(qa[1][1]), float(qa[1][2]))
				var p2 := Vector3(float(qa[2][0]), float(qa[2][1]), float(qa[2][2]))
				var p3 := Vector3(float(qa[3][0]), float(qa[3][1]), float(qa[3][2]))
				# Emit with consistent +Y upward normal (checked via cross product!)
				var n0 := (p1 - p0).cross(p2 - p0)
				if n0.y >= 0.0:
					w_faces.append(p0); w_faces.append(p1); w_faces.append(p2)
					if p2.distance_squared_to(p3) > 1e-6:
						w_faces.append(p0); w_faces.append(p2); w_faces.append(p3)
				else:
					w_faces.append(p0); w_faces.append(p2); w_faces.append(p1)
					if p2.distance_squared_to(p3) > 1e-6:
						w_faces.append(p0); w_faces.append(p3); w_faces.append(p2)
			if not w_faces.is_empty():
				var tw_shape := ConcavePolygonShape3D.new()
				tw_shape.backface_collision = true
				tw_shape.set_faces(w_faces)
				var tw_cs := CollisionShape3D.new()
				tw_cs.name = "GroveTrailWalk"
				tw_cs.shape = tw_shape
				body.add_child(tw_cs)
				cnt += 1

			var g_faces := PackedVector3Array()
			for q in (t_dict.get("guard_quads", []) as Array):
				var qa: Array = q
				var p0 := Vector3(float(qa[0][0]), float(qa[0][1]), float(qa[0][2]))
				var p1 := Vector3(float(qa[1][0]), float(qa[1][1]), float(qa[1][2]))
				var p2 := Vector3(float(qa[2][0]), float(qa[2][1]), float(qa[2][2]))
				var p3 := Vector3(float(qa[3][0]), float(qa[3][1]), float(qa[3][2]))
				g_faces.append(p0); g_faces.append(p1); g_faces.append(p2)
				g_faces.append(p0); g_faces.append(p2); g_faces.append(p3)
			if not g_faces.is_empty():
				var tg_shape := ConcavePolygonShape3D.new()
				tg_shape.backface_collision = true
				tg_shape.set_faces(g_faces)
				var tg_cs := CollisionShape3D.new()
				tg_cs.name = "GroveTrailGuards"
				tg_cs.shape = tg_shape
				body.add_child(tg_cs)
				cnt += 1
	return cnt
