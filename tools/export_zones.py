"""
Export Gardens-11.blend into decoupled Godot 4 .glb zones + city_manifest.json.
Never modifies or overwrites the source .blend file.
Coordinate conversion: Blender (X, Y, Z) -> Godot Y-up (X, Z, -Y).
"""
import bpy
import json
import math
from pathlib import Path
from mathutils import Vector

ROOT = Path(r"I:\AIhelp\Codex\嗤笑之城")
STAGE11 = ROOT / "墓园球场与汽车影院"
NINE = ROOT / "空中庆典"
EIGHT = ROOT / "河谷小城"
SEVEN = ROOT / "沿河公寓"
OUT_GODOT = ROOT / "godot"
OUT_ZONES = OUT_GODOT / "assets" / "zones"
OUT_DATA = OUT_GODOT / "assets" / "data"
OUT_ZONES.mkdir(parents=True, exist_ok=True)
OUT_DATA.mkdir(parents=True, exist_ok=True)


def b2g_pos(p):
    return [round(float(p[0]), 4), round(float(p[2]), 4), round(float(-p[1]), 4)]


def b2g_dir(d):
    v = Vector((float(d[0]), float(d[2]), float(-d[1])))
    if v.length > 1e-6:
        v.normalize()
    return [round(v.x, 5), round(v.y, 5), round(v.z, 5)]


def web2b_pos(x, y, z):
    # Reverse of web town.js: wx = -100 - bx, wy = 321.5 - by, wz = bz - 2
    return [-100.0 - float(x), 321.5 - float(y), float(z) + 2.0]


def prepare_materials_for_gltf():
    """Simplify procedural node trees in memory so glTF 2.0 preserves all flat palette colors,
    glass alpha, emissions, and baked image textures (e.g., Blast Park projection)."""
    fixed = 0
    textured = 0
    for mat in bpy.data.materials:
        if not mat.node_tree:
            continue
        tree = mat.node_tree
        nodes = tree.nodes
        links = tree.links

        out = next((n for n in nodes if n.type == "OUTPUT_MATERIAL"), None)
        bsdf = next((n for n in nodes if n.type == "BSDF_PRINCIPLED"), None)
        if not out or not bsdf:
            continue

        tex_nodes = [n for n in nodes if n.type == "TEX_IMAGE" and n.image is not None]
        has_transparent = any(n.type == "BSDF_TRANSPARENT" for n in nodes)

        # Clear material/node-tree animation (7-seg digits driven by Godot script)
        if mat.animation_data:
            mat.animation_data_clear()
        if tree.animation_data:
            tree.animation_data_clear()

        # Always connect Principled BSDF directly to Material Output
        for l in list(out.inputs["Surface"].links):
            links.remove(l)
        links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

        if tex_nodes:
            textured += 1
            # Keep image texture connected to Base Color & Emission Color
            tex = tex_nodes[0]
            tex.extension = "EXTEND"
            if not bsdf.inputs["Base Color"].is_linked:
                links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
            if not bsdf.inputs["Emission Color"].is_linked:
                links.new(tex.outputs["Color"], bsdf.inputs["Emission Color"])
            if bsdf.inputs["Emission Strength"].default_value < 0.05:
                bsdf.inputs["Emission Strength"].default_value = 0.35
            continue

        # Disconnect procedural noise/bump/mix links so glTF exports clean colors
        for inp_name in ("Base Color", "Roughness", "Metallic", "Normal", "Specular IOR Level", "Coat Weight"):
            if inp_name in bsdf.inputs:
                for l in list(bsdf.inputs[inp_name].links):
                    links.remove(l)

        # Ensure reliable base color (diffuse_color matches true palette color in this scene)
        dc = mat.diffuse_color
        bc = bsdf.inputs["Base Color"].default_value
        if (bc[0] + bc[1] + bc[2]) < 1e-4 and (dc[0] + dc[1] + dc[2]) > 1e-4:
            bsdf.inputs["Base Color"].default_value = (dc[0], dc[1], dc[2], 1.0)
        else:
            bsdf.inputs["Base Color"].default_value = (dc[0], dc[1], dc[2], 1.0)

        # Handle glass / translucent materials
        if has_transparent or mat.name in ("Glass", "10 · pane", "10 · prism", "10 · shaft"):
            alpha = bsdf.inputs["Alpha"].default_value
            if alpha > 0.95:
                alpha = 0.26 if mat.name == "Glass" else 0.21
            bsdf.inputs["Alpha"].default_value = alpha
            bsdf.inputs["Roughness"].default_value = min(bsdf.inputs["Roughness"].default_value, 0.16)

        # Reset 7-segment clock digit materials to clean initial state (driven in Godot)
        if mat.name.startswith("10 · seconds"):
            bsdf.inputs["Base Color"].default_value = (0.20, 0.08, 0.06, 1.0)
            bsdf.inputs["Emission Color"].default_value = (1.0, 0.62, 0.12, 1.0)
            bsdf.inputs["Emission Strength"].default_value = 0.0

        fixed += 1
    print(f"[EXPORT] Materials prepared: flat={fixed}, textured={textured}", flush=True)


def collect_objects(col_names, exclude_subcols=(), exclude_objs=()):
    objs = []
    seen = set()
    excl_set = set(exclude_objs)
    for ex in exclude_subcols:
        c = bpy.data.collections.get(ex)
        if c:
            for o in c.all_objects:
                excl_set.add(o.name)

    for cname in col_names:
        c = bpy.data.collections.get(cname)
        if not c:
            print(f"[WARN] Collection not found: {cname}", flush=True)
            continue
        for o in c.all_objects:
            if o.name in seen or o.name in excl_set:
                continue
            if o.type in ("CAMERA", "LIGHT"):
                continue
            seen.add(o.name)
            objs.append(o)
    # Include parent empties if any object has a parent outside list
    extra = []
    for o in objs:
        p = o.parent
        while p:
            if p.name not in seen:
                seen.add(p.name)
                extra.append(p)
            p = p.parent
    return extra + objs


def select_only(objs):
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.hide_viewport = False
        o.hide_set(False)
        o.select_set(True)
    if objs:
        bpy.context.view_layer.objects.active = objs[0]


def export_glb(filename, objs, anim_mode="NONE", frame_start=1, frame_end=1, step=1):
    out_path = OUT_ZONES / filename
    select_only(objs)
    scene = bpy.context.scene
    scene.frame_start = int(frame_start)
    scene.frame_end = int(frame_end)
    scene.frame_set(int(frame_start))

    kwargs = dict(
        filepath=str(out_path),
        export_format="GLB",
        use_selection=True,
        export_yup=True,
        export_extras=True,
        export_materials="EXPORT",
        export_image_format="AUTO",
        export_cameras=False,
        export_lights=False,
    )
    if anim_mode == "NONE":
        kwargs["export_animations"] = False
    elif anim_mode == "SCENE":
        kwargs.update(
            export_animations=True,
            export_animation_mode="SCENE",
            export_anim_scene_split_object=False,
            export_frame_range=True,
            export_frame_step=step,
            export_force_sampling=True,
            export_anim_slide_to_zero=True,
            export_optimize_animation_size=True,
        )
    elif anim_mode == "NLA":
        kwargs.update(
            export_animations=True,
            export_animation_mode="NLA_TRACKS",
            export_frame_range=False,
            export_frame_step=step,
            export_force_sampling=True,
            export_anim_slide_to_zero=True,
            export_optimize_animation_size=True,
        )

    bpy.ops.export_scene.gltf(**kwargs)
    mb = out_path.stat().st_size / (1024 * 1024)
    print(f"[EXPORT] {filename}: objs={len(objs)}, anim={anim_mode}, size={mb:.2f} MB", flush=True)


def group_loops_to_nla(objs):
    """Push animated objects with loop_s into NLA tracks named loop_<period> so each period loops cleanly."""
    groups = {}
    for o in objs:
        if not (o.animation_data and o.animation_data.action):
            continue
        loop_s = float(o.get("loop_s", 0.0))
        if loop_s <= 0:
            continue
        track_name = f"loop_{loop_s:.3f}".rstrip("0").rstrip(".")
        groups.setdefault(track_name, []).append((o, loop_s))

    for track_name, items in groups.items():
        for o, loop_s in items:
            ad = o.animation_data
            act = ad.action
            # Clear existing nla_tracks
            for tr in list(ad.nla_tracks):
                ad.nla_tracks.remove(tr)
            tr = ad.nla_tracks.new()
            tr.name = track_name
            end_frame = max(2.0, 1.0 + loop_s * 24.0)
            strip = tr.strips.new(track_name, 1, act)
            strip.action_frame_start = 1.0
            strip.action_frame_end = end_frame
            strip.frame_end = end_frame
            ad.action = None
    return {k: v[0][1] for k, v in groups.items()}


def collect_house_slots():
    """Extract bounding boxes of 26a-26e main street buildings, flagging ones with existing roof props."""
    slots = []
    for cname in (
        "26a  临海 · 抵达",
        "26b  沿河 · 西岸",
        "26c  沿河 · 河心岛",
        "26d  沿河 · 东岸",
        "26e  上游 · 山涧桥",
    ):
        col = bpy.data.collections.get(cname)
        if not col:
            continue
        zone_tag = cname.split()[0]
        roof_prefixes = {o.name.replace("的屋顶", "") for o in col.objects if "的屋顶" in o.name}
        for o in col.objects:
            if o.type != "MESH" or "的屋顶" in o.name:
                continue
            ws = [o.matrix_world @ Vector(c) for c in o.bound_box]
            lo = Vector((min(v.x for v in ws), min(v.y for v in ws), min(v.z for v in ws)))
            hi = Vector((max(v.x for v in ws), max(v.y for v in ws), max(v.z for v in ws)))
            sz = hi - lo
            center_b = Vector(((lo.x + hi.x) * 0.5, (lo.y + hi.y) * 0.5, lo.z))
            roof_b = Vector(((lo.x + hi.x) * 0.5, (lo.y + hi.y) * 0.5, hi.z))
            slots.append(
                {
                    "name": o.name,
                    "zone": zone_tag,
                    "has_existing_roof": o.name in roof_prefixes,
                    "base_pos": b2g_pos(center_b),
                    "roof_pos": b2g_pos(roof_b),
                    "size_x": round(sz.x, 2),
                    "size_y": round(sz.z, 2),
                    "size_z": round(sz.y, 2),
                }
            )
    return slots


def build_manifest(quay_loops, blast_loops, house_slots):
    aims = json.loads((STAGE11 / "work" / "aims.json").read_text(encoding="utf-8-sig"))
    quay = json.loads((STAGE11 / "work" / "quay.json").read_text(encoding="utf-8-sig"))
    score = json.loads((NINE / "work" / "score.json").read_text(encoding="utf-8-sig"))
    shots_raw = json.loads((STAGE11 / "src" / "shots.json").read_text(encoding="utf-8-sig"))
    programme = json.loads((SEVEN / "work" / "radio" / "programme.json").read_text(encoding="utf-8-sig"))

    # Scopes in Godot coordinates
    scopes = []
    for s in aims:
        scopes.append(
            {
                "id": s["id"],
                "room": s["room"],
                "low": bool(s["low"]),
                "pivot": b2g_pos(s["pivot"]),
                "axis": b2g_dir(s["axis"]),
                "target": b2g_pos(s["target"]),
            }
        )

    # Festival director shots converted to Godot coordinates
    shots = []
    for item in shots_raw:
        start_t, frm, to = item[0], item[1], item[2]
        label = item[3] if len(item) > 3 else ""
        shots.append(
            {
                "t": round(float(start_t), 3),
                "label": label,
                "from_pos": b2g_pos(frm[:3]),
                "from_look": b2g_pos(frm[3:6]),
                "from_lens": round(float(frm[6]), 2),
                "to_pos": b2g_pos(to[:3]),
                "to_look": b2g_pos(to[3:6]),
                "to_lens": round(float(to[6]), 2),
            }
        )

    # Spawn / teleport points (Blender coords -> Godot coords)
    # Using verified ground heights + eye offset handled by player script (feet pos)
    spawns = {
        "pier": {
            "label": "渡口出发",
            "pos": b2g_pos([-71.09, 158.70, 1.00]),
            "look": b2g_pos([-71.00, 180.00, 6.83]),
        },
        "table6": {
            "label": "六号桌 · 倒计时花签",
            "pos": b2g_pos([-69.88, 174.59, 2.00]),
            "look": b2g_pos([-70.18, 176.52, 3.02]),
        },
        "laundry": {
            "label": "自助洗衣房",
            "pos": b2g_pos([-64.12, 177.39, 2.00]),
            "look": b2g_pos([-66.02, 182.30, 4.45]),
        },
        "blast_lot": {
            "label": "左岸 · 爆炸停车场",
            "pos": b2g_pos([-68.90, 264.95, 2.00]),
            "look": b2g_pos([-68.45, 281.10, 8.05]),
            "lens_mm": 19.8,
        },
        "memorial": {
            "label": "右岸 · 永青纪念园",
            "pos": b2g_pos([53.40, 259.50, 2.00]),
            "look": b2g_pos([79.25, 259.50, 2.30]),
        },
        "pool": {
            "label": "浪花游泳馆",
            "pos": b2g_pos(web2b_pos(-0.65, -18.0, 0.0)),
            "look": b2g_pos(web2b_pos(-0.65, -4.0, 1.6)),
        },
        "island": {
            "label": "河心岛 · 观景望远镜",
            "pos": b2g_pos([-9.50, 340.30, 2.00]),
            "look": b2g_pos([-45.00, 341.00, 5.00]),
        },
        "cinema": {
            "label": "海岸 · 海边电影馆",
            "pos": b2g_pos([87.6, 172.35, 2]),
            "look": b2g_pos([89.5, 190, 6.9]),
            "lens_mm": 18.5,
        },
        "skate": {
            "label": "河心岛 · 双人旱冰场",
            "pos": b2g_pos([-11.618, 267.754, 2]),
            "look": b2g_pos([-2.352, 266.943, 4.05]),
            "lens_mm": 18.6,
        },
        "bus": {
            "label": "左岸 · 公交总站",
            "pos": b2g_pos([-22.5, 455.7, 2]),
            "look": b2g_pos([-37.0, 449.4, 6.15]),
            "lens_mm": 18.8,
        },
        "bridge_west": {
            "label": "庆典桥西",
            "pos": b2g_pos(web2b_pos(-78.0, -166.5, 0.0)),
            "look": b2g_pos(web2b_pos(-100.0, -166.5, 4.5)),
        },
        "bridge": {
            "label": "中心岛前端（直看庆典）",
            "pos": [6.16, 2.05, -444.74],
            "look": [0.0, 34.0, -512.0], "lens_mm": 15.8,
        },
    }

    # Pool door world info (Blender world space -> Godot)
    door_center_b = web2b_pos(-0.65, -11.19, 0.0)
    pool_center_b = web2b_pos(0.0, 0.0, 0.0)

    bowl_ev = quay["events"]["bowl"]
    manifest = {
        "version": 2,
        "coordinate_system": "Godot Y-up (X, Z, -Y from Blender)",
        "spawns": spawns,
        "scopes": scopes,
        "bowl": {
            "launch": b2g_pos(bowl_ev["launch"]),
            "axis": b2g_dir(bowl_ev["axis"]),
            "duration_s": float(bowl_ev["seconds"]),
        },
        "pool": {
            "center": b2g_pos(pool_center_b),
            "door_center": b2g_pos(door_center_b),
            "door_open_s": 1.12,
            "door_close_s": 1.283,
            "door_slide_dist": 1.18,
            "song_length": float(programme["songLength"]),
            "song_quiet": float(programme["quiet"]),
            "song_offset": float(programme["offset"]),
        },
        "festa": {
            "trigger_center": b2g_pos(web2b_pos(-100.0, -166.5, 0.0)),
            "trigger_half_x": 16.9,
            "trigger_half_z": 4.2,
            "duration_s": float(score["end"]),
            "f4_start_s": float(score["start"]),
            "f4_gain": float(score["songGain"]),
            "answer_s": float(score["answer"]),
            "shots": shots,
        },
        "loops": {
            "quay": quay_loops,
            "blast_lot": blast_loops,
        },
        "house_slots": house_slots,
    }
    import sys
    sys.path.insert(0, str(ROOT / "tools"))
    from central_banks import align_manifest
    align_manifest(manifest)
    out_file = OUT_DATA / "city_manifest.json"
    out_file.write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"[EXPORT] city_manifest.json written ({len(house_slots)} house slots, {len(scopes)} scopes, {len(shots)} shots)", flush=True)


def render_walk_map(excluded):
    """Rebuild the Tab map with the same orthographic camera used by its live pin.
    Run separately with --zones map after building the current street blocks.
    """
    import qa_cleanup
    scene = bpy.context.scene
    # The celebration reel binds its own cameras to the timeline.
    for marker in scene.timeline_markers:
        if marker.camera:
            marker.camera = None
    scene.frame_set(1)
    scene.camera = bpy.data.objects["V17  小城平面"]
    for col in bpy.data.collections:
        if col.name.startswith(("26a ", "26b ", "26c ", "26d ", "26e ") + tuple(f"{i} " for i in range(31, 41))):
            col.hide_render = True
    for name in excluded:
        if name in bpy.data.objects:
            bpy.data.objects[name].hide_render = True
    blocks, _, _ = qa_cleanup._import_live_city_blocks()
    for obj in blocks:
        if obj.name.startswith("footprint"):
            obj.hide_render = True
    import dam_site
    dam_site.add_to_map(OUT_GODOT)
    scene.render.resolution_x = 1200
    scene.render.resolution_y = 1783
    scene.render.resolution_percentage = 100
    scene.render.use_border = False
    scene.render.image_settings.file_format = 'PNG'
    scene.render.image_settings.color_mode = 'RGB'
    scene.render.image_settings.color_depth = '8'
    scene.render.filepath = str(OUT_GODOT / "assets/ui/map.png")
    prefs=bpy.context.preferences.addons['cycles'].preferences
    for device in ('OPTIX','CUDA','HIP'):
        try:
            prefs.compute_device_type=device
            prefs.get_devices()
            for dev in prefs.devices:dev.use=dev.type==device
            if any(dev.use for dev in prefs.devices):
                scene.cycles.device='GPU'
                break
        except (TypeError,RuntimeError):pass
    scene.cycles.samples = 20
    scene.cycles.use_denoising = True
    bpy.ops.render.render(write_still=True)


def main():
    import sys
    manifest_only = "--manifest-only" in sys.argv
    no_qa = "--no-qa" in sys.argv
    only_zones = None
    for idx, arg in enumerate(sys.argv):
        if arg == "--zones" and idx + 1 < len(sys.argv):
            only_zones = {z.strip() for z in sys.argv[idx + 1].split(",") if z.strip()}

    def want(zkey):
        return only_zones is None or zkey in only_zones

    house_slots = collect_house_slots()
    if manifest_only:
        quay_loops = {"loop_5.06": 5.06, "loop_8.75": 8.75, "loop_8.97": 8.97, "loop_10.125": 10.125, "loop_12.625": 12.625, "loop_22.75": 22.75}
        blast_loops = {"loop_2.56": 2.56}
        build_manifest(quay_loops, blast_loops, house_slots)
        print("[EXPORT] MANIFEST ONLY DONE!", flush=True)
        return

    excluded_qa = set()
    if not no_qa:
        sys.path.insert(0, str(ROOT / "tools"))
        import qa_cleanup
        excluded_qa = qa_cleanup.apply_all_qa_fixes()

    if want("terrain") or want("map"):
        sys.path.insert(0, str(ROOT / "tools"))
        import dam_site
        excluded_qa.update(dam_site.fit_site())

    if only_zones == {"map"}:
        sys.path.insert(0, str(ROOT / "tools"))
        render_walk_map(excluded_qa)
        return
    prepare_materials_for_gltf()

    # 1. Static terrain, river, bridges, mountains, plazas. Main owns the dam.
    if want("terrain"):
        export_glb(
            "zone_terrain_river.glb",
            collect_objects([
                "14  临水步道 · 磨石、铜扶手与水阶",
                "23  河口与上游 · 低码头、双塔和水口",
                "24  两条河 · 岸墙与磨石",
                "25  桥 · 六处步行过河",
                "27b  露台与广场 · 彩色磨石",
                "28  环山 · 树冠与山脊",
            ], exclude_objs=excluded_qa),
            anim_mode="NONE",
        )

    # 2. Foliage, street lamps, benches, festival pennants (17 巡游线 excluded by qa_cleanup)
    if want("foliage"):
        export_glb(
            "zone_foliage_props.glb",
            collect_objects([
                "15  树下 · 坐凳与雏菊",
                "16  节庆 · 旗绳与乳白玻璃球",
                "17  巡游线 · 南北车棚",
                "27a  树荫 · 沿河种植与街灯",
            ], exclude_objs=excluded_qa),
            anim_mode="NONE",
        )

    # 3. Riverfront apartments & visible bedroom interiors
    if want("apartments"):
        export_glb(
            "zone_apartments.glb",
            collect_objects([
                "12  河边人家 · 内廊与临街窗",
                "12b 屋里的下午 · 窗帘与家具",
                "12c 沿街和对岸 · 柱廊与雨篷",
                "19  两幢公寓 · 各户的百叶窗",
                "20  晾衣架上的红白浴巾",
            ]),
            anim_mode="NONE",
        )

    # 4. Existing street houses (26a-26e) as replaceable base layer
    if want("houses_base"):
        house_slots = collect_house_slots()
        export_glb(
            "zone_houses_base.glb",
            collect_objects([
                "26a  临海 · 抵达",
                "26b  沿河 · 西岸",
                "26c  沿河 · 河心岛",
                "26d  沿河 · 东岸",
                "26e  上游 · 山涧桥",
            ]),
            anim_mode="NONE",
        )

    # 5. Island telescopes
    if want("scopes"):
        export_glb(
            "zone_island_scopes.glb",
            collect_objects(["13  河心岛 · 七架观景镜"]),
            anim_mode="NONE",
        )

    # 6. Sunwave Pool (clear door animations so Godot smoothly drives door slide & collision; keep robot loop)
    if want("pool"):
        pool_objs = collect_objects(
            ["◆  浪花游泳馆 · 街坊精模"],
            exclude_subcols=["00  ·  VIEWS  /  取景与日光"],
        )
        for o in pool_objs:
            if o.get("act") == "door":
                if o.animation_data:
                    o.animation_data_clear()
        export_glb("zone_sunwave_pool.glb", pool_objs, anim_mode="SCENE", frame_start=1, frame_end=2068, step=2)

    # 7. Quay living street (NLA tracks grouped by exact loop_s)
    quay_loops = {"loop_5.06": 5.06, "loop_8.75": 8.75, "loop_8.97": 8.97, "loop_10.125": 10.125, "loop_12.625": 12.625, "loop_22.75": 22.75}
    if want("quay"):
        quay_objs = collect_objects(["10    渡 口 生 活 街   /   OFF THE PIER"])
        quay_loops = group_loops_to_nla(quay_objs)
        export_glb("zone_quay.glb", quay_objs, anim_mode="NLA", step=1)

    # 8. Evergreen Memorial Lanes (single 16.0s triggered bowl animation)
    if want("memorial"):
        memorial_objs = collect_objects(["11A    永 青 纪 念 园   /   EVERGREEN LANES"])
        export_glb("zone_memorial_lanes.glb", memorial_objs, anim_mode="SCENE", frame_start=1, frame_end=385, step=1)

    # 9. Blast Park (broken screen, wall projection textures, wrecked & intact cars, looping reels)
    blast_loops = {"loop_2.56": 2.56}
    if want("blast_lot"):
        blast_objs = collect_objects(["11B    爆 炸 停 车 场   /   BLAST PARK"])
        blast_loops = group_loops_to_nla(blast_objs)
        export_glb("zone_blast_lot.glb", blast_objs, anim_mode="NLA", step=1)

    # 10. Fake countdown plaque (hand-painted minutes + 14 7-segment second materials)
    if want("countdown"):
        countdown_objs = collect_objects(["11C    庆 典 倒 计 时   /   COUNTDOWN"])
        export_glb("zone_countdown.glb", countdown_objs, anim_mode="NONE")

    # 11. Sky Festa (single 115.0s one-shot choreography animation)
    if want("sky_festa"):
        festa_objs = collect_objects(
            ["09    空 中 庆 典    /    A FESTA NO AR"],
            exclude_subcols=["44   导演机位  /  观看整场"],
        )
        export_glb("zone_sky_festa.glb", festa_objs, anim_mode="SCENE", frame_start=1, frame_end=2760, step=2)

    if only_zones is None:
        build_manifest(quay_loops, blast_loops, house_slots)
    print("[EXPORT] ALL DONE!", flush=True)


if __name__ == "__main__":
    main()
