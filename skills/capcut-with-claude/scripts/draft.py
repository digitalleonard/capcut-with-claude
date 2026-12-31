"""CapCut project files: find, read, write. Standard library only. Written against CapCut desktop 10.0 on a Mac.
All CapCut times are microseconds. Positions are in half-frames from the centre (x right, y up); scale 1 means "fits inside the frame"."""
import json, os, re, shutil, subprocess, sys, time, uuid
from pathlib import Path

WIN = sys.platform == "win32"
MAIN = "draft_content.json" if WIN else "draft_info.json"   # Windows keeps the timeline under another name
FRAMES = {"16:9": (1920, 1080), "9:16": (1080, 1920), "1:1": (1080, 1080), "4:5": (1080, 1350)}
def die(m): sys.exit("ERROR: " + m)
def uid(): return str(uuid.uuid4()).upper()
def us(s, fps=30): return round(round(s * fps) * 1e6 / fps)          # seconds -> microseconds, on a frame

def root():
    p = os.environ.get("CAPCUT_PROJECTS")
    if p: return Path(p)
    U = Path(os.environ.get("LOCALAPPDATA", "")) / "CapCut/User Data" if WIN else Path.home() / "Movies/CapCut/User Data"
    try: q = re.search(r"^currentCustomDraftPath=(.+)$", (U / "Config/globalSetting").read_text(encoding="utf-8", errors="replace"), re.M)
    except OSError: q = None
    if q and Path(q[1].strip().strip('"')).is_dir(): return Path(q[1].strip().strip('"'))      # the person moved their projects in CapCut's settings
    return U / "Projects/com.lveditor.draft"
def running():
    if os.environ.get("CAPCUT_PROJECTS"): return False                # a test folder, not the real app
    if WIN: return "CapCut.exe" in subprocess.run(["tasklist"], capture_output=True, text=True, errors="replace").stdout
    return subprocess.run(["pgrep", "-x", "CapCut"], capture_output=True).returncode == 0
def must_be_closed():
    if running(): die("CapCut is open. It would overwrite this edit when it closes. Save and quit CapCut" + ("" if WIN else " (Cmd+Q)") + ", then run this again.")
def load(p): return json.loads(Path(p).read_text(encoding="utf-8"))
def save(p, d):
    p = Path(p); t = p.with_name(p.name + ".new"); t.write_text(json.dumps(d, ensure_ascii=False, separators=(",", ":")), encoding="utf-8"); t.replace(p)

def projects():
    R = root()
    if not R.exists(): die(f"no CapCut projects folder at {R}. Install CapCut desktop and open it once.")
    out = []
    for d in R.iterdir():
        if not (d / MAIN).exists(): continue
        try: m = load(d / "draft_meta_info.json")
        except Exception: m = {}
        out.append((m.get("tm_draft_modified", 0) or 0, m.get("draft_name") or d.name, d, (m.get("tm_duration") or 0) / 1e6))
    return sorted(out, key=lambda x: -x[0])
def find(name):
    P = projects(); hit = [p for p in P if name in (p[1], p[2].name)] or [p for p in P if name.lower() in p[1].lower()]
    if not hit: die(f"no CapCut project called '{name}'. Newest: " + ", ".join(p[1] for p in P[:6]))
    if len(hit) > 1 and name not in (hit[0][1], hit[0][2].name): die(f"'{name}' matches several projects: " + ", ".join(p[1] for p in hit[:8]))
    return hit[0][2]
def timeline(folder):
    try: d = load(folder / MAIN)
    except ValueError: die(f"{folder.name}: this version of CapCut stores its timeline in a form this tool can't read")
    return d
def copies(folder):
    """Every file that holds a copy of the open timeline"""
    F = [folder / MAIN, folder / (MAIN + ".bak"), folder / "template-2.tmp"]; j = folder / "Timelines/project.json"
    if j.exists(): t = folder / "Timelines" / load(j)["main_timeline_id"]; F += [t / MAIN, t / (MAIN + ".bak"), t / "template-2.tmp"]
    return F
def backup(folder):
    s = time.strftime("%Y%m%d-%H%M%S"); b = folder / "claude_backups" / s; k = 2
    while b.exists(): b = folder / "claude_backups" / f"{s}-{k}"; k += 1   # never write over an older backup
    b.mkdir(parents=True)
    for f in [folder / MAIN, folder / "draft_meta_info.json"]:
        if f.exists(): shutil.copy2(f, b / f.name)
    return b
def write_timeline(folder, d):
    for f in copies(folder):
        if f.parent.exists(): save(f, d)

# ---- materials -------------------------------------------------------------------------------------------------
def helpers(M, kind):
    """Small records CapCut expects beside every clip. Returns their ids."""
    ids = []
    def put(k, d): d = {"id": uid(), **d}; M.setdefault(k, []).append(d); ids.append(d["id"])
    if kind in ("video", "audio"):
        put("speeds", {"type": "speed", "mode": 0, "speed": 1.0, "curve_speed": None})
        put("placeholder_infos", {"type": "placeholder_info", "meta_type": "none", "res_path": "", "res_text": "", "error_path": "", "error_text": ""})
        put("sound_channel_mappings", {"type": "", "audio_channel_mapping": 0, "is_config_open": False})
        put("vocal_separations", {"type": "vocal_separation", "choice": 0, "removed_sounds": [], "time_range": None, "production_path": "", "final_algorithm": "", "enter_from": ""})
    if kind == "video":
        put("canvases", {"type": "canvas_color", "color": "", "blur": 0.0, "image": "", "album_image": "", "image_id": "", "image_name": "", "source_platform": 0, "team_id": ""})
        put("material_colors", {"is_color_clip": False, "is_gradient": False, "solid_color": "", "gradient_colors": [], "gradient_percents": [], "gradient_angle": 90.0, "width": 0.0, "height": 0.0})
    if kind in ("video", "text"): put("material_animations", {"type": "sticker_animation", "animations": [], "multi_language_current": "none"})
    return ids
def video_material(path, w, h, dur, photo, sound):
    return {"id": uid(), "type": "photo" if photo else "video", "duration": 10800000000 if photo else round(dur * 1e6), "path": str(path), "has_audio": bool(sound), "width": w, "height": h, "material_name": Path(path).name,
            "category_name": "local", "crop": {f"{a}_{b}_{c}": float(v) for a, b, c, v in [("upper", "left", "x", 0), ("upper", "left", "y", 0), ("upper", "right", "x", 1), ("upper", "right", "y", 0), ("lower", "left", "x", 0), ("lower", "left", "y", 1), ("lower", "right", "x", 1), ("lower", "right", "y", 1)]},
            "crop_ratio": "free", "crop_scale": 1.0, "extra_type_option": 0, "source": 0, "source_platform": 0, "check_flag": 62978047, "local_material_id": "", "aigc_type": "none", "picture_from": "none"}
def audio_material(path, dur, kind):
    return {"id": uid(), "type": "extract_music", "name": Path(path).name, "duration": round(dur * 1e6), "path": str(path), "category_name": "local", "category_id": "", "source_platform": 0, "check_flag": 1, "wave_points": [], "music_id": "", "local_material_id": ""}
def rgb(c): c = c.lstrip("#"); return [round(int(c[i:i + 2], 16) / 255, 4) for i in (0, 2, 4)]
def text_material(text, size, font, color="#FFFFFF", parts=None, stroke=None, box=None, align="center", shadow=False, caption=False, width=.86):
    """parts: [(first, last, colour)] recolours a stretch of letters. size is CapCut's own font size."""
    def style(a, b, c): return {"range": [a, b], "size": size, "useLetterColor": True, "bold": False, "italic": False, "font": {"id": "", "path": str(font)}, "fill": {"alpha": 1.0, "content": {"render_type": "solid", "solid": {"alpha": 1.0, "color": rgb(c)}}},
                                **({"strokes": [{"alpha": 1.0, "width": stroke[1], "content": {"render_type": "solid", "solid": {"alpha": 1.0, "color": rgb(stroke[0])}}}]} if stroke else {})}
    n = len(text.encode("utf-16-le")) // 2; S, p = [], 0
    for a, b, c in sorted(parts or []):
        if a > p: S.append(style(p, a, color))
        S.append(style(a, b, c)); p = b
    if p < n: S.append(style(p, n, color))
    return {"id": uid(), "type": "subtitle" if caption else "text", "content": json.dumps({"styles": S, "text": text}, ensure_ascii=False), "global_alpha": 1.0, "layer_weight": 1, "letter_spacing": 0.0, "line_spacing": .02, "alignment": {"left": 0, "center": 1, "right": 2}[align],
            "text_color": color, "text_alpha": 1.0, "font_path": str(font), "font_size": float(size), "text_size": 30, "typesetting": 0, "line_feed": 1, "line_max_width": width, "force_apply_line_max_width": False, "initial_scale": 1.0, "check_flag": 7 | (8 if stroke else 0) | (16 if box else 0) | (32 if shadow else 0),
            "border_color": stroke[0] if stroke else "", "border_width": stroke[1] if stroke else .08, "border_alpha": 1.0, "has_shadow": shadow, "shadow_color": "#000000" if shadow else "", "shadow_alpha": .6, "shadow_smoothing": .45, "shadow_distance": 5.0, "shadow_angle": -45.0,
            "background_style": 1 if box else 0, "background_color": box[0] if box else "", "background_alpha": box[1] if box else 1.0, "background_round_radius": .35, "background_width": .14, "background_height": .14, "background_horizontal_offset": 0.0, "background_vertical_offset": 0.0,
            "use_effect_default_color": False, "is_rich_text": bool(parts), "fixed_width": -1.0, "fixed_height": -1.0, "inner_padding": -1.0, "recognize_type": 0, "sub_type": 0, "words": {"start_time": [], "end_time": [], "text": []}}

KF = {"x": "KFTypePositionX", "y": "KFTypePositionY", "s": "KFTypeScaleX", "r": "KFTypeRotation", "a": "KFTypeAlpha", "v": "KFTypeVolume"}
def keyframes(tracks):
    """{"x": [(microseconds, value), ...]} -> CapCut keyframes"""
    return [{"id": uid(), "material_id": "", "property_type": KF[k], "keyframe_list": [{"id": uid(), "curveType": "Line", "graphID": "", "left_control": {"x": 0.0, "y": 0.0}, "right_control": {"x": 0.0, "y": 0.0}, "string_value": "", "time_offset": int(t), "values": [round(float(v), 6)]} for t, v in q]} for k, q in tracks.items() if q]
def segment(mat, refs, start, dur, src=0, src_dur=None, speed=1.0, volume=1.0, x=0., y=0., s=1., r=0., a=1., keys=None, order=0, layer=0, kind="video"):
    vis = kind != "audio"; pic = kind == "video"
    return {"id": uid(), "material_id": mat, "extra_material_refs": refs, "source_timerange": None if kind == "text" else {"start": int(src), "duration": int(src_dur if src_dur is not None else dur)}, "target_timerange": {"start": int(start), "duration": int(dur)}, "render_timerange": {"start": 0, "duration": 0},
            "desc": "", "state": 0, "speed": speed, "is_loop": False, "is_tone_modify": False, "reverse": False, "intensifies_audio": False, "cartoon": False, "volume": volume, "last_nonzero_volume": volume or 1.0,
            "clip": {"scale": {"x": s, "y": s}, "rotation": r, "transform": {"x": x, "y": y}, "flip": {"vertical": False, "horizontal": False}, "alpha": a} if vis else None, "uniform_scale": {"on": True, "value": 1.0} if vis else None,
            "render_index": order, "track_render_index": layer, "keyframe_refs": [], "enable_lut": pic, "enable_adjust": pic, "enable_hsl": False, "visible": True, "group_id": "", "enable_color_curves": True, "enable_hsl_curves": True, "enable_color_wheels": True, "enable_video_mask": True,
            "hdr_settings": {"mode": 1, "intensity": 1.0, "nits": 1000} if pic else None, "track_attribute": 0, "is_placeholder": False, "template_id": "", "template_scene": "default", "common_keyframes": keyframes(keys or {}), "caption_info": None, "raw_segment_id": "", "source": "segmentsourcenormal",
            "responsive_layout": {"enable": False, "target_follow": "", "size_layout": 0, "horizontal_pos_layout": 0, "vertical_pos_layout": 0}}
def track(kind, segs, name=""): return {"id": uid(), "type": kind, "flag": 0, "attribute": 0, "name": name, "is_default_name": not name, "segments": segs}

MATS = "ai_translates audio_balances audio_effects audio_fades audio_track_indexes audios beats canvases chromas color_curves common_mask digital_humans drafts effects flowers green_screens handwrites hsl images log_color_wheels loudnesses manual_deformations material_animations material_colors multi_language_refs placeholder_infos placeholders plugin_effects primary_color_wheels realtime_denoises shapes smart_crops smart_relights sound_channel_mappings speeds stickers tail_leaders text_templates texts time_marks transitions video_effects video_trackings videos vocal_beautifys vocal_separations".split()
def empty(fmt, fps=30):
    w, h = FRAMES[fmt]
    return {"id": uid(), "version": 360000, "new_version": "197.0.0", "name": "", "duration": 0, "create_time": 0, "update_time": 0, "fps": float(fps), "is_drop_frame_timecode": False, "color_space": 0, "canvas_config": {"ratio": fmt, "width": w, "height": h, "background": None},
            "config": {"video_mute": False, "maintrack_adsorb": False, "material_save_mode": 0, "subtitle_sync": True, "lyrics_sync": True, "sticker_max_index": 1, "adjust_max_index": 1, "combination_max_index": 1, "record_audio_last_index": 1, "extract_audio_last_index": 1, "original_sound_last_index": 1, "attachment_info": [], "subtitle_taskinfo": [], "lyrics_taskinfo": [], "system_font_list": [], "multi_language_mode": "none", "multi_language_main": "none", "multi_language_current": "none", "multi_language_list": []},
            "materials": {k: [] for k in MATS}, "tracks": [], "keyframes": {k: [] for k in "videos audios texts stickers filters adjusts handwrites effects".split()}, "keyframe_graph_list": [], "relationships": [], "group_container": None, "mutable_config": None, "cover": None, "retouch_cover": None, "extra_info": None,
            "platform": {"os": "windows" if WIN else "mac", "app_id": 359289, "app_version": "10.0.0", "app_source": "cc"}, "last_modified_platform": {"os": "windows" if WIN else "mac", "app_id": 359289, "app_version": "10.0.0", "app_source": "cc"},
            "render_index_track_mode_on": True, "free_render_index_mode_on": False, "static_cover_image_path": "", "source": "default", "time_marks": None, "path": "", "lyrics_effects": [], "draft_type": "video"}

def media_bin(M, now):
    v = []
    for m in M["videos"] + M["audios"]:
        if not m.get("path"): continue
        k = "music" if m in M["audios"] else m["type"]
        v.append({"id": str(uuid.uuid4()), "file_Path": m["path"], "extra_info": Path(m["path"]).name, "metetype": k, "type": 0, "width": m.get("width", 0), "height": m.get("height", 0), "duration": 5000000 if k == "photo" else m["duration"], "create_time": now // 10**6, "import_time": now // 10**6, "import_time_ms": now, "item_source": 1, "md5": "", "ai_group_type": "", "enter_from": 0, "material_color_tag": "",
                  "roughcut_time_range": {"start": 0, "duration": 5000000 if k == "photo" else m["duration"]}, "sub_time_range": {"start": -1, "duration": -1}})
    seen = set(); return [x for x in v if not (x["file_Path"] in seen or seen.add(x["file_Path"]))]
def safe(name): return re.sub(r'[\\/:*?"<>|]+', " ", name).strip() or "Claude edit"
def new_folder(name):
    """A free folder name. An existing project is never replaced."""
    R = root(); name = safe(name); taken = {p[1] for p in projects()}; n, k = name, 2
    while (R / n).exists() or n in taken: n = f"{name} ({k})"; k += 1
    return R / n
def register(folder, d, cover=None):
    """Write a new project and add it to CapCut's own list"""
    R = root(); now = time.time_ns() // 1000; name = folder.name; tid = uid(); T = folder / "Timelines" / tid; T.mkdir(parents=True, exist_ok=True); (folder / "common_attachment").mkdir(exist_ok=True)
    save(folder / "Timelines/project.json", {"config": {"color_space": -1, "hdr_vivid": False, "mixed_track_mode_on": False, "render_index_track_mode_on": False, "use_float_render": False}, "create_time": now, "id": uid(), "main_timeline_id": tid, "timelines": [{"create_time": now, "id": tid, "is_marked_delete": False, "name": "Timeline 01", "update_time": now}], "update_time": now, "version": 0})
    d["id"] = tid; write_timeline(folder, d)
    save(folder / "timeline_layout.json", {"dockItems": [{"dockIndex": 0, "ratio": 1, "timelineIds": [tid], "timelineNames": ["Timeline 01"]}], "layoutOrientation": 1})
    (folder / "draft_settings").write_text(f"[General]\ndraft_create_time={now // 10**6}\ndraft_last_edit_time={now // 10**6}\nreal_edit_keys=0\nreal_edit_seconds=0\n")
    if cover: shutil.copy(cover, folder / "draft_cover.jpg"); shutil.copy(cover, T / "draft_cover.jpg")
    did = uid(); size = sum(Path(m["path"]).stat().st_size for m in d["materials"]["videos"] + d["materials"]["audios"] if m.get("path") and Path(m["path"]).exists())
    both = {"draft_fold_path": str(folder), "draft_id": did, "draft_name": name, "draft_root_path": str(R), "tm_draft_create": now, "tm_draft_modified": now, "tm_draft_removed": 0, "tm_duration": d["duration"], "draft_new_version": "", "draft_type": "", "draft_is_ai_shorts": False, "draft_is_invisible": False, "draft_is_cloud_temp_draft": False, "cloud_draft_cover": False, "cloud_draft_sync": False}
    save(folder / "draft_meta_info.json", {**both, "draft_cover": "draft_cover.jpg", "draft_timeline_materials_size_": size, "draft_need_rename_folder": False, "draft_segment_extra_info": [], "draft_materials_copied_info": [], "draft_materials": [{"type": k, "value": media_bin(d["materials"], now) if k == 0 else []} for k in (0, 1, 2, 3, 6, 7, 8)]})
    f = R / "root_meta_info.json"
    if f.exists():
        shutil.copy2(f, R / "root_meta_info.claude_backup.json"); r = load(f); entry = {**both, "draft_cover": str(folder / "draft_cover.jpg"), "draft_json_file": str(folder / MAIN), "draft_timeline_materials_size": size, "streaming_edit_draft_ready": True, "tm_draft_cloud_completed": "", "tm_draft_cloud_modified": 0, "tm_draft_cloud_entry_id": -1, "tm_draft_cloud_parent_entry_id": -1, "tm_draft_cloud_space_id": -1, "tm_draft_cloud_user_id": -1}
        r["all_draft_store"] = [entry] + r.get("all_draft_store", [])
        if isinstance(r.get("draft_ids"), int): r["draft_ids"] += 1
        save(f, r)
    return did
def touch_meta(folder, d):
    f = folder / "draft_meta_info.json"; now = time.time_ns() // 1000
    if f.exists():
        m = load(f); m["tm_duration"] = d["duration"]; m["tm_draft_modified"] = now
        for g in m.get("draft_materials", []):
            if g["type"] == 0: have = {x.get("file_Path") for x in g["value"]}; g["value"] += [x for x in media_bin(d["materials"], now) if x["file_Path"] not in have]
        save(f, m)
    q = root() / "root_meta_info.json"
    if q.exists():
        shutil.copy2(q, root() / "root_meta_info.claude_backup.json"); r = load(q)
        for x in r.get("all_draft_store", []):
            if x.get("draft_fold_path") == str(folder): x["tm_duration"] = d["duration"]; x["tm_draft_modified"] = now
        save(q, r)
