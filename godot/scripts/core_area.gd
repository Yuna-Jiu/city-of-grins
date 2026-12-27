extends Node3D
class_name CoreAreaBuilder

## First exterior pass for the core area.
## The existing dam and towers stay untouched. This layer clarifies the approach
## from Celebration Bridge and splits the two bank routes without blocking the gate.

const CREAM := Color("fff3d4")
const PAPER := Color("f6e6bd")
const TEAL := Color("4da99e")
const MINT := Color("8bd7c6")
const CORAL := Color("e87567")
const GOLD := Color("e4ad45")
const BRASS := Color("b96b35")
const INK := Color("163c3e")

const GROUND_Y := 2.055
const TRIM_Y := 2.095

var _root: Node3D
var _colliders: StaticBody3D


func build() -> void:
	if get_node_or_null("CoreGround"):
		return
	_root = Node3D.new()
	_root.name = "CoreGround"
	add_child(_root)
	_colliders = StaticBody3D.new()
	_colliders.name = "CoreGroundColliders"
	_root.add_child(_colliders)

	_build_central_spine()
	_build_route_split()
	_build_bank_markers()
	_build_dam_edge()
	_build_sanctuary_front()


func _material(color: Color, unshaded := false) -> StandardMaterial3D:
	var mat := StandardMaterial3D.new()
	mat.albedo_color = color
	mat.roughness = 0.74
	if unshaded:
		mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	return mat


func _box(name: String, pos: Vector3, size: Vector3, color: Color, solid := false, unshaded := false) -> MeshInstance3D:
	var obj := MeshInstance3D.new()
	obj.name = name
	var mesh := BoxMesh.new()
	mesh.size = size
	mesh.material = _material(color, unshaded)
	obj.mesh = mesh
	obj.position = pos
	_root.add_child(obj)
	if solid:
		var shape := CollisionShape3D.new()
		var box := BoxShape3D.new()
		box.size = size
		shape.shape = box
		shape.position = pos
		_colliders.add_child(shape)
	return obj


func _cylinder(name: String, pos: Vector3, radius: float, height: float, color: Color, segments := 48) -> MeshInstance3D:
	var obj := MeshInstance3D.new()
	obj.name = name
	var mesh := CylinderMesh.new()
	mesh.top_radius = radius
	mesh.bottom_radius = radius
	mesh.height = height
	mesh.radial_segments = segments
	mesh.material = _material(color)
	obj.mesh = mesh
	obj.position = pos
	_root.add_child(obj)
	return obj


func _front_disc(name: String, pos: Vector3, radius: float, depth: float, color: Color, unshaded := false) -> MeshInstance3D:
	var obj := _cylinder(name, pos, radius, depth, color, 64)
	obj.rotation.x = PI * 0.5
	if unshaded:
		var mat: StandardMaterial3D = obj.mesh.material as StandardMaterial3D
		mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	return obj


func _low_dome(name: String, pos: Vector3, radius: float, height: float, color: Color) -> MeshInstance3D:
	var obj := MeshInstance3D.new()
	obj.name = name
	var mesh := SphereMesh.new()
	mesh.radius = radius
	mesh.height = height
	mesh.radial_segments = 64
	mesh.rings = 24
	mesh.material = _material(color)
	obj.mesh = mesh
	obj.position = pos
	obj.scale = Vector3(1.0, 0.62, 1.0)
	_root.add_child(obj)
	return obj


func _segment(name: String, a: Vector3, b: Vector3, width: float, height: float, color: Color, unshaded := false) -> MeshInstance3D:
	var delta := b - a
	var length := Vector2(delta.x, delta.z).length()
	var obj := _box(name, (a + b) * 0.5, Vector3(width, height, length), color, false, unshaded)
	obj.rotation.y = atan2(delta.x, delta.z)
	return obj


func _label(name: String, text: String, pos: Vector3, color: Color) -> void:
	var label := Label3D.new()
	label.name = name
	label.text = text
	label.font_size = 52
	label.modulate = color
	label.outline_size = 10
	label.outline_modulate = INK
	label.pixel_size = 0.0045
	label.visibility_range_end = 46.0
	label.position = pos
	label.rotation.y = PI
	_root.add_child(label)


func _build_central_spine() -> void:
	# A calm cream spine carries the player from the bridge toward the dam.
	_segment("坝前 · 公共前场", Vector3(0, GROUND_Y + .012, -486.4), Vector3(0, GROUND_Y + .012, -499.5), 10.8, .032, CREAM)
	_segment("坝前 · 中央导向带", Vector3(0, GROUND_Y + .032, -486.4), Vector3(0, GROUND_Y + .032, -499.5), 5.4, .035, PAPER)
	_segment("坝前 · 中央黄铜边", Vector3(-2.82, TRIM_Y, -486.4), Vector3(-2.82, TRIM_Y, -499.5), .09, .045, GOLD, true)
	_segment("坝前 · 中央黄铜边 2", Vector3(2.82, TRIM_Y, -486.4), Vector3(2.82, TRIM_Y, -499.5), .09, .045, GOLD, true)

	# Three quiet medallions make the direction legible from a distance.
	for i in 3:
		var z := -490.5 - float(i) * 4.4
		_cylinder("坝前 · 导向圆章 %d" % i, Vector3(0, GROUND_Y + .05, z), .92, .055, TEAL if i == 1 else GOLD)
		_cylinder("坝前 · 导向圆章内圈 %d" % i, Vector3(0, GROUND_Y + .081, z), .48, .024, CREAM)


func _build_route_split() -> void:
	# The split begins after the bridge sightline is established. The center remains open.
	var split := Vector3(0, GROUND_Y + .023, -499.0)
	_segment("西岸 · 分流色带", split, Vector3(-25.0, GROUND_Y + .023, -502.6), 2.6, .045, MINT)
	_segment("东岸 · 分流色带", split, Vector3(25.0, GROUND_Y + .023, -502.6), 2.6, .045, CORAL)
	_segment("西岸 · 黄铜边", Vector3(-1.55, TRIM_Y, -499.0), Vector3(-25.8, TRIM_Y, -502.6), .10, .06, GOLD, true)
	_segment("东岸 · 黄铜边", Vector3(1.55, TRIM_Y, -499.0), Vector3(25.8, TRIM_Y, -502.6), .10, .06, GOLD, true)
	_label("西岸 · 入口提示", "西岸馆区", Vector3(-11.0, 2.55, -500.2), MINT)
	_label("东岸 · 入口提示", "东岸馆区", Vector3(11.0, 2.55, -500.2), CORAL)


func _build_bank_markers() -> void:
	# Low markers sit outside the walking lane and keep the dam visible between them.
	for side in [-1.0, 1.0]:
		var x: float = side * 13.2
		var color := MINT if side < 0.0 else CORAL
		_box("核心区 · 分流柱", Vector3(x, 2.72, -496.4), Vector3(.30, 1.30, .30), color, true)
		_box("核心区 · 分流柱金环", Vector3(x, 3.10, -496.4), Vector3(.42, .10, .42), GOLD, false, true)
		_box("核心区 · 分流柱底座", Vector3(x, 2.20, -496.4), Vector3(.86, .20, .86), CREAM, true)


func _build_dam_edge() -> void:
	# A low, broken edge frames the water mouth and leaves a direct route to the towers.
	_segment("水口前 · 西侧矮沿", Vector3(-22.0, 2.24, -501.2), Vector3(-34.0, 2.24, -502.6), .42, .42, CREAM, false)
	_segment("水口前 · 东侧矮沿", Vector3(22.0, 2.24, -501.2), Vector3(34.0, 2.24, -502.6), .42, .42, CREAM, false)
	_segment("水口前 · 西侧金边", Vector3(-22.0, 2.46, -501.2), Vector3(-34.0, 2.46, -502.6), .12, .10, GOLD, true)
	_segment("水口前 · 东侧金边", Vector3(22.0, 2.46, -501.2), Vector3(34.0, 2.46, -502.6), .12, .10, GOLD, true)
	# Small central disc keeps the approach ceremonial without becoming a new landmark.
	_cylinder("水口前 · 中央浅台", Vector3(0, 2.11, -500.8), 3.9, .10, CREAM)
	_cylinder("水口前 · 中央浅台内圈", Vector3(0, 2.17, -500.8), 3.2, .030, TEAL, 64)
	_segment("水口前 · 中央留口", Vector3(-2.4, 2.22, -500.8), Vector3(2.4, 2.22, -500.8), .55, .08, PAPER, true)


func _build_sanctuary_front() -> void:
	# A restrained church-like front is attached to the existing dam wall. The
	# low dome sits behind the tower silhouette and reads only as the player nears.
	var front_z: float = -501.70
	var crown_z: float = -501.34
	_box("双塔水坝 · 中央圣殿基座", Vector3(0, 10.7, front_z), Vector3(18.0, 15.0, .72), CREAM, false)
	_box("双塔水坝 · 中央圣殿暗台", Vector3(0, 18.2, front_z - .04), Vector3(14.4, 2.0, .82), BRASS, false, true)

	# The dome is deliberately low and partially buried in the dam face.
	_low_dome("双塔水坝 · 半藏低穹顶", Vector3(0, 27.0, crown_z), 7.9, 8.4, PAPER)
	_front_disc("双塔水坝 · 中央圆窗外环", Vector3(0, 27.3, front_z - .46), 2.75, .16, GOLD, true)
	_front_disc("双塔水坝 · 中央圆窗内圈", Vector3(0, 27.3, front_z - .56), 2.05, .12, TEAL, true)
	_front_disc("双塔水坝 · 中央圆窗留白", Vector3(0, 27.3, front_z - .64), 1.34, .08, CREAM, true)

	# Four ribs echo the cathedral reference while keeping the dam's engineering mass.
	for side in [-1.0, 1.0]:
		for band in [0.0, 1.0]:
			var x: float = side * (5.2 + band * 2.25)
			var top_y: float = 33.4 - band * 1.1
			_segment("双塔水坝 · 对称肋架", Vector3(x, 20.2, front_z - .66), Vector3(side * (3.1 + band * 1.1), top_y, crown_z - .32), .22, .34, GOLD, true)
			_box("双塔水坝 · 肋架底座", Vector3(x, 20.5, front_z - .73), Vector3(.58, .72, .42), BRASS, false, true)

	# A narrow central gate keeps the approach readable and preserves the direct axis.
	_box("双塔水坝 · 中央门洞暗框", Vector3(0, 7.1, front_z - .48), Vector3(5.2, 8.1, .24), INK, false, true)
	_box("双塔水坝 · 中央门洞亮框", Vector3(0, 7.1, front_z - .62), Vector3(4.55, 7.45, .12), GOLD, false, true)
	_box("双塔水坝 · 门洞内光", Vector3(0, 7.1, front_z - .70), Vector3(3.92, 6.84, .08), TEAL, false, true)


