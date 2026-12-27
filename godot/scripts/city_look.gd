extends RefCounted

## Convert the known city palette at load time. Original GLBs remain editable.
## The 14 seconds bars and any unrecognized materials stay under their own controllers.
const PAINT := preload("res://shaders/city_paint.gdshader")
const WATER := preload("res://shaders/stylized_water.gdshader")
const GLASS := preload("res://shaders/city_glass.gdshader")
const REEL := preload("res://assets/zones/zone_blast_lot_celebration.png")
const DEPTH := preload("res://assets/data/projector_depth.png")
const QUAY := preload("res://assets/data/quay_contact.png")
const POOL := preload("res://assets/data/pool_contact.png")

# City paint IDs from the original web palette, indexed by the exported Blender names.
const GROUPS := {
	0: ["09 A", "09 D", "09 E", "09 F", "09 G", "09 I", "09 K", "09 L", "09 T", "09 W", "10 · avocado",
		"10 · black", "10 · cedar", "10 · clockHood", "10 · clockOff", "10 · dark", "10 · fudge", "10 · grey",
		"10 · ink", "10 · iron", "10 · leaf", "10 · moss", "10 · pine", "10 · rubber", "10 · shade",
		"10 · shadow", "Apricot", "Aqua", "Ash", "Beige", "Berry", "Black", "Brittle", "Canal", "Chalk",
		"Clay", "Cocoa", "Cookie", "Coral", "Cork", "Cotton", "Cream", "DeckJoint", "Drop", "Dust", "Faded",
		"Fern", "Flag", "Flame", "Foam", "Foam.001", "Gold", "Grout", "HAzure", "HBrick", "HCotton", "HCream",
		"HCyan", "HDenim", "HDk", "HDusk", "HFoliage", "HHoney", "HIvory", "HJoint", "HMarsh", "HNatural",
		"HPine", "HPink", "HRose", "HSage", "HSalt", "HScreen", "HShade", "HSheet", "HSpruce", "HTerra",
		"Hull", "Ice", "Ink", "Joint", "Lagoon", "Lemon", "Lilac", "Lime", "Mango", "Melon", "Milk",
		"Milk.001", "Mint", "Mud", "Navy", "Ochre", "Oil", "OldLime", "Oxide", "PFog", "PPoppy", "PSalt",
		"PShell", "PSlat", "Pacific", "Pale", "Pool", "Porcelain", "RBody", "RSoft", "Rose", "Shade", "Shadow",
		"Sheet", "Silver", "Slate", "Slot", "Spray", "Stone", "Stone.001", "Tangerine", "Teal", "Terracotta",
		"Tile", "Tire", "Tomato", "VBeach", "VClay", "VCove", "VDeep", "VGrout", "VMetal", "VMoss", "VPlank",
		"VRoof", "VSalmon", "VSeaBand", "VSeaWall", "VShadow", "VStone", "VStraw", "VStucco", "VTile",
		"VTreeBirch", "VTreeDusk", "VTreeJoint", "VTreeLeaf", "VTreeMint", "VTreePine", "VTreeTwig", "VWash",
		"Vermilion", "Vinyl.001", "Water", "Wire", "Yellow"],
	1: ["Glass"],
	2: ["Window"],
	3: ["Sunroof"],
	5: ["Led"],
	6: ["09 Light", "10 · lamp11", "Lamp"],
	7: ["BlockOpal", "10 · paper11", "10 · tube", "HLamp", "Opal", "PGlow", "RGlow", "Warm"],
	8: ["Alum", "Brass", "Chrome", "DarkSteel", "PBrass", "RGold", "RInk", "RNickel", "RSteel", "Steel"],
	9: ["Store"],
	10: ["RClay0", "RClay1", "RClay2", "RClay3", "RClay4", "RCool0", "RCool1", "RCool2", "RCool3",
		"RStone0", "RStone1", "RStone2", "RStone3", "RStone4", "RTile0", "RTile1", "RTile2", "RTile3",
		"RTile4", "RTile5", "Road", "RoadShade", "Walk"],
	11: ["CourtAqua"],
	12: ["10 · oak", "10 · walnut", "Walnut", "Wood"],
	13: ["BlockStucco", "10 · agate", "10 · aqua", "10 · ash", "10 · biscuit", "10 · blush", "10 · boxwood", "10 · butter",
		"10 · cinder", "10 · cinemint", "10 · clockFace", "10 · clockPaint", "10 · clover", "10 · cream",
		"10 · cypress", "10 · lawn", "10 · limestone", "10 · maple", "10 · maple2", "10 · maple3",
		"10 · melon", "10 · milk", "10 · mint", "10 · mist", "10 · oxide", "10 · paving", "10 · plaster",
		"10 · rose", "10 · sage", "10 · salt", "10 · scald", "10 · soft", "10 · soot", "10 · steel",
		"10 · stripe", "10 · surf", "10 · tarmac", "10 · travertine", "10 · wheat", "HBlush", "HButter",
		"HPeach", "HSky", "HTea", "Paint"],
	14: ["BlockGlaze", "09 B", "09 C", "09 J", "09 M", "09 R", "09 Y", "10 · ballorange", "10 · blue", "10 · china",
		"10 · clay", "10 · clockRim", "10 · coral", "10 · custard", "10 · gold", "10 · green", "10 · jade",
		"10 · lemon", "10 · orange", "10 · peach", "10 · pink", "10 · pool", "10 · red", "10 · ruby",
		"10 · rust", "10 · sea", "10 · sky", "10 · snow", "10 · tangerine", "10 · wine", "Glazed", "PEnamel",
		"PMilk", "PReed", "PinkRing", "RBlue", "RCandy", "RJade", "RNori", "RPapaya", "RPorc", "RPunch",
		"RSun", "Rubber", "SeaGlass", "Vinyl"],
	20: ["Beat0"],
	21: ["Beat1"],
	22: ["Beat2"],
	23: ["Beat3"],
	24: ["09 Glass", "Pearl0"],
	25: ["Pearl1"],
	26: ["Pearl2"],
	27: ["Pearl3"],
	30: ["Bath0", "Bath1", "Bath2", "Bath3", "Bath4", "Bath5"],
	31: ["BathWall0", "BathWall1", "BathWall2", "BathWall3", "BathWall4"],
	32: ["Stoneware0", "Stoneware1", "Stoneware2", "Stoneware3", "Stoneware4"],
	33: ["VHills0", "VHills1", "VHills2", "VHills3", "VHills4", "VHills5", "VHills6", "VHills7"],
	34: ["leaf0", "leaf1", "leaf10", "leaf11", "leaf12", "leaf13", "leaf14", "leaf15", "leaf2", "leaf3",
		"leaf4", "leaf5", "leaf6", "leaf7", "leaf8", "leaf9"],
	35: ["RiverGlass", "Sea"],
	36: ["RiverGlint"],
	37: ["RiverFoam"],
	38: ["RGlass", "RLens"],
	39: ["BlockWindow", "10 · window", "10 · windowlit", "HPanes0", "HPanes1", "HPanes2", "HPanes3", "HPanes4", "VWindow0",
		"VWindow1", "VWindow2", "VWindow3"],
	40: ["09 Au", "09 Br", "09 Chrome", "10 · bronze", "10 · chrome11", "10 · nickel"],
	41: ["09 Bub", "09 Ice", "09 Lo", "09 Milk", "09 Rouge", "09 Roy", "09 Silk", "09 Soda", "09 Sor",
		"10 · bulb"],
	42: ["09 Aqua", "09 Burst", "09 Sunray", "09 Twinkle"],
	43: ["10 · prism"],
	44: ["10 · ghost", "10 · patina", "10 · phosphor"],
	45: ["10 · screen", "10 · sleep"],
	46: ["10 · glint"],
	47: ["10 · filmCanvas"],
	50: ["BlockStone"],
	51: ["BlockWood"],
	52: ["BlockMetal"],
	53: ["BlockRoof"],
	55: ["BlockPorch"],
	56: ["BlockForecourt"],
	57: ["BlockWalk"],
	62: ["10 · shaft"],
}

# Unlit source pigments behind the projected texture, used only for the facade.
const WALL_COLORS := {
	"10 · avocado": Color("87b446"),
	"10 · butter": Color("ffe485"),
	"10 · cinemint": Color("9fdacf"),
	"10 · clay": Color("c45639"),
	"10 · cream": Color("ffe9bb"),
	"10 · gold": Color("ffac1f"),
	"10 · green": Color("179f8e"),
	"10 · leaf": Color("488955"),
	"10 · lemon": Color("ffdb52"),
	"10 · melon": Color("f7ab8b"),
	"10 · mint": Color("62b5ad"),
	"10 · mist": Color("cedfce"),
	"10 · pine": Color("215f49"),
	"10 · plaster": Color("fadbae"),
	"10 · red": Color("ee3834"),
	"10 · rose": Color("f69b86"),
	"10 · sea": Color("11757b"),
	"10 · window": Color("437b8a"),
}

var _kinds := {}
var _cache := {}


func _init() -> void:
	for kind in GROUPS:
		for label in GROUPS[kind]:
			_kinds[label] = kind


func apply_to(mi: MeshInstance3D, architecture: bool = false, zone: String = "") -> void:
	for index in mi.mesh.get_surface_count():
		var src := mi.get_active_material(index) as StandardMaterial3D
		if not src:
			continue
		var label := src.resource_name
		var key := label.trim_prefix("放映 · ")
		if not _kinds.has(key):
			continue
		var projected := label != key
		if projected and not WALL_COLORS.has(key):
			continue
		var kind: int = _kinds[key]
		# Only the outdoor paving receives courses. The same pigments also
		# occur on parapets, signs, houses and the celebration mechanisms.
		if key == "VStone" and mi.name.begins_with("铺地 · 从码头到山口"):
			kind = 54
		elif mi.name.begins_with("岸墙与分色") and key in ["VMetal", "VSeaWall"]:
			kind = 63
		elif mi.name.begins_with("岸墙与分色") and key in ["VTile", "VWash", "VClay"]:
			kind = 58
		elif mi.name.begins_with("前院 · 分块路面") and key in ["Road", "RoadShade", "Walk"]:
			kind = 56
		elif mi.name.begins_with("海岸、岛尖与两岸的铺花") and key in ["VTile", "VWash", "VSeaBand", "VBeach", "RSun"]:
			kind = 58
		elif mi.name.begins_with("海岸 · 舷窗外") and key in ["VTile", "VWash"]:
			kind = 56
		elif mi.name.begins_with("渡口 · 海边小码头") and key in ["Chalk", "Tile"]:
			kind = 58
		elif "露台瓷砖" in mi.name and key == "10 · cream":
			kind = 55
		elif key.begins_with("RStone") and ("桥" in mi.name or "水纹小巷" in mi.name or "潮水边" in mi.name):
			kind = 59
		elif mi.name.begins_with("06 · 山涧桥") and key in ["VTile", "VPlank", "VDeep"]:
			kind = 64 if key == "VPlank" else (65 if key == "VTile" else 66)
		elif key == "VPlank" and "桥" in mi.name:
			kind = 12
		# Use just the top face of the old residential slabs. Their ivory
		# material also appears on doors, sills and interior ceilings.
		var roof_height := -1.0
		if key == "HIvory" and mi.name.begins_with("岸上 · ") and mi.name.ends_with("号住宅"):
			roof_height = mi.mesh.get_aabb().end.y - 2.0
		elif mi.name.ends_with(" · 街屋") and key in ["HButter", "HSky", "HPeach"]:
			roof_height = mi.mesh.get_aabb().end.y + mi.position.y - 2.0
		var pigment: Color = WALL_COLORS[key] if projected else src.albedo_color
		if kind == 47:
			pigment = Color("fff0cc")
		elif src.albedo_texture and not projected:
			continue
		if key == "10 · lamp11" and "沿河霓虹招牌" in mi.name:
			kind = 48
		var festa_craft := (zone == "sky_festa" and kind in [0, 14, 40, 41]) or (mi.name.begins_with("05 · 庆典桥") and key in ["RCandy", "RPorc", "RSun"])
		var cache_key := label + pigment.to_html() + str(kind) + str(architecture) + ":" + str(festa_craft) + ":" + str(roof_height) + ":" + (zone if zone in ["pool", "quay"] else "")
		if not _cache.has(cache_key):
			_cache[cache_key] = _create_material(label, kind, pigment, projected, zone)
			if _cache[cache_key].shader == PAINT:
				_cache[cache_key].set_shader_parameter("architectural_finish", architecture)
				_cache[cache_key].set_shader_parameter("festa_craft", festa_craft)
				_cache[cache_key].set_shader_parameter("roof_height", roof_height)
		mi.set_surface_override_material(index, _cache[cache_key])


func _create_material(label: String, kind: int, color: Color, projected: bool, zone: String) -> ShaderMaterial:
	var mat := ShaderMaterial.new()
	mat.resource_name = label
	if kind >= 35 and kind <= 37:
		mat.shader = WATER
	else:
		if kind in [1, 2, 3, 43, 62]:
			mat.shader = GLASS
		else:
			mat.shader = PAINT
			if label.begins_with("Block"):
				mat.set_shader_parameter("use_vertex_paint", true)
			# Each legacy contact bake contains a grey background outside
			# the venue. Unassigned samplers are white on the shared streets.
			if zone == "quay":
				mat.set_shader_parameter("quay_contact", QUAY)
			elif zone == "pool":
				mat.set_shader_parameter("pool_contact", POOL)
			if projected or kind == 47:
				mat.set_shader_parameter("receives_film", true)
				mat.set_shader_parameter("film", REEL)
				mat.set_shader_parameter("first_surface", DEPTH)
		mat.set_shader_parameter("pigment", Vector3(color.r, color.g, color.b))
	mat.set_shader_parameter("kind", kind)
	return mat
