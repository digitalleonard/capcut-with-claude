#!/usr/bin/env python3
"""CapCut with Claude: builds and edits CapCut desktop projects. Standard library only."""
import argparse, json, os, re, shutil, subprocess, sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import build as B, draft as D
import steps, studio
SKILL = Path(__file__).resolve().parent.parent

def spec(a):
    P = Path(a.dir).expanduser().resolve(); f = P / "edit.json"
    if not f.exists(): D.die(f"{f} does not exist")
    try: s = D.load(f)
    except ValueError as e: D.die(f"edit.json is not valid JSON: {e}")
    for x in s.get("include", []):
        q = P / x
        if not q.exists(): D.die(f"edit.json includes {x}, which does not exist")
        q = D.load(q)
        for k in ("clips", "text", "audio"): s[k] = q.get(k, []) + s.get(k, [])
    return P, s
def make(P, s, d, into=False, media=None, f=None):
    q = steps.memory.load(studio.HOME); e = B.Edit(s, P, d, into, steps.bin_files(f, D.timeline(f))[0] if f and s.get("fill") else (), {**q.get("taste", {}), "folder": q["about"].get("sounds")}); e.media = media; old = d["duration"] / 1e6; total = e.run(old)
    [print("WARN ", w) for w in e.warn]; [print("ERROR", x) for x in e.err]
    if e.err: sys.exit(1)
    return e, total
def mark(P):
    """Every work folder signs its own clips, so two edits of one CapCut project never remove each other's"""
    f = P / ".edit_id"
    if not f.exists(): f.write_text(D.uid()[:8])
    return "claude:" + f.read_text().strip()
def target(s, P):
    if s.get("into"):
        f = D.find(s["into"]); d = D.timeline(f); strip(d, mark(P))
        if s.get("fill") and not d["tracks"]:                                       # a project they made and only put files in
            w, h = D.FRAMES[s.get("format", "16:9")]; d["canvas_config"].update(ratio=s.get("format", "16:9"), width=w, height=h); d["duration"] = 0
        return f, d
    if s.get("format", "16:9") not in D.FRAMES: D.die(f"format must be one of {list(D.FRAMES)}")
    return None, D.empty(s.get("format", "16:9"), s.get("fps", 30))
def strip(d, m):
    """Take out what an earlier build added, so building again replaces it and leaves the user's own clips alone"""
    for t in d["tracks"]: t["segments"] = [x for x in t["segments"] if x.get("desc") != m]
    d["tracks"] = [t for t in d["tracks"] if t["segments"]]
def check(a):
    P, s = spec(a); f, d = target(s, P); e, total = make(P, s, d, bool(f and d["tracks"]), f=f); n = {}
    for i in e.items: k = "caption" if i.get("caption") else "text" if "text" in i else "sound" if "audio" in i else "picture"; n[k] = n.get(k, 0) + 1
    print(f"OK  {total:.1f}s, " + ", ".join(f"{v} {k} clips" for k, v in n.items())); return e, total
def film(e, total, fps=5):
    """A small rough video of the edit with its sound, to watch before CapCut opens"""
    from concurrent.futures import ThreadPoolExecutor
    O = e.P / "preview/frames"; shutil.rmtree(O, ignore_errors=True); O.mkdir(parents=True); n = max(1, int(total * fps)); w = 270 if e.H > e.W else 480; B.HAS_TEXT()
    with ThreadPoolExecutor(min(6, os.cpu_count() or 2)) as x: list(x.map(lambda k: e.frame(k / fps, O / f"{k:05d}.png", w), range(n)))
    au = [(s, m) for (k, *_), q in e.lanes.items() if k == "audio" for s in q for m in e.M["audios"] if m["id"] == s["material_id"]]; g = []; inp = []
    for i, (s, m) in enumerate(au):
        t, r = s["target_timerange"], s["source_timerange"]; v = next(([p["values"][0] for p in k["keyframe_list"]] for k in s["common_keyframes"] if k["property_type"] == "KFTypeVolume"), [s["volume"]]); inp += ["-i", m["path"]]
        g.append(f"[{i + 1}:a]atrim={r['start'] / 1e6:.3f}:{(r['start'] + t['duration']) / 1e6:.3f},asetpts=PTS-STARTPTS,volume={min(v) if len(v) > 4 else max(v):.3f},aresample=48000,aformat=channel_layouts=stereo,adelay={t['start'] / 1000:.0f}:all=1[a{i}]")
    o = e.P / "preview/preview.mp4"; subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", str(fps), "-i", str(O / "%05d.png"), *inp, *(["-filter_complex", ";".join(g) + ";" + "".join(f"[a{i}]" for i in range(len(au))) + f"amix=inputs={len(au)}:normalize=0[o]", "-map", "0:v", "-map", "[o]"] if au else []), "-t", f"{total:.2f}", "-r", "15", "-c:v", "libx264", "-crf", "24", "-pix_fmt", "yuv420p", "-c:a", "aac", str(o)], check=True); shutil.rmtree(O); print(f"{o}  {total:.1f}s. Rough: CapCut shows it smoothly, with the real letters")
def preview(a):
    e, total = check(a); O = e.P / "preview"; shutil.rmtree(O, ignore_errors=True); O.mkdir(); T = [float(x) for x in a.at.split(",")] if a.at else [total * (k + .5) / a.count for k in range(a.count)]; port = e.H > e.W; w = 300 if port else 480; F = []
    for t in T: f = O / f"{t:07.2f}.png"; e.frame(t, f, w); F.append(f)
    c = min(len(F), 6 if port else 4); h = round(e.H * w / e.W / 2) * 2; o = O / "sheet.jpg"
    if len(F) == 1: subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", F[0], o])
    else: subprocess.run(["ffmpeg", "-v", "error", "-y", *[y for f in F for y in ("-i", str(f))], "-filter_complex", "".join(f"[{i}:v]" for i in range(len(F))) + f"xstack=inputs={len(F)}:fill=red:layout=" + "|".join(f"{(i % c) * (w + 6)}_{(i // c) * (h + 6)}" for i in range(len(F))), "-frames:v", "1", "-update", "1", str(o)], check=True)
    print(o, "at", ", ".join(f"{t:.1f}s" for t in T))
    if a.video: film(e, total)
def write(a):
    P, s = spec(a); D.must_be_closed(); f, d = target(s, P); new = f is None; ours = new or bool(s.get("fill") and not d["tracks"])   # nothing of theirs is on this timeline
    log = P / "built.json"; last = D.load(log).get("folder") if log.exists() else None
    make(P, s, json.loads(json.dumps(d)), not ours, f=f)                                      # everything is checked before anything is written
    if new:
        if last and Path(last).exists() and not a.again and not a.new: D.die(f"this edit is already in CapCut as '{Path(last).name}'. Use --again to update it (a backup is kept) or --new to make a second project")
        f = Path(last) if last and a.again and Path(last).exists() else D.new_folder(s.get("name", P.name)); upd = f.exists()
        if upd and not a.force and D.timeline(f).get("tracks") and hand_edited(f, log): D.die(f"'{f.name}' was changed in CapCut after Claude built it. Building again would undo those changes. Use --new for a second copy, or --force to replace it (a backup is kept)")
    else:
        upd = True
        if s.get("fill") and last == str(f) and not a.force and hand_edited(f, log): D.die(f"'{f.name}' was changed in CapCut after Claude filled it. Building again would undo those changes. See them with compare, or use --force to replace them (a backup is kept)")
    if upd: print("Backup:", D.backup(f))
    f.mkdir(exist_ok=True); e, total = make(P, s, d, not ours, f / "claude_media", None if new else f)
    for q in e.lanes.values():
        for x in q: x["desc"] = mark(P)
    e.tracks()
    if ours:                                                                            # a project of ours: its picture in the Projects list follows the edit
        c, j = P / "cover.png", P / "cover.jpg"; e.frame(min(1.5, total / 2), c, 640, B.HAS_TEXT()); subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(c), str(j)], check=True); c.unlink()
    if upd:
        d["id"] = D.load(f / "Timelines/project.json")["main_timeline_id"] if (f / "Timelines/project.json").exists() else d["id"]; D.write_timeline(f, d); D.touch_meta(f, d)
        for q in ([f / "draft_cover.jpg", *f.glob("Timelines/*/draft_cover.jpg")] if ours else []): q.write_bytes(j.read_bytes())
    else:
        D.register(f, d, j)
    D.save(log, {"folder": str(f), "at": time.time(), "duration": d["duration"], "print": fingerprint(d)}); D.save(P / "built_timeline.json", d); print(f"{'Updated' if upd else 'Created'} CapCut project '{f.name}': {d['duration'] / 1e6:.1f}s, {len(d['tracks'])} tracks, {sum(len(t['segments']) for t in d['tracks'])} clips\n{f}")
def fingerprint(d):
    """What a person could change by hand: times, place, size, turn, volume, words, keyframes"""
    X = {m["id"]: m for m in d["materials"].get("texts", [])}; out = []
    for t in d["tracks"]:
        q = []
        for s in t["segments"]:
            c = s.get("clip") or {}; tr, sc = c.get("transform") or {}, c.get("scale") or {}; m = X.get(s["material_id"]); w = ""
            if m:
                try: w = json.loads(m["content"]).get("text", "")
                except ValueError: w = m["content"]
            K = sorted([k["property_type"], [[p["time_offset"] / 1e6, *p["values"]] for p in k["keyframe_list"]]] for k in s.get("common_keyframes") or [])
            base = [] if K else [tr.get("x", 0), tr.get("y", 0), sc.get("x", 1), c.get("rotation", 0), c.get("alpha", 1), s.get("volume", 1)]    # with keyframes CapCut ignores these and rewrites them
            q.append([s["target_timerange"]["start"] / 1e6, s["target_timerange"]["duration"] / 1e6, base, K, w, 0 if any(k[0] == "KFTypeVolume" for k in K) else s.get("volume", 1)])
        out.append([t["type"], q])
    return out
def same(a, b):
    """CapCut rounds numbers a little when it saves, so tiny differences don't count"""
    if isinstance(a, list): return isinstance(b, list) and len(a) == len(b) and all(map(same, a, b))
    return abs(a - b) < .002 if isinstance(a, (int, float)) and isinstance(b, (int, float)) else a == b
def hand_edited(f, log):
    p = D.load(log).get("print")
    if p is None: return False
    now = fingerprint(D.timeline(f)); old = next((len(x) for _, q in p for x in q), 6)      # version 1.0 noted one thing fewer
    return not same(p, [[t, [x[:old] for x in q]] for t, q in now])
def projects(a):
    for t, n, p, dur in D.projects()[:a.top]: print(f"{time.strftime('%Y-%m-%d %H:%M', time.localtime(t / 1e6)) if t else '?':16} {dur:8.1f}s  {n}")
def inspect(a):
    f = D.find(a.project); d = D.timeline(f); M = {m["id"]: (k, m) for k, v in d["materials"].items() for m in v}; c = d["canvas_config"]; print(f"{f.name}: {c['width']}x{c['height']}, {d['duration'] / 1e6:.2f}s, {d['fps']:.0f} fps\n{f}")
    for n, t in enumerate(d["tracks"]):
        print(f"track {n} {t['type']}, {len(t['segments'])} clips")
        for s in t["segments"][:a.most]:
            k, m = M.get(s["material_id"], ("?", {})); r = s["target_timerange"]; src = s.get("source_timerange") or {}; txt = ""
            if k == "texts": txt = json.loads(m["content"]).get("text", "")[:60] if m.get("content", "").startswith("{") else ""
            print(f"  {r['start'] / 1e6:7.2f}-{(r['start'] + r['duration']) / 1e6:7.2f}  {k:7} {txt or m.get('path') or m.get('material_name') or m.get('name', '')}  from {src.get('start', 0) / 1e6:.2f}  vol {s.get('volume', 1):.2f}{'  [claude]' if str(s.get('desc')).startswith('claude') else ''}{'  keyframes' if s.get('common_keyframes') else ''}")
def pull(a):
    """Take the sound of a CapCut project out as one voice file with the same timing"""
    f = D.find(a.project); d = D.timeline(f); P = Path(a.dir).expanduser().resolve(); (P / "public").mkdir(parents=True, exist_ok=True); X = []
    def walk(d, off, lo, hi, gain):
        M = {m["id"]: m for k in ("videos", "audios") for m in d["materials"].get(k, [])}; sub = {m["id"]: m for m in d["materials"].get("drafts", [])}
        for t in d["tracks"]:
            for s in t["segments"]:
                if t["type"] not in ("video", "audio") or not s.get("volume", 1) or t.get("attribute", 0) & 1: continue
                m = M.get(s["material_id"], {}); r, q = s["target_timerange"], s["source_timerange"] or {"start": 0}; a0, z0 = max(r["start"], lo), min(r["start"] + r["duration"], hi); sp = s.get("speed") or 1
                if z0 <= a0: continue
                nest = next((sub[i] for i in s["extra_material_refs"] if i in sub), None)
                if nest: o = q["start"] + (a0 - r["start"]); walk(nest["draft"], off + a0 - o, o, o + z0 - a0, gain * s["volume"]); continue
                p = m.get("path", ""); p = str(steps.local(p, f)) if p else p
                if p and Path(p).exists() and m.get("type") != "photo" and B.probe(p)["sound"]: X.append((p, (q["start"] + (a0 - r["start"]) * sp) / 1e6, (z0 - a0) * sp / 1e6, sp, (off + a0) / 1e6, gain * s["volume"]))
    walk(d, 0, 0, 10**15, 1)
    if not X: D.die("no sound found in that project")
    g = [f"[{i}:a]atrim={s:.4f}:{s + n:.4f},asetpts=PTS-STARTPTS{',atempo=%.4f' % sp if abs(sp - 1) > .001 else ''},volume={v:.3f},aresample=48000,aformat=channel_layouts=stereo,adelay={at * 1000:.0f}:all=1[a{i}]" for i, (p, s, n, sp, at, v) in enumerate(X)]
    subprocess.run(["ffmpeg", "-v", "error", "-y", *[y for x in X for y in ("-i", x[0])], "-filter_complex", ";".join(g) + ";" + "".join(f"[a{i}]" for i in range(len(X))) + f"amix=inputs={len(X)}:normalize=0:duration=longest[o]", "-map", "[o]", str(P / "public/voice.wav")], check=True)
    c = d["canvas_config"]; fmt = min(D.FRAMES, key=lambda k: abs(D.FRAMES[k][0] / D.FRAMES[k][1] - c["width"] / c["height"]))
    if not (P / "edit.json").exists(): D.save(P / "edit.json", {"into": f.name, "format": fmt, "clips": [], "text": [], "captions": None, "audio": []})
    print(f"{P / 'public/voice.wav'}  {d['duration'] / 1e6:.1f}s from {len(X)} clips. edit.json adds to '{f.name}'. Next: listen {P}")
def restore(a):
    D.must_be_closed(); f = D.find(a.project); b = sorted((f / "claude_backups").glob("*")) if (f / "claude_backups").exists() else []
    if not b: D.die("no backups for that project")
    keep = D.backup(f); d = D.load(b[-1 if not a.first else 0] / D.MAIN); D.write_timeline(f, d); D.touch_meta(f, d); print(f"Restored {b[-1 if not a.first else 0].name}. What was there before is in {keep.name}")
def collect(a):
    """Find the video CapCut exported, check it is whole, and put a copy where the person can see it"""
    import shutil, time
    f = D.find(a.project); want = D.timeline(f)["duration"] / 1e6; d = Path(a.folder).expanduser() if a.folder else Path.home() / ("Videos" if D.WIN else "Movies/CapCut"); end = time.time() + a.wait; seen = {}
    def whole(p):
        r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(p)], capture_output=True, text=True).stdout.strip()
        try: return abs(float(r) - want) < .5
        except ValueError: return False
    while True:
        hits = [x for q in (d, *d.glob(".__capcut_export_temp_folder_*")) if q.is_dir() for x in q.iterdir() if x.suffix.lower() in (".mp4", ".mov") and re.fullmatch(re.escape(f.name) + r"( ?\(\d+\))?", x.stem)]
        for x in sorted(hits, key=lambda x: -x.stat().st_mtime):
            n = x.stat().st_size, x.stat().st_mtime
            if n[1] < a.after: continue
            if (seen.get(x) == n or time.time() - n[1] > 5) and whole(x):
                if x.parent == d: print(f"Exported: {x}  {want:.1f}s  {n[0] / 1e6:.0f} MB"); return
                o, k = d / x.name, 2
                while o.exists(): o = d / f"{x.stem} ({k}){x.suffix}"; k += 1
                shutil.copy2(x, o); print(f"Exported: {o}  {want:.1f}s  {n[0] / 1e6:.0f} MB\nCapCut had finished the video but not moved it out of its hidden folder, so this is a copy. If its Export window is still open and Cancel does nothing, quit CapCut; the project is already saved. The hidden file is still there: {x}"); return
            seen[x] = n
        if time.time() > end: D.die(f"no finished export of '{f.name}' in {d} yet" + (". It is still being written, run this again" if seen else ". Press Export in CapCut first, or give --folder if you export somewhere else"))
        time.sleep(2)
def transitions(a):
    """Names for "transition": "native:<name>" """
    L = B.library(); print("\n".join(f"native:{t['name']}  {t['duration'] / 1e6:.1f}s" for t in L.values()) or "None yet. Use a transition once in any CapCut project, save it, and it will be listed here.")
def open_(a):
    if D.WIN:
        x = Path(os.environ.get("LOCALAPPDATA", "")) / "CapCut/Apps/CapCut.exe"
        if not x.exists(): D.die("open CapCut from the Start menu")
        os.startfile(x); print("CapCut is opening. The project is first in the list."); return
    subprocess.run(["open", "-a", "CapCut"], check=True); print("CapCut is opening. The project is first in the list.")

if __name__ == "__main__":
    for o in (sys.stdout, sys.stderr): o.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description=__doc__); s = ap.add_subparsers(dest="c", required=True)
    q = s.add_parser("projects", help="list CapCut projects"); q.add_argument("--top", type=int, default=12); q.set_defaults(fn=projects)
    q = s.add_parser("inspect", help="show what is in a project"); q.add_argument("project"); q.add_argument("--most", type=int, default=40); q.set_defaults(fn=inspect)
    q = s.add_parser("pull", help="start an edit from a project that is already in CapCut"); q.add_argument("project"); q.add_argument("dir"); q.set_defaults(fn=pull)
    q = s.add_parser("check", help="test edit.json"); q.add_argument("dir"); q.set_defaults(fn=check)
    q = s.add_parser("preview", help="rough pictures of the edit"); q.add_argument("dir"); q.add_argument("--at"); q.add_argument("--count", type=int, default=12); q.add_argument("--video", action="store_true", help="also a small video with sound"); q.set_defaults(fn=preview)
    q = s.add_parser("build", help="write the CapCut project"); q.add_argument("dir"); q.add_argument("--again", action="store_true"); q.add_argument("--new", action="store_true"); q.add_argument("--force", action="store_true"); q.set_defaults(fn=write)
    q = s.add_parser("restore", help="go back to the last backup"); q.add_argument("project"); q.add_argument("--first", action="store_true"); q.set_defaults(fn=restore)
    q = s.add_parser("collect", help="after Export is pressed: wait for the finished video and check it"); q.add_argument("project"); q.add_argument("--folder"); q.add_argument("--wait", type=float, default=50); q.add_argument("--after", type=float, default=0, help="ignore files older than this time (seconds since 1970)"); q.set_defaults(fn=collect)
    s.add_parser("transitions", help="CapCut's own transitions that can be used here").set_defaults(fn=transitions)
    s.add_parser("open", help="open CapCut").set_defaults(fn=open_)
    studio.add(s); steps.add(s)
    if len(sys.argv) > 1 and sys.argv[1] in studio.RAW: studio.motion(*sys.argv[1:]); sys.exit()
    a = ap.parse_args(); a.fn(a)
