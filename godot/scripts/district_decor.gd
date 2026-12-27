extends Node3D
class_name DistrictDecorPopulator

## Roof furniture is fitted to the actual outline of each occupied lot.
## B hides only the furniture, never the roof, the sign or a rail bearing.
const GARDENS := preload("res://assets/modules/roof_gardens.glb")
const OLD_HOUSINGS := ["HCream", "HDenim", "RBody"]
const APARTMENTS := ["小巷 · 柠檬黄 · 街屋", "水阶北 · 青瓷 · 街屋", "水阶南 · 冰橙 · 街屋"]
var decor_visible := true


static func clean_apartment_roofs(zone: Node) -> void:
	# Before trimesh generation, remove just the legacy vent surfaces.
	for mi: MeshInstance3D in zone.find_children("*", "MeshInstance3D", true, false):
		var pipes := mi.name.begins_with("小楼 · 壁灯、落水管和屋顶排风")
		if not pipes and not String(mi.name) in APARTMENTS:
			continue
		var local := mi.mesh.duplicate() as ArrayMesh
		local.shadow_mesh = null
		for i in range(local.get_surface_count()-1, -1, -1):
			var key := local.surface_get_material(i).resource_name
			if key in OLD_HOUSINGS or (pipes and key == "HSalt"):
				local.surface_remove(i)
		mi.mesh = local


func populate(look: RefCounted) -> int:
	var roofs := GARDENS.instantiate()
	add_child(roofs)
	var pieces := roofs.find_children("*", "MeshInstance3D", true, false)
	for part: MeshInstance3D in pieces:
		look.apply_to(part, true)
		part.visibility_range_end = 220.0
		part.visibility_range_end_margin = 18.0
		part.lod_bias = .74
	return pieces.size()


func toggle_visible() -> bool:
	decor_visible = not decor_visible
	visible = decor_visible
	return decor_visible
