extends RefCounted

## The city exports batch lamps, pennants, planters and old tree parts together.
## Keep source resources intact. Pool overrides are preserved on the surviving faces.
const NURSERY := preload("res://assets/modules/street_nursery.glb")
const BOTANIC := preload("res://shaders/nursery.gdshader")

var _leaves: ShaderMaterial
var _bark: ShaderMaterial
var _boughs: ShaderMaterial
var _sprays: Array[GeometryInstance3D] = []


func remove_legacy(zone: Node) -> void:
	for part: MeshInstance3D in zone.find_children("*", "MeshInstance3D", true, false):
		var source := part.mesh as ArrayMesh
		if source == null:
			continue
		var label := String(part.name)
		var deciduous := label.begins_with("树池 · 阔叶") or label.begins_with("阔叶遮荫树 · 螺栓基脚")
		var palm := label.begins_with("棕榈 · 圆台") or label.begins_with("Coastal palm ")
		if "成片的树冠" in label or label.begins_with("棕榈 · 叶片") or label.begins_with("椰叶 · ") or label.begins_with("Frond-"):
			part.visible = false
			for sb in part.find_children("*", "StaticBody3D", true, false):
				var b := sb as StaticBody3D
				b.collision_layer = 0
				b.collision_mask = 0
				for ch in b.get_children():
					if ch is CollisionShape3D:
						(ch as CollisionShape3D).disabled = true
			continue
		var cut: Array[int] = []
		for i in source.get_surface_count():
			var mat := source.surface_get_material(i)
			if not mat:
				continue
			var key := mat.resource_name
			if key.begins_with("VTree") or (deciduous and (key.begins_with("leaf") or key in ["Fern", "Wood", "Walnut"])) or (palm and key in ["Wood", "Walnut", "Cocoa", "Beige", "Alum"]):
				cut.append(i)
		if cut.is_empty():
			continue
		if cut.size() == source.get_surface_count():
			part.visible = false
			continue
		var retained: Array[Material] = []
		for i in source.get_surface_count():
			if i not in cut:
				retained.append(part.get_surface_override_material(i))
		var local := source.duplicate() as ArrayMesh
		# A baked shadow mesh would continue to draw the old solid crowns.
		local.shadow_mesh = null
		cut.reverse()
		for i in cut:
			local.surface_remove(i)
		part.mesh = local
		for i in retained.size():
			part.set_surface_override_material(i, retained[i])


func plant(parent: Node3D) -> void:
	_leaves = ShaderMaterial.new()
	_leaves.shader = BOTANIC
	_leaves.resource_name = "MAT_Nursery_Foliage"
	_bark = _leaves.duplicate() as ShaderMaterial
	_bark.resource_name = "MAT_Nursery_Bark"
	_bark.set_shader_parameter("wood", true)
	_boughs = _leaves.duplicate() as ShaderMaterial
	_boughs.resource_name = "MAT_Nursery_Inner"
	_boughs.set_shader_parameter("inner", true)
	var palm := _bark.duplicate() as ShaderMaterial
	palm.set_shader_parameter("palm_bark", true)
	var soil := _bark.duplicate() as ShaderMaterial
	soil.set_shader_parameter("mulch", true)
	var ridge := _leaves.duplicate() as ShaderMaterial
	ridge.set_shader_parameter("ridge", true)
	var planted := NURSERY.instantiate()
	parent.add_child(planted)
	var count := 0
	for part: MeshInstance3D in planted.find_children("*", "MeshInstance3D", true, false):
		var label := String(part.name)
		if label.begins_with("Ridge"):
			part.material_override = ridge
			part.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			part.lod_bias = .52
			continue
		if label.begins_with("Soil"):
			part.material_override = soil
			part.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			continue
		var wood := palm if label.begins_with("Palm") else _bark
		for i in part.mesh.get_surface_count():
			var source := part.mesh.surface_get_material(i)
			var foliage := _leaves if label.begins_with("Spray") or label.begins_with("Palm") else _boughs
			part.set_surface_override_material(i, wood if "Bark" in source.resource_name else foliage)
		if label.begins_with("Spray"):
			_sprays.append(part)
			part.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		elif label.begins_with("Grove"):
			part.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			part.lod_bias = 0.42
		else:
			count += 1
	set_quality(false)
	print("[CITY] Nursery: %d street plantings, %d detail meshes" % [count,_sprays.size()])


func set_quality(low: bool) -> void:
	for part in _sprays:
		part.visibility_range_end = 25.0 if low else 63.0
		part.visibility_range_end_margin = 4.0
