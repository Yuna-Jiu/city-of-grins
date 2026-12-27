extends SceneTree

const MAIN_SCENE := preload("res://scenes/main.tscn")

func _initialize() -> void:
    call_deferred("_run")

func _run() -> void:
    var main := MAIN_SCENE.instantiate()
    root.add_child(main)
    for _i in range(180):
        await physics_frame
    var player = main.get_node("Player")
    player.controls_enabled = true
    var start := Vector3(39.32, 10.00, -629.5)
    player.teleport_to(start, start + Vector3(0.0, 1.4, -8.0))
    for _i in range(18):
        await physics_frame
    var grounded_at_start: bool = player.is_on_floor()
    print("[MOUNTAIN_PATH] start grounded=%s position=%s" % [str(grounded_at_start), str(player.global_position)])

    # The kiosk must stop the straight approach, then leave a usable side route.
    var toward_shop := InputEventKey.new()
    toward_shop.keycode = KEY_W
    toward_shop.physical_keycode = KEY_W
    toward_shop.pressed = true
    Input.parse_input_event(toward_shop)
    for _i in range(150):
        await physics_frame
    toward_shop.pressed = false
    Input.parse_input_event(toward_shop)
    for _i in range(3):
        await physics_frame
    var stopped_at_kiosk: Vector3 = player.global_position
    var approach_blocked := Vector2(stopped_at_kiosk.x - start.x, stopped_at_kiosk.z - start.z).length() < 5.2
    print("[MOUNTAIN_PATH] kiosk stopped approach=%s stop=%s" % [str(approach_blocked), str(stopped_at_kiosk)])

    # Walk around the hotel's side of the booth, then meet the stone path behind it.
    var route := [
        Vector3(40.90, 10.00, -633.8),
        Vector3(40.90, 10.00, -639.0),
        Vector3(39.32, 10.00, -639.0),
        Vector3(41.40, 11.70, -645.50),
    ]
    var forward_ok := grounded_at_start and approach_blocked
    for i in range(route.size()):
        var ok := await _walk_to(player, route[i], "out-%d" % (i + 1))
        forward_ok = forward_ok and ok
    var hill_pos: Vector3 = player.global_position
    print("[MOUNTAIN_PATH] uphill route=%s endpoint=%s grounded=%s" % [str(forward_ok), str(hill_pos), str(player.is_on_floor())])

    var return_ok := true
    for i in range(route.size() - 2, -1, -1):
        var ok := await _walk_to(player, route[i], "back-%d" % (route.size() - 1 - i))
        return_ok = return_ok and ok
    var final_ok := await _walk_to(player, start, "street-return")
    return_ok = return_ok and final_ok
    print("[MOUNTAIN_PATH] return route=%s endpoint=%s grounded=%s" % [str(return_ok), str(player.global_position), str(player.is_on_floor())])
    print("[MOUNTAIN_PATH] result=%s" % ("PASS" if forward_ok and return_ok else "FAIL"))
    quit(0 if forward_ok and return_ok else 1)

func _walk_to(player, target: Vector3, label: String) -> bool:
    var delta := Vector3(target.x - player.global_position.x, 0.0, target.z - player.global_position.z)
    var distance := Vector2(delta.x, delta.z).length()
    if distance <= 0.12:
        print("[MOUNTAIN_PATH] %s already at %s" % [label, str(player.global_position)])
        return player.is_on_floor()
    player.yaw = atan2(-delta.x, -delta.z)
    var event := InputEventKey.new()
    event.keycode = KEY_W
    event.physical_keycode = KEY_W
    event.pressed = true
    Input.parse_input_event(event)
    var limit := int(ceil(distance / maxf(player.current_pace, 0.5) * 60.0)) + 36
    for _i in range(limit):
        await physics_frame
        var remain := Vector2(target.x - player.global_position.x, target.z - player.global_position.z).length()
        if remain <= 0.12:
            break
    event.pressed = false
    Input.parse_input_event(event)
    for _i in range(3):
        await physics_frame
    var error: float = Vector2(target.x - player.global_position.x, target.z - player.global_position.z).length()
    var ok: bool = error <= 0.32 and player.is_on_floor()
    print("[MOUNTAIN_PATH] %s ok=%s error=%.2f grounded=%s position=%s" % [label, str(ok), error, str(player.is_on_floor()), str(player.global_position)])
    return ok
