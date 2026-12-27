extends SceneTree

## Representative street views in the running main scene, reused before and after.
func _initialize() -> void:
	call_deferred("_run")

func _run() -> void:
	var out_dir := "res://../work/street_renewal_20261223/before"
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--out="):
			out_dir = arg.trim_prefix("--out=")
	DirAccess.make_dir_recursive_absolute(out_dir)
	var main := (load("res://scenes/main.tscn") as PackedScene).instantiate()
	root.add_child(main)
	for _i in 24:
		await process_frame
	main.call("_on_spawn_requested", "pier", false)
	main.get("_festa").set("has_triggered", true)
	main.get("_hud").set("visible", false)
	var player: Node = main.get("_player")
	player.set("controls_enabled", false)
	var shots := [
		["01_coast", Vector3(62,2,-165),Vector3(62,7.5,-193),25.0],
		["02_west_lane",Vector3(-78,2,-232),Vector3(-100,6,-234),24.0],
		["03_mid_river",Vector3(5,3,-302),Vector3(-7,5.8,-309),20.0],
		["04_track_house",Vector3(-32,3,-388),Vector3(-49,6.7,-393),23.0],
		["05_east_shops",Vector3(126,2,-480),Vector3(125,6.2,-501),24.0],
		["06_west_shops",Vector3(-106,2,-527),Vector3(-111,6,-510),24.0],
		["07_dam_context",Vector3(0,36,-408),Vector3(0,38,-535),19.0],
		["08_hillside",Vector3(28,10,-614),Vector3(29,13,-630),22.0],
		["09_apartments",Vector3(-29,2,-339),Vector3(-49,6,-343),23.0],
		["10_quay",Vector3(-61,2,-169),Vector3(-69,5,-193),21.0],
	]
	for item in shots:
		player.call("teleport_to",item[1],item[2],item[3])
		player.call("set_active_camera")
		for _f in 8:
			await process_frame
		await RenderingServer.frame_post_draw
		var img := root.get_texture().get_image()
		if img == null or img.is_empty():
			push_error("A display-backed renderer is required for street captures")
			quit(3)
			return
		if img.get_width() > 1024:
			img.resize(1024,roundi(img.get_height()*1024.0/img.get_width()),Image.INTERPOLATE_LANCZOS)
		var path: String = out_dir.path_join(item[0]+".jpg")
		print("STREET_CAPTURE ",path," ",img.save_jpg(path,0.8))
	print("STREET_RENDER ",Performance.get_monitor(Performance.RENDER_TOTAL_OBJECTS_IN_FRAME)," objects, ",Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME)," primitives")
	quit(0)
