extends CanvasLayer
class_name TownHUD

## Direction 1 (Vintage Seaside Ferry Ticket & Paper Print) + Minimalist Play HUD for 嗤笑之城:
##  - Macro-zoomed tilted (+9.2 deg) ornate 1960s Luxury Ferry Boarding Pass cover with physical
##    split-half pinhole-perforation tear-off animation + organic cardstock rip SFX!
##  - Minimalist play HUD (top-right shrinks to whisper-light "Tab 导览"; Flight gated behind Dev Mode)
##  - Direction 1 Perforated Cream Paper-Ticket Interaction Prompt (notched cardstock + coral ink stamp E)
##  - Vintage Seaside Guidebook Tab Map + Settings + Developer Mode
##  - Optical dual-lens pier binoculars overlay

const UIWidgets := preload("res://scripts/ui_widgets.gd")
const BINOCULAR_SHADER := preload("res://shaders/ui_binoculars.gdshader")
const LINEN_BG_SHADER := preload("res://shaders/ui_linen_bg.gdshader")
const TICKET_TEAR_SFX_PATH := "res://assets/audio/ticket_tear.wav"

signal cover_prepare_spawn(spawn_key: String, watch_festa: bool)
signal spawn_requested(spawn_key: String, watch_festa: bool)
signal resume_requested()
signal home_requested()
signal toggle_sound_requested()
signal toggle_pace_requested()
signal toggle_flight_requested()
signal toggle_quality_requested()
signal toggle_camera_requested()
signal toggle_decor_requested()
signal walk_pace_changed(speed: float)
signal flight_speed_changed(speed: float)
signal dev_mode_changed(enabled: bool)

# Unified 1960s Seaside Print Palette
const COL_PAPER := Color("faf2df")
const COL_PAPER_INSET := Color("efe5ce")
const COL_PAPER_HOVER := Color("e6d7b7")
const COL_INK := Color("144a52")
const COL_INK_SOFT := Color("496c70")
const COL_TEAL_DEEP := Color("0d2f36")
const COL_TEAL_MID := Color("175761")
const COL_CORAL := Color("d94d3b")
const COL_GOLD := Color("e5a934")
const COL_BRASS := Color("c69742")
const COL_BRASS_SOFT := Color("c6974288")
const COL_IVORY := Color("fcf7ea")

var _font_reg: Font
var _font_bold: Font
var _font_title: Font
var _font_serif: Font

const TICKET_BASE_W := 1400.0
const TICKET_BASE_H := 760.0
const TICKET_LEFT_W := 1000.0
const TICKET_RIGHT_W := 400.0
const TICKET_TILT_DEG := 9.5

var _cover: Control
var _cover_desk: ColorRect
var _ticket_stage: Control
var _ticket_left: Control
var _ticket_left_bg: Control
var _ticket_right: Control
var _ticket_right_bg: Control
var _hand_tear: Control
var _tear_sfx: AudioStreamPlayer
var _jump_modal: Control
var _btn_tear: Button
var _btn_jump: Button
var _tearing := false
var _tear_ready := false
var _tear_time := 0.0
var _tear_spawn_key := "pier"
var _tear_watch_festa := false
var _stub_hover := false
var _stub_hover_t := 0.0

var _play_bar: Control
var _dev_bar: Control
var _btn_camera: Button
var _btn_flight_pill: Button
var _btn_sound: Button
var _btn_pace: Button
var _btn_flight: Button
var _btn_quality: Button
var _btn_decor: Button
var _fps_label: Label
var _dev_coords_pill: PanelContainer
var _dev_coords_hud: Label

# Direction 1 Notched Paper-Ticket Interaction Prompt
var _prompt_root: CenterContainer
var _prompt_ticket: PanelContainer
var _prompt_bg: Control
var _prompt_key_stamp: Control
var _prompt_stub_dash: ColorRect
var _prompt_dot_l: Control
var _prompt_dot_r: Control
var _prompt_label: Label

var _toast_panel: PanelContainer
var _toast_label: Label
var _arrival_hint: PanelContainer
var _arrival_shown := false
var _arrival_timer := 0.0

var _map_overlay: Control
var _map_tex_rect: TextureRect
var _map_pin: Control
var _map_hover_tip: PanelContainer
var _map_hover_lbl: Label
var _map_dots: Dictionary = {}
var _joy_seals: Array[Control] = []
var _joy_status_lbl: Label
var _resume: Button

# Settings & Developer Mode controls inside Tab overlay
var _set_sound_btn: Button
var _set_quality_btn: Button
var _dev_toggle: Button
var _dev_drawer: VBoxContainer
var _dev_flight_btn: Button
var _dev_decor_btn: Button
var _walk_slider: HSlider
var _walk_val_lbl: Label
var _fly_slider: HSlider
var _fly_val_lbl: Label
var _dev_coords_map: Label
var _syncing_sliders := false

var _scope_overlay: Control
var _scope_label: Label

var _spawns: Dictionary = {}
var _dev_mode := false
var _flying := false
var _in_director := false
var _toast_timer := 0.0
var _joy_points := 0
var _joy_threshold := 5


func setup(spawns: Dictionary) -> void:
	_spawns = spawns
	var names := PackedStringArray(["Microsoft YaHei", "PingFang SC", "Noto Sans CJK SC", "SimHei"])
	var f_reg := SystemFont.new()
	f_reg.font_names = names
	f_reg.font_weight = 500
	_font_reg = f_reg

	var f_bold := SystemFont.new()
	f_bold.font_names = names
	f_bold.font_weight = 700
	_font_bold = f_bold

	var f_title := SystemFont.new()
	f_title.font_names = names
	f_title.font_weight = 800
	_font_title = f_title

	# Classic vintage print serif (Songti) for retro seaside masthead / boarding pass titles!
	var f_serif := SystemFont.new()
	f_serif.font_names = PackedStringArray(["SimSun", "NSimSun", "Songti SC", "Noto Serif CJK SC", "Microsoft YaHei"])
	f_serif.font_weight = 800
	_font_serif = f_serif

	_build_scope_overlay()
	_build_play_hud()
	_build_cover(spawns)
	_build_map_overlay(spawns)
	_apply_dev_mode_visibility()
	show_cover()


func _process(delta: float) -> void:
	if _fps_label and _play_bar.visible and _dev_mode:
		_fps_label.text = "%d FPS" % Engine.get_frames_per_second()
	if _cover and _cover.visible:
		_process_cover_ticket(delta)
	if _toast_timer > 0.0:
		_toast_timer -= delta
		if _toast_panel:
			_toast_panel.modulate.a = clampf(_toast_timer * 2.2, 0.0, 1.0)
			if _toast_timer <= 0.0:
				_toast_panel.visible = false
	if _arrival_timer > 0.0 and _arrival_hint:
		_arrival_timer -= delta
		_arrival_hint.modulate.a = clampf(minf(_arrival_timer * 1.1, 1.0), 0.0, 0.92)
		if _arrival_timer <= 0.0:
			_arrival_hint.visible = false


func _process_cover_ticket(delta: float) -> void:
	if _tearing:
		_step_tear_animation(delta)
		return
	# Subtle tactile paper-stub hover anticipation: right stub lifts ~1.1 deg around the perforation seam!
	var target := 1.0 if _stub_hover else 0.0
	_stub_hover_t = move_toward(_stub_hover_t, target, delta * 7.5)
	if _ticket_right:
		var ease_h := _stub_hover_t * _stub_hover_t * (3.0 - 2.0 * _stub_hover_t)
		_ticket_right.position = Vector2(TICKET_LEFT_W + ease_h * 3.5, ease_h * 1.5)
		_ticket_right.rotation = deg_to_rad(ease_h * 1.25)
		if _ticket_right_bg:
			_ticket_right_bg.set_lift(1.0 + ease_h * 0.45)


func show_cover() -> void:
	_reset_cover_ticket()
	_cover.visible = true
	_play_bar.visible = false
	_map_overlay.visible = false
	_scope_overlay.visible = false
	_prompt_root.visible = false
	if _jump_modal:
		_jump_modal.visible = false
	_layout_cover_ticket()
	_arrival_shown = false
	_arrival_timer = 0.0
	if _arrival_hint:
		_arrival_hint.visible = false


func _reset_cover_ticket() -> void:
	_tearing = false
	_tear_ready = false
	_tear_time = 0.0
	_stub_hover = false
	_stub_hover_t = 0.0
	if _cover_desk:
		_cover_desk.visible = true
		_cover_desk.modulate.a = 1.0
		var dmat := _cover_desk.material as ShaderMaterial
		if dmat:
			dmat.set_shader_parameter("tear_y", 0.0)
			dmat.set_shader_parameter("desk_alpha", 1.0)
	if _ticket_stage:
		_ticket_stage.visible = true
	if _ticket_left:
		_ticket_left.position = Vector2.ZERO
		_ticket_left.rotation = 0.0
		_ticket_left.modulate.a = 1.0
		if _ticket_left_bg:
			_ticket_left_bg.set_tear(0.0)
			_ticket_left_bg.set_lift(1.0)
	if _ticket_right:
		_ticket_right.position = Vector2(TICKET_LEFT_W, 0.0)
		_ticket_right.rotation = 0.0
		_ticket_right.modulate.a = 1.0
		if _ticket_right_bg:
			_ticket_right_bg.set_tear(0.0)
			_ticket_right_bg.set_lift(1.0)
	if _hand_tear:
		_hand_tear.reset()
	if _btn_tear:
		_btn_tear.disabled = false
	if _btn_jump:
		_btn_jump.disabled = false


func begin_ticket_tear(spawn_key: String, watch_festa: bool) -> void:
	if _tearing:
		return
	_tearing = true
	_tear_ready = false
	_tear_time = 0.0
	_tear_spawn_key = spawn_key
	_tear_watch_festa = watch_festa
	var had_modal := _jump_modal != null and _jump_modal.visible
	if _jump_modal:
		_jump_modal.visible = false
	if _btn_tear:
		_btn_tear.disabled = true
	if _btn_jump:
		_btn_jump.disabled = true
	_stub_hover = false
	_stub_hover_t = 0.0
	if _ticket_right:
		_ticket_right.position = Vector2(TICKET_LEFT_W, 0.0)
		_ticket_right.rotation = 0.0
		if _ticket_right_bg:
			_ticket_right_bg.set_lift(1.0)
	_start_hand_tear_async(had_modal)


func _start_hand_tear_async(wait_extra_frame: bool) -> void:
	# Ensure any modal / hover micro-offset has cleared before capturing the crisp static cover texture!
	if wait_extra_frame:
		await get_tree().process_frame
	await RenderingServer.frame_post_draw
	if not _tearing:
		return
	_mount_hand_tear_snapshot()
	# Stage the live 3D sunlit pier IMMEDIATELY behind the two curling halves so the world tears right open!
	cover_prepare_spawn.emit(_tear_spawn_key, _tear_watch_festa)
	if _tear_sfx and _tear_sfx.stream:
		_tear_sfx.play()
	_tear_ready = true


func _mount_hand_tear_snapshot() -> void:
	var vp := get_viewport()
	if not vp or not _hand_tear:
		return
	var vsz := vp.get_visible_rect().size
	var img: Image = null
	if DisplayServer.get_name() != "headless":
		var tex_vp := vp.get_texture()
		if tex_vp:
			img = tex_vp.get_image()
	if img == null or img.is_empty():
		return
	var snap_tex := ImageTexture.create_from_image(img)
	var s := minf(vsz.x / 1600.0, vsz.y / 900.0) * 1.03
	var alpha := deg_to_rad(TICKET_TILT_DEG)
	var seam_nrm := Vector2(cos(alpha), sin(alpha))
	var seam_dir := Vector2(-sin(alpha), cos(alpha))
	var center := Vector2(vsz.x * 0.50, vsz.y * 0.502)
	var seam_offset_u := TICKET_LEFT_W - TICKET_BASE_W * 0.5
	var seam_origin := center + seam_nrm * (seam_offset_u * s)

	_hand_tear.prepare(snap_tex, vsz, seam_origin, seam_nrm, seam_dir, s, TICKET_LEFT_W, TICKET_RIGHT_W, TICKET_BASE_H)
	# Keep warm teak desk behind the pure cardstock halves with synchronized V-opening right behind the tear!
	if _cover_desk:
		_cover_desk.visible = true
		var dmat := _cover_desk.material as ShaderMaterial
		if dmat:
			dmat.set_shader_parameter("screen_size", vsz)
			dmat.set_shader_parameter("seam_origin", seam_origin)
			dmat.set_shader_parameter("seam_nrm", seam_nrm)
			dmat.set_shader_parameter("seam_dir", seam_dir)
			dmat.set_shader_parameter("ticket_scale", s)
			dmat.set_shader_parameter("ticket_h", TICKET_BASE_H)
			dmat.set_shader_parameter("tear_y", 0.0)
			dmat.set_shader_parameter("desk_alpha", 1.0)
	if _ticket_stage:
		_ticket_stage.visible = false


func begin_tear_preview_capture() -> void:
	## Helper for deterministic mid-tear 3D keyframe visual verification.
	_tearing = true
	_tear_ready = true
	_mount_hand_tear_snapshot()


func set_tear_preview_time(t_sec: float) -> void:
	_tear_time = clampf(t_sec, 0.0, 1.06)
	_apply_tear_pose(_tear_time, true)


func _step_tear_animation(delta: float) -> void:
	if not _tear_ready:
		return
	_tear_time += delta
	_apply_tear_pose(_tear_time, false)
	if _tear_time >= 1.06:
		_tearing = false
		_tear_ready = false
		if _hand_tear:
			_hand_tear.reset()
		spawn_requested.emit(_tear_spawn_key, _tear_watch_festa)


func _apply_tear_pose(t: float, preview_only: bool) -> void:
	# Stage 1 (0.00 -> 0.58s): Two-hand 3D rip from top to bottom!
	#   Left sheet curls FORWARD (+Z) toward viewer; right sheet curls BACKWARD (-Z) into depth;
	#   the live sunlit 3D harbor literally opens up through the widening jagged V-shaped tear!
	# Stage 2 (0.58 -> 1.06s): Tear completes at bottom -> both curled halves peel smoothly out of view!
	var p_rip := clampf(t / 0.58, 0.0, 1.0)
	var tear_y := pow(p_rip, 1.08)
	var p_sweep := clampf((t - 0.54) / 0.52, 0.0, 1.0)
	var alpha := clampf(1.0 - maxf(0.0, (p_sweep - 0.55) / 0.45), 0.0, 1.0)
	if _hand_tear and _hand_tear.visible:
		_hand_tear.update_tear(tear_y, p_sweep, alpha, preview_only)
	if _cover_desk and _cover_desk.visible:
		var dmat := _cover_desk.material as ShaderMaterial
		if dmat:
			dmat.set_shader_parameter("tear_y", tear_y)
			# Outer wooden deck corners dissolve gracefully right as the two pure paper halves peel wide open!
			var df := clampf((t - 0.24) / 0.34, 0.0, 1.0)
			dmat.set_shader_parameter("desk_alpha", 1.0 - df * df * (3.0 - 2.0 * df))


func _layout_cover_ticket() -> void:
	if not _ticket_stage:
		return
	var vp := get_viewport()
	if not vp:
		return
	var vsz := vp.get_visible_rect().size
	if vsz.x < 100.0 or vsz.y < 100.0:
		return
	# Exact macro close-up tilt (+9.5 deg clockwise): TL & BR bleed past top/bottom while TR & BL kiss left/right edges!
	var s := minf(vsz.x / 1600.0, vsz.y / 900.0) * 1.03
	_ticket_stage.scale = Vector2(s, s)
	_ticket_stage.pivot_offset = Vector2(TICKET_BASE_W * 0.5, TICKET_BASE_H * 0.5)
	_ticket_stage.position = Vector2(vsz.x * 0.50, vsz.y * 0.502) - _ticket_stage.pivot_offset
	_ticket_stage.rotation = deg_to_rad(TICKET_TILT_DEG)


func show_play() -> void:
	_cover.visible = false
	_play_bar.visible = true
	_map_overlay.visible = false
	_apply_dev_mode_visibility()
	_prompt_root.visible = not _flying and not _prompt_label.text.is_empty()
	if not _arrival_shown and _arrival_hint:
		_arrival_shown = true
		_arrival_hint.visible = true
		_arrival_hint.modulate.a = 0.92
		_arrival_timer = 5.0


func show_map(player_godot_pos: Vector3, player_yaw: float = 0.0) -> void:
	_cover.visible = false
	_play_bar.visible = false
	_map_overlay.visible = true
	_prompt_root.visible = false
	_update_map_pin(player_godot_pos, player_yaw)
	update_dev_coords(player_godot_pos)


func is_cover_open() -> bool:
	return _cover.visible


func is_map_open() -> bool:
	return _map_overlay.visible


func is_dev_mode_enabled() -> bool:
	return _dev_mode


func set_dev_mode(enabled: bool) -> void:
	_dev_mode = enabled
	_sync_dev_toggle_style()
	_apply_dev_mode_visibility()
	dev_mode_changed.emit(enabled)


func update_dev_coords(godot_pos: Vector3) -> void:
	var txt := "坐标  X %.1f · Y %.1f · Z %.1f" % [godot_pos.x, godot_pos.y, godot_pos.z]
	if _dev_coords_hud:
		_dev_coords_hud.text = txt
	if _dev_coords_map:
		_dev_coords_map.text = txt


func sync_speed_controls(walk_pace: float, fly_speed: float) -> void:
	_syncing_sliders = true
	if _walk_slider:
		_walk_slider.value = clampf(walk_pace, _walk_slider.min_value, _walk_slider.max_value)
	if _walk_val_lbl:
		_walk_val_lbl.text = "%.2f m/s" % walk_pace
	if _fly_slider:
		_fly_slider.value = clampf(fly_speed, _fly_slider.min_value, _fly_slider.max_value)
	if _fly_val_lbl:
		_fly_val_lbl.text = "%d m/s" % roundi(fly_speed)
	_syncing_sliders = false


func set_prompt(show_flag: bool, text: String) -> void:
	var clean := text.strip_edges()
	var has_key := clean.begins_with("E ") or clean.begins_with("E　")
	if has_key:
		_prompt_key_stamp.visible = true
		_prompt_stub_dash.visible = true
		_prompt_dot_l.visible = false
		_prompt_dot_r.visible = false
		_prompt_label.text = clean.substr(1).strip_edges()
	else:
		_prompt_key_stamp.visible = false
		_prompt_stub_dash.visible = false
		_prompt_dot_l.visible = true
		_prompt_dot_r.visible = true
		_prompt_label.text = clean
	_prompt_root.visible = show_flag and _play_bar.visible and not _flying and not clean.is_empty()


func set_scope_overlay(active: bool, room_name: String) -> void:
	_scope_overlay.visible = active
	_scope_label.text = room_name
	if _play_bar:
		_play_bar.visible = (not active) and (not _cover.visible) and (not _map_overlay.visible)


func set_festa_controls(running: bool, directed: bool) -> void:
	_in_director = directed
	_btn_camera.visible = running
	_btn_camera.text = ("G 回到飞行" if _flying else "G 回到步行") if directed else "G 演出镜头"
	_apply_dev_mode_visibility()


func update_status_labels(muted: bool, pace: float, low_quality: bool, decor_on: bool, flying: bool) -> void:
	_flying = flying
	_btn_flight.text = "F 返回" if flying else "F 飞行"
	_btn_flight.tooltip_text = "空格上升，C 下降，Shift 加速，滚轮调速，E 就地降落，F 返回起飞点" if flying else "自由飞行预览"
	_btn_flight_pill.text = "F 返回 · E 降落"
	_resume.text = "继续飞行 (Tab)" if flying and not _in_director else "继续散步 (Tab)"
	_prompt_root.visible = not flying and _play_bar.visible and not _prompt_label.text.is_empty()
	_btn_sound.text = "M 声音关" if muted else "M 声音开"
	_btn_pace.text = "V 飞行 %d m/s" % roundi(pace) if flying else "V %.2f m/s" % pace
	_btn_quality.text = "Q 轻量" if low_quality else "Q 标准"
	_btn_decor.text = "B 屋顶开" if decor_on else "B 屋顶关"
	if _set_sound_btn:
		_set_sound_btn.text = "声音：已静音 (M)" if muted else "声音：开启 (M)"
	if _set_quality_btn:
		_set_quality_btn.text = "画质：轻量 (Q)" if low_quality else "画质：标准 (Q)"
	if _dev_flight_btn:
		_dev_flight_btn.text = "结束飞行返回 (F)" if flying else "开启自由飞行 (F)"
	if _dev_decor_btn:
		_dev_decor_btn.text = "屋顶装饰：开启 (B)" if decor_on else "屋顶装饰：关闭 (B)"
	_apply_dev_mode_visibility()


func show_joy(points: int, threshold: int) -> void:
	_joy_points = points
	_joy_threshold = threshold
	for i in _joy_seals.size():
		_joy_seals[i].earned = i < points
	if _joy_status_lbl:
		if points >= threshold:
			_joy_status_lbl.text = "%d / %d  已达标 · 可赴水坝" % [points, threshold]
			_joy_status_lbl.add_theme_color_override("font_color", COL_CORAL)
		else:
			_joy_status_lbl.text = "%d / %d" % [points, threshold]
			_joy_status_lbl.add_theme_color_override("font_color", COL_INK_SOFT)
	if points > 0 and _play_bar.visible:
		show_toast("快乐值已达标，可以前往双塔水坝" if points >= threshold else "快乐值  %d / %d" % [points, threshold])


func show_toast(msg: String) -> void:
	if msg.is_empty():
		return
	_toast_label.text = msg
	_toast_panel.visible = true
	_toast_panel.modulate.a = 1.0
	_toast_timer = 2.6


func _apply_dev_mode_visibility() -> void:
	if _dev_bar:
		_dev_bar.visible = _dev_mode
	if _dev_coords_pill:
		_dev_coords_pill.visible = _dev_mode
	if _btn_flight:
		_btn_flight.visible = _dev_mode and not _in_director
	if _btn_flight_pill:
		_btn_flight_pill.visible = (not _dev_mode) and _flying and not _in_director
	if _dev_drawer:
		_dev_drawer.visible = _dev_mode


func _sync_dev_toggle_style() -> void:
	if not _dev_toggle:
		return
	_dev_toggle.text = "已开启" if _dev_mode else "关闭"
	var bg := COL_CORAL if _dev_mode else Color(0.985, 0.968, 0.925, 1.0)
	var bd := Color(0.99, 0.93, 0.78, 0.65) if _dev_mode else Color(0.76, 0.64, 0.44, 0.65)
	var fc := COL_IVORY if _dev_mode else COL_INK_SOFT
	var sb := StyleBoxFlat.new()
	sb.bg_color = bg
	sb.border_color = bd
	sb.set_border_width_all(1)
	sb.set_corner_radius_all(13)
	sb.content_margin_left = 12
	sb.content_margin_right = 12
	sb.content_margin_top = 3
	sb.content_margin_bottom = 3
	_dev_toggle.add_theme_stylebox_override("normal", sb)
	var h := sb.duplicate() as StyleBoxFlat
	h.bg_color = bg.lightened(0.09) if _dev_mode else COL_PAPER_HOVER
	_dev_toggle.add_theme_stylebox_override("hover", h)
	_dev_toggle.add_theme_stylebox_override("pressed", h)
	_dev_toggle.add_theme_color_override("font_color", fc)
	_dev_toggle.add_theme_color_override("font_hover_color", fc)


func _world_to_map_uv(bx: float, by: float) -> Vector2:
	var u := clampf(0.5 + bx / (566.0 * 0.673333), 0.02, 0.98)
	var v := clampf(0.5 - (by - 397.5) / 566.0, 0.02, 0.98)
	return Vector2(u, v)


func _update_map_pin(godot_pos: Vector3, player_yaw: float) -> void:
	var uv := _world_to_map_uv(godot_pos.x, -godot_pos.z)
	_map_pin.anchor_left = uv.x
	_map_pin.anchor_right = uv.x
	_map_pin.anchor_top = uv.y
	_map_pin.anchor_bottom = uv.y
	_map_pin.heading_rad = -player_yaw


func _load_ui_texture(res_path: String) -> Texture2D:
	if ResourceLoader.exists(res_path):
		var tex := load(res_path) as Texture2D
		if tex:
			return tex
	var abs_path := ProjectSettings.globalize_path(res_path)
	if FileAccess.file_exists(abs_path):
		var img := Image.load_from_file(abs_path)
		if img and not img.is_empty():
			return ImageTexture.create_from_image(img)
	return null


# ==============================================================================
# 1. MACRO TILTED LUXURY FERRY BOARDING PASS COVER + PHYSICAL TEAR-OFF ANIMATION
# ==============================================================================
func _build_cover(spawns: Dictionary) -> void:
	_cover = Control.new()
	_cover.set_anchors_preset(Control.PRESET_FULL_RECT)
	add_child(_cover)

	# Soft, natural hand-held cardstock perforation-rip SFX player
	_tear_sfx = AudioStreamPlayer.new()
	_tear_sfx.name = "TicketTearSFX"
	_tear_sfx.volume_db = -11.0
	if ResourceLoader.exists(TICKET_TEAR_SFX_PATH):
		_tear_sfx.stream = load(TICKET_TEAR_SFX_PATH) as AudioStream
	add_child(_tear_sfx)

	# 1. Sunlit warm honey-teak ferry-deck tabletop backdrop (peeking at corners around tilted ticket!)
	_cover_desk = ColorRect.new()
	_cover_desk.set_anchors_preset(Control.PRESET_FULL_RECT)
	var dmat := ShaderMaterial.new()
	dmat.shader = LINEN_BG_SHADER
	_cover_desk.material = dmat
	_cover.add_child(_cover_desk)

	# 2. Macro zoomed & tilted (+9.5 deg) two-half boarding pass stage (1400 x 760 base)
	_ticket_stage = Control.new()
	_ticket_stage.size = Vector2(TICKET_BASE_W, TICKET_BASE_H)
	_ticket_stage.pivot_offset = Vector2(TICKET_BASE_W * 0.5, TICKET_BASE_H * 0.5)
	_cover.add_child(_ticket_stage)

	_build_ticket_left_half()
	_build_ticket_right_stub()

	# 3. True 3D Two-Hand Curled Tear-Out Overlay (mounts on click to bend left forward & right backward!)
	_hand_tear = UIWidgets.HandTearOverlay.new()
	_cover.add_child(_hand_tear)

	# 4. Crisp un-tilted centered destination index modal ("选址直达")
	_build_jump_modal(spawns)

	# Auto-recompute responsive scale/centering on window resize
	get_viewport().size_changed.connect(_layout_cover_ticket)
	_layout_cover_ticket()


func _build_ticket_left_half() -> void:
	_ticket_left = Control.new()
	_ticket_left.position = Vector2.ZERO
	_ticket_left.size = Vector2(TICKET_LEFT_W, TICKET_BASE_H)
	_ticket_left.pivot_offset = Vector2(TICKET_LEFT_W * 0.5, TICKET_BASE_H * 0.5)
	_ticket_stage.add_child(_ticket_left)

	_ticket_left_bg = UIWidgets.TicketHalfBg.new(0, 18.0)
	_ticket_left.add_child(_ticket_left_bg)

	var guilloche := UIWidgets.TicketGuillocheOverlay.new(0, _font_bold, 18.0)
	_ticket_left.add_child(guilloche)

	# Main padded content container safely inside the engraved double-frame, corner rosettes & thumb notch (100% on-screen even with edge bleed!)
	var body := VBoxContainer.new()
	body.position = Vector2(68, 66)
	body.size = Vector2(TICKET_LEFT_W - 96, TICKET_BASE_H - 130)
	body.add_theme_constant_override("separation", 16)
	_ticket_left.add_child(body)

	# --- TOP ENGRAVED COASTAL-TEAL CIVIC HEADER BANNER ---
	var header_band := _make_card(Color("134c54"), COL_BRASS, 4, 18, 11)
	header_band.custom_minimum_size = Vector2(0, 62)
	body.add_child(header_band)

	var h_row := HBoxContainer.new()
	h_row.alignment = BoxContainer.ALIGNMENT_CENTER
	h_row.add_theme_constant_override("separation", 12)
	header_band.add_child(h_row)

	h_row.add_child(UIWidgets.DaisySeal.new(30.0, true))
	var h_title := _make_label("海 滨 欢 庆 市 政 渡 轮 局  ·  盛 夏 季 观 光 联 票", 17, COL_IVORY, _font_bold)
	h_title.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	h_row.add_child(h_title)

	var serial_tag := _make_card(COL_CORAL, Color(0.99, 0.94, 0.82, 0.72), 4, 11, 4)
	serial_tag.add_child(_make_label("头等免票 · NO. 04287", 13, COL_IVORY, _font_bold))
	h_row.add_child(serial_tag)

	# --- MIDDLE HERO SECTION: LEFT EDITORIAL TITLE + RIGHT ENGRAVED SCENIC VIGNETTE ---
	var hero := HBoxContainer.new()
	hero.size_flags_vertical = Control.SIZE_EXPAND_FILL
	hero.add_theme_constant_override("separation", 26)
	body.add_child(hero)

	# Left Editorial Column
	var ed := VBoxContainer.new()
	ed.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	ed.alignment = BoxContainer.ALIGNMENT_CENTER
	ed.add_theme_constant_override("separation", 10)
	hero.add_child(ed)

	var badge_row := HBoxContainer.new()
	badge_row.add_theme_constant_override("separation", 8)
	ed.add_child(badge_row)
	var ribbon := _make_card(COL_CORAL, Color(0.99, 0.94, 0.82, 0.65), 4, 10, 4)
	ribbon.add_child(_make_label("全 城 设 施 照 常 运 转", 12, COL_IVORY, _font_bold))
	badge_row.add_child(ribbon)
	var season_pill := _make_card(COL_PAPER_INSET, COL_BRASS, 4, 9, 4)
	season_pill.add_child(_make_label("盛 夏 特 快", 12, COL_INK, _font_bold))
	badge_row.add_child(season_pill)

	# Monumental Two-Tone Offset-Print Songti Masthead
	var title := _make_label("嗤 笑 之 城", 78, COL_INK, _font_serif)
	title.add_theme_color_override("font_shadow_color", Color(0.84, 0.67, 0.34, 0.42))
	title.add_theme_constant_override("shadow_offset_x", 3)
	title.add_theme_constant_override("shadow_offset_y", 3)
	ed.add_child(title)

	var en_row := HBoxContainer.new()
	en_row.add_theme_constant_override("separation", 10)
	ed.add_child(en_row)
	var accent_bar := ColorRect.new()
	accent_bar.custom_minimum_size = Vector2(28, 3)
	accent_bar.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	accent_bar.color = COL_CORAL
	en_row.add_child(accent_bar)
	en_row.add_child(_make_label("C I T Y   O F   G R I N S   ·   F E R R Y   P A S S", 13, COL_CORAL, _font_bold))

	var gold_div := ColorRect.new()
	gold_div.custom_minimum_size = Vector2(0, 1)
	gold_div.color = COL_BRASS_SOFT
	ed.add_child(gold_div)

	var copy := _make_label("小艇已停靠南岸渡口。\n请持本联票自由登城漫步，无需检票。", 16, COL_INK, _font_reg)
	copy.add_theme_constant_override("line_spacing", 5)
	ed.add_child(copy)

	# Small authentic stamped boarding specs strip
	var spec_row := HBoxContainer.new()
	spec_row.add_theme_constant_override("separation", 12)
	ed.add_child(spec_row)
	spec_row.add_child(_make_label("★ 凭票免费入园", 12, COL_INK_SOFT, _font_bold))
	spec_row.add_child(_make_label("◆ 无时间限制", 12, COL_INK_SOFT, _font_bold))
	spec_row.add_child(_make_label("◆ 随到随乘", 12, COL_INK_SOFT, _font_bold))

	# Right Bespoke 1960s Engraved Scenic Vignette Frame + Overlapping Customs Postmark + Daisy Seal!
	var art_wrap := Control.new()
	art_wrap.custom_minimum_size = Vector2(462, 344)
	art_wrap.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	hero.add_child(art_wrap)

	# Multi-layered vintage postage/lithograph mat frame
	var outer_mat := _make_card(Color("faf6ea"), COL_INK, 4, 8, 8)
	var omsb := outer_mat.get_theme_stylebox("panel") as StyleBoxFlat
	omsb.set_border_width_all(2)
	omsb.shadow_color = Color(0.06, 0.22, 0.24, 0.16)
	omsb.shadow_size = 8
	outer_mat.position = Vector2(12, 12)
	outer_mat.size = Vector2(428, 316)
	art_wrap.add_child(outer_mat)

	var mat_v := VBoxContainer.new()
	mat_v.add_theme_constant_override("separation", 6)
	outer_mat.add_child(mat_v)

	var inner_frame := _make_card(COL_TEAL_DEEP, COL_BRASS, 2, 2, 2)
	inner_frame.size_flags_vertical = Control.SIZE_EXPAND_FILL
	mat_v.add_child(inner_frame)

	var art_tex := TextureRect.new()
	art_tex.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	art_tex.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_COVERED
	art_tex.texture = _load_ui_texture("res://assets/ui/ticket_vignette.jpg")
	inner_frame.add_child(art_tex)

	var cap_lbl := _make_label("◆  南 岸 渡 口  ·  海 岸 长 廊  ·  庆 典 运 河  ◆", 11, COL_INK_SOFT, _font_bold)
	cap_lbl.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	mat_v.add_child(cap_lbl)

	# Overlapping 3-ring tilted civic customs postmark straddling upper-right of the vignette!
	var postmark := UIWidgets.PostmarkStamp.new(_font_bold, "海滨渡口", "准予登城", Color("134c54cc"), 108.0, "盛夏季")
	postmark.position = Vector2(360, -14)
	art_wrap.add_child(postmark)

	# Overlapping embossed golden-ivory 12-petal coastal Daisy Seal anchoring bottom-left of vignette!
	var seal_bg := _make_card(COL_PAPER, COL_BRASS, 32, 4, 4)
	seal_bg.position = Vector2(-6, 286)
	seal_bg.custom_minimum_size = Vector2(56, 56)
	seal_bg.add_child(UIWidgets.DaisySeal.new(48.0, true))
	art_wrap.add_child(seal_bg)

	# --- BOTTOM STRUCTURED 3-CELL FERRY MANIFEST LEDGER ---
	var ledger_box := _make_card(Color(0.955, 0.916, 0.828, 0.72), COL_INK, 4, 16, 11)
	body.add_child(ledger_box)

	var l_row := HBoxContainer.new()
	l_row.add_theme_constant_override("separation", 18)
	ledger_box.add_child(l_row)

	l_row.add_child(_make_ledger_cell("登岸泊位 · PIER", "南岸渡口 · 01 号", "外海观光小艇直达", 0.95))
	l_row.add_child(_make_v_rule())
	l_row.add_child(_make_ledger_cell("推荐动线 · ROUTE", "外海渡口 → 海岸广场 → 中心运河", "沿河长廊与海滨场馆全线开放", 1.55))
	l_row.add_child(_make_v_rule())
	l_row.add_child(_make_ledger_cell("有效期限 · VALIDITY", "盛夏季无限次通票", "免费登城 · 随时凭票返程", 1.0))

	# --- MICRO CIVIC PRINT COLOPHON ---
	var foot_row := HBoxContainer.new()
	body.add_child(foot_row)
	var f_l := _make_label("海滨欢庆观光局印制   ·   沿右侧齿孔撕下副券即可登岸", 11, COL_INK_SOFT, _font_reg)
	f_l.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	foot_row.add_child(f_l)
	foot_row.add_child(_make_label("SERIES 1964-S   ·   EDITION I", 11, COL_INK_SOFT, _font_bold))


func _build_ticket_right_stub() -> void:
	_ticket_right = Control.new()
	_ticket_right.position = Vector2(TICKET_LEFT_W, 0.0)
	_ticket_right.size = Vector2(TICKET_RIGHT_W, TICKET_BASE_H)
	# Pivot cleanly on the perforation seam so hover & rip tilt physically right off the pinholes!
	_ticket_right.pivot_offset = Vector2(0.0, TICKET_BASE_H * 0.5)
	_ticket_stage.add_child(_ticket_right)

	_ticket_right_bg = UIWidgets.TicketHalfBg.new(1, 18.0)
	_ticket_right.add_child(_ticket_right_bg)

	var guilloche := UIWidgets.TicketGuillocheOverlay.new(1, _font_bold, 18.0)
	_ticket_right.add_child(guilloche)

	# Padded content column inside right stub (cleanly inside corner rosettes, right thumb notch & above retro barcode!)
	var stub := VBoxContainer.new()
	stub.position = Vector2(28, 66)
	stub.size = Vector2(TICKET_RIGHT_W - 92, TICKET_BASE_H - 196)
	stub.add_theme_constant_override("separation", 14)
	_ticket_right.add_child(stub)

	# --- TOP CORAL-VERMILION STUB HEADER BAND ---
	var stub_hdr := _make_card(COL_CORAL, Color(0.99, 0.94, 0.82, 0.80), 4, 12, 9)
	stub_hdr.custom_minimum_size = Vector2(0, 62)
	stub.add_child(stub_hdr)

	var sh_v := VBoxContainer.new()
	sh_v.alignment = BoxContainer.ALIGNMENT_CENTER
	sh_v.add_theme_constant_override("separation", 1)
	stub_hdr.add_child(sh_v)
	var sh_t := _make_label("登  城  副  券", 20, COL_IVORY, _font_title)
	sh_t.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	sh_v.add_child(sh_t)
	var sh_e := _make_label("ADMIT ONE  ·  TEAR STUB", 10, Color(0.99, 0.93, 0.80, 0.90), _font_bold)
	sh_e.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	sh_v.add_child(sh_e)

	# Tear-line cue strip
	var cue := _make_label("◂  沿左侧齿孔撕开   ·   NO. 04287", 11, COL_INK_SOFT, _font_bold)
	cue.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	stub.add_child(cue)

	# Center Focal Medallion + Primary & Secondary Buttons
	var mid := VBoxContainer.new()
	mid.size_flags_vertical = Control.SIZE_EXPAND_FILL
	mid.alignment = BoxContainer.ALIGNMENT_CENTER
	mid.add_theme_constant_override("separation", 16)
	stub.add_child(mid)

	var med_center := CenterContainer.new()
	mid.add_child(med_center)
	var med_ring := _make_card(COL_PAPER_INSET, COL_BRASS, 38, 10, 10)
	med_ring.custom_minimum_size = Vector2(74, 74)
	med_ring.add_child(UIWidgets.DaisySeal.new(54.0, true))
	med_center.add_child(med_ring)

	var dock_lbl := _make_label("南 岸 渡 口  ·  即 刻 登 岸", 14, COL_INK, _font_bold)
	dock_lbl.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	mid.add_child(dock_lbl)

	# BIG TACTILE CORAL STAMP CTA BUTTON: "撕 票 登 城"
	_btn_tear = Button.new()
	_btn_tear.text = "撕  票  登  城"
	_btn_tear.focus_mode = Control.FOCUS_NONE
	_btn_tear.custom_minimum_size = Vector2(0, 68)
	_btn_tear.mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND
	_btn_tear.add_theme_font_override("font", _font_title)
	_btn_tear.add_theme_font_size_override("font_size", 24)
	var t_sb := StyleBoxFlat.new()
	t_sb.bg_color = COL_CORAL
	t_sb.border_color = Color(0.99, 0.95, 0.85, 0.90)
	t_sb.set_border_width_all(2)
	t_sb.set_corner_radius_all(6)
	t_sb.shadow_color = Color(0.10, 0.25, 0.27, 0.24)
	t_sb.shadow_size = 6
	t_sb.shadow_offset = Vector2(0, 3)
	_btn_tear.add_theme_stylebox_override("normal", t_sb)
	var t_hov := t_sb.duplicate() as StyleBoxFlat
	t_hov.bg_color = COL_CORAL.lightened(0.08)
	t_hov.border_color = COL_IVORY
	_btn_tear.add_theme_stylebox_override("hover", t_hov)
	var t_pr := t_sb.duplicate() as StyleBoxFlat
	t_pr.bg_color = COL_CORAL.darkened(0.08)
	_btn_tear.add_theme_stylebox_override("pressed", t_pr)
	_btn_tear.add_theme_stylebox_override("disabled", t_pr)
	_btn_tear.add_theme_color_override("font_color", COL_IVORY)
	_btn_tear.add_theme_color_override("font_hover_color", COL_IVORY)
	_btn_tear.add_theme_color_override("font_pressed_color", COL_IVORY)
	_btn_tear.add_theme_color_override("font_disabled_color", Color(0.99, 0.95, 0.85, 0.72))
	_btn_tear.mouse_entered.connect(func(): _stub_hover = true)
	_btn_tear.mouse_exited.connect(func(): _stub_hover = false)
	_btn_tear.pressed.connect(func(): begin_ticket_tear("pier", false))
	mid.add_child(_btn_tear)

	# SECONDARY BUTTON: "选 址 直 达 ▾"
	_btn_jump = _make_paper_btn("选  址  直  达  ▾", 16, 44)
	_btn_jump.mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND
	_btn_jump.pressed.connect(func():
		if _jump_modal and not _tearing:
			_jump_modal.visible = not _jump_modal.visible
	)
	mid.add_child(_btn_jump)

	# Vintage validation badges + compact control whisper
	var check_lbl := _make_label("✓ 漫步   ·   ✓ 观演   ·   ✓ 渡轮", 12, COL_CORAL, _font_bold)
	check_lbl.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	mid.add_child(check_lbl)

	var keys_lbl := _make_label("WASD 漫步 · Shift 奔跑 · C 俯身\nE 交互 · Tab 导览地图与设置", 12, COL_INK_SOFT, _font_reg)
	keys_lbl.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	mid.add_child(keys_lbl)


func _build_jump_modal(spawns: Dictionary) -> void:
	## Clean un-tilted vintage "直达航线 · 选址名录" overlay so picking any landmark is effortless & also plays the rip animation!
	_jump_modal = Control.new()
	_jump_modal.set_anchors_preset(Control.PRESET_FULL_RECT)
	_jump_modal.visible = false
	_cover.add_child(_jump_modal)

	var dim_btn := Button.new()
	dim_btn.set_anchors_preset(Control.PRESET_FULL_RECT)
	dim_btn.focus_mode = Control.FOCUS_NONE
	var dsb := StyleBoxFlat.new()
	dsb.bg_color = Color(0.03, 0.13, 0.15, 0.56)
	dim_btn.add_theme_stylebox_override("normal", dsb)
	dim_btn.add_theme_stylebox_override("hover", dsb)
	dim_btn.add_theme_stylebox_override("pressed", dsb)
	dim_btn.pressed.connect(func(): _jump_modal.visible = false)
	_jump_modal.add_child(dim_btn)

	var center := CenterContainer.new()
	center.set_anchors_preset(Control.PRESET_FULL_RECT)
	center.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_jump_modal.add_child(center)

	var card := _make_card(COL_PAPER, COL_INK, 10, 22, 18)
	var csb := card.get_theme_stylebox("panel") as StyleBoxFlat
	csb.set_border_width_all(2)
	csb.shadow_color = Color(0.02, 0.08, 0.10, 0.45)
	csb.shadow_size = 20
	card.custom_minimum_size = Vector2(560, 0)
	center.add_child(card)

	var vbox := VBoxContainer.new()
	vbox.add_theme_constant_override("separation", 12)
	card.add_child(vbox)

	var hdr := HBoxContainer.new()
	hdr.add_theme_constant_override("separation", 10)
	vbox.add_child(hdr)
	hdr.add_child(UIWidgets.DaisySeal.new(24.0, true))
	var ht := _make_label("直达航线 · 选择登岸地点", 17, COL_INK, _font_title)
	ht.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	hdr.add_child(ht)
	var close_b := _make_paper_btn("关闭", 12, 28)
	close_b.pressed.connect(func(): _jump_modal.visible = false)
	hdr.add_child(close_b)

	var sep := ColorRect.new()
	sep.custom_minimum_size = Vector2(0, 1)
	sep.color = COL_BRASS_SOFT
	vbox.add_child(sep)

	var jgrid := GridContainer.new()
	jgrid.columns = 2
	jgrid.add_theme_constant_override("h_separation", 10)
	jgrid.add_theme_constant_override("v_separation", 8)
	vbox.add_child(jgrid)

	var quick_keys: Array[String] = ["pier", "blast_lot", "memorial", "worry_depot", "pool", "island", "bridge", "dam", "clinic", "grove"]
	for key in quick_keys:
		if not spawns.has(key):
			continue
		var lbl := _short_label(String(spawns[key]["label"]))
		var b := _make_paper_btn(lbl, 14, 38)
		b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		var watch: bool = (key == "bridge")
		b.pressed.connect(func(): begin_ticket_tear(key, watch))
		jgrid.add_child(b)


func _make_ledger_cell(kicker: String, main_txt: String, sub_txt: String, stretch: float) -> VBoxContainer:
	var v := VBoxContainer.new()
	v.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	v.size_flags_stretch_ratio = stretch
	v.add_theme_constant_override("separation", 2)
	v.add_child(_make_label(kicker, 10, COL_CORAL, _font_bold))
	v.add_child(_make_label(main_txt, 14, COL_INK, _font_bold))
	v.add_child(_make_label(sub_txt, 11, COL_INK_SOFT, _font_reg))
	return v


func _make_v_rule() -> ColorRect:
	var r := ColorRect.new()
	r.custom_minimum_size = Vector2(1, 44)
	r.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	r.color = COL_BRASS_SOFT
	return r


# ==============================================================================
# 2. MINIMALIST PLAY HUD + DIRECTION 1 PAPER-TICKET INTERACTION PROMPT
# ==============================================================================
func _build_play_hud() -> void:
	_play_bar = Control.new()
	_play_bar.set_anchors_preset(Control.PRESET_FULL_RECT)
	_play_bar.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_play_bar)

	# Top-right bar (shrunk to ONLY a light cream-paper "Tab 导览" corner tag in normal play!)
	var top_wrap := VBoxContainer.new()
	top_wrap.anchor_left = 1.0
	top_wrap.anchor_right = 1.0
	top_wrap.offset_left = -820
	top_wrap.offset_right = -18
	top_wrap.offset_top = 16
	top_wrap.offset_bottom = 86
	top_wrap.add_theme_constant_override("separation", 5)
	top_wrap.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_play_bar.add_child(top_wrap)

	var top_row := HBoxContainer.new()
	top_row.alignment = BoxContainer.ALIGNMENT_END
	top_row.add_theme_constant_override("separation", 8)
	top_row.mouse_filter = Control.MOUSE_FILTER_IGNORE
	top_wrap.add_child(top_row)

	# Developer Mode floating toolbar (hidden by default!)
	_dev_bar = HBoxContainer.new()
	_dev_bar.alignment = BoxContainer.ALIGNMENT_END
	_dev_bar.add_theme_constant_override("separation", 6)
	_dev_bar.visible = false
	top_row.add_child(_dev_bar)

	var fps_pill := _make_card(Color(0.976, 0.945, 0.871, 0.92), Color(COL_INK.r, COL_INK.g, COL_INK.b, 0.55), 6, 10, 4)
	_fps_label = _make_label("60 FPS", 12, COL_CORAL, _font_bold)
	fps_pill.add_child(_fps_label)
	_dev_bar.add_child(fps_pill)

	_btn_decor = _make_pill_btn("B 屋顶开", false)
	_btn_decor.pressed.connect(func(): toggle_decor_requested.emit())
	_dev_bar.add_child(_btn_decor)

	_btn_quality = _make_pill_btn("Q 标准", false)
	_btn_quality.pressed.connect(func(): toggle_quality_requested.emit())
	_dev_bar.add_child(_btn_quality)

	_btn_sound = _make_pill_btn("M 声音开", false)
	_btn_sound.pressed.connect(func(): toggle_sound_requested.emit())
	_dev_bar.add_child(_btn_sound)

	_btn_pace = _make_pill_btn("V 2.05 m/s", false)
	_btn_pace.pressed.connect(func(): toggle_pace_requested.emit())
	_dev_bar.add_child(_btn_pace)

	_btn_flight = _make_pill_btn("F 飞行", false)
	_btn_flight.pressed.connect(func(): toggle_flight_requested.emit())
	_dev_bar.add_child(_btn_flight)

	_btn_camera = _make_pill_btn("G 演出镜头", true)
	_btn_camera.visible = false
	_btn_camera.pressed.connect(func(): toggle_camera_requested.emit())
	top_row.add_child(_btn_camera)

	_btn_flight_pill = _make_pill_btn("F 返回 · E 降落", true)
	_btn_flight_pill.visible = false
	_btn_flight_pill.pressed.connect(func(): toggle_flight_requested.emit())
	top_row.add_child(_btn_flight_pill)

	# Quiet paper-stub "Tab 导览" corner tag (matching Direction 1 cream cardstock aesthetic!)
	var btn_map := _make_pill_btn("Tab 导览", false)
	btn_map.modulate.a = 0.86
	btn_map.mouse_entered.connect(func(): btn_map.modulate.a = 1.0)
	btn_map.mouse_exited.connect(func(): btn_map.modulate.a = 0.86)
	btn_map.pressed.connect(func(): resume_requested.emit())
	top_row.add_child(btn_map)

	# Live coordinate micro-pill right below Dev Bar when Dev Mode is ON
	var coord_row := HBoxContainer.new()
	coord_row.alignment = BoxContainer.ALIGNMENT_END
	coord_row.mouse_filter = Control.MOUSE_FILTER_IGNORE
	top_wrap.add_child(coord_row)
	_dev_coords_pill = _make_card(Color(0.976, 0.945, 0.871, 0.88), Color(COL_INK.r, COL_INK.g, COL_INK.b, 0.40), 5, 8, 2)
	_dev_coords_pill.visible = false
	_dev_coords_pill.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_dev_coords_hud = _make_label("", 11, COL_INK, _font_reg)
	_dev_coords_pill.add_child(_dev_coords_hud)
	coord_row.add_child(_dev_coords_pill)

	# --- DIRECTION 1: PERFORATED CREAM PAPER-TICKET INTERACTION PROMPT ---
	_prompt_root = CenterContainer.new()
	_prompt_root.anchor_left = 0.0
	_prompt_root.anchor_right = 1.0
	_prompt_root.anchor_top = 1.0
	_prompt_root.anchor_bottom = 1.0
	_prompt_root.offset_top = -102
	_prompt_root.offset_bottom = -36
	_prompt_root.visible = false
	_prompt_root.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_play_bar.add_child(_prompt_root)

	var p_ticket := _make_paper_ticket_box(
		28, 13,
		COL_PAPER,
		Color(COL_INK.r, COL_INK.g, COL_INK.b, 0.92),
		Color(COL_CORAL.r, COL_CORAL.g, COL_CORAL.b, 0.54),
		6.5, 5.5, 5.0, 4.5
	)
	_prompt_ticket = p_ticket["root"]
	_prompt_bg = p_ticket["bg"]
	_prompt_root.add_child(_prompt_ticket)

	var p_row := HBoxContainer.new()
	p_row.alignment = BoxContainer.ALIGNMENT_CENTER
	p_row.add_theme_constant_override("separation", 10)
	p_row.mouse_filter = Control.MOUSE_FILTER_IGNORE
	(p_ticket["inner"] as MarginContainer).add_child(p_row)

	# Tiny geometric daisy ink dot for pure status/narrative paper tags
	_prompt_dot_l = UIWidgets.DaisySeal.new(15.0, true)
	p_row.add_child(_prompt_dot_l)

	# Coral carnival ink stamp [E] + tiny vertical ticket divider for actionable interactions
	_prompt_key_stamp = UIWidgets.InkKeyStamp.new(_font_bold, 26.0, "E")
	p_row.add_child(_prompt_key_stamp)

	_prompt_stub_dash = ColorRect.new()
	_prompt_stub_dash.custom_minimum_size = Vector2(1, 18)
	_prompt_stub_dash.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	_prompt_stub_dash.color = Color(COL_INK.r, COL_INK.g, COL_INK.b, 0.28)
	p_row.add_child(_prompt_stub_dash)

	_prompt_label = _make_label("", 15, COL_INK, _font_bold)
	_prompt_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	p_row.add_child(_prompt_label)

	_prompt_dot_r = UIWidgets.DaisySeal.new(15.0, true)
	p_row.add_child(_prompt_dot_r)

	# Top-center perforated cream paper-ticket Toast
	var toast_center := CenterContainer.new()
	toast_center.anchor_left = 0.0
	toast_center.anchor_right = 1.0
	toast_center.offset_top = 18
	toast_center.offset_bottom = 72
	toast_center.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_play_bar.add_child(toast_center)

	var t_ticket := _make_paper_ticket_box(
		26, 11,
		COL_PAPER,
		Color(COL_INK.r, COL_INK.g, COL_INK.b, 0.88),
		Color(COL_BRASS.r, COL_BRASS.g, COL_BRASS.b, 0.58),
		5.5, 5.0, 4.5, 4.0
	)
	_toast_panel = t_ticket["root"]
	_toast_panel.visible = false
	toast_center.add_child(_toast_panel)

	var t_row := HBoxContainer.new()
	t_row.alignment = BoxContainer.ALIGNMENT_CENTER
	t_row.add_theme_constant_override("separation", 8)
	(t_ticket["inner"] as MarginContainer).add_child(t_row)
	t_row.add_child(UIWidgets.DaisySeal.new(18.0, true))
	_toast_label = _make_label("", 14, COL_INK, _font_bold)
	t_row.add_child(_toast_label)

	# Brief first-arrival bottom whisper paper strip (fades gently after ~5s)
	var arr_center := CenterContainer.new()
	arr_center.anchor_left = 0.0
	arr_center.anchor_right = 1.0
	arr_center.anchor_top = 1.0
	arr_center.anchor_bottom = 1.0
	arr_center.offset_top = -42
	arr_center.offset_bottom = -8
	arr_center.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_play_bar.add_child(arr_center)

	var a_ticket := _make_paper_ticket_box(
		20, 7,
		Color(0.98, 0.95, 0.88, 0.94),
		Color(COL_INK.r, COL_INK.g, COL_INK.b, 0.58),
		Color(COL_BRASS.r, COL_BRASS.g, COL_BRASS.b, 0.35),
		4.0, 4.0, 3.5, 3.0
	)
	_arrival_hint = a_ticket["root"]
	_arrival_hint.visible = false
	arr_center.add_child(_arrival_hint)
	(a_ticket["inner"] as MarginContainer).add_child(_make_label("按 Tab 随时打开导览地图、设置与开发者模式", 12, COL_INK, _font_reg))


# ==============================================================================
# 3. VINTAGE SEASIDE GUIDEBOOK MAP + SETTINGS + DEVELOPER MODE (TAB)
# ==============================================================================
func _build_map_overlay(spawns: Dictionary) -> void:
	_map_overlay = Control.new()
	_map_overlay.set_anchors_preset(Control.PRESET_FULL_RECT)
	_map_overlay.visible = false
	add_child(_map_overlay)

	var dim := ColorRect.new()
	dim.set_anchors_preset(Control.PRESET_FULL_RECT)
	dim.color = Color(0.04, 0.14, 0.17, 0.72)
	_map_overlay.add_child(dim)

	var center := CenterContainer.new()
	center.set_anchors_preset(Control.PRESET_FULL_RECT)
	_map_overlay.add_child(center)

	var folio := _make_card(COL_PAPER, COL_INK, 12, 18, 16)
	var f_sb := folio.get_theme_stylebox("panel") as StyleBoxFlat
	f_sb.border_width_left = 2
	f_sb.border_width_right = 2
	f_sb.border_width_top = 2
	f_sb.border_width_bottom = 2
	f_sb.shadow_color = Color(0.02, 0.08, 0.10, 0.45)
	f_sb.shadow_size = 22
	center.add_child(folio)

	var hbox := HBoxContainer.new()
	hbox.add_theme_constant_override("separation", 20)
	folio.add_child(hbox)

	var map_frame := _make_card(COL_TEAL_DEEP, COL_BRASS, 8, 4, 4)
	hbox.add_child(map_frame)

	var map_box := Control.new()
	map_box.custom_minimum_size = Vector2(408, 606)
	map_box.clip_contents = true
	map_frame.add_child(map_box)

	_map_tex_rect = TextureRect.new()
	_map_tex_rect.set_anchors_preset(Control.PRESET_FULL_RECT)
	_map_tex_rect.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	_map_tex_rect.stretch_mode = TextureRect.STRETCH_SCALE
	_map_tex_rect.texture = _load_ui_texture("res://assets/ui/map.png")
	map_box.add_child(_map_tex_rect)

	var compass := UIWidgets.CompassRose.new(_font_bold)
	compass.anchor_left = 1.0
	compass.anchor_right = 1.0
	compass.offset_left = -54
	compass.offset_right = -8
	compass.offset_top = 8
	compass.offset_bottom = 54
	map_box.add_child(compass)

	_map_dots.clear()
	for key in spawns.keys():
		var sp: Dictionary = spawns[key]
		if not sp.has("pos"):
			continue
		var p: Array = sp["pos"]
		var uv := _world_to_map_uv(float(p[0]), -float(p[2]))
		var dot := _make_map_dot(key, String(sp["label"]), uv, key == "bridge")
		map_box.add_child(dot)
		_map_dots[key] = dot

	_map_pin = UIWidgets.MapPinArrow.new()
	map_box.add_child(_map_pin)

	_map_hover_tip = _make_card(COL_TEAL_DEEP, COL_BRASS, 8, 9, 4)
	_map_hover_tip.visible = false
	_map_hover_tip.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_map_hover_lbl = _make_label("", 12, COL_IVORY, _font_bold)
	_map_hover_tip.add_child(_map_hover_lbl)
	map_box.add_child(_map_hover_tip)

	var cap_pill := _make_card(Color(0.98, 0.95, 0.88, 0.90), COL_INK, 6, 8, 3)
	cap_pill.anchor_top = 1.0
	cap_pill.anchor_bottom = 1.0
	cap_pill.offset_left = 8
	cap_pill.offset_top = -30
	cap_pill.offset_bottom = -8
	cap_pill.mouse_filter = Control.MOUSE_FILTER_IGNORE
	cap_pill.add_child(_make_label("点击地图圆点或右侧名录即可前往", 11, COL_INK, _font_bold))
	map_box.add_child(cap_pill)

	var side := VBoxContainer.new()
	side.custom_minimum_size = Vector2(400, 614)
	side.add_theme_constant_override("separation", 10)
	hbox.add_child(side)

	var hdr := HBoxContainer.new()
	hdr.add_theme_constant_override("separation", 10)
	side.add_child(hdr)
	hdr.add_child(UIWidgets.DaisySeal.new(26.0, true))
	var hdr_title := _make_label("小城导览 · 地图与设置", 20, COL_INK, _font_title)
	hdr_title.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	hdr.add_child(hdr_title)
	_resume = _make_ticket_btn("继续散步 (Tab)", true, 13, 34)
	_resume.custom_minimum_size = Vector2(124, 34)
	_resume.pressed.connect(func(): resume_requested.emit())
	hdr.add_child(_resume)

	var joy_bar := _make_card(COL_PAPER_INSET, COL_BRASS_SOFT, 8, 12, 7)
	side.add_child(joy_bar)
	var j_row := HBoxContainer.new()
	j_row.add_theme_constant_override("separation", 8)
	j_row.alignment = BoxContainer.ALIGNMENT_BEGIN
	joy_bar.add_child(j_row)
	j_row.add_child(_make_label("快乐值", 14, COL_INK, _font_bold))
	_joy_seals.clear()
	for i in 5:
		var seal := UIWidgets.DaisySeal.new(22.0, false)
		_joy_seals.append(seal)
		j_row.add_child(seal)
	_joy_status_lbl = _make_label("0 / 5", 13, COL_INK_SOFT, _font_bold)
	_joy_status_lbl.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_joy_status_lbl.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	j_row.add_child(_joy_status_lbl)

	var scroll := ScrollContainer.new()
	scroll.size_flags_vertical = Control.SIZE_EXPAND_FILL
	scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	side.add_child(scroll)

	var dir_box := VBoxContainer.new()
	dir_box.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	dir_box.add_theme_constant_override("separation", 8)
	scroll.add_child(dir_box)

	var sections := [
		{"title": "海岸与外城区", "keys": ["pier", "table6", "laundry", "cinema", "blast_lot", "memorial", "worry_depot", "pool"]},
		{"title": "河心岛与庆典轴线", "keys": ["skate", "island", "bus", "bridge_west", "bridge"]},
		{"title": "中心五馆", "keys": ["clinic", "casino", "library", "arcade", "museum"]},
		{"title": "双塔水坝与北山", "keys": ["dam", "grove"]},
	]
	for sec in sections:
		var sec_lbl := _make_label(String(sec["title"]), 12, COL_INK_SOFT, _font_bold)
		dir_box.add_child(sec_lbl)
		var g := GridContainer.new()
		g.columns = 2
		g.add_theme_constant_override("h_separation", 6)
		g.add_theme_constant_override("v_separation", 6)
		dir_box.add_child(g)
		for key in sec["keys"]:
			if not spawns.has(key):
				continue
			var b := _make_paper_btn(_short_label(String(spawns[key]["label"])), 13, 30)
			b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
			var watch: bool = (key == "bridge")
			b.pressed.connect(func(): spawn_requested.emit(key, watch))
			b.mouse_entered.connect(func(): _highlight_dot(key, true))
			b.mouse_exited.connect(func(): _highlight_dot(key, false))
			g.add_child(b)

	var set_card := _make_card(COL_PAPER_INSET, COL_BRASS_SOFT, 10, 12, 10)
	side.add_child(set_card)

	var set_box := VBoxContainer.new()
	set_box.add_theme_constant_override("separation", 8)
	set_card.add_child(set_box)

	var std_row := HBoxContainer.new()
	std_row.add_theme_constant_override("separation", 6)
	set_box.add_child(std_row)

	_set_sound_btn = _make_paper_btn("声音：开启 (M)", 12, 30)
	_set_sound_btn.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_set_sound_btn.pressed.connect(func(): toggle_sound_requested.emit())
	std_row.add_child(_set_sound_btn)

	_set_quality_btn = _make_paper_btn("画质：标准 (Q)", 12, 30)
	_set_quality_btn.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_set_quality_btn.pressed.connect(func(): toggle_quality_requested.emit())
	std_row.add_child(_set_quality_btn)

	var btn_home := _make_paper_btn("回到封面", 12, 30)
	btn_home.custom_minimum_size = Vector2(78, 30)
	btn_home.pressed.connect(func(): home_requested.emit())
	std_row.add_child(btn_home)

	var dev_hdr := HBoxContainer.new()
	dev_hdr.add_theme_constant_override("separation", 8)
	set_box.add_child(dev_hdr)

	dev_hdr.add_child(_make_label("开发者模式", 13, COL_INK, _font_bold))
	var dev_desc := _make_label("启用飞行、步速、屋顶装饰与实时帧率", 11, COL_INK_SOFT, _font_reg)
	dev_desc.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	dev_hdr.add_child(dev_desc)

	_dev_toggle = Button.new()
	_dev_toggle.focus_mode = Control.FOCUS_NONE
	_dev_toggle.custom_minimum_size = Vector2(68, 26)
	_dev_toggle.add_theme_font_override("font", _font_bold)
	_dev_toggle.add_theme_font_size_override("font_size", 12)
	_dev_toggle.pressed.connect(func(): set_dev_mode(not _dev_mode))
	_sync_dev_toggle_style()
	dev_hdr.add_child(_dev_toggle)

	_dev_drawer = VBoxContainer.new()
	_dev_drawer.add_theme_constant_override("separation", 7)
	_dev_drawer.visible = false
	set_box.add_child(_dev_drawer)

	var sep := ColorRect.new()
	sep.custom_minimum_size = Vector2(0, 1)
	sep.color = COL_BRASS_SOFT
	_dev_drawer.add_child(sep)

	var dev_btns := HBoxContainer.new()
	dev_btns.add_theme_constant_override("separation", 6)
	_dev_drawer.add_child(dev_btns)

	_dev_flight_btn = _make_ticket_btn("开启自由飞行 (F)", false, 12, 30)
	_dev_flight_btn.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_dev_flight_btn.pressed.connect(func(): toggle_flight_requested.emit())
	dev_btns.add_child(_dev_flight_btn)

	_dev_decor_btn = _make_paper_btn("屋顶装饰：开启 (B)", 12, 30)
	_dev_decor_btn.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_dev_decor_btn.pressed.connect(func(): toggle_decor_requested.emit())
	dev_btns.add_child(_dev_decor_btn)

	var w_row := HBoxContainer.new()
	w_row.add_theme_constant_override("separation", 8)
	_dev_drawer.add_child(w_row)
	var w_lbl := _make_label("步行速度", 12, COL_INK, _font_bold)
	w_lbl.custom_minimum_size = Vector2(58, 0)
	w_row.add_child(w_lbl)
	_walk_slider = HSlider.new()
	_walk_slider.min_value = 1.2
	_walk_slider.max_value = 6.0
	_walk_slider.step = 0.05
	_walk_slider.value = 2.05
	_walk_slider.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_style_slider(_walk_slider)
	_walk_slider.value_changed.connect(func(val: float):
		if _syncing_sliders:
			return
		_walk_val_lbl.text = "%.2f m/s" % val
		walk_pace_changed.emit(val)
	)
	w_row.add_child(_walk_slider)
	_walk_val_lbl = _make_label("2.05 m/s", 12, COL_INK_SOFT, _font_bold)
	_walk_val_lbl.custom_minimum_size = Vector2(64, 0)
	_walk_val_lbl.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	w_row.add_child(_walk_val_lbl)

	var f_row := HBoxContainer.new()
	f_row.add_theme_constant_override("separation", 8)
	_dev_drawer.add_child(f_row)
	var f_lbl := _make_label("飞行速度", 12, COL_INK, _font_bold)
	f_lbl.custom_minimum_size = Vector2(58, 0)
	f_row.add_child(f_lbl)
	_fly_slider = HSlider.new()
	_fly_slider.min_value = 4.0
	_fly_slider.max_value = 64.0
	_fly_slider.step = 2.0
	_fly_slider.value = 16.0
	_fly_slider.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_style_slider(_fly_slider)
	_fly_slider.value_changed.connect(func(val: float):
		if _syncing_sliders:
			return
		_fly_val_lbl.text = "%d m/s" % roundi(val)
		flight_speed_changed.emit(val)
	)
	f_row.add_child(_fly_slider)
	_fly_val_lbl = _make_label("16 m/s", 12, COL_INK_SOFT, _font_bold)
	_fly_val_lbl.custom_minimum_size = Vector2(64, 0)
	_fly_val_lbl.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	f_row.add_child(_fly_val_lbl)

	_dev_coords_map = _make_label("坐标  X 0.0 · Y 0.0 · Z 0.0", 11, COL_INK_SOFT, _font_reg)
	_dev_coords_map.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	_dev_drawer.add_child(_dev_coords_map)


func _make_map_dot(key: String, label_text: String, uv: Vector2, watch_festa: bool) -> Button:
	var b := Button.new()
	b.focus_mode = Control.FOCUS_NONE
	b.anchor_left = uv.x
	b.anchor_right = uv.x
	b.anchor_top = uv.y
	b.anchor_bottom = uv.y
	b.offset_left = -6
	b.offset_top = -6
	b.offset_right = 6
	b.offset_bottom = 6
	var sb := StyleBoxFlat.new()
	sb.bg_color = Color(0.99, 0.96, 0.87, 0.94)
	sb.border_color = COL_TEAL_DEEP
	sb.set_border_width_all(2)
	sb.set_corner_radius_all(8)
	b.add_theme_stylebox_override("normal", sb)
	var h := sb.duplicate() as StyleBoxFlat
	h.bg_color = COL_CORAL
	h.border_color = COL_IVORY
	b.add_theme_stylebox_override("hover", h)
	b.add_theme_stylebox_override("pressed", h)
	b.pressed.connect(func(): spawn_requested.emit(key, watch_festa))
	b.mouse_entered.connect(func(): _show_map_tip(uv, label_text))
	b.mouse_exited.connect(func(): _map_hover_tip.visible = false)
	return b


func _highlight_dot(key: String, on: bool) -> void:
	if not _map_dots.has(key):
		return
	var b := _map_dots[key] as Button
	if on:
		b.offset_left = -8
		b.offset_top = -8
		b.offset_right = 8
		b.offset_bottom = 8
		var sp: Dictionary = _spawns[key]
		var p: Array = sp["pos"]
		_show_map_tip(_world_to_map_uv(float(p[0]), -float(p[2])), String(sp["label"]))
	else:
		b.offset_left = -6
		b.offset_top = -6
		b.offset_right = 6
		b.offset_bottom = 6
		_map_hover_tip.visible = false


func _show_map_tip(uv: Vector2, txt: String) -> void:
	_map_hover_lbl.text = txt
	_map_hover_tip.visible = true
	var anchor_x := clampf(uv.x, 0.20, 0.80)
	var above := uv.y > 0.14
	_map_hover_tip.anchor_left = anchor_x
	_map_hover_tip.anchor_right = anchor_x
	_map_hover_tip.anchor_top = uv.y
	_map_hover_tip.anchor_bottom = uv.y
	_map_hover_tip.grow_horizontal = Control.GROW_DIRECTION_BOTH
	_map_hover_tip.offset_left = -40
	_map_hover_tip.offset_right = 40
	_map_hover_tip.offset_top = -38 if above else 12
	_map_hover_tip.offset_bottom = -12 if above else 38


# ==============================================================================
# 4. OPTICAL BINOCULAR OVERLAY
# ==============================================================================
func _build_scope_overlay() -> void:
	_scope_overlay = Control.new()
	_scope_overlay.set_anchors_preset(Control.PRESET_FULL_RECT)
	_scope_overlay.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_scope_overlay.visible = false
	add_child(_scope_overlay)

	var lens := ColorRect.new()
	lens.set_anchors_preset(Control.PRESET_FULL_RECT)
	lens.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var mat := ShaderMaterial.new()
	mat.shader = BINOCULAR_SHADER
	lens.material = mat
	_scope_overlay.add_child(lens)

	var plate_center := CenterContainer.new()
	plate_center.anchor_left = 0.0
	plate_center.anchor_right = 1.0
	plate_center.offset_top = 20
	plate_center.offset_bottom = 66
	plate_center.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_scope_overlay.add_child(plate_center)

	var plate_ticket := _make_paper_ticket_box(
		26, 11,
		COL_PAPER,
		Color(COL_INK.r, COL_INK.g, COL_INK.b, 0.90),
		Color(COL_CORAL.r, COL_CORAL.g, COL_CORAL.b, 0.45),
		5.5, 5.0, 4.0, 3.8
	)
	plate_center.add_child(plate_ticket["root"])

	_scope_label = _make_label("", 14, COL_INK, _font_bold)
	_scope_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	(plate_ticket["inner"] as MarginContainer).add_child(_scope_label)

	var exit_lbl := _make_label("按 E 或 Esc 离开望远镜", 12, Color(0.95, 0.90, 0.78, 0.78), _font_reg)
	exit_lbl.anchor_left = 0.5
	exit_lbl.anchor_right = 0.5
	exit_lbl.anchor_top = 1.0
	exit_lbl.anchor_bottom = 1.0
	exit_lbl.offset_left = -120
	exit_lbl.offset_right = 120
	exit_lbl.offset_top = -44
	exit_lbl.offset_bottom = -20
	exit_lbl.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_scope_overlay.add_child(exit_lbl)


# ==============================================================================
# STYLE HELPERS
# ==============================================================================
func _short_label(full: String) -> String:
	var clean := full.replace("左岸 · ", "").replace("右岸 · ", "").replace("海岸 · ", "").replace("河心岛 · ", "").replace("中心区 · ", "").replace("北山 · ", "")
	return clean.replace("中心岛前端（直看庆典）", "岛尖 · 直看庆典").replace("双塔水坝 · 西岸汀步", "双塔水坝 · 汀步")


func _make_paper_ticket_box(
	pad_x: int,
	pad_y: int,
	paper_col: Color,
	outer_col: Color,
	inner_col: Color,
	notch_r := 6.0,
	corner_r := 5.0,
	margin_px := 4.5,
	inner_inset := 4.0
) -> Dictionary:
	## Auto-sizing full-bleed notched cardstock container: PanelContainer(0 margins) wraps
	## PaperTicketBg (full outer rect!) + MarginContainer (padded content driving outer size).
	var pc := PanelContainer.new()
	pc.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var empty := StyleBoxEmpty.new()
	pc.add_theme_stylebox_override("panel", empty)

	var bg := UIWidgets.PaperTicketBg.new(paper_col, outer_col, inner_col, notch_r, corner_r, margin_px, inner_inset, -1.0, false)
	pc.add_child(bg)

	var mc := MarginContainer.new()
	mc.mouse_filter = Control.MOUSE_FILTER_IGNORE
	mc.add_theme_constant_override("margin_left", pad_x)
	mc.add_theme_constant_override("margin_right", pad_x)
	mc.add_theme_constant_override("margin_top", pad_y)
	mc.add_theme_constant_override("margin_bottom", pad_y)
	pc.add_child(mc)
	return {"root": pc, "bg": bg, "inner": mc}


func _make_card(bg: Color, border: Color, radius := 12, pad_x := 16, pad_y := 12) -> PanelContainer:
	var pc := PanelContainer.new()
	var sb := StyleBoxFlat.new()
	sb.bg_color = bg
	sb.border_color = border
	sb.set_border_width_all(1 if border.a > 0.0 else 0)
	sb.set_corner_radius_all(radius)
	sb.content_margin_left = pad_x
	sb.content_margin_right = pad_x
	sb.content_margin_top = pad_y
	sb.content_margin_bottom = pad_y
	pc.add_theme_stylebox_override("panel", sb)
	return pc


func _make_ticket_btn(txt: String, coral: bool, fsize := 15, min_h := 40) -> Button:
	var b := Button.new()
	b.text = txt
	b.focus_mode = Control.FOCUS_NONE
	b.custom_minimum_size = Vector2(0, min_h)
	b.add_theme_font_override("font", _font_bold)
	b.add_theme_font_size_override("font_size", fsize)
	var base := COL_CORAL if coral else COL_TEAL_MID
	var sb := StyleBoxFlat.new()
	sb.bg_color = base
	sb.border_color = Color(0.99, 0.93, 0.78, 0.65) if coral else COL_BRASS_SOFT
	sb.set_border_width_all(1)
	sb.set_corner_radius_all(6)
	sb.content_margin_left = 14
	sb.content_margin_right = 14
	b.add_theme_stylebox_override("normal", sb)
	var h := sb.duplicate() as StyleBoxFlat
	h.bg_color = base.lightened(0.10)
	b.add_theme_stylebox_override("hover", h)
	var pr := sb.duplicate() as StyleBoxFlat
	pr.bg_color = base.darkened(0.08)
	b.add_theme_stylebox_override("pressed", pr)
	b.add_theme_color_override("font_color", COL_IVORY)
	b.add_theme_color_override("font_hover_color", COL_IVORY)
	return b


func _make_paper_btn(txt: String, fsize := 13, min_h := 30) -> Button:
	var b := Button.new()
	b.text = txt
	b.focus_mode = Control.FOCUS_NONE
	b.custom_minimum_size = Vector2(0, min_h)
	b.add_theme_font_override("font", _font_reg)
	b.add_theme_font_size_override("font_size", fsize)
	var sb := StyleBoxFlat.new()
	sb.bg_color = Color(0.99, 0.972, 0.93, 1.0)
	sb.border_color = Color(0.76, 0.64, 0.44, 0.58)
	sb.set_border_width_all(1)
	sb.set_corner_radius_all(5)
	sb.content_margin_left = 9
	sb.content_margin_right = 9
	b.add_theme_stylebox_override("normal", sb)
	var h := sb.duplicate() as StyleBoxFlat
	h.bg_color = COL_PAPER_HOVER
	h.border_color = COL_CORAL
	b.add_theme_stylebox_override("hover", h)
	var pr := sb.duplicate() as StyleBoxFlat
	pr.bg_color = COL_TEAL_MID
	pr.border_color = COL_TEAL_DEEP
	b.add_theme_stylebox_override("pressed", pr)
	b.add_theme_color_override("font_color", COL_INK)
	b.add_theme_color_override("font_hover_color", COL_INK)
	b.add_theme_color_override("font_pressed_color", COL_IVORY)
	return b


func _make_pill_btn(txt: String, accent: bool) -> Button:
	## Direction 1 light cream-paper / coral-stamp corner tag (harmonizes with the sunlit city!)
	var b := Button.new()
	b.text = txt
	b.focus_mode = Control.FOCUS_NONE
	b.add_theme_font_override("font", _font_bold)
	b.add_theme_font_size_override("font_size", 12)
	var sb := StyleBoxFlat.new()
	sb.bg_color = Color(0.85, 0.30, 0.23, 0.94) if accent else Color(0.976, 0.945, 0.871, 0.90)
	sb.border_color = Color(0.99, 0.94, 0.84, 0.72) if accent else Color(COL_INK.r, COL_INK.g, COL_INK.b, 0.62)
	sb.set_border_width_all(1)
	sb.set_corner_radius_all(5)
	sb.content_margin_left = 10
	sb.content_margin_right = 10
	sb.content_margin_top = 4
	sb.content_margin_bottom = 4
	b.add_theme_stylebox_override("normal", sb)
	var h := sb.duplicate() as StyleBoxFlat
	h.bg_color = sb.bg_color.lightened(0.08) if accent else COL_PAPER_HOVER
	h.border_color = COL_IVORY if accent else COL_CORAL
	b.add_theme_stylebox_override("hover", h)
	b.add_theme_color_override("font_color", COL_IVORY if accent else COL_INK)
	b.add_theme_color_override("font_hover_color", COL_IVORY if accent else COL_CORAL)
	return b


func _style_slider(sl: HSlider) -> void:
	sl.focus_mode = Control.FOCUS_NONE
	var track := StyleBoxFlat.new()
	track.bg_color = Color(0.82, 0.76, 0.63, 1.0)
	track.border_color = Color(0.68, 0.56, 0.36, 0.55)
	track.set_border_width_all(1)
	track.set_corner_radius_all(4)
	track.content_margin_top = 4
	track.content_margin_bottom = 4
	sl.add_theme_stylebox_override("slider", track)
	var fill := StyleBoxFlat.new()
	fill.bg_color = COL_TEAL_MID
	fill.set_corner_radius_all(4)
	fill.content_margin_top = 4
	fill.content_margin_bottom = 4
	sl.add_theme_stylebox_override("grabber_area", fill)
	var fill_h := fill.duplicate() as StyleBoxFlat
	fill_h.bg_color = COL_CORAL
	sl.add_theme_stylebox_override("grabber_area_highlight", fill_h)


func _make_label(txt: String, size: int, col: Color, font_res: Font = null) -> Label:
	var l := Label.new()
	l.text = txt
	l.add_theme_font_override("font", font_res if font_res else _font_reg)
	l.add_theme_font_size_override("font_size", size)
	l.add_theme_color_override("font_color", col)
	return l
