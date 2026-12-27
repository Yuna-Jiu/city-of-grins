extends RefCounted

## Two short ceramic borders follow the shop corners. The long stretch between
## them stays bare. All inlays share the surrounding city's sunlight and shade.
const PAINT := preload("res://shaders/city_paint.gdshader")
const JADE := Color("349f95")
const FOAM := Color("8bcfc0")
const RED := Color("df6551")
const HONEY := Color("edac49")
const SHELL := Color("fff0c6")
const LEVEL := 2.016

var _surface: SurfaceTool

func build(world: Node3D) -> void:
	_corner(world, "洗衣房 · 雏菊釉砖", Vector2(-46.45, -181.73), Vector2.RIGHT, 3.24, 10.25, 9.52, false)
	_corner(world, "入场口 · 星芒釉砖", Vector2(-49.69, -256.96), Vector2.UP, 3.32, 8.68, 0.0, true)


func _corner(world: Node3D, label: String, center: Vector2, direction: Vector2, radius: float, lead: float, tail: float, lot: bool) -> void:
	_surface = SurfaceTool.new()
	_surface.begin(Mesh.PRIMITIVE_TRIANGLES)
	_surface.set_normal(Vector3.UP)
	var total := lead + radius * PI / 2.0 + tail
	var steps := roundi(total / 0.335)
	var primary := RED if lot else JADE
	var secondary := HONEY if lot else FOAM
	if lot:
		var edge := _frame(center, direction, radius, -lead)
		var cap := _frame(center, direction, radius, -lead - 0.062)
		_strip(cap, edge, -0.29, 0.29, primary)
	for j in steps:
		var a := (j + 0.017) * total / steps
		var b := (j + 0.983) * total / steps
		var p := _frame(center, direction, radius, a - lead)
		var q := _frame(center, direction, radius, b - lead)
		_strip(p, q, -0.29, -0.228, primary)
		_strip(p, q, 0.228, 0.29, primary)
		if j % 2 == 0:
			_strip(p, q, -0.178, 0.178, secondary)
			if lot and j == 0:
				_diamond(_frame(center, direction, radius, (a + b) * 0.5 - lead), 0.105, SHELL)
		else:
			_strip(p, q, -0.178, 0.178, SHELL)
			var mid := _frame(center, direction, radius, (a + b) * 0.5 - lead)
			_diamond(mid, 0.105, primary)
	var accent := _frame(center, direction, radius, radius * PI / 4.0)
	_badge(accent.origin, lot)
	var decoration := MeshInstance3D.new()
	decoration.name = label
	decoration.mesh = _surface.commit()
	decoration.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	decoration.visibility_range_end = 62.0
	var glaze := ShaderMaterial.new()
	glaze.shader = PAINT
	glaze.set_shader_parameter("kind", 49)
	decoration.material_override = glaze
	world.add_child(decoration)


func _frame(center: Vector2, direction: Vector2, radius: float, s: float) -> Transform2D:
	var arc := clampf(s, 0.0, radius * PI * 0.5)
	var tangent := direction.rotated(-arc / radius)
	var outer := tangent.rotated(PI / 2.0)
	return Transform2D(tangent, outer, center + radius * outer + (s - arc) * tangent)


func _strip(a: Transform2D, b: Transform2D, lo: float, hi: float, dye: Color) -> void:
	var l := a.origin + a.y * lo
	var r := a.origin + a.y * hi
	var u := b.origin + b.y * lo
	var v := b.origin + b.y * hi
	_tri(l, u, v, dye, LEVEL)
	_tri(l, v, r, dye, LEVEL)


func _diamond(frame: Transform2D, r: float, dye: Color) -> void:
	var o := frame.origin
	_tri(o - frame.x*r, o - frame.y*r, o + frame.x*r, dye, LEVEL + 0.002)
	_tri(o + frame.x*r, o + frame.y*r, o - frame.x*r, dye, LEVEL + 0.002)


func _badge(center: Vector2, lot: bool) -> void:
	# Echo the white daisy above the machines and the little burst on the marquee.
	var primary := RED if lot else JADE
	var secondary := HONEY if lot else FOAM
	for i in 48:
		var a := Vector2.from_angle(TAU * i / 48.0)
		var b := Vector2.from_angle(TAU * (i + 1) / 48.0)
		_tri(center, center + a*0.832, center + b*0.832, SHELL, LEVEL + 0.004)
		_tri(center, center + a*0.761, center + b*0.761, primary, LEVEL + 0.006)
		_tri(center, center + a*0.625, center + b*0.625, secondary, LEVEL + 0.008)
		_tri(center, center + a*0.155, center + b*0.155, HONEY if not lot else RED, LEVEL + 0.013)
	for i in 8:
		var axis := Vector2.from_angle(TAU * i / 8.0 + 0.22)
		var side := axis.orthogonal()
		if lot:
			var reach := 0.598 if i % 2 == 0 else 0.392
			_tri(center + side*0.135, center + axis*reach, center - side*0.135, SHELL, LEVEL + 0.01)
		else:
			var petal := center + axis * 0.349
			for k in 12:
				var a := Vector2.from_angle(TAU * k / 12.0)
				var b := Vector2.from_angle(TAU * (k+1) / 12.0)
				_tri(petal, petal + axis*a.x*0.204 + side*a.y*0.104, petal + axis*b.x*0.204 + side*b.y*0.104, SHELL, LEVEL + 0.01)


func _tri(a: Vector2, b: Vector2, c: Vector2, dye: Color, y: float) -> void:
	_surface.set_color(dye)
	_surface.add_vertex(Vector3(a.x, y, a.y))
	_surface.add_vertex(Vector3(b.x, y, b.y))
	_surface.add_vertex(Vector3(c.x, y, c.y))
