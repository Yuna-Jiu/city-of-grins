extends RefCounted

## Group B Legacy Craft Upgrade:
## Non-destructively strips the 14 legacy smooth 3-tier bullet-cone cypresses from
## zone_memorial_lanes.glb (11 · 沿街 · 修剪过的矮篱与常青树) — preserving all low trimmed hedges,
## circular travertine planter curbs, walls, tombstones, and colliders — and installs
## 14 sculpted Blender 5.3 coastal Italian cypresses shaded with nursery.gdshader.

const CYPRESS_GLB := preload("res://assets/modules/memorial_cypresses.glb")
const BOTANIC := preload("res://shaders/nursery.gdshader")

# Exact 14 cypress centers in Godot XZ coordinates (Godot X = Blender X, Godot Z = -Blender Y)
const CYPRESS_CENTERS: Array[Vector2] = [
	Vector2(55.10, -249.77),
	Vector2(55.10, -269.23),
	Vector2(68.61, -249.77),
	Vector2(68.61, -269.23),
	Vector2(84.47, -249.77),
	Vector2(84.47, -269.23),
	Vector2(94.25, -249.77),
	Vector2(94.25, -269.23),
	Vector2(96.42, -252.56),
	Vector2(96.42, -254.87),
	Vector2(96.42, -257.18),
	Vector2(96.42, -261.82),
	Vector2(96.42, -264.13),
	Vector2(96.42, -266.44),
]

const STRIP_RADIUS := 0.92


func install(world_root: Node3D, memorial_zone: Node) -> void:
	if memorial_zone:
		_strip_legacy_memorial_cypresses(memorial_zone)
	var inst := CYPRESS_GLB.instantiate()
	inst.name = "MemorialCypressUpgrade"
	world_root.add_child(inst)

	var leaf_mat := ShaderMaterial.new()
	leaf_mat.shader = BOTANIC
	leaf_mat.resource_name = "MAT_MemorialCypress_Foliage"

	var core_mat := leaf_mat.duplicate() as ShaderMaterial
	core_mat.resource_name = "MAT_MemorialCypress_Core"
	core_mat.set_shader_parameter("inner", true)

	var bark_mat := leaf_mat.duplicate() as ShaderMaterial
	bark_mat.resource_name = "MAT_MemorialCypress_Bark"
	bark_mat.set_shader_parameter("wood", true)

	var count := 0
	for part: MeshInstance3D in inst.find_children("*", "MeshInstance3D", true, false):
		if not part.mesh:
			continue
		for s in part.mesh.get_surface_count():
			var m := part.mesh.surface_get_material(s)
			var mname := m.resource_name if m else ""
			if "Bark" in mname:
				part.set_surface_override_material(s, bark_mat)
			elif "Core" in mname:
				part.set_surface_override_material(s, core_mat)
			else:
				part.set_surface_override_material(s, leaf_mat)
		part.layers = 8
		count += 1
	print("[LEGACY_UPGRADE] Installed 14 sculpted Memorial cypresses (%d mesh layers)" % count)


func _is_cypress_center(p: Vector3) -> bool:
	for c in CYPRESS_CENTERS:
		var dx := p.x - c.x
		var dz := p.z - c.y
		if dx * dx + dz * dz <= STRIP_RADIUS * STRIP_RADIUS:
			return true
	return false


func _strip_legacy_memorial_cypresses(memorial_zone: Node) -> void:
	var hedge_mesh := memorial_zone.find_child("11 · 沿街 · 修剪过的矮篱与常青树", true, false) as MeshInstance3D
	if not hedge_mesh or not (hedge_mesh.mesh is ArrayMesh):
		push_warning("[LEGACY_UPGRADE] Could not find memorial cypress host mesh")
		return
	var src := hedge_mesh.mesh as ArrayMesh
	var dst := ArrayMesh.new()
	var overrides: Array[Material] = []
	var xf := hedge_mesh.global_transform
	var removed_tris := 0

	for s in src.get_surface_count():
		var mat := src.surface_get_material(s)
		var ov := hedge_mesh.get_surface_override_material(s)
		var mname := mat.resource_name if mat else ""
		var arrs := src.surface_get_arrays(s)
		# Strip ALL triangles of 10 · cypress and 10 · walnut (only used by the 14 cypresses),
		# plus the upper smooth cone tiers of 10 · boxwood / 10 · leaf (y >= 3.00m near the 14 centers).
		if mname == "10 · cypress" or mname == "10 · walnut":
			var idxs: PackedInt32Array = arrs[Mesh.ARRAY_INDEX]
			removed_tris += idxs.size() / 3
			continue
		if mname == "10 · boxwood" or mname == "10 · leaf":
			var verts: PackedVector3Array = arrs[Mesh.ARRAY_VERTEX]
			var idxs: PackedInt32Array = arrs[Mesh.ARRAY_INDEX]
			var kept := PackedInt32Array()
			for j in range(0, idxs.size(), 3):
				var i0 := idxs[j]
				var i1 := idxs[j + 1]
				var i2 := idxs[j + 2]
				var w0 := xf * verts[i0]
				var w1 := xf * verts[i1]
				var w2 := xf * verts[i2]
				var cen := (w0 + w1 + w2) / 3.0
				if cen.y >= 3.00 and _is_cypress_center(cen):
					removed_tris += 1
					continue
				kept.append(i0)
				kept.append(i1)
				kept.append(i2)
			if kept.is_empty():
				continue
			arrs[Mesh.ARRAY_INDEX] = kept
		dst.add_surface_from_arrays(src.surface_get_primitive_type(s), arrs)
		dst.surface_set_material(dst.get_surface_count() - 1, mat)
		overrides.append(ov)

	for s in src.get_surface_count():
		hedge_mesh.set_surface_override_material(s, null)
	dst.shadow_mesh = null
	hedge_mesh.mesh = dst
	for s in overrides.size():
		if overrides[s]:
			hedge_mesh.set_surface_override_material(s, overrides[s])
	print("[LEGACY_UPGRADE] Stripped %d legacy bullet-cone cypress triangles (kept hedges & curbs)" % removed_tris)
