extends SubViewport

## The clinic sees its own room. From the casino only the glass layer remains.
## The reflected eye uses the bounds of the exported pane as its projection plane.
const MIRROR_LAYER := 1 << 19
var _pane: MeshInstance3D
var _eye: Camera3D
var _extent: Vector2


func _ready() -> void:
	_pane = get_parent() as MeshInstance3D
	var bounds := _pane.get_aabb()
	_extent = Vector2(bounds.size.x, bounds.size.y)
	_pane.position += bounds.get_center()
	_pane.layers = MIRROR_LAYER
	_pane.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	size = Vector2i(1024, roundi(1024.0 * _extent.y / _extent.x))
	render_target_update_mode = SubViewport.UPDATE_DISABLED
	disable_3d = false
	positional_shadow_atlas_size = 0
	_eye = Camera3D.new()
	_eye.cull_mask &= ~MIRROR_LAYER
	_eye.keep_aspect = Camera3D.KEEP_HEIGHT
	_eye.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	add_child(_eye)
	var silver := StandardMaterial3D.new()
	silver.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	silver.albedo_color = Color(0.79, 0.92, 0.93)
	silver.albedo_texture = get_texture()
	silver.uv1_scale = Vector3(-1, 1, 1)
	silver.uv1_offset = Vector3(1, 0, 0)
	var quad := QuadMesh.new()
	quad.size = _extent
	quad.material = silver
	_pane.mesh = quad
	process_priority = 10


func _process(_delta: float) -> void:
	var camera := _pane.get_viewport().get_camera_3d()
	if not camera:
		return
	var at := _pane.to_local(camera.global_position)
	if at.z < 0.08 or at.z > 49.0 or absf(at.x) > 16.5 or absf(at.y) > 2.65:
		return
	# A sliver is visible through the off-centre door from the queue outside.
	# Project the pane onto that wall and skip the pass once it misses the door.
	if at.z > 9.7:
		var t := 9.7 / at.z
		var half_span := (1.0 - t) * _extent.x * 0.5
		if absf(at.x * t - 7.16) > 1.9 + half_span:
			return
	if -camera.global_basis.z.dot(_pane.global_basis.z) > 0.86:
		return
	var reflected := Vector3(at.x, at.y, -at.z)
	_eye.global_transform = _pane.global_transform * Transform3D(Basis(Vector3.UP, PI), reflected)
	# Clipping just beyond the glass keeps the other room out of the reflection.
	var near_plane := at.z + 0.045
	var scale_at_near := near_plane / at.z
	_eye.set_frustum(_extent.y * scale_at_near, Vector2(at.x, -at.y) * scale_at_near,
		near_plane, near_plane + 26.0)
	render_target_update_mode = SubViewport.UPDATE_ONCE
