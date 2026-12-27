extends RefCounted

## Use the same four bank profiles as the exported quay walls. Only replace
## the old paint layers once the original structural colliders have been made.
const START := 170
const TIP := 464
const END := 514
const STEP := 2
const ROWS := (END - START) / STEP + 1

func apply(terrain: Node3D, look: RefCounted) -> void:
	var grid := Image.create(ROWS, 1, false, Image.FORMAT_RGBAF)
	var walls: Array[MeshInstance3D] = []
	var old_paint: Array[MeshInstance3D] = []
	var ground: MeshInstance3D
	var alley: MeshInstance3D
	var coast: MeshInstance3D
	var channel: MeshInstance3D
	var highlights: MeshInstance3D
	for node in terrain.find_children("*", "MeshInstance3D", true, false):
		var mi := node as MeshInstance3D
		if mi.name.begins_with("岸墙与分色"):
			var bank := String(mi.name).right(1).to_int() - 1
			if bank < 0 or bank > 3 or not _read_edge(mi, bank, grid):
				push_warning("Missing river profile: " + mi.name)
				return
			walls.append(mi)
		elif mi.name.begins_with("河面 ·"):
			channel = mi
		elif mi.name.begins_with("碎光 ·"):
			highlights = mi
		elif mi.name.begins_with("潮水边 ·"):
			old_paint.append(mi)
		elif mi.name.begins_with("水纹小巷 ·"):
			alley = mi
		elif mi.name.begins_with("海岸 · 舷窗外"):
			coast = mi
		elif mi.name.begins_with("铺地 · 从码头到山口"):
			ground = mi
	if not ground or not coast or walls.size() != 4:
		push_warning("River walk: incomplete terrain, keeping original paving.")
		return
	var stone := ground.get_active_material(0) as ShaderMaterial
	if not stone or stone.get_shader_parameter("kind") != 54:
		push_warning("River walk: missing ground receiver.")
		return
	var edges := ImageTexture.create_from_image(grid)
	stone.set_shader_parameter("bank_edges", edges)
	stone.set_shader_parameter("upper_plan", preload("res://assets/data/upper_walk.png"))
	if channel:
		# The sun and foam are evaluated on the continuous water sheet.
		# Remove the old floating slivers, never the upstream water mesh.
		var source := channel.mesh as ArrayMesh
		var sheet := source.duplicate() as ArrayMesh
		var water: ShaderMaterial
		for i in range(source.get_surface_count()-1, -1, -1):
			if source.surface_get_material(i).resource_name == "RiverGlass":
				water = channel.get_active_material(i) as ShaderMaterial
			else:
				sheet.surface_remove(i)
		if water and sheet.get_surface_count() == 1:
			sheet.shadow_mesh = null
			channel.mesh = sheet
			channel.set_surface_override_material(0, water)
			water.set_shader_parameter("bank_edges", edges)
			water.set_shader_parameter("canal", true)
			if highlights:
				highlights.visible = false
	stone.set_shader_parameter("river_walk", true)
	for mi in old_paint:
		mi.visible = false
	if alley:
		# Baked into the same street surface, including its two round ends.
		alley.visible = false
	for wall in walls:
		_strip_paint(wall, look)
	_strip_paint(coast, look)
	_fix_bridge_zfighting(terrain, look)


func _read_edge(wall: MeshInstance3D, bank: int, grid: Image) -> bool:
	var found := {}
	var island := bank == 1 or bank == 2
	for i in wall.mesh.get_surface_count():
		if wall.mesh.surface_get_material(i).resource_name != "VSeaWall":
			continue
		var points: PackedVector3Array = wall.mesh.surface_get_arrays(i)[Mesh.ARRAY_VERTEX]
		for v in points:
			# The flat land's seawall coping starts 38 cm below street level.
			if absf(v.y - 1.62) > 0.026:
				continue
			var slot := roundi((-v.z - START) / STEP)
			if slot < 0 or slot >= ROWS:
				continue
			found[slot] = v.x
	var last := (TIP - START) / STEP if island else ROWS - 1
	for j in ROWS:
		var k := mini(j, last)
		if not found.has(k):
			return false
		var row := grid.get_pixel(j, 0)
		row[bank] = found[k]
		grid.set_pixel(j, 0, row)
	return true


func _above_grade(p: Vector3) -> bool:
	var height := p.y - 2.0 - clampf((-p.z-558.0)*.16,0.,8.)
	return height > .002 and height < .031


func _strip_paint(mi: MeshInstance3D, look: RefCounted) -> void:
	var source := mi.mesh
	var result := ArrayMesh.new()
	for i in source.get_surface_count():
		var mat := source.surface_get_material(i)
		var arrays := source.surface_get_arrays(i)
		var points: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
		var indices: PackedInt32Array = arrays[Mesh.ARRAY_INDEX]
		var kept := PackedInt32Array()
		for j in range(0, indices.size(), 3):
			var a := points[indices[j]]
			var b := points[indices[j+1]]
			var c := points[indices[j+2]]
			# Remove the old colour strips at both street grades.
			if _above_grade(a) and _above_grade(b) and _above_grade(c):
				continue
			kept.append(indices[j])
			kept.append(indices[j+1])
			kept.append(indices[j+2])
		if kept.is_empty():
			continue
		arrays[Mesh.ARRAY_INDEX] = kept
		result.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
		result.surface_set_material(result.get_surface_count()-1, mat)
	for i in source.get_surface_count():
		mi.set_surface_override_material(i, null)
	mi.mesh = result
	look.apply_to(mi)


func _fix_bridge_zfighting(terrain: Node3D, look: RefCounted) -> void:
	## Eliminate exact 0.000mm coplanar Z-fighting on all 6 canal bridges (01..06):
	##   1) Bridge VTile deck side wall (Y=1.438..2.014 / 9.438..10.014) shared the EXACT
	##      vertical plane with VMetal underside flange (Y=1.362..1.523 / 9.363..9.523) right
	##      below the colored side beam (1.508..1.715). Lifting VTile's bottom edge +0.092m to
	##      1.530 / 9.530 tucks it cleanly behind the colored beam above VMetal (ZERO overlap!).
	##   2) Thin 1.2cm top accent stripe on the deck (2.041..2.053) raised +0.009m on top face
	##      for crisp oblique-angle depth separation.
	const ACCENT_MATS := ["RSun", "RJade", "VSalmon", "HAzure", "RCandy", "VDeep"]
	for node in terrain.find_children("*", "MeshInstance3D", true, false):
		var mi := node as MeshInstance3D
		var nm := String(mi.name)
		if not (nm.begins_with("01 · ") or nm.begins_with("02 · ") or nm.begins_with("03 · ")
			or nm.begins_with("04 · ") or nm.begins_with("05 · ") or nm.begins_with("06 · ")):
			continue
		if not (mi.mesh is ArrayMesh):
			continue
		var is_upper := nm.begins_with("06 · ")
		var y_vtile_bot := 9.438 if is_upper else 1.438
		var y_stripe_top := 10.053 if is_upper else 2.053
		var src := mi.mesh as ArrayMesh
		var dst := ArrayMesh.new()
		var changed := false
		for s in src.get_surface_count():
			var mat := src.surface_get_material(s)
			var mname := mat.resource_name if mat else ""
			var arrs := src.surface_get_arrays(s)
			if mname == "VTile" or mname in ACCENT_MATS:
				var verts: PackedVector3Array = (arrs[Mesh.ARRAY_VERTEX] as PackedVector3Array).duplicate()
				var mod := false
				for vi in verts.size():
					var v := verts[vi]
					if mname == "VTile" and absf(v.y - y_vtile_bot) < 0.025:
						v.y += 0.092
						verts[vi] = v
						mod = true
					elif mname in ACCENT_MATS and absf(v.y - y_stripe_top) < 0.006:
						v.y += 0.009
						verts[vi] = v
						mod = true
				if mod:
					arrs[Mesh.ARRAY_VERTEX] = verts
					changed = true
			dst.add_surface_from_arrays(src.surface_get_primitive_type(s), arrs)
			dst.surface_set_material(s, mat)
		if changed:
			for s in src.get_surface_count():
				mi.set_surface_override_material(s, null)
			dst.shadow_mesh = null
			mi.mesh = dst
			look.apply_to(mi)
