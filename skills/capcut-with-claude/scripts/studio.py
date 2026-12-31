"""Everything around the CapCut timeline: setup, voice, listening, cutting, motion graphics, music and Google Flow pictures"""
import hashlib, json, os, re, shutil, subprocess, sys, time
from pathlib import Path
import build as B, draft as D
SKILL = Path(__file__).resolve().parent.parent; MOTION = SKILL / "motion/scripts/editor.py"; HOME = Path(os.environ.get("CAPCUT_CLAUDE_HOME", Path.home() / ".capcut-with-claude")); ENGINE = HOME / "engine"
def motion(*x, quiet=False):
    r = subprocess.run([sys.executable, str(MOTION), *map(str, x)], text=True, encoding="utf-8", capture_output=quiet)
    if r.returncode: sys.exit((r.stderr or r.stdout or "").strip() if quiet else r.returncode)
    return r.stdout or ""
def P_(a): return Path(a.dir).expanduser().resolve()
def edit_file(P): f = P / "edit.json"; return D.load(f) if f.exists() else None
def write_json(p, d): Path(p).write_text(json.dumps(d, indent=1, ensure_ascii=False), encoding="utf-8")

def doctor(a):
    ok = lambda b: "yes" if b else "NO "; R = D.root(); v = "?"
    try: import plistlib; v = plistlib.loads(Path("/Applications/CapCut.app/Contents/Info.plist").read_bytes()).get("CFBundleShortVersionString", "?")
    except Exception: pass
    print(f"{ok(R.exists())} CapCut projects folder   {R}  (CapCut {v}, {'open now' if D.running() else 'closed'})")
    for t, why in (("ffmpeg", "cutting and previews"), ("node", "motion graphics and Flow"), ("npm", "installing the graphics engine")): print(f"{ok(shutil.which(t))} {t:24} {why}")
    print(f"{ok(shutil.which('whisper-cli') or list((HOME / 'whisper').rglob('whisper-cli.exe')))} whisper                  hears the words, for captions and timing")
    print(f"{ok((ENGINE / 'node_modules/.installed').exists())} graphics engine          run: setup")
    print(f"{ok((HOME / 'voice/kokoro-v1.0.onnx').exists())} free voice (Kokoro)      optional, about 340 MB, run: setup --voice"); print(f"{ok((HOME / 'flow/signed-in').exists())} Google Flow browser      optional, run: flow open")
def setup(a):
    motion("setup")
    if a.voice:
        t = HOME / "hello.txt"; HOME.mkdir(parents=True, exist_ok=True); t.write_text("The free voice is ready."); motion("voice", t, HOME / "hello.wav"); t.unlink()
    print("Setup finished.")
def start(a):
    x = ["new", a.media, a.dir] + (["--format", a.format] if a.format else []); motion(*x); P = P_(a); pr = D.load(P / "project.json"); head = pr["mode"] == "headshot"
    s = {"name": a.name or Path(a.media).stem, "format": pr["format"], "clips": [{"src": "public/speaker.mp4", "at": 0, "volume": 1}] if head else [], "text": [], "captions": {"style": "highlight"}, "audio": [] if head else [{"src": "public/voice.wav", "kind": "voice", "at": 0}]}
    write_json(P / "edit.json", s); print("Next: listen")
def blank(a):
    P = P_(a); P.mkdir(parents=True, exist_ok=True)
    if (P / "edit.json").exists(): D.die("that folder already has an edit.json")
    write_json(P / "edit.json", {"name": a.name or P.name, "format": a.format, "clips": [], "text": [], "audio": []}); print(P / "edit.json")
def voice(a):
    out = Path(a.out).expanduser().resolve(); out.parent.mkdir(parents=True, exist_ok=True); motion("voice", a.script, out, "--voice", a.voice, "--speed", a.speed)
    raw = out.with_name(out.stem + ".raw.wav"); out.replace(raw); subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(raw), "-af", "loudnorm=I=-15:TP=-1.5:LRA=11", "-ar", "48000", str(out)], check=True); raw.unlink()   # the free voice is quiet by itself
def listen(a): motion("listen", a.dir, "--lang", a.lang, *(["--names", a.names] if a.names else []))
def tighten(a):
    """Cut pauses and "um"s. In CapCut each piece stays its own clip, so any cut can be dragged open again."""
    P = P_(a); motion("trim", a.dir, "--gap", a.gap, *(["--apply"] if a.apply else []))
    if not a.apply: return
    keep = D.load(P / "keep.json") if (P / "keep.json").exists() else D.die("nothing was cut"); s = edit_file(P); t = 0; C = []; src = P / "before_trim/speaker.mp4"
    if src.exists():
        for n, (x, y) in enumerate(keep): C.append({"src": "before_trim/speaker.mp4", "at": round(t, 4), "for": round(y - x, 4), "from": x, "volume": 1, **({"scale": 1.06} if a.zoom and n % 2 else {})}); t += y - x
        s["clips"] = C + [c for c in s["clips"] if "speaker.mp4" not in c["src"]]; write_json(P / "edit.json", s); print(f"{len(C)} speaker clips written to edit.json")
    print("Now run listen again: every word time has changed.")

def graphics(a):
    """storyboard.json -> one clip per scene. Over a full-screen speaker the clip is see-through; anything else fills the frame."""
    P = P_(a); b = D.load(P / "storyboard.json") if (P / "storyboard.json").exists() else D.die("no storyboard.json; run plan first")
    if b.pop("music", None): write_json(P / "storyboard.json", b); print("Music moved out of the storyboard: in CapCut it is its own track (run music)")
    motion("check", P); subprocess.run([sys.executable, "-c", f"import sys;sys.path.insert(0,{str(MOTION.parent)!r});import editor as e;from pathlib import Path;P=Path({str(P)!r});e.sync();B=e.load(P/'compiled.json');e.mattes(P,B)"], check=True)
    shutil.copy(SKILL / "motion/engine/clips.mjs", ENGINE / "clips.mjs"); Bd = D.load(P / "compiled.json"); Bd["captions"] = False; head = "video" in Bd; O = P / "graphics"; O.mkdir(exist_ok=True); F = lambda t: round(t * 30); jobs, C = [], []; Bd["overlay"] = head; write_json(P / "layers.json", Bd); S = Bd["scenes"]; pick = set(a.scenes.split(",")) if a.scenes else None
    code = hashlib.md5(b"premultiplied" + b"".join(f.read_bytes() for f in sorted((SKILL / "motion/engine/src").glob("*.ts*")))).hexdigest(); have = D.load(O / "done.json") if (O / "done.json").exists() else {}
    for i, s in enumerate(S):
        full = head and (sk := s.get("spots") or []) and all(k.get("full") for k in sk) and (not s.get("spotFrom") or s["spotFrom"].get("full")); clear = bool(full and not s.get("matteSrc")); f, z = F(s["start"]), F(s["end"])
        if clear and not s["elements"]: continue                                       # the speaker alone needs no graphic
        art = [q for q in re.findall(r'"src": "([^"]+)"', json.dumps(s)) if (P / "public" / q).exists()]; key = hashlib.md5(json.dumps([s, Bd["look"], Bd.get("accent"), Bd["format"], S[i + 1].get("transition") if i + 1 < len(S) else "", clear, code, [(P / "public" / q).stat().st_mtime for q in art + (["speaker.mp4"] if head and not clear else [])]], sort_keys=True).encode()).hexdigest(); o = O / f"{i + 1:03d}_{s['id']}.{'mov' if clear else 'mp4'}"
        C.append({"src": f"graphics/{o.name}", "at": f / 30, "for": (z - f) / 30, "layer": 1 if head else 0, "fit": "cover", "in": "none", "volume": 0, **({"premultiplied": True} if clear else {})})
        if (pick and s["id"] not in pick) or (have.get(o.name) == key and o.exists() and not pick): continue
        jobs.append({"from": f, "to": z - 1, "out": str(o), "clear": clear, "key": key})
    print(f"{len(jobs)} scenes to render, {len(C) - len(jobs)} unchanged")
    if jobs:
        n = max(1, min(a.jobs, len(jobs))); parts = [jobs[k::n] for k in range(n)]; ps = []
        for k, q in enumerate(parts): j = O / f"jobs{k}.json"; write_json(j, q); ps.append(subprocess.Popen(["node", "clips.mjs", str(P / "layers.json"), str(P / "public"), str(j)], cwd=ENGINE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True))
        bad = []
        for p in ps:
            o, _ = p.communicate()
            if p.returncode: bad.append(o[-1500:])
        for q in jobs:
            if q["clear"] and Path(q["out"]).exists() and not bad:   # CapCut reads see-through footage as premultiplied; without this, soft glows turn into hard blobs
                o = Path(q["out"]); raw = o.with_suffix(".raw.mov"); o.replace(raw); subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(raw), "-vf", "format=yuva444p10le,premultiply=inplace=1", "-c:v", "prores_ks", "-profile:v", "4444", "-pix_fmt", "yuva444p10le", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-an", str(o)], check=True); raw.unlink()
            if Path(q["out"]).exists() and not bad: have[Path(q["out"]).name] = q["key"]
        write_json(O / "done.json", have); [j.unlink() for j in O.glob("jobs*.json")]
        if bad: D.die("rendering failed:\n" + bad[0])
    snd = [{"src": x["name"], "at": x["at"], "volume": x["volume"]} for x in Bd.get("sfx", [])]; write_json(P / "graphics.json", {"clips": C, "audio": snd}); s = edit_file(P)
    if s is not None and "graphics.json" not in s.get("include", []): s["include"] = s.get("include", []) + ["graphics.json"]; write_json(P / "edit.json", s)
    print(f"{len(C)} graphic clips and {len(snd)} sound effects -> graphics.json (included in edit.json)")
def music(a):
    P = P_(a); W = P / "words.json"; dur = a.seconds or (D.load(W)[-1]["e"] + 1.5 if W.exists() else D.die("give --seconds")); raw = P / "music_raw.wav"; out = P / "music.wav"
    subprocess.run(["node", str(SKILL / "motion/scripts/music.mjs"), str(raw), f"{dur:.2f}", a.mood, a.marks, str(a.seed)], check=True, capture_output=True); subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(raw), "-af", "loudnorm=I=-18:TP=-2:LRA=9", "-ar", "48000", str(out)], check=True); raw.unlink(); s = edit_file(P)
    if s is not None and not any(x.get("kind") == "music" for x in s.get("audio", [])): s.setdefault("audio", []).append({"src": "music.wav", "kind": "music", "at": 0, "volume": .3}); write_json(P / "edit.json", s)
    print(f"{out}  {dur:.1f}s, added to edit.json. It drops under the voice by itself.")
def flow(a): sys.exit(subprocess.run(["node", str(SKILL / "scripts/flow.mjs"), *a.args], env={**os.environ, "CAPCUT_CLAUDE_HOME": str(HOME)}).returncode)
RAW = {"suggest": "styles that fit the recording: suggest <folder>", "plan": "first motion-graphics storyboard: plan <folder> --style <id>", "stills": "pictures of each graphic: stills <folder>",
       "capture": "picture of a real web page: capture <url> <folder>", "learn": "remember a preference: learn --rule \"...\"", "profile": "what is remembered", "catalog": "every graphic, shape and style"}

def add(s):
    s.add_parser("doctor", help="what is installed").set_defaults(fn=doctor)
    q = s.add_parser("setup", help="install the free tools once"); q.add_argument("--voice", action="store_true", help="also the free voice"); q.set_defaults(fn=setup)
    q = s.add_parser("start", help="new edit from a voiceover or a talking-head video"); q.add_argument("media"); q.add_argument("dir"); q.add_argument("--name"); q.add_argument("--format", choices=["16:9", "9:16", "1:1"]); q.set_defaults(fn=start)
    q = s.add_parser("blank", help="new empty edit"); q.add_argument("dir"); q.add_argument("--name"); q.add_argument("--format", default="16:9", choices=list(D.FRAMES)); q.set_defaults(fn=blank)
    q = s.add_parser("voice", help="read a script aloud with the free voice"); q.add_argument("script"); q.add_argument("out"); q.add_argument("--voice", default="am_michael"); q.add_argument("--speed", type=float, default=1.05); q.set_defaults(fn=voice)
    q = s.add_parser("listen", help="word-by-word transcript"); q.add_argument("dir"); q.add_argument("--lang", default="en"); q.add_argument("--names"); q.set_defaults(fn=listen)
    q = s.add_parser("tighten", help="cut pauses and ums"); q.add_argument("dir"); q.add_argument("--gap", type=float, default=.45); q.add_argument("--apply", action="store_true"); q.add_argument("--zoom", action="store_true", help="alternate a slight zoom to hide the cuts"); q.set_defaults(fn=tighten)
    for c, h in RAW.items(): s.add_parser(c, help=h)   # handled before argparse, in capcut.py
    q = s.add_parser("graphics", help="render storyboard.json as CapCut layers"); q.add_argument("dir"); q.add_argument("--scenes"); q.add_argument("--jobs", type=int, default=3); q.set_defaults(fn=graphics)
    q = s.add_parser("music", help="original background music"); q.add_argument("dir"); q.add_argument("--mood", choices=["upbeat", "calm", "tense"], default="upbeat"); q.add_argument("--seconds", type=float); q.add_argument("--marks", default=""); q.add_argument("--seed", type=int, default=7); q.set_defaults(fn=music)
    q = s.add_parser("flow", help="Google Flow pictures in Claude's own browser window"); q.add_argument("args", nargs=argparse.REMAINDER); q.set_defaults(fn=flow)
import argparse
