extends RefCounted
class_name TownUIWidgets

## Direction 1 Tactile Print & Vintage Seaside Guidebook vector widgets for 嗤笑之城.
## Zero external image dependencies, crisp resolution-independent antialiasing, strictly honors DESIGN.md
## (geometric coastal daisies, ornate guilloche ticket printwork & vintage rubber stamps — zero anthropomorphic smileys).

const TICKET_SHADER := preload("res://shaders/ui_paper_ticket.gdshader")
const TICKET_HALF_SHADER := preload("res://shaders/ui_ticket_half.gdshader")
const HAND_TEAR_SHADER := preload("res://shaders/ui_hand_tear_3d.gdshader")


class PaperTicketBg extends ColorRect:
	var _mat: ShaderMaterial

	func _init(
		paper_col := Color("faf2df"),
		outer_col := Color("144a52eb"),
		inner_col := Color("d94d3b88"),
		notch_r := 6.5,
		corner_r := 6.0,
		margin_px := 5.0,
		inner_inset := 4.5,
		stub_split_x := -1.0,
		v_notches := false
	) -> void:
		mouse_filter = Control.MOUSE_FILTER_IGNORE
		set_anchors_preset(Control.PRESET_FULL_RECT)
		_mat = ShaderMaterial.new()
		_mat.shader = TICKET_SHADER
		_mat.set_shader_parameter("paper_color", paper_col)
		_mat.set_shader_parameter("outer_ink", outer_col)
		_mat.set_shader_parameter("inner_ink", inner_col)
		_mat.set_shader_parameter("notch_radius", notch_r)
		_mat.set_shader_parameter("corner_radius", corner_r)
		_mat.set_shader_parameter("margin_px", margin_px)
		_mat.set_shader_parameter("inner_inset", inner_inset)
		_mat.set_shader_parameter("stub_split_x", stub_split_x)
		_mat.set_shader_parameter("vertical_notches", v_notches)
		material = _mat
		resized.connect(_sync_size)

	func set_colors(paper_col: Color, outer_col: Color, inner_col: Color) -> void:
		_mat.set_shader_parameter("paper_color", paper_col)
		_mat.set_shader_parameter("outer_ink", outer_col)
		_mat.set_shader_parameter("inner_ink", inner_col)

	func _notification(what: int) -> void:
		if what == NOTIFICATION_RESIZED or what == NOTIFICATION_VISIBILITY_CHANGED:
			_sync_size()

	func _sync_size() -> void:
		if _mat and size.x > 1.0 and size.y > 1.0:
			_mat.set_shader_parameter("box_size", size)


class TicketHalfBg extends ColorRect:
	## Physical split-half 300gsm boarding pass backing with real perforated pinholes that unzip when torn!
	var _mat: ShaderMaterial

	func _init(side: int, margin_px := 18.0) -> void:
		mouse_filter = Control.MOUSE_FILTER_IGNORE
		set_anchors_preset(Control.PRESET_FULL_RECT)
		_mat = ShaderMaterial.new()
		_mat.shader = TICKET_HALF_SHADER
		_mat.set_shader_parameter("half_side", side)
		_mat.set_shader_parameter("margin_px", margin_px)
		_mat.set_shader_parameter("tear_progress", 0.0)
		_mat.set_shader_parameter("shadow_lift", 1.0)
		material = _mat
		resized.connect(_sync_size)

	func set_tear(progress: float) -> void:
		if _mat:
			_mat.set_shader_parameter("tear_progress", clampf(progress, 0.0, 1.0))

	func set_lift(lift: float) -> void:
		if _mat:
			_mat.set_shader_parameter("shadow_lift", lift)

	func _notification(what: int) -> void:
		if what == NOTIFICATION_RESIZED or what == NOTIFICATION_VISIBILITY_CHANGED:
			_sync_size()

	func _sync_size() -> void:
		if _mat and size.x > 1.0 and size.y > 1.0:
			_mat.set_shader_parameter("box_size", size)


class TicketGuillocheOverlay extends Control:
	## Ornate 1960s luxury steamship / railway boarding-pass engraved printwork:
	## double filigree borders, art-deco corner rosettes, faint giant daisy watermark,
	## conductor validation punch marks, and vintage barcode styling on the tear-off stub.
	var _side: int
	var _margin: float
	var _font: Font

	func _init(side: int, font: Font, margin_px := 18.0) -> void:
		_side = side
		_font = font
		_margin = margin_px
		mouse_filter = Control.MOUSE_FILTER_IGNORE
		set_anchors_preset(Control.PRESET_FULL_RECT)

	func _draw() -> void:
		var w := size.x
		var h := size.y
		if w < 40.0 or h < 40.0:
			return
		var teal := Color("134c54")
		var teal_soft := Color("134c5452")
		var coral := Color("d64b39")
		var coral_soft := Color("d64b3999")
		var brass := Color("c49238")
		var brass_soft := Color("c4923866")

		var x0 := (_margin + 12.0) if _side == 0 else 14.0
		var x1 := (w - 14.0) if _side == 0 else (w - _margin - 12.0)
		var y0 := _margin + 12.0
		var y1 := h - _margin - 12.0
		var cy := (y0 + y1) * 0.5

		# 1. Faint large embossed geometric 12-petal daisy watermark in the paper background!
		if _side == 0:
			var wm_c := Vector2(x0 + 235.0, cy + 16.0)
			var wm_r := 178.0
			var wm_col := Color(0.74, 0.57, 0.25, 0.085)
			draw_arc(wm_c, wm_r, 0.0, TAU, 64, wm_col, 1.5, true)
			draw_arc(wm_c, wm_r - 12.0, 0.0, TAU, 64, wm_col, 1.0, true)
			for i in 12:
				var a := i * TAU / 12.0
				var d_dir := Vector2(cos(a), sin(a))
				var perp := Vector2(-d_dir.y, d_dir.x)
				var pts := PackedVector2Array([
					wm_c + d_dir * 42.0 - perp * 14.0,
					wm_c + d_dir * 120.0 - perp * 22.0,
					wm_c + d_dir * (wm_r - 14.0),
					wm_c + d_dir * 120.0 + perp * 22.0,
					wm_c + d_dir * 42.0 + perp * 14.0,
				])
				draw_polyline(pts, wm_col, 1.4, true)
			draw_arc(wm_c, 42.0, 0.0, TAU, 36, wm_col, 1.6, true)
			draw_arc(wm_c, 22.0, 0.0, TAU, 28, wm_col, 1.1, true)
		else:
			var wm_c := Vector2((x0 + x1) * 0.5, cy - 10.0)
			var wm_col := Color(0.08, 0.30, 0.33, 0.06)
			draw_arc(wm_c, 128.0, 0.0, TAU, 48, wm_col, 1.4, true)
			draw_arc(wm_c, 108.0, 0.0, TAU, 48, wm_col, 1.0, true)
			for i in 16:
				var a := i * TAU / 16.0
				draw_line(wm_c + Vector2(cos(a), sin(a)) * 108.0, wm_c + Vector2(cos(a), sin(a)) * 128.0, wm_col, 1.0, true)

		# 2. Double ornamental engraved printing frame (leaving gap around outer conductor thumb notch!)
		var notch_gap := 30.0
		# Top & Bottom double rules
		draw_line(Vector2(x0, y0), Vector2(x1, y0), teal, 2.2, true)
		draw_line(Vector2(x0, y1), Vector2(x1, y1), teal, 2.2, true)
		draw_line(Vector2(x0 + 5.0, y0 + 5.0), Vector2(x1 - 5.0, y0 + 5.0), coral_soft, 1.2, true)
		draw_line(Vector2(x0 + 5.0, y1 - 5.0), Vector2(x1 - 5.0, y1 - 5.0), coral_soft, 1.2, true)

		# Outer vertical edge (split cleanly above & below the semicircular conductor thumb notch!)
		var outer_x := x0 if _side == 0 else x1
		var inner_shift := 5.0 if _side == 0 else -5.0
		draw_line(Vector2(outer_x, y0), Vector2(outer_x, cy - notch_gap), teal, 2.2, true)
		draw_line(Vector2(outer_x, cy + notch_gap), Vector2(outer_x, y1), teal, 2.2, true)
		draw_line(Vector2(outer_x + inner_shift, y0 + 5.0), Vector2(outer_x + inner_shift, cy - notch_gap - 2.0), coral_soft, 1.2, true)
		draw_line(Vector2(outer_x + inner_shift, cy + notch_gap + 2.0), Vector2(outer_x + inner_shift, y1 - 5.0), coral_soft, 1.2, true)
		# Delicate scalloped brass dots flanking the conductor thumb notch
		draw_circle(Vector2(outer_x + inner_shift * 2.2, cy - notch_gap - 5.0), 2.5, brass)
		draw_circle(Vector2(outer_x + inner_shift * 2.2, cy + notch_gap + 5.0), 2.5, brass)

		# Seam-side inner closing hairline (frames the printed area neatly right beside the perforations!)
		var seam_inner_x := x1 if _side == 0 else x0
		draw_line(Vector2(seam_inner_x, y0 + 8.0), Vector2(seam_inner_x, y1 - 8.0), brass_soft, 1.2, true)

		# 3. Delicate repeating guilloche bead/diamond frieze along top and bottom border strips!
		var step := 18.0
		var bx := x0 + 28.0
		while bx < x1 - 24.0:
			for by: float in [y0 + 2.5, y1 - 2.5]:
				var dpts := PackedVector2Array([
					Vector2(bx, by - 2.2),
					Vector2(bx + 2.6, by),
					Vector2(bx, by + 2.2),
					Vector2(bx - 2.6, by),
				])
				draw_colored_polygon(dpts, brass_soft)
			bx += step

		# 4. Ornate art-deco corner rosettes on the outer two corners of each half!
		var sx_dir := 1.0 if _side == 0 else -1.0
		for corner_y_pair in [[y0, 1.0], [y1, -1.0]]:
			var corner_y: float = corner_y_pair[0]
			var sy_dir: float = corner_y_pair[1]
			var cpos := Vector2(outer_x + sx_dir * 13.0, corner_y + sy_dir * 13.0)
			draw_circle(cpos, 6.2, Color("faf2df"))
			draw_arc(cpos, 6.2, 0.0, TAU, 20, teal, 1.4, true)
			draw_circle(cpos, 2.6, coral)
			# Corner bracket ticks
			draw_line(Vector2(outer_x + sx_dir * 22.0, corner_y + sy_dir * 13.0), Vector2(outer_x + sx_dir * 38.0, corner_y + sy_dir * 13.0), brass, 1.4, true)
			draw_line(Vector2(outer_x + sx_dir * 13.0, corner_y + sy_dir * 22.0), Vector2(outer_x + sx_dir * 13.0, corner_y + sy_dir * 38.0), brass, 1.4, true)

		# 5. Decorative top-ribbon gold trim line & bottom-stub vintage barcode + conductor punch marks
		var band_bot := y0 + 106.0
		draw_line(Vector2(x0 + 20.0, band_bot + 4.0), Vector2(x1 - 12.0, band_bot + 4.0), brass, 1.4, true)

		if _side == 1:
			# Vintage decorative serial barcode + conductor validation punch-rings along bottom of stub!
			var bc_y := y1 - 88.0
			var bc_x0 := x0 + 22.0
			var bc_x1 := x1 - 44.0
			draw_line(Vector2(bc_x0, bc_y - 10.0), Vector2(bc_x1, bc_y - 10.0), teal_soft, 1.0, true)
			# Deterministic retro ticket barcode pattern
			var bar_x := bc_x0 + 8.0
			var seed_idx := 0
			while bar_x < bc_x1 - 12.0:
				var bw := 1.6 if (seed_idx % 3 == 0) else (3.4 if (seed_idx % 5 == 0) else 2.3)
				var bh := 20.0 if (seed_idx % 7 == 0) else 15.0
				draw_rect(Rect2(bar_x, bc_y, bw, bh), Color(teal.r, teal.g, teal.b, 0.72), true)
				bar_x += bw + (2.6 if (seed_idx % 2 == 0) else 4.2)
				seed_idx += 1
			if _font:
				var ser := "FERRY · 04287 · SUMMER · PASS"
				var sw := _font.get_string_size(ser, HORIZONTAL_ALIGNMENT_LEFT, -1, 9).x
				draw_string(_font, Vector2((bc_x0 + bc_x1) * 0.5 - sw * 0.5, bc_y + 32.0), ser, HORIZONTAL_ALIGNMENT_LEFT, -1, 9, Color(teal.r, teal.g, teal.b, 0.62))


class InkKeyStamp extends Control:
	## Circular coral-vermilion carnival ink stamp for the [E] key inside paper-ticket prompts.
	var key_text := "E":
		set(v):
			key_text = v
			queue_redraw()
	var fill_col := Color("d94d3b")
	var ring_col := Color("faf2df")
	var _font: Font

	func _init(font: Font, sz := 25.0, txt := "E") -> void:
		_font = font
		key_text = txt
		custom_minimum_size = Vector2(sz, sz)
		mouse_filter = Control.MOUSE_FILTER_IGNORE

	func _draw() -> void:
		var c := size * 0.5
		var r := minf(size.x, size.y) * 0.48
		draw_circle(c, r, fill_col)
		draw_arc(c, r - 2.3, 0.0, TAU, 28, Color(ring_col.r, ring_col.g, ring_col.b, 0.72), 1.0, true)
		if _font:
			var fsz := int(roundf(r * 1.15))
			var tsz := _font.get_string_size(key_text, HORIZONTAL_ALIGNMENT_CENTER, -1, fsz)
			var baseline := Vector2(c.x - tsz.x * 0.5, c.y + tsz.y * 0.31)
			draw_string(_font, baseline, key_text, HORIZONTAL_ALIGNMENT_LEFT, -1, fsz, ring_col)


class PostmarkStamp extends Control:
	## Rich tilted vintage 3-ring civic customs postmark ("海滨渡口 · 盛夏季 · 准予登城") with wavy postal cancellation stripes!
	var _font: Font
	var _top_txt: String
	var _mid_txt: String
	var _bot_txt: String
	var _ink: Color

	func _init(font: Font, top_txt := "海滨渡口", bot_txt := "准予登城", ink := Color("134c54cc"), sz := 104.0, mid_txt := "盛夏季") -> void:
		_font = font
		_top_txt = top_txt
		_mid_txt = mid_txt
		_bot_txt = bot_txt
		_ink = ink
		custom_minimum_size = Vector2(sz, sz)
		mouse_filter = Control.MOUSE_FILTER_IGNORE

	func _draw() -> void:
		var c := size * 0.5
		var r := minf(size.x, size.y) * 0.44
		var coral_ink := Color(0.84, 0.30, 0.23, _ink.a * 0.95)
		draw_set_transform(c, deg_to_rad(-14.0), Vector2.ONE)

		# Subtle warm cardstock halo behind stamp so it pops cleanly even over artwork borders
		draw_circle(Vector2.ZERO, r + 2.0, Color(0.985, 0.955, 0.885, 0.52))

		# Wavy vintage postal cancellation lines sweeping out to the right!
		for row in 4:
			var wy := -15.0 + row * 10.0
			var wpts := PackedVector2Array()
			for k in 14:
				var u := k / 13.0
				var wx := r + 4.0 + u * 44.0
				var yv := wy + sin(u * TAU * 2.2) * 2.6
				wpts.append(Vector2(wx, yv))
			draw_polyline(wpts, Color(_ink.r, _ink.g, _ink.b, _ink.a * 0.58), 1.35, true)

		# Double outer ink rings + inner toothed stamp track
		draw_arc(Vector2.ZERO, r, 0.0, TAU, 42, _ink, 2.2, true)
		draw_arc(Vector2.ZERO, r - 4.2, 0.0, TAU, 42, Color(_ink.r, _ink.g, _ink.b, _ink.a * 0.72), 1.1, true)
		draw_line(Vector2(-r + 6.5, -10.0), Vector2(r - 6.5, -10.0), _ink, 1.2, true)
		draw_line(Vector2(-r + 6.5,  10.0), Vector2(r - 6.5,  10.0), _ink, 1.2, true)
		# Tiny flank dots inside date band
		draw_circle(Vector2(-r + 12.0, 0.0), 1.8, coral_ink)
		draw_circle(Vector2( r - 12.0, 0.0), 1.8, coral_ink)

		if _font:
			var f_side := int(roundf(r * 0.25))
			var f_mid := int(roundf(r * 0.30))
			var w1 := _font.get_string_size(_top_txt, HORIZONTAL_ALIGNMENT_LEFT, -1, f_side).x
			draw_string(_font, Vector2(-w1 * 0.5, -15.5), _top_txt, HORIZONTAL_ALIGNMENT_LEFT, -1, f_side, _ink)
			var w2 := _font.get_string_size(_bot_txt, HORIZONTAL_ALIGNMENT_LEFT, -1, f_side).x
			draw_string(_font, Vector2(-w2 * 0.5, 25.5), _bot_txt, HORIZONTAL_ALIGNMENT_LEFT, -1, f_side, _ink)
			var wm := _font.get_string_size(_mid_txt, HORIZONTAL_ALIGNMENT_LEFT, -1, f_mid).x
			draw_string(_font, Vector2(-wm * 0.5, 5.2), _mid_txt, HORIZONTAL_ALIGNMENT_LEFT, -1, f_mid, coral_ink)
		draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)


class TicketRipDust extends Control:
	## Tactile micro-confetti & cotton-paper fiber flecks bursting along the serrated tear seam!
	var _particles: Array[Dictionary] = []
	var _active := false

	func _init() -> void:
		mouse_filter = Control.MOUSE_FILTER_IGNORE
		set_anchors_preset(Control.PRESET_FULL_RECT)

	func clear() -> void:
		_particles.clear()
		_active = false
		queue_redraw()

	func emit_at(local_pos: Vector2, count := 3) -> void:
		_active = true
		var palette: Array[Color] = [
			Color("fffbf0"),
			Color("f7ebd2"),
			Color("e8b243"),
			Color("dc5642"),
			Color("29848b"),
		]
		for _i in count:
			var ang := randf_range(-PI * 0.45, PI * 0.45) + (0.0 if randf() > 0.35 else PI)
			var spd := randf_range(55.0, 210.0)
			var col: Color = palette[0] if randf() < 0.65 else palette[randi() % palette.size()]
			_particles.append({
				"pos": local_pos + Vector2(randf_range(-4.0, 4.0), randf_range(-6.0, 6.0)),
				"vel": Vector2(cos(ang) * spd, sin(ang) * spd - randf_range(20.0, 75.0)),
				"rot": randf_range(0.0, TAU),
				"vrot": randf_range(-10.0, 10.0),
				"sz": Vector2(randf_range(3.0, 7.5), randf_range(2.2, 5.0)),
				"life": randf_range(0.45, 0.82),
				"age": 0.0,
				"col": col,
			})
		queue_redraw()

	func _process(delta: float) -> void:
		if not _active:
			return
		var alive: Array[Dictionary] = []
		for p in _particles:
			p["age"] = float(p["age"]) + delta
			if float(p["age"]) < float(p["life"]):
				var vel: Vector2 = p["vel"]
				vel.y += 420.0 * delta
				vel *= pow(0.32, delta)
				p["vel"] = vel
				p["pos"] = (p["pos"] as Vector2) + vel * delta
				p["rot"] = float(p["rot"]) + float(p["vrot"]) * delta
				alive.append(p)
		_particles = alive
		if _particles.is_empty():
			_active = false
		queue_redraw()

	func _draw() -> void:
		for p in _particles:
			var t := float(p["age"]) / maxf(0.01, float(p["life"]))
			var a := clampf(1.0 - t * t, 0.0, 1.0)
			var col: Color = p["col"]
			col.a *= a
			var sz: Vector2 = p["sz"]
			draw_set_transform(p["pos"] as Vector2, float(p["rot"]), Vector2.ONE)
			draw_rect(Rect2(-sz * 0.5, sz), col, true)
		draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)


class HandTearOverlay extends Control:
	## True 3D two-hand paper-tearing overlay:
	## Builds two densely subdivided ArrayMesh halves meeting flush along the ticket's tilted seam.
	## Left half curls FORWARD (+Z) toward the camera from the top; right half curls BACKWARD (-Z)
	## away from the camera, ripping open the live 3D game scene straight through the jagged paper fissure!
	var _mesh_right: MeshInstance2D
	var _mesh_left: MeshInstance2D
	var _mat_right: ShaderMaterial
	var _mat_left: ShaderMaterial
	var _dust: TicketRipDust
	var _seam_origin := Vector2.ZERO
	var _seam_dir := Vector2(0, 1)
	var _y_top := -500.0
	var _y_bot := 500.0
	var _prev_tear_y := 0.0

	func _init() -> void:
		mouse_filter = Control.MOUSE_FILTER_IGNORE
		set_anchors_preset(Control.PRESET_FULL_RECT)
		visible = false

		_mesh_right = MeshInstance2D.new()
		_mesh_right.z_index = 0
		_mat_right = ShaderMaterial.new()
		_mat_right.shader = HAND_TEAR_SHADER
		_mat_right.set_shader_parameter("half_side", 1)
		_mesh_right.material = _mat_right
		add_child(_mesh_right)

		_mesh_left = MeshInstance2D.new()
		_mesh_left.z_index = 1
		_mat_left = ShaderMaterial.new()
		_mat_left.shader = HAND_TEAR_SHADER
		_mat_left.set_shader_parameter("half_side", 0)
		_mesh_left.material = _mat_left
		add_child(_mesh_left)

		_dust = TicketRipDust.new()
		_dust.z_index = 2
		add_child(_dust)

	func reset() -> void:
		visible = false
		_prev_tear_y = 0.0
		_dust.clear()

	func prepare(
		cover_tex: Texture2D,
		screen_sz: Vector2,
		seam_origin: Vector2,
		seam_nrm: Vector2,
		seam_dir: Vector2,
		ticket_scale: float,
		left_w := 1000.0,
		right_w := 400.0,
		ticket_h := 760.0
	) -> void:
		_seam_origin = seam_origin
		_seam_dir = seam_dir.normalized()
		var nrm := seam_nrm.normalized()
		_prev_tear_y = 0.0
		_dust.clear()

		# Exact physical cardstock bounds along seam coordinates!
		var half_h_px := (ticket_h * 0.5 - 18.0) * ticket_scale
		_y_top = -half_h_px
		_y_bot = half_h_px
		var pad := 24.0 * ticket_scale
		_mesh_left.mesh = _build_half_mesh(0, -left_w * ticket_scale - pad, 0.0, -ticket_h * 0.5 * ticket_scale - pad, ticket_h * 0.5 * ticket_scale + pad, seam_origin, nrm, _seam_dir, screen_sz)
		_mesh_right.mesh = _build_half_mesh(1, 0.0, right_w * ticket_scale + pad, -ticket_h * 0.5 * ticket_scale - pad, ticket_h * 0.5 * ticket_scale + pad, seam_origin, nrm, _seam_dir, screen_sz)

		for m: ShaderMaterial in [_mat_left, _mat_right]:
			m.set_shader_parameter("cover_tex", cover_tex)
			m.set_shader_parameter("screen_size", screen_sz)
			m.set_shader_parameter("seam_origin", seam_origin)
			m.set_shader_parameter("seam_nrm", nrm)
			m.set_shader_parameter("seam_dir", _seam_dir)
			m.set_shader_parameter("ticket_scale", ticket_scale)
			m.set_shader_parameter("left_w", left_w)
			m.set_shader_parameter("right_w", right_w)
			m.set_shader_parameter("ticket_h", ticket_h)
			m.set_shader_parameter("tear_y", 0.0)
			m.set_shader_parameter("sweep_t", 0.0)
			m.set_shader_parameter("sheet_alpha", 1.0)
		visible = true

	func update_tear(tear_y: float, sweep_t: float, alpha: float, preview_burst := false) -> void:
		for m: ShaderMaterial in [_mat_left, _mat_right]:
			m.set_shader_parameter("tear_y", clampf(tear_y, 0.0, 1.0))
			m.set_shader_parameter("sweep_t", clampf(sweep_t, 0.0, 1.0))
			m.set_shader_parameter("sheet_alpha", clampf(alpha, 0.0, 1.0))

		if preview_burst:
			_dust.clear()
			if tear_y > 0.12 and tear_y < 0.96:
				for k in 6:
					var f := lerpf(maxf(0.05, tear_y - 0.35), tear_y, float(k) / 5.0)
					var pos := _seam_origin + _seam_dir * lerpf(_y_top, _y_bot, f)
					_dust.emit_at(pos, 3)
		elif tear_y > _prev_tear_y + 0.028 and tear_y < 0.99:
			var pos := _seam_origin + _seam_dir * lerpf(_y_top, _y_bot, tear_y)
			_dust.emit_at(pos, 4)
			_prev_tear_y = tear_y

	func _build_half_mesh(
		side: int,
		x_start: float,
		x_end: float,
		y_start: float,
		y_end: float,
		origin: Vector2,
		nrm: Vector2,
		sdir: Vector2,
		screen_sz: Vector2
	) -> ArrayMesh:
		var nx := 32 if side == 0 else 24
		var ny := 56
		var verts := PackedVector2Array()
		var uvs := PackedVector2Array()
		var indices := PackedInt32Array()
		verts.resize((nx + 1) * (ny + 1))
		uvs.resize((nx + 1) * (ny + 1))

		for j in range(ny + 1):
			var v := float(j) / float(ny)
			var y_a := lerpf(y_start, y_end, v)
			for i in range(nx + 1):
				var u := float(i) / float(nx)
				# Cluster extra vertex columns tightly near the seam (d_seam = 0) for ultra-smooth 3D paper curl!
				var x_a: float
				if side == 0:
					x_a = lerpf(0.0, x_start, pow(1.0 - u, 1.55))
				else:
					x_a = lerpf(0.0, x_end, pow(u, 1.55))
				var pos := origin + nrm * x_a + sdir * y_a
				var idx := j * (nx + 1) + i
				verts[idx] = pos
				uvs[idx] = Vector2(pos.x / maxf(1.0, screen_sz.x), pos.y / maxf(1.0, screen_sz.y))

		indices.resize(nx * ny * 6)
		var ptr := 0
		for j in range(ny):
			for i in range(nx):
				var i0 := j * (nx + 1) + i
				var i1 := i0 + 1
				var i2 := i0 + (nx + 1)
				var i3 := i2 + 1
				indices[ptr] = i0
				indices[ptr + 1] = i1
				indices[ptr + 2] = i3
				indices[ptr + 3] = i0
				indices[ptr + 4] = i3
				indices[ptr + 5] = i2
				ptr += 6

		var arrays := []
		arrays.resize(Mesh.ARRAY_MAX)
		arrays[Mesh.ARRAY_VERTEX] = verts
		arrays[Mesh.ARRAY_TEX_UV] = uvs
		arrays[Mesh.ARRAY_INDEX] = indices
		var am := ArrayMesh.new()
		am.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
		return am


class DaisySeal extends Control:
	var earned := true:
		set(v):
			earned = v
			queue_redraw()
	var petals := 12
	var accent_coral := Color(0.847, 0.318, 0.247)
	var ivory_petal := Color(0.985, 0.955, 0.875)
	var gold_core := Color(0.925, 0.718, 0.265)
	var muted_ink := Color(0.55, 0.64, 0.62, 0.40)

	func _init(sz := 26.0, is_earned := true) -> void:
		custom_minimum_size = Vector2(sz, sz)
		earned = is_earned
		mouse_filter = Control.MOUSE_FILTER_IGNORE

	func _draw() -> void:
		var c := size * 0.5
		var r := minf(size.x, size.y) * 0.44
		if not earned:
			draw_arc(c, r * 0.92, 0.0, TAU, 28, muted_ink, 1.3, true)
			for i in petals:
				var a := i * TAU / petals
				var p0 := c + Vector2(cos(a), sin(a)) * (r * 0.36)
				var p1 := c + Vector2(cos(a), sin(a)) * (r * 0.82)
				draw_line(p0, p1, muted_ink, 1.2, true)
			draw_arc(c, r * 0.28, 0.0, TAU, 18, muted_ink, 1.3, true)
			return
		var petal_outline := Color(0.68, 0.50, 0.20, 0.65)
		for i in petals:
			var a := i * TAU / petals - PI * 0.5
			var dir := Vector2(cos(a), sin(a))
			var perp := Vector2(-dir.y, dir.x)
			var pts := PackedVector2Array([
				c + dir * (r * 0.26) - perp * (r * 0.11),
				c + dir * (r * 0.68) - perp * (r * 0.145),
				c + dir * (r * 0.98),
				c + dir * (r * 0.68) + perp * (r * 0.145),
				c + dir * (r * 0.26) + perp * (r * 0.11),
			])
			draw_colored_polygon(pts, ivory_petal)
			draw_polyline(PackedVector2Array([pts[0], pts[1], pts[2], pts[3], pts[4]]), petal_outline, 0.9, true)
		draw_circle(c, r * 0.38, gold_core)
		draw_arc(c, r * 0.38, 0.0, TAU, 24, Color(0.68, 0.46, 0.14, 0.85), 1.3, true)
		draw_circle(c, r * 0.17, accent_coral)


class MapPinArrow extends Control:
	var heading_rad := 0.0:
		set(v):
			heading_rad = v
			queue_redraw()
	var _pulse := 0.0

	func _init() -> void:
		custom_minimum_size = Vector2(44, 44)
		offset_left = -22
		offset_top = -22
		offset_right = 22
		offset_bottom = 22
		mouse_filter = Control.MOUSE_FILTER_IGNORE

	func _process(delta: float) -> void:
		if is_visible_in_tree():
			_pulse = fmod(_pulse + delta * 2.4, TAU)
			queue_redraw()

	func _draw() -> void:
		var c := size * 0.5
		var p_t := 0.5 + 0.5 * sin(_pulse)
		draw_circle(c, 9.5 + p_t * 5.0, Color(0.87, 0.31, 0.23, 0.24 * (1.0 - p_t * 0.55)))
		var dir := Vector2(sin(heading_rad), -cos(heading_rad))
		var perp := Vector2(-dir.y, dir.x)
		var cone := PackedVector2Array([
			c,
			c + dir * 21.0 - perp * 10.5,
			c + dir * 24.0,
			c + dir * 21.0 + perp * 10.5,
		])
		draw_colored_polygon(cone, Color(0.95, 0.36, 0.26, 0.34))
		var arrow := PackedVector2Array([
			c + dir * 12.0,
			c - dir * 5.5 + perp * 7.0,
			c - dir * 2.5,
			c - dir * 5.5 - perp * 7.0,
		])
		draw_colored_polygon(arrow, Color(0.92, 0.29, 0.22, 1.0))
		draw_polyline(PackedVector2Array([arrow[0], arrow[1], arrow[2], arrow[3], arrow[0]]), Color(0.99, 0.96, 0.88, 0.96), 1.6, true)
		draw_circle(c, 3.0, Color(0.99, 0.96, 0.88, 1.0))


class CompassRose extends Control:
	var _font: Font

	func _init(font: Font) -> void:
		_font = font
		custom_minimum_size = Vector2(46, 46)
		mouse_filter = Control.MOUSE_FILTER_IGNORE

	func _draw() -> void:
		var c := size * 0.5 + Vector2(0, 4)
		var r := 15.0
		var brass := Color(0.84, 0.67, 0.34, 0.92)
		var teal_bg := Color(0.06, 0.21, 0.24, 0.82)
		draw_circle(c, r + 4.0, teal_bg)
		draw_arc(c, r + 4.0, 0.0, TAU, 32, brass, 1.4, true)
		draw_colored_polygon(PackedVector2Array([c + Vector2(0, -r + 1), c + Vector2(3.8, 0), c + Vector2(-3.8, 0)]), Color(0.89, 0.35, 0.26))
		draw_colored_polygon(PackedVector2Array([c + Vector2(0, r - 1), c + Vector2(3.8, 0), c + Vector2(-3.8, 0)]), Color(0.95, 0.91, 0.81))
		draw_line(c + Vector2(-r * 0.65, 0), c + Vector2(r * 0.65, 0), brass, 1.2, true)
		draw_circle(c, 2.2, brass)
		if _font:
			draw_string(_font, Vector2(size.x * 0.5 - 4.5, 11.0), "N", HORIZONTAL_ALIGNMENT_CENTER, -1, 11, Color(0.99, 0.95, 0.84))
