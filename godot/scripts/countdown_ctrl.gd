extends Node3D
class_name CountdownController

## Drives the physical-fake countdown plaques:
## Painted-on "1428 天 09 时 42 分" never moves; only the 2 seven-segment seconds digits tick 59 -> 00 -> 59.

const DIGIT_PATTERNS := [63, 6, 91, 79, 102, 109, 125, 7, 127, 111]
const COLOR_ON := Color("ffcf51")
const COLOR_OFF := Color("52312d")

# digit -> bar -> Array[StandardMaterial3D]
var _segment_mats: Array = [[], []]
var _last_sec := -1
var _elapsed := 0.0


func _ready() -> void:
	for d in 2:
		var bars := []
		for _b in 7:
			bars.append([])
		_segment_mats[d] = bars


func register_sign_root(root: Node) -> void:
	_collect_materials(root)
	_apply_seconds(59)


func _collect_materials(node: Node) -> void:
	if node is MeshInstance3D:
		var mi := node as MeshInstance3D
		var mesh := mi.mesh
		if mesh:
			for s in mesh.get_surface_count():
				var mat := mi.get_active_material(s)
				if mat == null:
					continue
				var mname := mat.resource_name
				var idx := mname.find("seconds")
				if idx == -1:
					continue
				var suffix := mname.substr(idx + 7)
				var parts := suffix.split("_")
				if parts.size() != 2:
					continue
				var digit := int(parts[0])
				var bar := int(parts[1])
				if digit >= 0 and digit < 2 and bar >= 0 and bar < 7:
					var dup := mat.duplicate() as StandardMaterial3D
					if dup:
						dup.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
						dup.emission_enabled = false
						mi.set_surface_override_material(s, dup)
						_segment_mats[digit][bar].append(dup)
	for child in node.get_children():
		_collect_materials(child)


func _process(delta: float) -> void:
	_elapsed += delta
	var sec := 59 - (int(floor(_elapsed)) % 60)
	if sec != _last_sec:
		_last_sec = sec
		_apply_seconds(sec)


func _apply_seconds(sec: int) -> void:
	var digits := [sec / 10, sec % 10]
	for d in 2:
		var mask: int = DIGIT_PATTERNS[digits[d]]
		for bar in 7:
			var lit := (mask & (1 << bar)) != 0
			for mat in _segment_mats[d][bar]:
				var sm := mat as StandardMaterial3D
				if sm:
					sm.albedo_color = COLOR_ON if lit else COLOR_OFF
