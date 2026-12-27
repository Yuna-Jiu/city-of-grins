extends SceneTree

func _initialize() -> void:
	call_deferred("_run")


func _run() -> void:
	var args := OS.get_cmdline_user_args()
	var out_dir := "C:/Users/优奈玖/AppData/Local/Temp/city_material_sample/baseline"
	for arg in args:
		if arg.begins_with("--out="):
			out_dir = arg.trim_prefix("--out=")
	DirAccess.make_dir_recursive_absolute(out_dir)
	var packed := load("res://scenes/main.tscn") as PackedScene
	if not packed:
		push_error("Could not load main scene")
		quit(2)
		return
	var main := packed.instantiate()
	root.add_child(main)
	for _i in 30:
		await process_frame
	main.call("_on_spawn_requested", "pier", false)
	var player: Node = main.get("_player")
	var hud: Node = main.get("_hud")
	if hud:
		hud.set("visible", false)
	var shots := [
		{"name":"house_close.jpg", "feet":Vector3(62.0, 2.0, -175.2), "look":Vector3(62.0, 4.3, -183.2), "lens":35.0},
		{"name":"house_mid.jpg", "feet":Vector3(61.0, 2.2, -154.5), "look":Vector3(62.0, 7.0, -184.0), "lens":22.5},
		{"name":"museum_close.jpg", "feet":Vector3(48.0, 12.0, -592.5), "look":Vector3(48.0, 16.2, -600.0), "lens":35.0},
		{"name":"museum_mid.jpg", "feet":Vector3(61.32, 6.2224, -584.39), "look":Vector3(48.4, 14.98, -600.85), "lens":18.6},
	]
	for item in shots:
		player.teleport_to(item["feet"], item["look"], item["lens"])
		player.set_active_camera()
		for _f in 5:
			await process_frame
		var img := root.get_texture().get_image()
		if img == null or img.is_empty():
			push_error("Viewport image is empty. A display-backed renderer is required for visual captures.")
			quit(3)
			return
		var path := out_dir.path_join(item["name"])
		var error := img.save_jpg(path, 0.8)
		print("MATERIAL_SAMPLE_CAPTURE ", path, " ", error, " ", img.get_width(), "x", img.get_height())
	quit(0)
