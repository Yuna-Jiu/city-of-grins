extends RefCounted
class_name PromenadeGardens

## Direction B City-Wide Landscaping & Single West Riverside Asphalt Boulevard Controller:
##   - Mounts the single 294.5m West Riverside Zero-Guardrail Asphalt Boulevard (d in [5.00, 9.10],
##     zero side aprons, zero overlap with 不眠咖啡座's blue umbrella court!)
##   - Relocates 43 bank-edge & cramped trees (8 West, 14 East, 20 Center Island -> canal strip d=2.15m
##     clear of all turquoise mosaic ribbons, plus Oak 328 -> Blooms & Bowls grove) with synced colliders
##   - Retires 19 crowded duplicate Citrus/Laurel double-tree beds (+ their *-colonly colliders & linked
##     street_nursery Pair/Bed/Soil parts), strictly preserving ALL 5 festival chimes & key market beds!
##   - Hides all 41 clunky legacy white tubs + strips all ~87 baked riverside/street white tubs & high
##     VMetal oak trunk collars cleanly without touching lamps, benches, or chimes
##   - Grounds every uncovered oak cleanly so zero root stubs hover anywhere in the city
##   - Mounts ~35 curated 3D Granite-Curbed Lawns (tree-linked shade groves + treeless sunlit tropical
##     flower meadows!) populated with 28m-cell bucketed 3D swaying grass & 3 colorful tropical flower drifts
##   - Seats all remaining sidewalk/canal trees in sleek flush architectural cast-iron tree grates

const GARDENS_GLB := preload("res://assets/modules/promenade_gardens.glb")
const PBR_SHADER := preload("res://shaders/promenade_pbr.gdshader")
const ROAD_SHADER := preload("res://shaders/promenade_road.gdshader")
const GRASS_SHADER := preload("res://shaders/promenade_grass.gdshader")
const NURSERY_SHADER := preload("res://shaders/nursery.gdshader")
const DATA_PATH := "res://assets/data/promenade_grass_points.json"

const ROAD_ALBEDO := preload("res://assets/modules/promenade_tex/asphalt_road_albedo.png")
const ROAD_NORMAL := preload("res://assets/modules/promenade_tex/asphalt_road_normal.png")
const ROAD_ROUGH  := preload("res://assets/modules/promenade_tex/asphalt_road_rough.png")

const TURF_ALBEDO := preload("res://assets/modules/promenade_tex/coastal_turf_albedo.png")
const TURF_NORMAL := preload("res://assets/modules/promenade_tex/coastal_turf_normal.png")
const TURF_ROUGH  := preload("res://assets/modules/promenade_tex/coastal_turf_rough.png")

const CURB_ALBEDO := preload("res://assets/modules/promenade_tex/granite_curb_albedo.png")
const CURB_NORMAL := preload("res://assets/modules/promenade_tex/granite_curb_normal.png")
const CURB_ROUGH  := preload("res://assets/modules/promenade_tex/granite_curb_rough.png")

const LEGACY_TUB_PREFIXES := ["花床 · 灯下", "棕榈 · 圆台", "树池 · 阔叶"]
const TUB_STRIP_MATS := {
	"VStucco": true, "VTile": true, "VSalmon": true, "VMetal": true,
	"VSeaBand": true, "VDeep": true, "VClay": true, "Milk": true, "Chalk": true,
}

var _root: Node3D
var _hidden_legacy: Array[Node3D] = []


func _make_pbr(albedo: Texture2D, normal: Texture2D, rough: Texture2D, tint: Color, uv_scale: float, normal_str: float, rough_sc: float, spec: float, use_vc: bool) -> ShaderMaterial:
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
	mat.set_shader_parameter("use_vcol", use_vc)
	return mat


func install(world_root: Node3D, foliage_zone: Node, city_look) -> void:
	var data: Dictionary = {}
	if FileAccess.file_exists(DATA_PATH):
		var parsed: Variant = JSON.parse_string(FileAccess.get_file_as_string(DATA_PATH))
		if parsed is Dictionary:
			data = parsed as Dictionary

	# 1. Retire crowded duplicate festival_streets planters (+ disable their colliders!) & linked nursery parts
	var retired_beds_arr: Array = data.get("retired_beds", [])
	var retired_nursery_arr: Array = data.get("retired_nursery", [])
	var retired_cnt := _retire_crowded_beds(world_root, retired_beds_arr, retired_nursery_arr)

	# 2. Hide all 41 clunky legacy white tubs in zone_foliage_props + strip baked tubs/collars + hide soils
	if foliage_zone:
		_hide_by_prefix(foliage_zone, LEGACY_TUB_PREFIXES)
		var strip_centers: Array = data.get("strip_tub_centers", [])
		if strip_centers.size() > 0:
			_strip_baked_tubs(foliage_zone, strip_centers)

	var hide_soils_arr: Array = data.get("hide_soils", [])
	var hide_soils_set := {}
	for s in hide_soils_arr:
		hide_soils_set[String(s)] = true
	if hide_soils_set.size() > 0:
		_hide_by_exact(world_root, hide_soils_set)

	# 3. Ground every uncovered Oak + SprayOak cleanly & relocate/sanitize all foliage colliders
	var drops: Dictionary = data.get("ground_drops", {})
	var moved: Array = data.get("moved_trees", [])
	var grounded_cnt := _ground_and_move_trees(world_root, drops, moved)
	var col_stats := _sanitize_foliage_colliders(world_root, moved)

	# 4. Mount Direction B city-wide GLB (Single West Boulevard + ~35 Lawns + Flush Grates + 4 Flora Protos)
	_root = GARDENS_GLB.instantiate() as Node3D
	_root.name = "PromenadeCityWide"
	world_root.add_child(_root)

	var road_mat := ShaderMaterial.new()
	road_mat.shader = ROAD_SHADER
	road_mat.set_shader_parameter("albedo_tex", ROAD_ALBEDO)
	road_mat.set_shader_parameter("normal_tex", ROAD_NORMAL)
	road_mat.set_shader_parameter("rough_tex", ROAD_ROUGH)
	var turf_mat := _make_pbr(TURF_ALBEDO, TURF_NORMAL, TURF_ROUGH, Color(0.96, 0.98, 0.94), 1.0, 1.25, 1.0, 0.10, true)
	var curb_mat := _make_pbr(CURB_ALBEDO, CURB_NORMAL, CURB_ROUGH, Color(0.95, 0.94, 0.92), 1.0, 1.10, 1.0, 0.22, true)
	var grass_mat := ShaderMaterial.new()
	grass_mat.shader = GRASS_SHADER
	var flower_mat := ShaderMaterial.new()
	flower_mat.shader = NURSERY_SHADER

	var grass_mesh: Mesh = null
	var flower_meshes := {}

	for node in _root.find_children("*", "MeshInstance3D", true, false):
		var mi := node as MeshInstance3D
		if not mi.mesh:
			continue
		match mi.name:
			"Boulevard_Asphalt":
				mi.set_surface_override_material(0, road_mat)
				mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			"Lawn_GraniteCurbs":
				mi.set_surface_override_material(0, curb_mat)
				mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON
			"Lawn_TurfMounds":
				mi.set_surface_override_material(0, turf_mat)
				mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			"GrassTuftProto":
				grass_mesh = mi.mesh
				mi.visible = false
			"FlowerGoldProto":
				flower_meshes["flowers_gold"] = mi.mesh
				mi.visible = false
			"FlowerCoralProto":
				flower_meshes["flowers_coral"] = mi.mesh
				mi.visible = false
			"FlowerCreamProto":
				flower_meshes["flowers_cream"] = mi.mesh
				mi.visible = false
			_:
				city_look.apply_to(mi, true, "houses")
				mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF

	var counts := _populate_multimeshes(data, grass_mesh, grass_mat, flower_meshes, flower_mat)
	print("[CITY] Promenade Direction B mounted (retired %d bed/nursery/col nodes, hidden %d tubs/soils, grounded %d parts, moved %d trees/%d cols, disabled %d ghost beds, shrunk %d tree cols, grass=%d, flowers=%d)" % [
		retired_cnt, _hidden_legacy.size(), grounded_cnt, moved.size(), col_stats[0], col_stats[1], col_stats[2], counts[0], counts[1]
	])


func _retire_crowded_beds(world_root: Node, bed_names: Array, nursery_names: Array) -> int:
	if bed_names.is_empty() and nursery_names.is_empty():
		return 0
	var bed_set := {}
	for b in bed_names:
		bed_set[String(b)] = true
	var nurs_set := {}
	for n in nursery_names:
		nurs_set[String(n)] = true

	var count := 0
	var retired_positions: Array[Vector2] = []
	for node in world_root.find_children("*", "Node3D", true, false):
		var n3 := node as Node3D
		var raw := String(n3.name)
		var is_bed := bed_set.has(raw)
		if not is_bed:
			for bkey in bed_set:
				var bs := String(bkey)
				if raw == bs + "-colonly" or raw == bs + "_colonly" or raw.begins_with(bs + "-"):
					is_bed = true
					break
		if is_bed:
			if n3 is MeshInstance3D:
				var ab := (n3 as MeshInstance3D).get_aabb()
				var wc := n3.global_transform * (ab.position + ab.size * 0.5)
				retired_positions.append(Vector2(wc.x, wc.z))
			else:
				retired_positions.append(Vector2(n3.global_position.x, n3.global_position.z))
			n3.visible = false
			_disable_colliders_recursive(n3)
			count += 1
		elif nurs_set.has(raw):
			n3.visible = false
			_disable_colliders_recursive(n3)
			count += 1

	# Godot's glTF importer creates separate unnamed sibling @StaticBody3D nodes for *-colonly meshes
	# directly under festival_streets — match them by exact world XZ position against retired bed centers!
	if not retired_positions.is_empty():
		var fs := world_root.find_child("festival_streets", true, false)
		if fs:
			for ch in fs.get_children():
				if ch is StaticBody3D:
					var sb := ch as StaticBody3D
					var p2 := Vector2(sb.global_position.x, sb.global_position.z)
					for rp in retired_positions:
						if p2.distance_to(rp) < 1.35:
							_disable_colliders_recursive(sb)
							count += 1
							break
	return count


func _disable_colliders_recursive(root_node: Node) -> void:
	if root_node is CollisionShape3D:
		(root_node as CollisionShape3D).disabled = true
	elif root_node is CollisionObject3D:
		(root_node as CollisionObject3D).collision_layer = 0
		(root_node as CollisionObject3D).collision_mask = 0
	for ch in root_node.get_children():
		_disable_colliders_recursive(ch)


func _strip_baked_tubs(foliage_zone: Node, centers: Array) -> void:
	## Strip low (y < 2.54m) circular white tub triangles + high (y < 4.55m, r < 0.60m) VMetal
	## oak trunk collars around exact street/canal tree centers inside 河岸 · 灯和坐处 * and 零散的行道树 *.
	var pts_2d: PackedVector2Array = PackedVector2Array()
	for c in centers:
		var arr: Array = c
		pts_2d.append(Vector2(float(arr[0]), float(arr[1])))

	for node in foliage_zone.find_children("*", "MeshInstance3D", true, false):
		var mi := node as MeshInstance3D
		var nm := String(mi.name)
		if not (nm.begins_with("河岸 · 灯和坐处") or nm.begins_with("零散的行道树")):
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
			var m_name := String(orig_m.resource_name) if orig_m else (String(ov.resource_name) if ov else "")
			var arrays := source.surface_get_arrays(s_idx)
			if not TUB_STRIP_MATS.has(m_name):
				rebuilt.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
				if orig_m:
					rebuilt.surface_set_material(rebuilt.get_surface_count() - 1, orig_m)
				overrides.append(ov)
				continue

			var verts: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
			var indices: PackedInt32Array = arrays[Mesh.ARRAY_INDEX]
			if indices.is_empty():
				rebuilt.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
				if orig_m:
					rebuilt.surface_set_material(rebuilt.get_surface_count() - 1, orig_m)
				overrides.append(ov)
				continue

			var is_vmetal := (m_name == "VMetal")
			var max_y := 4.55 if is_vmetal else 2.54
			var max_r2 := 0.36 if is_vmetal else 1.90
			var kill_v := PackedByteArray()
			kill_v.resize(verts.size())
			var surf_cut := false
			for vi in verts.size():
				var wp := xf * verts[vi]
				if wp.y > max_y:
					continue
				for ci in pts_2d.size():
					var c2 := pts_2d[ci]
					var dx := wp.x - c2.x
					var dz := wp.z - c2.y
					if dx * dx + dz * dz < max_r2:
						kill_v[vi] = 1
						surf_cut = true
						break

			if not surf_cut:
				rebuilt.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
				if orig_m:
					rebuilt.surface_set_material(rebuilt.get_surface_count() - 1, orig_m)
				overrides.append(ov)
				continue

			any_cut = true
			var kept := PackedInt32Array()
			for j in range(0, indices.size(), 3):
				var i0 := indices[j]
				var i1 := indices[j + 1]
				var i2 := indices[j + 2]
				if kill_v[i0] == 1 and kill_v[i1] == 1 and kill_v[i2] == 1:
					continue
				kept.append(i0)
				kept.append(i1)
				kept.append(i2)
			if kept.is_empty():
				continue
			arrays[Mesh.ARRAY_INDEX] = kept
			rebuilt.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
			if orig_m:
				rebuilt.surface_set_material(rebuilt.get_surface_count() - 1, orig_m)
			overrides.append(ov)

		if any_cut:
			if rebuilt.get_surface_count() == 0:
				mi.visible = false
			else:
				rebuilt.shadow_mesh = null
				mi.mesh = rebuilt
				for s_idx in overrides.size():
					if overrides[s_idx]:
						mi.set_surface_override_material(s_idx, overrides[s_idx])


func _ground_and_move_trees(scope: Node, drops: Dictionary, moved: Array) -> int:
	var move_map := {}
	for item in moved:
		var d: Dictionary = item
		var delta := Vector3(float(d["dx"]), 0.0, float(d["dz"]))
		move_map[String(d["name"])] = delta
		var sp := String(d.get("spray", ""))
		if sp != "":
			move_map[sp] = delta

	var count := 0
	for node in scope.find_children("*", "Node3D", true, false):
		var n3 := node as Node3D
		var raw := String(n3.name)
		var changed := false
		if drops.has(raw):
			n3.position.y += float(drops[raw])
			changed = true
		if move_map.has(raw):
			var delta: Vector3 = move_map[raw]
			n3.position.x += delta.x
			n3.position.z += delta.z
			changed = true
		if changed:
			count += 1
	return count


func _sanitize_foliage_colliders(world_root: Node, moved: Array) -> Array:
	## 1. Disable all 18 ghost BoxShape3D colliders from hidden legacy white flowerbeds (up to 6.65m invisible walls!).
	## 2. Shift all moved tree colliders accurately (tree kinds only, never lamps/benches).
	## 3. Shrink all oversized white-tub tree cylinders (r=0.95..1.38m) down to real trunk radii (0.34m/0.38m).
	var body := world_root.get_node_or_null("FoliageColliders") as Node3D
	if not body:
		return [0, 0, 0]
	var moved_cnt := 0
	var ghost_cnt := 0
	var shrunk_cnt := 0
	var tree_kinds := {
		"river_tree": true, "street_tree": true, "planter_tree": true,
		"palm_base": true, "palm": true,
	}
	for child in body.get_children():
		var cs := child as CollisionShape3D
		if not cs:
			continue
		var kind := String(cs.get_meta("kind", ""))
		# 1. Disable ALL hidden legacy white flowerbed boxes (18 giant invisible walls!)
		if kind == "flowerbed":
			cs.disabled = true
			ghost_cnt += 1
			continue
		# 2. Shift moved trees (tree kinds only!)
		if tree_kinds.has(kind) and not moved.is_empty():
			for item in moved:
				var d: Dictionary = item
				var ox := float(d["old_x"])
				var oz := float(d["old_z"])
				if Vector2(cs.position.x - ox, cs.position.z - oz).length() < 0.78:
					cs.position.x += float(d["dx"])
					cs.position.z += float(d["dz"])
					moved_cnt += 1
					break
		# 3. Shrink giant stripped-tub cylinders down to real tree-trunk / café-table radii!
		if cs.shape is CylinderShape3D:
			var orig_cyl := cs.shape as CylinderShape3D
			var target_r := orig_cyl.radius
			if kind in ["palm", "palm_base"]:
				target_r = minf(orig_cyl.radius, 0.38)
			elif kind in ["river_tree", "street_tree", "planter_tree"]:
				target_r = minf(orig_cyl.radius, 0.34)
			elif kind == "umbrella_table":
				target_r = minf(orig_cyl.radius, 0.68)
			if target_r < orig_cyl.radius - 0.01:
				var ncyl := orig_cyl.duplicate() as CylinderShape3D
				ncyl.radius = target_r
				cs.shape = ncyl
				shrunk_cnt += 1
	return [moved_cnt, ghost_cnt, shrunk_cnt]


func _populate_multimeshes(data: Dictionary, grass_mesh: Mesh, grass_mat: ShaderMaterial, flower_meshes: Dictionary, flower_mat: ShaderMaterial) -> Array:
	var g_arr: Array = data.get("grass", [])

	if grass_mesh and g_arr.size() > 0:
		var g_cells := {}
		for item in g_arr:
			var p: Array = item
			var key := "%d_%d" % [int(floor(float(p[0]) / 28.0)), int(floor(float(p[2]) / 28.0))]
			if not g_cells.has(key):
				g_cells[key] = []
			(g_cells[key] as Array).append(p)
		for key in g_cells:
			var cell_pts: Array = g_cells[key]
			var mm := MultiMesh.new()
			mm.transform_format = MultiMesh.TRANSFORM_3D
			mm.use_custom_data = true
			mm.mesh = grass_mesh
			mm.instance_count = cell_pts.size()
			for i in cell_pts.size():
				var p: Array = cell_pts[i]
				var sc := float(p[4])
				var basis := Basis(Vector3.UP, float(p[3])).scaled(Vector3(sc, sc, sc))
				mm.set_instance_transform(i, Transform3D(basis, Vector3(float(p[0]), float(p[1]), float(p[2]))))
				mm.set_instance_custom_data(i, Color(float(p[5]), 0.0, 0.0, 1.0))
			var mmi := MultiMeshInstance3D.new()
			mmi.name = "LawnGrassCarpet3D_" + String(key)
			mmi.multimesh = mm
			mmi.material_override = grass_mat
			mmi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			mmi.visibility_range_end = 78.0
			mmi.visibility_range_end_margin = 16.0
			mmi.visibility_range_fade_mode = GeometryInstance3D.VISIBILITY_RANGE_FADE_SELF
			_root.add_child(mmi)

	var flower_total := 0
	for fkey in flower_meshes:
		var fmesh: Mesh = flower_meshes[fkey]
		var f_arr: Array = data.get(fkey, [])
		if not fmesh or f_arr.is_empty():
			continue
		flower_total += f_arr.size()
		var f_cells := {}
		for item in f_arr:
			var p: Array = item
			var key := "%d_%d" % [int(floor(float(p[0]) / 28.0)), int(floor(float(p[2]) / 28.0))]
			if not f_cells.has(key):
				f_cells[key] = []
			(f_cells[key] as Array).append(p)
		for key in f_cells:
			var cell_pts: Array = f_cells[key]
			var mmf := MultiMesh.new()
			mmf.transform_format = MultiMesh.TRANSFORM_3D
			mmf.mesh = fmesh
			mmf.instance_count = cell_pts.size()
			for i in cell_pts.size():
				var p: Array = cell_pts[i]
				var sc := float(p[4])
				var basis := Basis(Vector3.UP, float(p[3])).scaled(Vector3(sc, sc, sc))
				mmf.set_instance_transform(i, Transform3D(basis, Vector3(float(p[0]), float(p[1]), float(p[2]))))
			var mmif := MultiMeshInstance3D.new()
			mmif.name = "LawnFlowers3D_%s_%s" % [String(fkey), String(key)]
			mmif.multimesh = mmf
			mmif.material_override = flower_mat
			mmif.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			mmif.visibility_range_end = 68.0
			mmif.visibility_range_end_margin = 14.0
			mmif.visibility_range_fade_mode = GeometryInstance3D.VISIBILITY_RANGE_FADE_SELF
			_root.add_child(mmif)

	return [g_arr.size(), flower_total]


func _hide_by_prefix(scope: Node, prefixes: Array) -> void:
	for node in scope.find_children("*", "Node3D", true, false):
		var n3 := node as Node3D
		var raw := String(n3.name)
		for pref in prefixes:
			if raw.begins_with(String(pref)):
				n3.visible = false
				_hidden_legacy.append(n3)
				break


func _hide_by_exact(scope: Node, name_set: Dictionary) -> void:
	for node in scope.find_children("*", "Node3D", true, false):
		var n3 := node as Node3D
		if name_set.has(String(n3.name)):
			n3.visible = false
			_hidden_legacy.append(n3)
