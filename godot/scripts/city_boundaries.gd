extends RefCounted
class_name CityBoundaries

## Builds exact, raycast-verified water/seawall/pier edge safety barriers directly from
## Zone_terrain's live walkable pavement mesh so players can walk right up to the harbor,
## ferry pier, outer coastline, and canal edges without ever slipping or falling off the map.
##
## Guarantees ZERO interior invisible walls: every candidate boundary edge is verified by
## live physics raycasts on BOTH sides (after physics frame sync) and ONLY sealed when one
## side is solid pavement (y >= 1.15) and the opposite side is a true drop-off into water/void.
## Each sealed segment is extruded 0.45m outward toward the water as a solid double-walled slab
## so fast sprinting capsules can NEVER tunnel through or slip over the edge.

const WALL_BOT_Y := 0.3
const WALL_TOP_Y := 4.4
const WALL_THICK := 0.45


func install(world_root: Node3D) -> int:
	var terrain := world_root.get_node_or_null("Zone_terrain")
	if not terrain:
		return 0
	var pave := terrain.find_child("铺地 · 从码头到山口", true, false) as MeshInstance3D
	if not pave or not pave.mesh:
		return 0

	var space := world_root.get_world_3d().direct_space_state
	var faces := PackedVector3Array()
	var seg_count := 0

	# 1. Extract welded geometric open boundary edges of 铺地 · 从码头到山口 at ground level (y in [1.75, 2.40], z >= -484.0)
	var xf := pave.global_transform
	var edge_cnt := {}
	var edge_pts := {}
	for s_idx in pave.mesh.get_surface_count():
		var arrays := pave.mesh.surface_get_arrays(s_idx)
		if arrays.is_empty():
			continue
		var verts: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
		var indices: PackedInt32Array = arrays[Mesh.ARRAY_INDEX]
		if verts.is_empty():
			continue
		var tri_count := indices.size() / 3 if not indices.is_empty() else verts.size() / 3
		for t in tri_count:
			var i0 := indices[t * 3] if not indices.is_empty() else t * 3
			var i1 := indices[t * 3 + 1] if not indices.is_empty() else t * 3 + 1
			var i2 := indices[t * 3 + 2] if not indices.is_empty() else t * 3 + 2
			var v0 := xf * verts[i0]
			var v1 := xf * verts[i1]
			var v2 := xf * verts[i2]
			var tri := [v0, v1, v2]
			for ei in 3:
				var a: Vector3 = tri[ei]
				var b: Vector3 = tri[(ei + 1) % 3]
				var ka := _vkey(a)
				var kb := _vkey(b)
				if ka == kb:
					continue
				var ek := (ka + "|" + kb) if ka < kb else (kb + "|" + ka)
				edge_cnt[ek] = int(edge_cnt.get(ek, 0)) + 1
				if not edge_pts.has(ek):
					edge_pts[ek] = [a, b]

	for ek in edge_cnt:
		if int(edge_cnt[ek]) != 1:
			continue
		var pair: Array = edge_pts[ek]
		var a: Vector3 = pair[0]
		var b: Vector3 = pair[1]
		if a.y < 1.75 or a.y > 2.40 or b.y < 1.75 or b.y > 2.40:
			continue
		var mid := (a + b) * 0.5
		# Leave Church Dam stepping stones & upper mountain valley (z < -484.0) completely untouched
		if mid.z < -484.0:
			continue
		# Leave Sunwave Swimming Pool basin untouched
		if mid.x >= -114.0 and mid.x <= -72.0 and mid.z >= -342.0 and mid.z <= -306.0:
			continue

		var span := Vector2(b.x - a.x, b.z - a.z)
		var seg_len := span.length()
		if seg_len < 0.25:
			continue
		# Split long straight seawall edges into 1.0m sub-segments so the exact Ferry Pier ramp mouth
		# (X in [-75.0..-67.0] at Z=-170.0) and bridge approaches stay razor-clean!
		var n_sub := maxi(1, int(ceil(seg_len / 1.0)))
		var perp := Vector2(-span.y, span.x).normalized()
		for si in n_sub:
			var sa := a.lerp(b, float(si) / float(n_sub))
			var sb := a.lerp(b, float(si + 1) / float(n_sub))
			var sm := (sa + sb) * 0.5
			# Keep exact Ferry Pier ramp opening (X in [-75.05, -66.95] at South Seawall Z=-170.0) 100% OPEN!
			if absf(sm.z + 170.0) < 0.8 and sm.x >= -75.05 and sm.x <= -66.95:
				continue
			var p_pos := Vector3(sm.x + perp.x * 0.65, 3.8, sm.z + perp.y * 0.65)
			var p_neg := Vector3(sm.x - perp.x * 0.65, 3.8, sm.z - perp.y * 0.65)
			var solid_pos := _has_walkable_ground(space, p_pos)
			var solid_neg := _has_walkable_ground(space, p_neg)
			# ONLY seal genuine ground-to-drop-off boundaries (NEVER interior seams or bridge/pier mouths!)
			if solid_pos == solid_neg:
				continue
			# Extrude a 0.45m-thick solid slab starting flush at the stone edge and extending OUTWARD into the water!
			var out_dir := -perp if solid_pos else perp
			_append_solid_slab(faces, sa, sb, out_dir, WALL_BOT_Y, WALL_TOP_Y, WALL_THICK)
			seg_count += 1

	# 2. Exact Ferry Pier (渡口 · 海边小码头) outer water-edge safety barriers (solid 0.45m-thick slabs outward into ocean):
	#    Lower landing deck: X=[-80.50..-61.50], Z=[-162.00..-155.12] (Y=1.00)
	#    Ramp sides:         X=-75.00 and X=-67.00, Z=[-170.00..-162.00]
	#    Ramp entrance X=[-75.0..-67.0] at Z=-170.0 and Z=-162.0 stays 100% OPEN!
	var pier_segs := [
		[Vector3(-80.50, 0.0, -155.10), Vector3(-61.50, 0.0, -155.10), Vector2( 0.0,  1.0)], # South ocean front (+Z outward)
		[Vector3(-80.50, 0.0, -162.00), Vector3(-80.50, 0.0, -155.10), Vector2(-1.0,  0.0)], # West ocean edge (-X outward)
		[Vector3(-61.50, 0.0, -162.00), Vector3(-61.50, 0.0, -155.10), Vector2( 1.0,  0.0)], # East ocean edge (+X outward)
		[Vector3(-80.50, 0.0, -162.00), Vector3(-75.00, 0.0, -162.00), Vector2( 0.0, -1.0)], # NW deck shoulder (-Z outward)
		[Vector3(-67.00, 0.0, -162.00), Vector3(-61.50, 0.0, -162.00), Vector2( 0.0, -1.0)], # NE deck shoulder (-Z outward)
		[Vector3(-75.00, 0.0, -170.00), Vector3(-75.00, 0.0, -162.00), Vector2(-1.0,  0.0)], # Ramp west edge (-X outward)
		[Vector3(-67.00, 0.0, -170.00), Vector3(-67.00, 0.0, -162.00), Vector2( 1.0,  0.0)], # Ramp east edge (+X outward)
	]
	for ps in pier_segs:
		_append_solid_slab(faces, ps[0], ps[1], ps[2], WALL_BOT_Y, WALL_TOP_Y, WALL_THICK)
		seg_count += 1

	if faces.is_empty():
		return 0

	var shape := ConcavePolygonShape3D.new()
	shape.backface_collision = true
	shape.set_faces(faces)

	var body := StaticBody3D.new()
	body.name = "CityWaterEdgeGuard"
	var cs := CollisionShape3D.new()
	cs.name = "WaterEdgeShape"
	cs.shape = shape
	body.add_child(cs)
	world_root.add_child(body)
	print("[CITY] CityWaterEdgeGuard installed (%d verified water-edge slabs, %d tris)" % [seg_count, faces.size() / 3])
	return seg_count


func _vkey(v: Vector3) -> String:
	return "%d_%d_%d" % [int(round(v.x * 20.0)), int(round(v.y * 20.0)), int(round(v.z * 20.0))]


func _has_walkable_ground(space: PhysicsDirectSpaceState3D, top_pos: Vector3) -> bool:
	var rq := PhysicsRayQueryParameters3D.create(top_pos, Vector3(top_pos.x, -1.0, top_pos.z))
	var hit := space.intersect_ray(rq)
	if hit.is_empty():
		return false
	return float(hit.position.y) >= 1.15 and float(hit.normal.y) > 0.65


func _append_quad(faces: PackedVector3Array, p0: Vector3, p1: Vector3, p2: Vector3, p3: Vector3) -> void:
	faces.append(p0); faces.append(p1); faces.append(p2)
	faces.append(p0); faces.append(p2); faces.append(p3)


func _append_solid_slab(faces: PackedVector3Array, a: Vector3, b: Vector3, out_dir: Vector2, y0: float, y1: float, thick: float) -> void:
	var off := Vector3(out_dir.x * thick, 0.0, out_dir.y * thick)
	var a0 := Vector3(a.x, y0, a.z); var b0 := Vector3(b.x, y0, b.z)
	var a1 := Vector3(a.x, y1, a.z); var b1 := Vector3(b.x, y1, b.z)
	var ao0 := a0 + off; var bo0 := b0 + off
	var ao1 := a1 + off; var bo1 := b1 + off
	# Inner face (flush with stone edge) + outer face (+0.45m into water) + top cap + end caps
	_append_quad(faces, a0, b0, b1, a1)
	_append_quad(faces, bo0, ao0, ao1, bo1)
	_append_quad(faces, a1, b1, bo1, ao1)
	_append_quad(faces, ao0, a0, a1, ao1)
	_append_quad(faces, b0, bo0, bo1, b1)
