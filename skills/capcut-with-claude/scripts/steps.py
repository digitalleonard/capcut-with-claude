"""The steps around an edit: a project the person filled themselves, the shot list, placing pictures, learning from their changes, thumbnails"""
import csv, hashlib, json, re, shutil, statistics, subprocess, sys
from pathlib import Path
import build as B, draft as D, studio as S
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "motion/scripts"))
import memory
local = lambda p, f: Path(re.sub(r"^##_draftpath_placeholder_[^#]*##", lambda m: str(f), p))   # CapCut's own way of writing "in this project's folder"
natural = lambda p: [int(x) if x.isdigit() else x.lower() for x in re.split(r"(\d+)", Path(p).name)]
SOUND = {".mp3", ".wav", ".m4a", ".aac", ".flac", ".ogg", ".aiff"}
clock = lambda t: f"{int(t // 60)}m{t % 60:04.1f}s"

def sheet(files, out, cols=6, w=300):
    """Pictures side by side, in reading order"""
    if not files: return
    h = round(w * 9 / 16 / 2) * 2; r = lambda i: f"[{i}:v]scale={w}:{h}:force_original_aspect_ratio=decrease,pad={w}:{h}:-1:-1:color=0x222222,setsar=1,format=rgb24[s{i}]"; inp = []
    for f in files: inp += ([] if Path(f).suffix.lower() in B.PHOTO else ["-ss", "0.5"]) + ["-i", str(f)]
    if len(files) == 1: g = r(0).replace("[s0]", "[o]")
    else: g = ";".join(r(i) for i in range(len(files))) + ";" + "".join(f"[s{i}]" for i in range(len(files))) + f"xstack=inputs={len(files)}:fill=black:layout=" + "|".join(f"{(i % cols) * (w + 6)}_{(i // cols) * (h + 6)}" for i in range(len(files))) + "[o]"
    subprocess.run(["ffmpeg", "-v", "error", "-y", *inp, "-filter_complex", g, "-map", "[o]", "-frames:v", "1", "-update", "1", str(out)], check=True)
def sheets(files, P, name, per=36):
    out = []
    for k in range(0, len(files), per): o = P / f"{name}{'' if len(files) <= per else '_' + str(k // per + 1)}.jpg"; sheet(files[k:k + per], o); out.append(o)
    return out

# ---- a project the person made and filled with files ----
def bin_files(f, d):
    """What was imported into a CapCut project, in the order CapCut keeps it"""
    m = D.load(f / "draft_meta_info.json") if (f / "draft_meta_info.json").exists() else {}; L = [x.get("file_Path", "") for g in m.get("draft_materials", []) if g.get("type") == 0 for x in g.get("value", [])] + [x.get("path", "") for k in ("videos", "audios") for x in d["materials"].get(k, [])]
    out, seen, gone = [], set(), []
    for p in L:
        q = local(p, f) if p else None
        if not q or str(q) in seen: continue
        seen.add(str(q)); (out if q.exists() else gone).append(q)
    return out, gone
def arrange(a):
    """A CapCut project with files imported but nothing on the timeline -> a work folder that fills it"""
    f = D.find(a.project); d = D.timeline(f); P = S.P_(a)
    if any(t["segments"] for t in d["tracks"]): D.die(f"'{f.name}' already has clips on its timeline. Use  pull \"{f.name}\" <folder>  to add to it")
    files, gone = bin_files(f, d); [print(f"WARN  {q} is in the project but not on this computer") for q in gone]
    if not files: D.die(f"no files found in '{f.name}'. Import them in CapCut, open the project once more, then quit CapCut so it saves")
    if (P / "edit.json").exists(): D.die(f"{P} already has an edit.json")
    pics, clips, sound = [], [], []
    for q in files:
        i = B.probe(q); (sound if not i["video"] else pics if i["photo"] else clips).append((q, i))
    tag = lambda q: "music" if re.search(r"music|song|bgm|beat|instrumental|soundtrack", q.stem, re.I) else "voice" if re.search(r"voice|narrat|speech|\bvo\b|_vo\b|\bvo_|vocal", q.stem, re.I) else ""
    if a.voice: v = next((q for q, _ in sound if a.voice.lower() in q.name.lower()), None) or D.die(f"no sound called '{a.voice}' in the project")
    else:
        c = [q for q, _ in sound if tag(q) == "voice"] or [q for q, i in sound if tag(q) != "music" and i["dur"] > 8]
        if len(c) > 1: D.die("which of these is the voiceover? " + ", ".join(q.name for q in c) + ". Run again with --voice <part of its name>")
        v = c[0] if c else None
    w = [(i["w"], i["h"]) for _, i in pics + clips]; c = d["canvas_config"]; fmt = a.format or (min(D.FRAMES, key=lambda k: abs(D.FRAMES[k][0] / D.FRAMES[k][1] - statistics.median(x / y for x, y in w))) if w else "16:9")
    P.mkdir(parents=True, exist_ok=True); s = {"into": f.name, "fill": True, "name": f.name, "format": fmt, "clips": [], "text": [], "audio": []}
    if v: S.motion("new", v, P, "--format", fmt if fmt in ("16:9", "9:16", "1:1") else "9:16"); s["captions"] = None; s["audio"].append({"src": str(v), "kind": "voice", "at": 0})   # the file they imported, so CapCut's media list has no doubles
    m = next((q for q, _ in sound if q != v and tag(q) == "music"), None)
    if m: s["audio"].append({"src": str(m), "kind": "music", "at": 0, "volume": .25})
    vis = sorted(pics + clips, key=lambda x: natural(x[0])); S.write_json(P / "edit.json", s); S.write_json(P / "media.json", {"pictures": [{"n": n + 1, "file": str(q), "seconds": None if i["photo"] else round(i["dur"], 2), "w": i["w"], "h": i["h"]} for n, (q, i) in enumerate(vis)], "sounds": [{"file": str(q), "seconds": round(i["dur"], 2)} for q, i in sound if q not in (v, m)]})
    o = sheets([q for q, _ in vis], P, "media"); print(f"'{f.name}': {len(pics)} pictures, {len(clips)} video clips, voice {v.name if v else 'none'}, music {m.name if m else 'none'}, {fmt}\nLook at: {', '.join(map(str, o)) or 'no pictures'} (numbered left to right, top to bottom, names in media.json)\n" + (f"Next: listen {P}, then shots {P}" if v else "No voiceover found. Write the clips in edit.json yourself"))

# ---- script with times, and pictures onto it ----
def shots(a):
    """words.json -> one line per picture, with exact times"""
    P = S.P_(a); W = D.load(P / "words.json") if (P / "words.json").exists() else D.die("run listen first"); f = P / "shots.json"
    if f.exists() and not a.again: D.die("shots.json exists. Add --again to cut it afresh (the old one is kept as shots_old.json)")
    if f.exists(): shutil.copy(f, P / "shots_old.json")
    G = [[]]; W = [w for w in W if w["w"]]
    for i, w in enumerate(W):
        G[-1].append(w); n = W[i + 1] if i + 1 < len(W) else None; t = w["e"] - G[-1][0]["s"]; stop = bool(re.search(r"[.!?]$", w["w"])); soft = bool(re.search(r"[,;:]$", w["w"])) or (n and n["s"] - w["e"] > .3)
        if n and (stop and t >= a.every * .5 or soft and t >= a.every * .8 or t >= a.every * 1.5): G.append([])
    if len(G) > 1 and G[-1] and G[-1][-1]["e"] - G[-1][0]["s"] < a.every * .35: last = G.pop(); G[-1] += last
    out = []
    for n, g in enumerate(G): s = 0 if n == 0 else round(g[0]["s"] - .06, 2); e = round(G[n + 1][0]["s"] - .06, 2) if n + 1 < len(G) else round(g[-1]["e"] + .4, 2); out.append({"n": n + 1, "start": s, "end": e, "says": " ".join(w["w"] for w in g), "file": f"{n + 1:02d}_{clock(s)}", "picture": "", "prompt": ""})
    S.write_json(f, out)
    with open(P / "shots.csv", "w", newline="", encoding="utf-8-sig") as h: c = csv.writer(h); c.writerow(["shot", "start", "end", "seconds", "voice says", "name the picture"]); [c.writerow([x["n"], x["start"], x["end"], round(x["end"] - x["start"], 2), x["says"], x["file"]]) for x in out]
    for x in out: print(f"{x['n']:3}  {x['start']:7.2f}-{x['end']:7.2f}  {x['says'][:90]}")
    print(f"{len(out)} shots -> {f} and shots.csv. Name each picture by its shot number: {out[0]['file']}.png")
MOVES = ["push", "pan-right", "pull", "pan-left", "tilt", "pan-up"]
def place(a):
    """Pictures onto their shots, each with a gentle, different move"""
    P = S.P_(a); X = D.load(P / "shots.json") if (P / "shots.json").exists() else D.die("run shots first"); s = S.edit_file(P) or D.die("no edit.json"); byname = {}
    if a.pictures: src = Path(a.pictures).expanduser(); src = src if src.is_absolute() else (P / src if (P / src).exists() else src); F = sorted([q.resolve() for q in src.iterdir() if q.suffix.lower() in B.PHOTO | {".mp4", ".mov", ".webm", ".m4v"}], key=natural) if src.is_dir() else D.die(f"no folder {src}")
    elif (P / "media.json").exists(): F = [Path(x["file"]) for x in D.load(P / "media.json")["pictures"]]
    else: D.die("say which folder holds the pictures")
    for q in F:
        m = re.match(r"(?:shot|scene|image|img|frame|pic)?[ _-]*0*(\d+)(?!\d)", q.stem, re.I)
        if m: byname.setdefault(int(m[1]), q)
    named = len(byname) == len(F) and set(byname) <= {x["n"] for x in X}; C, miss, used = [], [], set()
    if not named and len(F) != len(X) and not any(x.get("picture") for x in X): D.die(f"{len(F)} pictures for {len(X)} shots, and the names don't start with shot numbers. Look at the pictures, write each file into \"picture\" in shots.json, then run place again")
    for k, x in enumerate(X):
        p = x.get("picture"); q = (next((y for y in F if p in (y.name, y.stem, str(y))), None) or (P / p if (P / p).exists() else None)) if p else byname.get(x["n"]) if named else F[k] if len(F) == len(X) else None
        if p and not q: D.die(f"shot {x['n']}: picture '{p}' was not found")
        if not q: miss.append(x["n"]); continue
        used.add(q); i = B.probe(q); src = q.relative_to(P).as_posix() if P in q.parents else str(q); c = {"src": src, "at": 0 if not C else x["start"], "shot": x["n"]}
        if i["photo"]: c.update(move=MOVES[len(C) % len(MOVES)], amount=a.amount)
        else: gap = (X[k + 1]["start"] if k + 1 < len(X) else x["end"]) - c["at"]; c["for"] = round(min(gap, i["dur"]), 2); c["volume"] = 0; c.update({"speed": round(max(.5, i["dur"] / gap), 3), "for": round(gap, 2)} if i["dur"] < gap - .05 and i["dur"] / gap >= .5 else {})
        C.append(c)
    s["clips"] = C + [c for c in s.get("clips", []) if "shot" not in c]; S.write_json(P / "edit.json", s); left = [q.name for q in F if q not in used]
    print(f"{len(C)} pictures placed on {len(X)} shots" + (f". No picture for shots {miss}, so the one before stays on screen" if miss else "") + (f". Not used: {', '.join(left)}" if left else "") + ". Next: titles, captions, sounds, then check")

# ---- what the person changed in CapCut ----
def read_clips(d):
    M = {m["id"]: m for k in ("videos", "audios", "texts") for m in d["materials"].get(k, [])}; out = {}
    for t in d["tracks"]:
        for s in t["segments"]:
            m = M.get(s["material_id"], {}); c = s.get("clip") or {}; K = {k["property_type"]: [p["values"][0] for p in k["keyframe_list"]] for k in s.get("common_keyframes") or [] if k.get("keyframe_list")}; r = s["target_timerange"]; sc = K.get("KFTypeScaleX") or [(c.get("scale") or {}).get("x", 1)]; tr = c.get("transform") or {}; v = K.get("KFTypeVolume") or [s.get("volume", 1)]
            x = {"id": s["id"], "type": t["type"], "at": r["start"] / 1e6, "for": r["duration"] / 1e6, "scale": statistics.median(sc), "zoom": max(sc) / max(min(sc), 1e-6) - 1, "y": statistics.median(K.get("KFTypePositionY") or [tr.get("y", 0)]), "x": statistics.median(K.get("KFTypePositionX") or [tr.get("x", 0)]), "vol": max(v), "file": Path(m.get("path") or "").name, "ours": str(s.get("desc", "")).startswith("claude"), "len": (m.get("duration") or 0) / 1e6}
            if t["type"] == "text":
                try: q = json.loads(m.get("content", "{}")); x["text"] = q.get("text", ""); x["size"] = max([y.get("size", 0) for y in q.get("styles", [])] or [0])
                except ValueError: x["text"], x["size"] = m.get("content", ""), 0
                x["caption"] = m.get("type") == "subtitle"
            out[s["id"]] = x
    return out
def compare(a):
    """The edit as it was built against the project as it is now. With --learn, carried into the next edits"""
    P = S.P_(a); log = P / "built.json"; old = P / "built_timeline.json"
    if not old.exists(): D.die("nothing to compare: build this edit first")
    f = Path(D.load(log)["folder"]); D.running() and print("WARN  CapCut is open. Changes it hasn't saved yet are not in here"); f.exists() or D.die(f"the project folder is gone: {f}"); now = D.timeline(f); A, Z = read_clips(D.load(old)), read_clips(now); L, T = [], {}; ratio = lambda k, v: T.setdefault(k, []).append(v)
    kind = lambda x: "caption" if x.get("caption") else "title" if x["type"] == "text" else "music" if x["type"] == "audio" and x["for"] > 15 and "voice" not in x["file"] else "voice" if "voice" in x["file"] else "sound" if x["type"] == "audio" else "picture"; name = lambda x: f"{kind(x)} \"{(x.get('text') or x['file'])[:34]}\" at {x['at']:.1f}s"
    extra = [z for i, z in Z.items() if i not in A]; gone = [x for i, x in A.items() if i not in Z]; quiet = {}
    for x in list(gone):   # split or remade by CapCut: same thing, new number
        m = next((z for z in extra if kind(z) == kind(x) and (z.get("text"), z["file"]) == (x.get("text"), x["file"]) and abs(z["at"] - x["at"]) < 1), None)
        if m: Z[x["id"]] = m; extra.remove(m); gone.remove(x)
    for i, x in A.items():
        z = Z.get(i)
        if not z: continue
        k = kind(x); say = []
        if abs(z["at"] - x["at"]) > .05: say.append(f"moved to {z['at']:.1f}s")
        if abs(z["for"] - x["for"]) > .05: say.append(f"{x['for']:.1f}s -> {z['for']:.1f}s long"); k == "picture" and x["for"] > .3 and ratio("pace", z["for"] / x["for"])
        if x["type"] == "text":
            if z["text"] != x["text"]: say.append(f"now says \"{z['text'][:40]}\"")
            q = z["size"] * z["scale"] / max(x["size"] * x["scale"], 1e-6)
            if abs(q - 1) > .03: say.append(f"size {q:.0%}"); ratio("caption" if k == "caption" else "text", q)
            if abs(z["y"] - x["y"]) > .02 or abs(z["x"] - x["x"]) > .02: say.append("moved on screen"); k == "caption" and ratio("captionY", (x["y"] - z["y"]) * 50)
        elif x["type"] == "video":
            if x["zoom"] > .01 and abs(z["zoom"] / x["zoom"] - 1) > .12: say.append(f"zoom {x['zoom']:.0%} -> {z['zoom']:.0%}"); ratio("move", z["zoom"] / x["zoom"])
            elif abs(z["scale"] / max(x["scale"], 1e-6) - 1) > .03: say.append(f"size {z['scale'] / x['scale']:.0%}")
        if x["vol"] > .001 and abs(z["vol"] / x["vol"] - 1) > .08: say.append(f"volume {z['vol'] / x['vol']:.0%}"); k in ("music", "sound") and ratio({"music": "music", "sound": "sfx"}[k], z["vol"] / x["vol"])
        if z["file"] != x["file"]: say.append(f"swapped for {z['file']}")
        if say: quiet.setdefault((k, "; ".join(say)) if k == "caption" else (name(x), "; ".join(say)), []).append(x)
    for (n, say), q in quiet.items(): L.append(f"{f'{len(q)} captions' if n == 'caption' else n}: {say}")
    n = lambda q, k: sum(kind(x) == k for x in q); total = lambda k: max(1, n(A.values(), k))
    for k in ("picture", "title", "caption", "sound", "music", "voice"):
        g = [x for x in gone if kind(x) == k]
        if g: L.append(f"removed {len(g)} {k} clip{'s' * (len(g) > 1)}" + (": " + ", ".join((x.get("text") or x["file"])[:24] for x in g[:5]) if k != "caption" else ""))
        g = [x for x in extra if kind(x) == k]
        if g: L.append(f"added {len(g)} {k} clip{'s' * (len(g) > 1)}: " + ", ".join((x.get("text") or x["file"])[:24] for x in g[:5]))
    tr = len(now["materials"].get("transitions", [])) - len(D.load(old)["materials"].get("transitions", []))
    if tr > 0: L.append(f"added {tr} CapCut transitions")
    if not L: print(f"'{f.name}' is exactly as it was built"); return
    print(f"Changes made by hand in '{f.name}':"); [print(" ", x) for x in L[:60]]; len(L) > 60 and print(f"  and {len(L) - 60} more")
    many = {"text": n(A.values(), "title"), "caption": n(A.values(), "caption"), "captionY": n(A.values(), "caption"), "move": sum(x["zoom"] > .01 for x in A.values() if x["type"] == "video"), "music": 1, "sfx": n(A.values(), "sound")}; keep, rules = {}, []
    for k, v in T.items():   # one tweak on one clip is about that clip; the same tweak on a third of them is a habit
        if k in many and len(v) >= max(1, many[k] / 3): keep[k] = round(statistics.median(v), 3)
    if len(T.get("pace", [])) >= n(A.values(), "picture") / 3 and abs(statistics.median(T["pace"]) - 1) > .12: rules.append("Pictures stay " + ("shorter" if statistics.median(T["pace"]) < 1 else "longer") + f" on screen, about {statistics.median(T['pace']):.0%} of what was planned")
    if n(gone, "caption") > total("caption") * .7 and n(A.values(), "caption"): rules.append("No captions unless asked")
    if n(gone, "sound") >= max(2, total("sound") / 2): rules.append("Use fewer sound effects")
    if n(gone, "title") >= max(2, total("title") / 2): rules.append("Use fewer titles")
    if tr >= 3: rules.append("Likes CapCut's own transitions between pictures")
    label = {"text": "titles {:.0%} of the size", "caption": "captions {:.0%} of the size", "captionY": "captions {:+.0f}% lower", "move": "zooms and moves {:.0%} as strong", "music": "music at {:.0%} of the volume", "sfx": "sound effects at {:.0%} of the volume"}
    if not keep and not rules: print("\nNothing here looks like a habit yet: too few clips were changed the same way. If the person says why they changed something, save it with  learn --rule"); return
    print("\nCarry into the next edits:"); [print("  " + label[k].format(v)) for k, v in keep.items()]; [print("  " + r) for r in rules]
    if not a.learn: print("Show this to the person. With their yes: compare", P, "--learn"); return
    mark = hashlib.md5(json.dumps(Z, sort_keys=True).encode()).hexdigest(); g = P / ".learned"
    if g.exists() and g.read_text() == mark: print("Already learned from this version"); return
    q = memory.load(S.HOME); t = q.setdefault("taste", {})
    for k, v in keep.items(): t[k] = round(max(-25, min(25, t.get(k, 0) + v)) if k == "captionY" else max(.3, min(2, t.get(k, 1) * v)), 3)
    memory.save(S.HOME, q); [memory.rule(S.HOME, r) for r in rules]; g.write_text(mark); print("Learned. Sizes, volumes and movement are applied by themselves from the next build on. See or undo with: profile, taste")
def taste(a):
    q = memory.load(S.HOME)
    if a.forget: q["taste"] = {}; memory.save(S.HOME, q); print("Forgotten"); return
    print("\n".join(f"{k}: {v}" for k, v in q.get("taste", {}).items()) or "Nothing learned from CapCut changes yet")

# ---- their own sounds ----
def sounds(a):
    """Built-in sounds, and the person's own folder of music and effects"""
    q = memory.load(S.HOME)
    if a.folder:
        f = Path(a.folder).expanduser().resolve()
        if not f.is_dir(): D.die(f"no folder {f}")
        q["about"]["sounds"] = str(f); memory.save(S.HOME, q)
    print("Built in: " + ", ".join(sorted(x.stem for x in (S.SKILL / "sfx").glob("*.wav")))); f = q["about"].get("sounds")
    if f and Path(f).is_dir():
        F = sorted((x for x in Path(f).rglob("*") if x.suffix.lower() in SOUND), key=natural); print(f"Theirs, {f}:")
        for x in F[:200]: print(f"  {B.probe(x)['dur']:7.1f}s  {x.relative_to(f)}")
        len(F) > 200 and print(f"  and {len(F) - 200} more")
    else: print("Their own: none yet. sounds <folder> remembers one")

# ---- a CapCut timeline as a drawing ----
def timeline(a):
    """A real CapCut project -> timeline.json for the `timeline` graphic"""
    f = D.find(a.project); d = D.timeline(f); P = S.P_(a); O = P / "public/timeline"; O.mkdir(parents=True, exist_ok=True); C = sorted(read_clips(d).values(), key=lambda x: x["at"]); M = {Path(m["path"]).name: local(m["path"], f) for m in d["materials"].get("videos", []) if m.get("path")}; total = d["duration"] / 1e6
    au = [x for x in C if x["type"] == "audio"]; vo = [x for x in au if re.search("voice|narrat", x["file"], re.I)] or sorted([x for x in au if x["for"] > total * .5], key=lambda x: "music" in x["file"])[:1]; mu = [x for x in au if x not in vo and x["for"] > 15]; fx = [x for x in au if x not in vo and x not in mu]; ti = [x for x in C if x["type"] == "text"]; ti = [x for x in ti if not x["caption"]] if len([x for x in ti if not x["caption"]]) > 2 else ti; done = {}
    def thumb(n):
        if n not in done:
            p = M.get(n); o = O / (hashlib.md5(n.encode()).hexdigest()[:10] + ".jpg"); done[n] = None
            if p and p.exists() and (o.exists() or not subprocess.run(["ffmpeg", "-v", "error", "-y", *([] if p.suffix.lower() in B.PHOTO else ["-ss", "0.5"]), "-i", str(p), "-vf", "scale=-2:168,format=yuvj420p", "-frames:v", "1", "-update", "1", str(o)], capture_output=True).returncode): done[n] = f"timeline/{o.name}"
        return done[n]
    def row(name, kind, q):
        out = []
        for i, x in enumerate(q):
            z = x["at"] + x["for"]; z = min(z, q[i + 1]["at"]) if i + 1 < len(q) else z
            if z - x["at"] > .05: out.append([round(x["at"], 2), round(z - x["at"], 2), (x.get("text") or x["file"]).replace("\n", " ")[:40], *([thumb(x["file"])] if kind == "video" else [])])
        return {"name": name, "kind": kind, "clips": out}
    T = [row(*x) for x in (("Text", "text", ti), ("Pictures", "video", [x for x in C if x["type"] == "video"]), ("Voice", "voice", vo), ("Music", "music", mu), ("Sounds", "sound", fx)) if x[2]]; S.write_json(P / "timeline.json", {"title": f.name, "total": round(total, 2), "tracks": T}); print(f"{P / 'timeline.json'}  " + ", ".join(f"{t['name']} {len(t['clips'])}" for t in T) + f". Use it with {{\"type\": \"timeline\"}}")

# ---- thumbnails ----
LAYOUTS = {"full", "side", "versus", "zoom"}
def thumbnails(a):
    """thumbnails.json -> 1280x720 pictures, plus how they look at phone size"""
    P = S.P_(a); f = P / "thumbnails.json"
    if not f.exists():
        F = sorted([q for g in ("pictures", "graphics", ".") for q in (P / g).glob("*") if q.suffix.lower() in B.PHOTO and not q.name.startswith(("media", "sheet", "cover", "thumbnails"))], key=natural)[:3] or [Path(x["src"]) for x in (S.edit_file(P) or {}).get("clips", []) if Path(x["src"]).suffix.lower() in B.PHOTO][:3]
        if not F: D.die("no pictures to use yet")
        rel = [q.relative_to(P).as_posix() if q.is_absolute() and P in q.parents else str(q) for q in F]; rel += rel[:1] * (3 - len(rel)); S.write_json(f, [{"layout": "side", "picture": rel[0], "text": "TWO *WORDS*", "bg": "#FFC400"}, {"layout": "full", "picture": rel[1], "text": "OR *THREE*"}, {"layout": "versus", "picture": rel[0], "picture2": rel[2], "text": "THIS VS *THAT*"}]); print(f"{f} written as a start. Put in the real pictures and words, then run this again"); return
    T = D.load(f); (S.ENGINE / "node_modules").exists() or D.die("the graphics engine is not installed; run setup"); O = P / "thumbnails"; O.mkdir(exist_ok=True); pub = P / "public"; (pub / "thumbs").mkdir(parents=True, exist_ok=True); jobs = []
    for n, t in enumerate(T):
        if t.get("layout", "full") not in LAYOUTS: D.die(f"thumbnail {n + 1}: layout must be one of {sorted(LAYOUTS)}")
        words = re.sub(r"[*\n]", " ", t.get("text", "")).split()
        if len(words) > 4: print(f"WARN  thumbnail {n + 1}: {len(words)} words; four or fewer can be read on a phone")
        q = dict(t)
        for k in ("picture", "picture2"):
            if not t.get(k): continue
            p = Path(t[k]).expanduser(); p = p if p.is_absolute() else P / p
            if not p.exists(): D.die(f"thumbnail {n + 1}: {t[k]} was not found")
            o = pub / "thumbs" / f"{n + 1}_{k}{p.suffix.lower()}"; shutil.copy(p, o); q[k] = f"thumbs/{o.name}"
        if t.get("layout") == "versus" and not t.get("picture2"): D.die(f"thumbnail {n + 1}: versus needs picture2")
        jobs.append({"thumb": q, "out": str(O / f"{n + 1}.png")})
    subprocess.run([sys.executable, "-c", f"import sys;sys.path.insert(0,{str(S.MOTION.parent)!r});import editor as e;from pathlib import Path;e.sync();e.fonts(Path({str(pub)!r}))"], check=True); shutil.copy(S.SKILL / "motion/engine/clips.mjs", S.ENGINE / "clips.mjs"); j = O / "jobs.json"; S.write_json(j, jobs); S.write_json(O / "props.json", {"format": "16:9", "fps": 30, "duration": 1, "look": "clean", "scenes": [], "sfx": [], "words": []})
    r = subprocess.run(["node", "clips.mjs", str(O / "props.json"), str(pub), str(j)], cwd=S.ENGINE, capture_output=True, text=True, encoding="utf-8", errors="replace"); j.unlink(); (O / "props.json").unlink()
    if r.returncode: D.die("drawing the thumbnails failed:\n" + (r.stderr or r.stdout)[-1200:])
    F = [Path(x["out"]) for x in jobs]; sheet(F, P / "thumbnails.jpg", 3, 480); sheet(F, P / "thumbnails_small.jpg", 3, 168); print("\n".join(map(str, F)) + f"\nLook at {P / 'thumbnails.jpg'} and at phone size {P / 'thumbnails_small.jpg'}")

def add(s):
    q = s.add_parser("arrange", help="fill a CapCut project whose files are imported but not on the timeline"); q.add_argument("project"); q.add_argument("dir"); q.add_argument("--voice", help="part of the voiceover's file name"); q.add_argument("--format", choices=list(D.FRAMES)); q.set_defaults(fn=arrange)
    q = s.add_parser("shots", help="the script with exact times, one line per picture"); q.add_argument("dir"); q.add_argument("--every", type=float, default=4, help="seconds per picture, about"); q.add_argument("--again", action="store_true"); q.set_defaults(fn=shots)
    q = s.add_parser("place", help="put numbered pictures on their shots"); q.add_argument("dir"); q.add_argument("pictures", nargs="?"); q.add_argument("--amount", type=float, default=.6, help="how strong the zooms and pans are"); q.set_defaults(fn=place)
    q = s.add_parser("compare", help="what the person changed in CapCut after the build"); q.add_argument("dir"); q.add_argument("--learn", action="store_true"); q.set_defaults(fn=compare)
    q = s.add_parser("taste", help="what was learned from those changes"); q.add_argument("--forget", action="store_true"); q.set_defaults(fn=taste)
    q = s.add_parser("sounds", help="sound effects and music that can be used"); q.add_argument("folder", nargs="?"); q.set_defaults(fn=sounds)
    q = s.add_parser("timeline", help="draw a real CapCut timeline in a motion graphic"); q.add_argument("project"); q.add_argument("dir"); q.set_defaults(fn=timeline)
    q = s.add_parser("thumbnails", help="three thumbnails from the pictures of the edit"); q.add_argument("dir"); q.set_defaults(fn=thumbnails)
