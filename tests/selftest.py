#!/usr/bin/env python3
"""Runs the whole editing path against a pretend CapCut folder, so it works without CapCut. Needs ffmpeg.
python tests/selftest.py            build, preview, update, add to a project, restore, collect
python tests/selftest.py --graphics also installs the graphics engine and draws one scene"""
import json, os, re, shutil, subprocess, sys, tempfile
from pathlib import Path
CAP = Path(__file__).resolve().parent.parent / "skills/capcut-with-claude/scripts/capcut.py"; WIN = sys.platform == "win32"; MAIN = "draft_content.json" if WIN else "draft_info.json"
T = Path(tempfile.mkdtemp(prefix="cap ")) / "it's a test"; T.mkdir(); W = T / "work"; W.mkdir(); bad = 0
data = T / "AppData/CapCut/User Data" if WIN else T / "Movies/CapCut/User Data"; moved = T / "My drafts"; moved.mkdir(); (data / "Config").mkdir(parents=True); (data / "Projects/com.lveditor.draft").mkdir(parents=True)
(data / "Config/globalSetting").write_text(f"[General]\ncurrentCustomDraftPath={moved.as_posix()}\n", encoding="utf-8"); (moved / "root_meta_info.json").write_text(json.dumps({"all_draft_store": [], "draft_ids": 0}))
env = {**os.environ, "PYTHONUTF8": "1", "CAPCUT_CLAUDE_PROFILE": str(T / "profile.json"), "CAPCUT_CLAUDE_HOME": os.environ.get("CAPCUT_CLAUDE_HOME", str(Path.home() / ".capcut-with-claude")), **({"LOCALAPPDATA": str(T / "AppData")} if WIN else {"HOME": str(T)})}
def cap(*a, ok=True, e=env):
    r = subprocess.run([sys.executable, str(CAP), *map(str, a)], env=e, capture_output=True, text=True, encoding="utf-8", errors="replace"); r.all = r.stdout + r.stderr
    if ok and r.returncode: print(r.all[-1500:])
    return r
def test(name, ok):
    global bad; bad += not ok; print("PASS" if ok else "FAIL", name, flush=True)
def ff(*a): subprocess.run(["ffmpeg", "-v", "error", "-y", *map(str, a)], check=True)

r = cap("projects", e=env); test("finds a projects folder that was moved in CapCut's settings", r.returncode == 0)
fake = {**env, "CAPCUT_PROJECTS": str(moved)}   # from here on, a CapCut that is open on this computer doesn't matter
c = lambda *a, ok=True: cap(*a, ok=ok, e=fake)
ff("-f", "lavfi", "-i", "color=c=0x2255aa:s=1280x720", "-frames:v", 1, W / "one.png"); ff("-f", "lavfi", "-i", "color=c=0xaa5522:s=1080x1920", "-frames:v", 1, W / "två.png")
ff("-f", "lavfi", "-i", "testsrc=s=640x360:r=30:d=6", "-f", "lavfi", "-i", "sine=440:d=6", "-shortest", "-pix_fmt", "yuv420p", W / "clip.mp4"); ff("-i", W / "clip.mp4", "-vn", W / "voice.wav")
words = "this is a small test of captions and cuts".split(); (W / "words.json").write_text(json.dumps([{"w": w, "s": i * .6, "e": i * .6 + .5} for i, w in enumerate(words)]))
plan = {"name": "Self test", "format": "9:16", "clips": [{"src": "one.png", "at": 0, "for": 2, "move": "push"}, {"src": "två.png", "for": 2, "transition": "slide-left", "move": "pan-up"}, {"src": "clip.mp4", "for": 2, "transition": "dissolve"}, {"src": "one.png", "for": 2, "transition": "zoom", "move": "float"}, {"src": "två.png", "layer": 1, "at": 1, "for": 2, "w": 40, "in": "pop", "out": "fade"}],
        "text": [{"text": "It's 100%: *big*\nnews", "at": .5, "for": 2, "y": 20, "in": "rise", "out": "fade"}], "captions": {"style": "highlight"}, "audio": [{"src": "voice.wav", "kind": "voice"}, {"src": "pop", "at": 1}]}
save = lambda p: (W / "edit.json").write_text(json.dumps(p, ensure_ascii=False), encoding="utf-8"); save(plan)
test("check", c("check", W).returncode == 0); c("preview", W, "--at", "0.8,2.1,5"); s = W / "preview/sheet.jpg"; test("preview picture", s.exists() and s.stat().st_size > 3000)
test("build", c("build", W).returncode == 0); P = moved / "Self test"; load = lambda f=P: json.loads((f / MAIN).read_text(encoding="utf-8"))
d = load() if (P / MAIN).exists() else {"tracks": [], "materials": {"videos": [], "audios": []}}; segs = [x for t in d["tracks"] for x in t["segments"]]; media = [m["path"] for m in d["materials"]["videos"] + d["materials"]["audios"] if m.get("path")]
test("every file in the project exists", bool(media) and all(Path(m).exists() for m in media)); test("clips have keyframes", sum(bool(x["common_keyframes"]) for x in segs) >= 5)
size = next(json.loads(m["content"])["styles"][0]["size"] for m in load()["materials"]["texts"] if "news" in m["content"]); test("title size fits a portrait frame", abs(size - 90 / (8.92 * 1080 / 1920)) < .02)
test("the project is in CapCut's list", json.loads((moved / "root_meta_info.json").read_text(encoding="utf-8"))["all_draft_store"][:1] != [] and "Self test" in c("projects").stdout)
plan["text"][0]["text"] = "Changed"; save(plan); test("update", c("build", W, "--again").returncode == 0 and "Changed" in json.dumps(load())); test("restore", c("restore", "Self test").returncode == 0 and "Changed" not in json.dumps(load()))
V = T / "two"; test("sound out of a project", c("pull", "Self test", V).returncode == 0 and (V / "public/voice.wav").exists()); n = sum(len(t["segments"]) for t in load()["tracks"])
(V / "edit.json").write_text(json.dumps({"into": "Self test", "format": "9:16", "clips": [], "text": [{"text": "Added", "at": 1, "for": 1}], "audio": []})); test("add to a project", c("build", V).returncode == 0 and sum(len(t["segments"]) for t in load()["tracks"]) == n + 1)
out = T / "exports"; out.mkdir(); ff("-f", "lavfi", "-i", f"color=s=108x192:d={load()['duration'] / 1e6}", out / "Self test.mp4"); test("collect", c("collect", "Self test", "--folder", out, "--wait", 8).returncode == 0)
big = T / "big"; big.mkdir(); (big / "words.json").write_text(json.dumps([{"w": w, "s": i * .6, "e": i * .6 + .5} for i, w in enumerate("people who knew every line. internationally understanding".split())]))
(big / "edit.json").write_text(json.dumps({"name": "Big captions", "format": "9:16", "clips": [], "captions": {"style": "big"}})); c("build", big); fits = [(len(x["text"]), x["styles"][0]["size"] * 8.92 * 1080 / 1920) for x in (json.loads(m["content"]) for m in load(moved / "Big captions")["materials"]["texts"])]
test("big captions stay inside a portrait frame", bool(fits) and all(n * px * .72 < 1080 * .95 for n, px in fits))
plan["clips"][1]["transition"] = "native:Nope"; save(plan); test("unknown CapCut transition is refused", c("check", W, ok=False).returncode != 0)
# the person's own music folder, and a video to watch before CapCut
own = T / "my sounds"; own.mkdir(); ff("-f", "lavfi", "-i", "sine=90:d=1", own / "Boom one.wav"); test("own sounds folder", "Boom one" in c("sounds", own).stdout)
plan["clips"][1]["transition"] = "slide-left"; plan["audio"].append({"src": "Boom one", "at": 2}); save(plan); test("a sound from that folder is found by name", c("check", W).returncode == 0)
c("preview", W, "--video"); mp4 = W / "preview/preview.mp4"; secs = lambda f: float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(f)], capture_output=True, text=True).stdout.strip() or 0); test("preview video with sound", mp4.exists() and abs(secs(mp4) - 10) < 2.5 and "audio" in subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type", "-of", "csv=p=0", str(mp4)], capture_output=True, text=True).stdout)
# changes made by hand are read, learned once, and used in the next build
plan["name"] = "Learn from me"; save(plan); c("build", W, "--new"); L = moved / "Learn from me"; test("nothing changed is seen as nothing changed", "exactly as it was built" in c("compare", W).stdout)
def edit(f, d):
    for x in [f / MAIN, *f.glob(f"Timelines/*/{MAIN}")]: x.write_text(json.dumps(d, ensure_ascii=False), encoding="utf-8")
d = load(L); ids = {m["id"] for m in d["materials"]["texts"] if "Changed" in m["content"]}
for t in d["tracks"]:
    for x in t["segments"]:
        if x["material_id"] in ids: x["clip"]["scale"] = {"x": x["clip"]["scale"]["x"] * .8, "y": x["clip"]["scale"]["y"] * .8}; [p["values"].__setitem__(0, p["values"][0] * .8) for k in x["common_keyframes"] if k["property_type"].startswith("KFTypeScale") for p in k["keyframe_list"]]
        if t["type"] == "video" and x["target_timerange"]["start"] == 0: x["target_timerange"]["duration"] -= 200000
edit(L, d); r = c("compare", W, "--learn").stdout; test("changes made in CapCut are read", "size 80%" in r and "long" in r); test("a habit is learned", "text: 0.8" in c("taste").stdout); c("compare", W, "--learn"); test("the same change is learned once", "text: 0.8" in c("taste").stdout)
size2 = lambda f: next(json.loads(m["content"])["styles"][0]["size"] for m in load(f)["materials"]["texts"] if "Changed" in m["content"]); was = size2(L); plan["name"] = "After learning"; save(plan); c("build", W, "--new"); test("the next build uses it", abs(size2(moved / "After learning") / was - .8) < .02); c("taste", "--forget"); test("and it can be forgotten", "Nothing" in c("taste").stdout)
if "--graphics" in sys.argv:
    G = T / "graphics test"; test("setup", c("setup").returncode == 0); print(c("doctor").stdout); ex = CAP.parent.parent / "examples"
    c("start", W / "voice.wav", G, "--format", "9:16"); (G / "words.json").write_text((W / "words.json").read_text()); c("plan", G, "--style", "bright-tutorial"); r = c("graphics", G); test("motion graphics", r.returncode == 0 and any(x.stat().st_size > 5000 for x in (G / "graphics").glob("0*.m*")))
    # a project the person made, with files imported and an empty timeline
    H = moved / "Filled by hand"; plan["name"] = H.name; save(plan); c("build", W, "--new"); d = load(H); d["tracks"] = []; d["duration"] = 0; d["canvas_config"].update(ratio="original", width=1920, height=1080); d["materials"] = {k: [] for k in d["materials"]}; edit(H, d); shutil.rmtree(H / "claude_media")
    m = json.loads((H / "draft_meta_info.json").read_text(encoding="utf-8")); files = [W / "voice.wav", W / "två.png", W / "one.png", W / "clip.mp4"]; m["draft_materials"] = [{"type": 0, "value": [{"file_Path": x.as_posix(), "metetype": "photo", "id": x.name} for x in files]}]; (H / "draft_meta_info.json").write_text(json.dumps(m, ensure_ascii=False), encoding="utf-8")
    A = T / "arranged"; r = c("arrange", H.name, A, "--format", "16:9"); test("reads a project filled by hand", r.returncode == 0 and "2 pictures, 1 video clips, voice voice.wav" in r.stdout and (A / "media.jpg").exists()); (A / "words.json").write_text((W / "words.json").read_text())
    r = c("shots", A, "--every", "1.2"); X = json.loads((A / "shots.json").read_text(encoding="utf-8")); test("shot list with times", len(X) >= 3 and X[0]["start"] == 0 and all(a["end"] == b["start"] and a["end"] > a["start"] for a, b in zip(X, X[1:])) and " ".join(x["says"] for x in X) == " ".join(words))
    N = A / "pictures"; N.mkdir(); [shutil.copy(W / ("one.png" if i % 2 else "två.png"), N / f"{x['n']:02d}_{i}.png") for i, x in enumerate(X)]; r = c("place", A, "pictures"); test("pictures land on their shots", f"{len(X)} pictures placed on {len(X)} shots" in r.stdout)
    r = c("build", A); d = load(H); v = [m["path"] for m in d["materials"]["audios"]]; test("fills that project", r.returncode == 0 and d["canvas_config"]["width"] == 1920 and sum(len(t["segments"]) for t in d["tracks"] if t["type"] == "video") >= len(X) and any(Path(x) == W / "voice.wav" for x in v)); test("an update of it", c("build", A, "--again").returncode == 0)
    d = load(H); d["tracks"][0]["segments"][0]["volume"] = .5; edit(H, d); test("changes made by hand are not overwritten", c("build", A, "--again", ok=False).returncode != 0)
    c("timeline", H.name, G); (G / "public/pic.png").write_bytes((W / "one.png").read_bytes()); E = [{"type": "chat", "text": "Edit **this**", "send": False}, {"type": "timeline", "angles": [{"at": 0, "ry": -20, "s": 1.2}], "soft": "left"}, {"type": "wall", "srcs": ["pic.png"] * 6}, {"type": "receipt", "items": [{"label": "Voice", "value": "$0"}], "total": "$0"}]
    b = json.loads((G / "storyboard.json").read_text(encoding="utf-8")); b.update(look="studio", captions=False, scenes=[{"id": f"s{i}", "start": i * 1.5, "end": i * 1.5 + 1.5, "elements": [{"at": 0, **e}]} for i, e in enumerate(E)]); (G / "storyboard.json").write_text(json.dumps(b)); r = c("stills", G); test("app mock-ups and the slanted camera", r.returncode == 0 and any(G.glob("storyboard_*.png")))
    (G / "thumbnails.json").write_text(json.dumps([{"layout": x, "picture": "public/pic.png", "picture2": "public/pic.png", "text": "TWO *WORDS*"} for x in ("side", "full", "versus")])); r = c("thumbnails", G); test("thumbnails", r.returncode == 0 and len(list((G / "thumbnails").glob("*.png"))) == 3)
print("\nall passed" if not bad else f"\n{bad} failed"); shutil.rmtree(T.parent, ignore_errors=True); sys.exit(bool(bad))
