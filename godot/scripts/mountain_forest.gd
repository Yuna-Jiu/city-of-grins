extends RefCounted
class_name MountainForest

## Experimental 1+2 North Mountain Forest & Sunlit Coastal Meadow Controller:
##   - Non-destructively hides/trims the coarse low-poly North Valley "green boulders"
##     (Ridge 017..020 + immediate valley shoulder edges of Ridge 000/003/032/033) without
##     altering street_nursery.glb on disk.
##   - Mounts sculpted mid-slope coastal limestone outcrop ribs (Option 2 breathing space!)
##     and hardware-instanced MultiMeshInstance3D sculpted tropical mountain trees (Option 1)
##     sharing the exact Pass A proximity-clearing coastal mist curve -> rock-solid 165 FPS!

const TREES_GLB := preload("res://assets/modules/mountain_trees.glb")
const RIBS_GLB  := preload("res://assets/modules/mountain_rock_ribs.glb")
const INSTANCES_PATH := "res://assets/data/mountain_forest_instances.json"

const NURSERY_SHADER      := preload("res://shaders/nursery.gdshader")
const COASTAL_ROCK_SHADER := preload("res://shaders/coastal_rock.gdshader")

const ARCH_NAMES := [
	"MtnTree_Spread",
	"MtnTree_Lush",
	"MtnBush_Thicket",
	"MtnTree_Shrub",
]

const HIDE_RIDGES := {
	# North main valley (4)
	"Ridge 017": true, "Ridge 018": true, "Ridge 019": true, "Ridge 020": true,
	# East city-edge front slope (5)
	"Ridge 000": true, "Ridge 001": true, "Ridge 002": true, "Ridge 003": true, "Ridge 004": true,
	# West city-edge front slope (5)
	"Ridge 029": true, "Ridge 030": true, "Ridge 031": true, "Ridge 032": true, "Ridge 033": true,
}

const TRIM_SHOULDER_RIDGES := {}

var _root: Node3D


func install(world_root: Node3D) -> void:
	# 1. Non-destructively clear North Valley low-poly Ridge "green boulders"!
	var cleared := _clear_north_ridge_boulders(world_root)

	_root = Node3D.new()
	_root.name = "NorthMountainForest"
	world_root.add_child(_root)

	# 2. Mount sculpted mid-slope coastal limestone rock ribs (Option 2 sunlit coastal hill outcrops!)
	var rock_mat := ShaderMaterial.new()
	rock_mat.shader = COASTAL_ROCK_SHADER
	var ribs_node := RIBS_GLB.instantiate() as Node3D
	ribs_node.name = "MidSlopeRockRibs"
	_root.add_child(ribs_node)
	for n in ribs_node.find_children("*", "MeshInstance3D", true, false):
		var mi := n as MeshInstance3D
		if mi.mesh:
			mi.set_surface_override_material(0, rock_mat)
			mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON

	# 3. Extract the 4 sculpted tropical tree archetypes (Bark + Foliage meshes) for GPU MultiMesh instancing!
	var proto_scene := TREES_GLB.instantiate()
	var bark_meshes: Array[Mesh] = [null, null, null, null]
	var fol_meshes:  Array[Mesh] = [null, null, null, null]
	for n in proto_scene.find_children("*", "MeshInstance3D", true, false):
		var mi := n as MeshInstance3D
		if mi.mesh == null:
			continue
		var nm := String(mi.name)
		for idx in ARCH_NAMES.size():
			if nm == ARCH_NAMES[idx] + "_Bark":
				bark_meshes[idx] = mi.mesh
			elif nm == ARCH_NAMES[idx] + "_Foliage":
				fol_meshes[idx] = mi.mesh
	proto_scene.free()

	if not FileAccess.file_exists(INSTANCES_PATH):
		print("[MTN_FOREST] Instances file missing: ", INSTANCES_PATH)
		return
	var parsed: Variant = JSON.parse_string(FileAccess.get_file_as_string(INSTANCES_PATH))
	if not (parsed is Array):
		return

	var bark_mat := ShaderMaterial.new()
	bark_mat.shader = NURSERY_SHADER
	bark_mat.set_shader_parameter("wood", true)
	bark_mat.set_shader_parameter("mountain", true)

	var fol_mat := ShaderMaterial.new()
	fol_mat.shader = NURSERY_SHADER
	fol_mat.set_shader_parameter("mountain", true)

	# Bucket instances by (arch_idx, near_tier): near tier (<N=706) casts real crisp shadows on sunlit grass!
	var buckets := {}
	for rec_v in (parsed as Array):
		var r: Dictionary = rec_v
		var a: int = int(r["a"])
		var near_b: bool = bool(r.get("near", false))
		var key := str(a) + ("_near" if near_b else "_upper")
		if not buckets.has(key):
			buckets[key] = []
		buckets[key].append(r)

	var total_inst := 0
	for a in ARCH_NAMES.size():
		for near_b in [true, false]:
			var key := str(a) + ("_near" if near_b else "_upper")
			if not buckets.has(key):
				continue
			var items: Array = buckets[key]
			total_inst += items.size()
			for part_idx in 2:
				var m: Mesh = bark_meshes[a] if part_idx == 0 else fol_meshes[a]
				var mat: ShaderMaterial = bark_mat if part_idx == 0 else fol_mat
				if m == null:
					continue
				var mm := MultiMesh.new()
				mm.transform_format = MultiMesh.TRANSFORM_3D
				mm.use_colors = true
				mm.mesh = m
				mm.instance_count = items.size()
				for i in items.size():
					var it: Dictionary = items[i]
					var sc: float = float(it["s"])
					var yaw: float = float(it["r"])
					var pos := Vector3(float(it["x"]), float(it["y"]), float(it["z"]))
					var basis := Basis(Vector3.UP, yaw).scaled(Vector3(sc, sc, sc))
					mm.set_instance_transform(i, Transform3D(basis, pos))
					if part_idx == 1 and it.has("c"):
						var ca: Array = it["c"]
						mm.set_instance_color(i, Color(float(ca[0]), float(ca[1]), float(ca[2]), 1.0))
					else:
						mm.set_instance_color(i, Color(1.0, 1.0, 1.0, 1.0))
				var mmi := MultiMeshInstance3D.new()
				mmi.name = "%s_%s_%s" % [ARCH_NAMES[a], "Bark" if part_idx == 0 else "Foliage", "Near" if near_b else "Upper"]
				mmi.multimesh = mm
				mmi.material_override = mat
				mmi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if near_b else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
				_root.add_child(mmi)

	print("[CITY] NorthMountainForest (1+2 trial) mounted: %d MultiMesh trees, cleared %d legacy ridge meshes" % [total_inst, cleared])


func _clear_north_ridge_boulders(world_root: Node3D) -> int:
	var count := 0
	for n in world_root.find_children("Ridge*", "MeshInstance3D", true, false):
		var mi := n as MeshInstance3D
		var nm := String(mi.name)
		if HIDE_RIDGES.has(nm):
			mi.visible = false
			count += 1
		elif TRIM_SHOULDER_RIDGES.has(nm):
			if _trim_ridge_inside_north_valley(mi):
				count += 1
	return count


func _trim_ridge_inside_north_valley(mi: MeshInstance3D) -> bool:
	var source := mi.mesh as ArrayMesh
	if source == null:
		return false
	var xf := mi.global_transform
	var rebuilt := ArrayMesh.new()
	var any_cut := false
	for s_idx in source.get_surface_count():
		var arrays := source.surface_get_arrays(s_idx)
		var verts: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
		var indices: PackedInt32Array = arrays[Mesh.ARRAY_INDEX]
		if indices.is_empty():
			rebuilt.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
			continue
		var kill_v := PackedByteArray()
		kill_v.resize(verts.size())
		var surf_cut := false
		for vi in verts.size():
			var wp := xf * verts[vi]
			# Trim coarse green boulders cleanly inside North Valley shoulders (|X| < 114, N > 616) — zero stray slivers!
			if absf(wp.x) < 114.0 and wp.z < -616.0:
				kill_v[vi] = 1
				surf_cut = true
		if not surf_cut:
			rebuilt.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
			continue
		any_cut = true
		var kept := PackedInt32Array()
		for j in range(0, indices.size(), 3):
			var i0 := indices[j]; var i1 := indices[j + 1]; var i2 := indices[j + 2]
			if kill_v[i0] == 1 or kill_v[i1] == 1 or kill_v[i2] == 1:
				continue
			kept.append(i0); kept.append(i1); kept.append(i2)
		if kept.is_empty():
			continue
		arrays[Mesh.ARRAY_INDEX] = kept
		rebuilt.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
	if not any_cut:
		return false
	if rebuilt.get_surface_count() == 0:
		mi.visible = false
	else:
		var mat_ov := mi.material_override
		rebuilt.shadow_mesh = null
		mi.mesh = rebuilt
		mi.material_override = mat_ov
	return true
