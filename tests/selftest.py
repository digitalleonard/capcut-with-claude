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
env = {**os.environ, "PYTHONUTF8": "1", "CAPCUT_CLAUDE_HOME": os.environ.get("CAPCUT_CLAUDE_HOME", str(Path.home() / ".capcut-with-claude")), **({"LOCALAPPDATA": str(T / "AppData")} if WIN else {"HOME": str(T)})}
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
if "--graphics" in sys.argv:
    G = T / "graphics test"; test("setup", c("setup").returncode == 0); print(c("doctor").stdout); ex = CAP.parent.parent / "examples"
    c("start", W / "voice.wav", G, "--format", "9:16"); (G / "words.json").write_text((W / "words.json").read_text()); c("plan", G, "--style", "bright-tutorial"); r = c("graphics", G); test("motion graphics", r.returncode == 0 and any(x.stat().st_size > 5000 for x in (G / "graphics").glob("0*.m*")))
print("\nall passed" if not bad else f"\n{bad} failed"); shutil.rmtree(T.parent, ignore_errors=True); sys.exit(bool(bad))
