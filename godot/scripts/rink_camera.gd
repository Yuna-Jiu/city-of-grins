extends Area3D

## Local to the wedding gate. The prop runs once per crossing.
var _bulb: MeshInstance3D
var _print: Node3D
var _cycle: Tween


func _ready() -> void:
	collision_layer = 0
	collision_mask = 1
	var gate := CollisionShape3D.new()
	var shape := BoxShape3D.new()
	shape.size = Vector3(1.62, 2.3, 1.74)
	gate.shape = shape
	gate.position = Vector3(0, 1.15, -0.65)
	add_child(gate)
	body_entered.connect(_expose)
	_bulb = _piece(self, Vector3(0, 2.286, -4.934), Vector3(0.99, 0.30, 0.022), Color(2.7, 2.2, 1.7))
	_bulb.hide()
	_print = Node3D.new()
	_print.name = "纪念相纸"
	_print.position = Vector3(0, 0.63, -4.737)
	add_child(_print)
	_piece(_print, Vector3.ZERO, Vector3(0.38, 0.009, 0.42), Color("fff5df"))
	_piece(_print, Vector3(0, 0.005, -0.02), Vector3(0.34, 0.002, 0.32), Color("28626a"))
	# The souvenir is a stylised print of an empty arch. No viewport readback.
	for i in 17:
		var t := PI * i / 16.0
		var tile := _piece(_print, Vector3(0.1 * cos(t), 0.007, 0.006 - 0.104 * sin(t)),
				Vector3(0.025, 0.002, 0.025), Color("ffd08b") if i % 2 else Color("ed644c"))
		tile.rotation.y = t
	for s in [-1.0, 1.0]:
		_piece(_print, Vector3(0.1 * s, 0.007, 0.045), Vector3(0.018, 0.002, 0.08), Color("fff0d1"))
	_print.hide()


func _piece(parent: Node, pos: Vector3, size: Vector3, ink: Color) -> MeshInstance3D:
	var obj := MeshInstance3D.new()
	var shape := BoxMesh.new()
	shape.size = size
	obj.mesh = shape
	obj.position = pos
	var mat := StandardMaterial3D.new()
	mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	mat.albedo_color = ink
	obj.material_override = mat
	obj.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	obj.visibility_range_end = 28
	parent.add_child(obj)
	return obj


func _expose(body: Node3D) -> void:
	if not body is TownPlayer or (_cycle and _cycle.is_running()):
		return
	_print.hide()
	_print.position = Vector3(0, 0.63, -4.951)
	_print.rotation.x = 0
	_bulb.show()
	_cycle = create_tween()
	_cycle.tween_interval(0.18)
	_cycle.tween_callback(_bulb.hide)
	_cycle.tween_interval(0.27)
	_cycle.tween_callback(_print.show)
	_cycle.tween_property(_print, "position:z", -4.54, 0.74)
	_cycle.tween_property(_print, "rotation:x", 0.53, 0.24)
	_cycle.parallel().tween_property(_print, "position", Vector3(0, 0.50, -4.45), 0.24)
	_cycle.tween_property(_print, "position", Vector3(0, 0.213, -4.36), 0.26).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
	_cycle.parallel().tween_property(_print, "rotation:x", 0.0, 0.26)
