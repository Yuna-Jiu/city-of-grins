extends RefCounted
class_name VenueSigns

## Mounts standalone true-3D beveled Blender signage GLBs onto Fascia anchors
## and shades them with the exact city_paint.gdshader via CityLook (zero sticker look,
## zero modification to shared building .glb files).

const SPECS := {
	"糖 果 铺": {
		"min_height": 0.70,
		"glb": "res://assets/signs/sign_candy.glb",
		"offset": Vector3.ZERO,
		"extra": {
			"glb": "res://assets/signs/sign_candy_crest.glb",
			"offset": Vector3(0.0, 1.98, -2.165),
		},
	},
	"冰淇淋屋": {
		"min_height": 0.55,
		"glb": "res://assets/signs/sign_icecream.glb",
		"offset": Vector3.ZERO,
	},
	"赌   场": {
		"min_height": 0.70,
		"glb": "res://assets/signs/sign_casino.glb",
		"offset": Vector3.ZERO,
	},
	"医   院": {
		"min_height": 0.80,
		"glb": "res://assets/signs/sign_hospital.glb",
		"offset": Vector3.ZERO,
	},
	"游  戏  厅": {
		"min_height": 0.90,
		"glb": "res://assets/signs/sign_arcade.glb",
		"offset": Vector3.ZERO,
	},
	"花 店": {
		"min_height": 0.45,
		"glb": "res://assets/signs/sign_florist.glb",
		"offset": Vector3.ZERO,
	},
	"咖啡座": {
		"min_height": 0.55,
		"glb": "res://assets/signs/sign_cafe.glb",
		"offset": Vector3.ZERO,
	},
	"海 边 电 影 馆": {
		"min_height": 0.90,
		"glb": "res://assets/signs/sign_cinema.glb",
		"offset": Vector3.ZERO,
	},
	"放 映 间": {
		"min_height": 0.70,
		"glb": "res://assets/signs/sign_screen.glb",
		"offset": Vector3.ZERO,
	},
	"唱 片 行": {
		"min_height": 0.55,
		"glb": "res://assets/signs/sign_records.glb",
		"offset": Vector3.ZERO,
	},
	"轮 滑 行": {
		"min_height": 0.60,
		"glb": "res://assets/signs/sign_skateshop.glb",
		"offset": Vector3.ZERO,
	},
	"广 播 站": {
		"min_height": 0.65,
		"glb": "res://assets/signs/sign_radio.glb",
		"offset": Vector3.ZERO,
	},
	"山 口 旅 店": {
		"min_height": 0.50,
		"glb": "res://assets/signs/sign_lodge.glb",
		"offset": Vector3.ZERO,
	},
	"海 滨 俱 乐 部": {
		"min_height": 0.25,
		"glb": "res://assets/signs/sign_lido.glb",
		"offset": Vector3.ZERO,
	},
	"赛 书 图 书 馆": {
		"min_height": 0.80,
		"glb": "res://assets/signs/sign_library.glb",
		"offset": Vector3.ZERO,
	},
	"弹 珠 博 物 馆": {
		"min_height": 0.80,
		"glb": "res://assets/signs/sign_museum.glb",
		"offset": Vector3.ZERO,
	},
	"双 人 旱 冰 场": {
		"min_height": 0.70,
		"glb": "res://assets/signs/sign_matchmaking.glb",
		"offset": Vector3.ZERO,
	},
	"租赁": {
		"min_height": 0.25,
		"glb": "res://assets/signs/sign_rink_rental.glb",
		"offset": Vector3.ZERO,
	},
	"文 明 礼 让 示 范 总 站": {
		"min_height": 0.70,
		"glb": "res://assets/signs/sign_terminal.glb",
		"offset": Vector3.ZERO,
	},
	# 预制待命：如后续放回街区即自动挂接真 3D 立体招牌
	"乐队排练房": {
		"min_height": 0.55,
		"glb": "res://assets/signs/sign_band.glb",
		"offset": Vector3.ZERO,
	},
	"乐 队 排 练 房": {
		"min_height": 0.55,
		"glb": "res://assets/signs/sign_band.glb",
		"offset": Vector3.ZERO,
	},
	"舞   厅": {
		"min_height": 0.70,
		"glb": "res://assets/signs/sign_ballroom.glb",
		"offset": Vector3.ZERO,
	},
	"舞 厅": {
		"min_height": 0.70,
		"glb": "res://assets/signs/sign_ballroom.glb",
		"offset": Vector3.ZERO,
	},
}


static func try_mount(holder: Node3D, info: Dictionary, city_look: RefCounted = null) -> bool:
	var caption := String(info.get("caption", ""))
	if not SPECS.has(caption):
		return false
	var spec: Dictionary = SPECS[caption]
	var anchor_h := float(info.get("height", 0.0))
	if anchor_h < float(spec.get("min_height", 0.0)):
		return false

	_mount_glb(holder, "立体招牌", String(spec["glb"]), spec.get("offset", Vector3.ZERO) as Vector3, city_look)
	if spec.has("extra"):
		var ex: Dictionary = spec["extra"]
		_mount_glb(holder, "立体上墙徽章", String(ex["glb"]), ex.get("offset", Vector3.ZERO) as Vector3, city_look)
	return true


static func strip_quay_legacy_sign(quay: Node) -> void:
	var awning := quay.find_child("渡 · 洗衣房 • 门楣、釉砖与霓虹牌", true, false) as MeshInstance3D
	if awning == null or not (awning.mesh is ArrayMesh):
		return
	var src := awning.mesh as ArrayMesh
	var dst := ArrayMesh.new()
	var stripped := false
	for s in src.get_surface_count():
		var mat := src.surface_get_material(s)
		var mname := mat.resource_name if mat else ""
		var sname := src.surface_get_name(s)
		if mname == "10 · tube" or sname == "10 · tube":
			stripped = true
			continue
		var arrs := src.surface_get_arrays(s)
		var prim := src.surface_get_primitive_type(s)
		dst.add_surface_from_arrays(prim, arrs)
		var new_idx := dst.get_surface_count() - 1
		if mat:
			dst.surface_set_material(new_idx, mat)
		if not sname.is_empty():
			dst.surface_set_name(new_idx, sname)
	if stripped:
		awning.mesh = dst


static func mount_quay_signs(quay: Node, city_look: RefCounted = null) -> void:
	_mount_glb(quay, "立体招牌 · 自助洗衣", "res://assets/signs/sign_laundry.glb", Vector3(-49.629, 5.632, -178.919), city_look)


static func mount_grove_signs(world_root: Node3D, city_look: RefCounted = null) -> void:
	var grove := world_root.get_node_or_null("PrivateGrove") as Node3D
	if grove == null:
		return
	_mount_glb(grove, "立体招牌 · 翠岭包场处", "res://assets/signs/sign_grove_pavilion.glb", Vector3(17.2, 15.42, -626.25), city_look)
	_mount_glb(grove, "立体招牌 · 翠岭入口", "res://assets/signs/sign_grove_arch.glb", Vector3(31.2, 13.54, -639.4), city_look)
	_mount_glb(grove, "立体招牌 · 一级循环水闸", "res://assets/signs/sign_grove_culvert.glb", Vector3(-3.53, 14.28, -641.885), city_look)


static func _mount_glb(parent: Node3D, node_name: String, glb_path: String, offset: Vector3, city_look: RefCounted) -> void:
	if not ResourceLoader.exists(glb_path):
		push_warning("[VenueSigns] Missing 3D sign GLB: " + glb_path)
		return
	var packed := load(glb_path) as PackedScene
	if packed == null:
		push_warning("[VenueSigns] Failed to load 3D sign GLB: " + glb_path)
		return
	var inst := packed.instantiate()
	inst.name = node_name
	inst.position = offset
	parent.add_child(inst)
	_apply_city_look(inst, city_look)


static func _apply_city_look(node: Node, city_look: RefCounted) -> void:
	if node is MeshInstance3D:
		var mi := node as MeshInstance3D
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON
		if city_look and mi.mesh:
			city_look.call("apply_to", mi, false, "")
	for child in node.get_children():
		_apply_city_look(child, city_look)
