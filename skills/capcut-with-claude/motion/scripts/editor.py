#!/usr/bin/env python3
"""The motion-graphics engine, from Cutaway (MIT, Creator Frame): a voiceover or a talking-head video becomes a finished, illustrated edit. Standard library only.
  setup new listen suggest plan trim check stills render sheet srt music voice capture learn profile catalog   (editor.py <command> -h)"""
import argparse, difflib, hashlib, json, os, re, shutil, subprocess, sys, urllib.request, zipfile
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import director, memory, speaker as sp

SKILL = Path(__file__).resolve().parent.parent
HOME = Path(os.environ.get("CAPCUT_CLAUDE_HOME", Path.home() / ".capcut-with-claude"))
ENGINE = HOME / "engine"
MODEL_URL = "https://huggingface.co/ggerganov/whisper.cpp/resolve/main/ggml-large-v3-turbo-q5_0.bin"
MODELS = [HOME / "models/ggml-large-v3-turbo-q5_0.bin", Path.home() / ".cutaway/models/ggml-large-v3-turbo-q5_0.bin", Path.home() / ".motion-graphic-editor/models/ggml-large-v3-turbo-q5_0.bin", Path.home() / ".claude-video-vision/models/ggml-large-v3-turbo.bin"]  # reuse a copy that is already on this computer
TYPES = {"headline", "ghost", "chip", "counter", "obj3d", "line", "price", "bars", "checklist", "compare", "flow", "map", "progress", "phone", "browser", "prompt",
         "terminal", "cursor", "arrow", "scribble", "orbit", "image", "icon", "blob", "step", "lowerthird", "cta", "footage", "burst", "stick", "walk", "toon", "level", "chat", "timeline", "wall", "receipt"}
POSES = {"stand", "point", "up", "think", "cheer", "shrug", "sad", "sit", "hold", "push"}; MOODS = {"calm", "happy", "sad", "shock", "angry"}
OBJ = {"coin", "key", "lock", "hourglass", "stopwatch", "gift", "bulb", "magnifier", "trophy", "rocket", "candles", "chip", "robot", "gear", "cash"}
LOOKS = {"soft", "clean", "redblack", "editorial", "collage", "cinema", "atlas", "whiteboard", "neon", "mint", "studio"}; TINTS = {"blue", "magenta", "green", "slate"}
ACTS = {"stand", "point", "think", "cheer", "shrug", "sad", "hold", "work", "phone", "headhands", "crossed", "carry", "give", "sit", "hips"}; FEEL = {"calm", "happy", "proud", "sad", "tired", "angry", "shock", "scared"}
def toon_names(): t = (SKILL / "engine/src/Props.tsx").read_text(encoding="utf-8"); a, b = t.split("export const SETS"); return set(re.findall(r"^  (\w+): \(", a, re.M)), set(re.findall(r"^  (\w+): \{", b, re.M))
TRANS = {"blur", "whip", "whipup", "zoom", "ribbon", "circle", "flash", "cut", "glide"}
SFX_T = {"blur": ("swish", .22), "whip": ("whip", .3), "whipup": ("whip", .3), "zoom": ("whoosh", .32), "ribbon": ("whoosh", .38), "circle": ("whoosh", .34), "flash": ("impact", .4)}
SFX_E = {"level": ("impact", .3), "obj3d": ("whoosh", .16), "chip": ("pop", .24), "counter": ("counter", .2), "step": ("impact", .34), "cta": ("pop", .3), "phone": ("swish", .22), "browser": ("typing", .22), "prompt": ("typing", .24), "chat": ("typing", .24), "timeline": ("swish", .22), "wall": ("shimmer", .2), "receipt": ("swish", .2), "terminal": ("typing", .24),
         "arrow": ("draw", .2), "scribble": ("draw", .24), "icon": ("pop", .2), "image": ("pop", .18), "map": ("whoosh", .24), "burst": ("shimmer", .26), "line": ("draw", .16), "price": ("draw", .16), "lowerthird": ("swish", .2)}

WIN = sys.platform == "win32"
WHISPER_URL = "https://github.com/ggml-org/whisper.cpp/releases/download/v1.9.2/whisper-bin-x64.zip"
WHISPER_SHA = "49dcc16de826f20bd53d44f947a1ae49dfa81f86cad67a64d80820cb192d674a"

def whisper():  # on the PATH, or the copy that setup keeps on Windows
    return shutil.which("whisper-cli") or next((str(x) for x in (HOME / "whisper").rglob("whisper-cli.exe")), None)
def get_whisper():
    print("Downloading whisper.cpp for Windows (one time, about 8 MB)..."); HOME.mkdir(parents=True, exist_ok=True); z = HOME / "whisper.zip"; urllib.request.urlretrieve(WHISPER_URL, z)
    if hashlib.sha256(z.read_bytes()).hexdigest() != WHISPER_SHA: z.unlink(); die("the whisper.cpp download is damaged; run setup again")
    with zipfile.ZipFile(z) as f: f.extractall(HOME / "whisper")
    z.unlink()

def die(m): sys.exit("ERROR: " + m)
def run(c, **k):
    r = subprocess.run([str(x) for x in c], capture_output=True, text=True, encoding="utf-8", errors="replace", **k)
    if r.returncode: die(f"{Path(str(c[0])).name} failed:\n{(r.stderr or r.stdout)[-1800:]}")
    return r.stdout + r.stderr
def probe(f):
    d = json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", str(f)], capture_output=True, text=True, encoding="utf-8", errors="replace").stdout or "{}")
    if not d.get("format"): die(f"can't read {f}")
    v = next((s for s in d["streams"] if s["codec_type"] == "video" and not s.get("disposition", {}).get("attached_pic")), None)
    w = h = 0
    if v:
        w, h = v["width"], v["height"]
        if any(abs(int(x.get("rotation", 0))) in (90, 270) for x in v.get("side_data_list", [])): w, h = h, w
    return {"dur": float(d["format"].get("duration") or 0), "video": bool(v), "audio": any(s["codec_type"] == "audio" for s in d["streams"]), "w": w, "h": h}
def load(p): return json.loads(Path(p).read_text(encoding="utf-8"))
def save(p, d): Path(p).write_text(json.dumps(d, indent=1, ensure_ascii=False), encoding="utf-8")
NUM = dict(zip("one two three four five six seven eight nine ten".split(), "1 2 3 4 5 6 7 8 9 10".split()))
def norm(s):  # "three" and "3" count as the same word
    x = re.sub(r"[^a-z0-9$%]", "", s.lower().replace("’", "").replace("'", "")); return NUM.get(x, x)
def model():
    return next((m for m in MODELS if m.exists()), None)

def setup(a):
    miss = [x for x in ("ffmpeg", "ffprobe", "node", "npm") if not shutil.which(x)] + ([] if WIN or whisper() else ["whisper-cli"])
    if miss: die("missing: " + ", ".join(miss) + ("\nOn Windows, in PowerShell: winget install Gyan.FFmpeg   and   winget install OpenJS.NodeJS.LTS   then restart the Claude app" if WIN else "\nOn a Mac: brew install ffmpeg node whisper-cpp"))
    if WIN and not whisper(): get_whisper()
    HOME.mkdir(parents=True, exist_ok=True)
    shutil.copytree(SKILL / "engine", ENGINE, dirs_exist_ok=True, ignore=shutil.ignore_patterns("node_modules", "out"))
    stamp = ENGINE / "node_modules/.installed"; want = (ENGINE / "package.json").read_text(encoding="utf-8")
    if not stamp.exists() or stamp.read_text(encoding="utf-8") != want:
        print("Installing the render engine (one time)..."); run([shutil.which("npm"), "install", "--no-audit", "--no-fund"], cwd=ENGINE); stamp.write_text(want, encoding="utf-8")
    if not (ENGINE / "node_modules/.remotion").exists():
        print("Downloading the render browser (one time, about 100 MB)..."); run(["node", ENGINE / "node_modules/@remotion/cli/remotion-cli.js", "browser", "ensure"], cwd=ENGINE)
    if not model():
        print("Downloading the speech model (one time, about 550 MB)..."); m = MODELS[0]; m.parent.mkdir(exist_ok=True); t = m.with_suffix(".part"); urllib.request.urlretrieve(MODEL_URL, t); t.rename(m)
    print("Ready. Engine:", ENGINE, "| speech model:", model().name)

def fonts(pub):
    (pub / "fonts").mkdir(parents=True, exist_ok=True); fs = ENGINE / "node_modules/@fontsource"
    if not fs.exists(): die("run setup first")
    for d, s in {"inter-400": "inter/files/inter-latin-400-normal", "inter-800": "inter/files/inter-latin-800-normal", "playfair-400i": "playfair-display/files/playfair-display-latin-400-italic", "playfair-900i": "playfair-display/files/playfair-display-latin-900-italic",
                 "anton-400": "anton/files/anton-latin-400-normal", "caveat-700": "caveat/files/caveat-latin-700-normal", "mono-400": "jetbrains-mono/files/jetbrains-mono-latin-400-normal"}.items(): shutil.copy(fs / (s + ".woff2"), pub / "fonts" / (d + ".woff2"))
def new(a):
    src = Path(a.media).expanduser().resolve(); i = probe(src); P = Path(a.dir).expanduser().resolve()
    if (P / "project.json").exists(): die(f"{P} already holds a project")
    if not i["audio"]: die("that file has no sound")
    pub = P / "public"; (pub / "fonts").mkdir(parents=True); shutil.copytree(SKILL.parent / "sfx", pub / "sfx"); fonts(pub)
    mode = "headshot" if i["video"] else "voiceover"; fmt = a.format or ("9:16" if i["video"] and i["h"] > i["w"] else "16:9")
    if mode == "headshot":  # constant frame rate, otherwise lips drift
        run(["ffmpeg", "-v", "error", "-y", "-i", src, "-vf", "scale='if(gt(iw,ih),-2,min(1080,iw))':'if(gt(iw,ih),min(1080,ih),-2)',fps=30", "-c:v", "libx264", "-crf", "17", "-preset", "fast", "-pix_fmt", "yuv420p", "-g", "30", "-c:a", "aac", "-b:a", "256k", pub / "speaker.mp4"])
    run(["ffmpeg", "-v", "error", "-y", "-i", pub / "speaker.mp4" if mode == "headshot" else src, "-vn", "-ar", "48000", "-ac", "2", pub / "voice.wav"])
    save(P / "project.json", {"mode": mode, "format": fmt, "source": str(src)}); print(f"{mode} project, {fmt}, {i['dur']:.1f}s -> {P}")

def listen(a):
    P = Path(a.dir).resolve(); m = model() or die("run setup first"); w16 = P / "voice16.wav"; run(["ffmpeg", "-v", "error", "-y", "-i", P / "public/voice.wav", "-ar", "16000", "-ac", "1", w16])
    cmd = [whisper() or die("run setup first"), "-m", m, "-f", w16, "-l", a.lang, "-ojf", "-of", P / "whisper", "-np"]
    if a.names: cmd += ["--prompt", a.names]
    if "large-v3-turbo" in m.name: cmd += ["-dtw", "large.v3.turbo", "-nfa"]
    run(cmd); raw = json.loads((P / "whisper.json").read_text(encoding="utf-8", errors="replace")); W = []
    for seg in raw["transcription"]:
        for t in seg.get("tokens", []):
            x = t["text"]
            if x.startswith("[_") or not x.strip(): continue
            s, e = t["offsets"]["from"] / 1000, t["offsets"]["to"] / 1000; d = t.get("t_dtw", -1)
            if d and d > 0: s = max(0, d / 100 - .06)
            if x.startswith(" ") or not W: W.append({"w": x.strip(), "s": s, "e": max(e, s + .05)})
            else: W[-1]["w"] += x; W[-1]["e"] = max(W[-1]["e"], e)
    for i, w in enumerate(W):
        if i and w["s"] < W[i - 1]["s"]: w["s"] = W[i - 1]["s"] + .02
        if i: W[i - 1]["e"] = min(max(W[i - 1]["e"], W[i - 1]["s"] + .05), w["s"])
        w["s"], w["e"] = round(w["s"], 2), round(max(w["e"], w["s"] + .05), 2)
    if not W: die("no speech found")
    save(P / "words.json", W); out, cur = [], []
    for i, w in enumerate(W):
        cur.append(w); gap = W[i + 1]["s"] - w["e"] if i + 1 < len(W) else 9
        if re.search(r"[.!?]$", w["w"]) or gap > .7 or len(cur) > 22: out.append(f"[{cur[0]['s']:.2f}-{cur[-1]['e']:.2f}] " + " ".join(x["w"] for x in cur)); cur = []
    (P / "transcript.txt").write_text("\n".join(out), encoding="utf-8"); print("\n".join(out)); print(f"\n{len(W)} words, {probe(P / 'public/voice.wav')['dur']:.2f}s total")

def trim(a):
    P = Path(a.dir).resolve(); pub = P / "public"; v = pub / "voice.wav"; D = probe(v)["dur"]
    mean = float(re.search(r"mean_volume: (-?[\d.]+)", run(["ffmpeg", "-i", v, "-af", "volumedetect", "-f", "null", "-"])).group(1))
    log = run(["ffmpeg", "-i", v, "-af", f"silencedetect=n={max(-50, mean - 14):.0f}dB:d={a.gap}", "-f", "null", "-"]); st = [float(x) for x in re.findall(r"silence_start: (-?[\d.]+)", log)]; en = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", log)] + [D]
    cuts = [(max(0, s) + (.14 if s > .05 else 0), e - .12 if e < D - .05 else D) for s, e in zip(st, en)]
    if (P / "words.json").exists(): cuts += [(w["s"], w["e"]) for w in load(P / "words.json") if norm(w["w"]) in {"um", "umm", "uh", "uhh", "erm", "hmm"}]
    cuts = sorted(c for c in cuts if c[1] - c[0] > .1); keep, t = [], 0
    for s, e in cuts:
        if s > t + .05: keep.append((t, s))
        t = max(t, e)
    if D - t > .05: keep.append((t, D))
    cut = D - sum(e - s for s, e in keep); print(f"{len(cuts)} pauses/fillers, {D:.1f}s -> {D - cut:.1f}s"); [print(f"  cut {s:.2f}-{e:.2f}") for s, e in cuts[:60]]
    if not a.apply: return print("Preview only. Add --apply to cut.")
    if not keep or not cuts: return print("Nothing to cut.")
    vid = (pub / "speaker.mp4").exists(); inp = pub / ("speaker.mp4" if vid else "voice.wav"); g = []
    keep = [(round(s * 30) / 30, round(e * 30) / 30) for s, e in keep]; save(P / "keep.json", keep)
    for i, (s, e) in enumerate(keep):
        if vid: g.append(f"[0:v]trim={s:.4f}:{e:.4f},setpts=PTS-STARTPTS[v{i}]")
        g.append(f"[0:a]atrim={s:.4f}:{e:.4f},asetpts=PTS-STARTPTS,afade=t=in:d=0.012,afade=t=out:st={max(0, e - s - .012):.4f}:d=0.012[a{i}]")
    g.append("".join((f"[v{i}]" if vid else "") + f"[a{i}]" for i in range(len(keep))) + f"concat=n={len(keep)}:v={int(vid)}:a=1" + ("[v]" if vid else "") + "[a]"); (P / "cut.txt").write_text(";\n".join(g))
    tmp = P / ("cut.mp4" if vid else "cut.wav"); run(["ffmpeg", "-v", "error", "-y", "-i", inp, "-/filter_complex", P / "cut.txt"] + (["-map", "[v]", "-c:v", "libx264", "-crf", "17", "-preset", "fast", "-pix_fmt", "yuv420p", "-g", "30", "-c:a", "aac", "-b:a", "256k"] if vid else []) + ["-map", "[a]", tmp])
    (P / "before_trim").mkdir(exist_ok=True); b = P / "before_trim" / inp.name
    if not b.exists(): shutil.copy(inp, b)
    tmp.replace(inp)
    if vid: run(["ffmpeg", "-v", "error", "-y", "-i", inp, "-vn", "-ar", "48000", "-ac", "2", v])
    print("Cut. The original is in before_trim/. Now run listen again: every word time has changed.")

def compile_(P):
    B = load(P / "storyboard.json"); W = load(P / "words.json"); pr = load(P / "project.json"); D = probe(P / "public/voice.wav")["dur"]; err, warn, sfx, icons = [], [], [], set()
    B.setdefault("format", pr["format"]); B.setdefault("look", "clean"); B["fps"] = 30; B["duration"] = round(D + B.get("tail", .4), 3); B["voice"] = "voice.wav"; B["words"] = W; S = B.get("scenes") or die("storyboard has no scenes")
    if B["look"] not in LOOKS: err.append(f"look '{B['look']}' must be one of {sorted(LOOKS)}")
    fmt = B["format"]
    if pr["mode"] == "headshot":
        own = B.get("video") or {}; i = probe(P / "public/speaker.mp4"); B["video"] = {"src": "speaker.mp4", "w": i["w"], "h": i["h"], **own}
        if "faceX" not in own:
            B["video"]["track"] = sp.find_face(P, HOME, SKILL)
            if not B["video"]["track"]: warn.append("no face found automatically: look at a frame and set video.faceX, faceY (centre of the face, 0-1) and faceH (its height, 0-1)")
    else: B.pop("video", None)
    idx = 0
    def find(phrase, lo, hi):
        q = [norm(x) for x in str(phrase).split() if norm(x)]; n = 1; m = re.search(r"#(\d+)$", str(phrase))
        if m: n = int(m.group(1)); q = [norm(x) for x in str(phrase)[:m.start()].split()]
        for i in range(len(W)):
            if lo - .05 <= W[i]["s"] < hi and q and [norm(x["w"]) for x in W[i:i + len(q)]] == q:
                n -= 1
                if n == 0: return W[i]["s"]
    for i, s in enumerate(S):
        s.setdefault("id", f"s{i + 1}")
        if "from" in s: # scene starts on a spoken phrase
            t = find(s["from"], S[i - 1]["start"] + .1 if i else 0, 1e9)
            if t is None: err.append(f"{s['id']}: phrase \"{s['from']}\" not found after the previous scene"); t = S[i - 1]["start"] + 2 if i else 0
            s["start"] = 0 if i == 0 else max(0, t - .12)
        if i == 0: s.setdefault("start", 0)
        if "start" not in s: err.append(f"{s['id']}: needs 'from' (a spoken phrase) or 'start'"); s["start"] = S[i - 1]["start"] + 2 if i else 0
        if i == 0: s["start"] = 0
    for i, s in enumerate(S): s["end"] = S[i + 1]["start"] if i + 1 < len(S) else B["duration"]
    was = None  # where the speaker was when the last scene ended
    for i, s in enumerate(S):
        if "video" not in B: s.pop("speaker", None); s.pop("moves", None); s.pop("punch", None); continue
        a, z, n = s["start"], s["end"], s["id"]; s.setdefault("speaker", "full"); K = []
        try:
            for m in [{"at": 0, "to": s["speaker"]}] + (s.get("moves") or []):
                t = m.get("at", 0)
                if "cue" in m:
                    t = find(m["cue"], a, z)
                    if t is None: err.append(f"{n}: move cue \"{m['cue']}\" is not spoken in this scene"); continue
                    t = max(0, t - a - .1)
                if K and t - K[-1]["at"] < .8: warn.append(f"{n}: the speaker moves again after {t - K[-1]['at']:.1f}s; leave at least 0.8s")
                K.append({"at": round(t, 3), **sp.spot(m["to"], fmt, {k: v for k, v in K[-1].items() if k != "at"} if K else was)})
        except (ValueError, KeyError) as e: err.append(f"{n}: speaker: {e}"); K = [{"at": 0, **sp.spot("full", fmt)}]
        first = K[0]; seen = was and not was.get("off")
        if first.get("off") and not s.get("moves"): K = []
        if "transition" not in s and i: s["transition"] = "glide" if seen and K and not first.get("off") else "blur"
        if s.get("transition") == "glide":
            if not (seen and K): warn.append(f"{n}: 'glide' needs the speaker on screen on both sides of the cut; using blur"); s["transition"] = "blur"
            else: s["spotFrom"] = was; s["zoomFrom"] = (S[i - 1].get("zoom") or [1, 1.06])[1]
        s["spots"] = K; was = {k: v for k, v in K[-1].items() if k != "at"} if K else {**sp.spot("none", fmt)}
        for q in s.get("punch") or []:
            if "cue" in q:
                t = find(q["cue"], a, z)
                if t is None: err.append(f"{n}: punch cue \"{q['cue']}\" is not spoken in this scene"); t = a
                q["at"] = round(max(0, t - a - .05), 3)
            q.setdefault("z", 1.16)
    prev = None; heavy = B.get("introEnd", min(D, 90))
    for i, s in enumerate(S):
        n = s["id"]; a, z = s["start"], s["end"]; L = z - a; E = s.setdefault("elements", [])
        if L < .5: err.append(f"{n}: only {L:.2f}s long"); 
        for k, ok in (("look", LOOKS), ("tint", TINTS), ("transition", TRANS), ):
            if s.get(k) is not None and s[k] not in ok: err.append(f"{n}: {k} '{s[k]}' must be one of {sorted(ok)}")
        if i: 
            nm = SFX_T.get(s.get("transition", "blur"))
            if nm: sfx.append({"name": nm[0], "at": round(a - (.3 if nm[0] == "whoosh" else .12), 3), "volume": nm[1]})
        def when(d, dflt, tag):
            if "cue" in d:
                t = find(d["cue"], a, z)
                if t is None: err.append(f"{tag}: cue \"{d['cue']}\" is not spoken in this scene ({a:.2f}-{z:.2f}s)"); return dflt
                return round(max(0, t - a - .04), 3)
            return round(d["at"], 3) if "at" in d else dflt
        beats = [0.]
        for j, e in enumerate(E):
            ty = e.get("type"); tag = f"{n}.{j + 1} {ty}"
            if ty not in TYPES: err.append(f"{tag}: unknown type"); continue
            e["at"] = when(e, 0 if ty == "headline" else .1 + .12 * j, tag)
            gone = s.get("spotFrom")  # wait for the speaker to slide out of the way
            if gone and not e.get("behind") and ty != "map" and e["at"] < .36 and not s["spots"][0].get("full") and (gone.get("full") or sp.covers({**e, "lines": []}, gone, fmt) > .02 or ty == "headline"): e["at"] = .36
            if "outCue" in e: e["out"] = when({"cue": e.pop("outCue")}, L, tag)
            if e["at"] >= L: err.append(f"{tag}: appears after the scene ends")
            for q in ("items", "nodes", "messages", "rows", "levels", "routes", "pins", "path", "zooms", "boxes", "marks", "poses", "stops", "light", "angles", "lit", "spans", "swaps"):
                for g, it in enumerate(e.get(q) or []):
                    if isinstance(it, dict):
                        if "cue" in it or q in ("zooms", "boxes", "poses", "stops", "light", "angles", "lit", "spans", "swaps"): it["at"] = when(it, e["at"], tag + f" {q}[{g}]")
                        if "at" in it: beats.append(it["at"])
                        if it.get("icon"): icons.add(it["icon"])
                        if "outCue" in it: it["out"] = when({"cue": it.pop("outCue")}, L, tag)
            for q in ("left", "right"):
                if isinstance(e.get(q), dict): e[q]["at"] = when(e[q], e["at"] + (.3 if q == "right" else 0), tag)
            for q, o in (("actCue", "actAt"), ("highlightCue", "highlightAt"), ("focusCue", "focusAt"), ("sendCue", "sendAt"), ("totalCue", "totalAt")):
                if q in e: e[o] = when({"cue": e.pop(q)}, e["at"] + .7, tag)
            if ty == "headline":
                if "text" in e: e["lines"] = e.pop("text")
                L2, t, used, cur = [], e["at"], 0, None
                pos = next((k for k, w in enumerate(W) if w["s"] >= a + e["at"] - .1), len(W))
                for ln in e.get("lines") or []:
                    ln = ln if isinstance(ln, list) else [ln]; o = []
                    for part in ln:
                        # "plain *key* ~soft~" : *...* is the big coloured keyword
                        segs = re.findall(r"\*\*[^*]+\*\*|\*[^*]+\*|~[^~]+~|[^*~]+", part) if isinstance(part, str) else [part]
                        for sg in segs:
                            if isinstance(sg, dict): sty, c, tx = sg.get("s", "small"), sg.get("c"), sg["t"]
                            elif sg.startswith("**"): sty, c, tx = "huge", None, sg[2:-2]
                            elif sg.startswith("*"): sty, c, tx = "key", None, sg[1:-1]
                            elif sg.startswith("~"): sty, c, tx = "small", "soft", sg[1:-1]
                            else: sty, c, tx = "small", None, sg
                            for w in tx.split():
                                k = next((k for k in range(pos, min(pos + 14, len(W))) if W[k]["s"] < z and norm(W[k]["w"]) == norm(w) and norm(w)), None)
                                if k is not None and W[k]["s"] - a - t > (1.1 if sty == "small" else 2): k = None  # don't leave a half-empty frame waiting for a word
                                if k is not None: t = max(t, W[k]["s"] - a - .05); pos = k + 1
                                else: t = t + .11 if o or L2 else t
                                o.append({"t": w, "s": sty, "at": round(min(t, max(0, L - .35)), 3), **({"c": c} if c else {})})
                    L2.append(o)
                e["lines"] = L2; ws = [w for l in L2 for w in l]
                if ws and (late := min(.35, ws[-1]["at"] - (L - .75))) > 0:  # last word too close to the cut: bring the second half in a touch early
                    ws[-1]["at"] -= late
                    for k in range(len(ws) - 2, -1, -1): ws[k]["at"] = min(ws[k]["at"], ws[k + 1]["at"] - .06)
                    for w in ws: w["at"] = round(max(0, w["at"]), 3)
                ws = [w for l in L2 for w in l]; beats += [w["at"] for w in ws]
                if not ws: err.append(f"{tag}: no text")
                if len(ws) > 9: warn.append(f"{tag}: {len(ws)} words on screen; keep to 7 or fewer")
                if L > 0 and ws and L - ws[-1]["at"] < .3: warn.append(f"{tag}: last word gets only {L - ws[-1]['at']:.2f}s on screen")
                port = B["format"] == "9:16"; mx = {"small": .5, "key": .58, "huge": .58}
                for l in L2:
                    wd = sum({"small": 72, "key": 148, "huge": 230, "note": 66}.get(w["s"], 72) * e.get("size", 1) * (len(w["t"]) * mx.get(w["s"], .5) + .25) for w in l)
                    if wd > (1000 if B["format"] != "16:9" else 1800): warn.append(f"{tag}: line \"{' '.join(w['t'] for w in l)}\" is about {wd:.0f} wide; split it or lower size")
            if ty == "obj3d":
                if e.get("name") not in OBJ: err.append(f"{tag}: name must be one of {sorted(OBJ)}")
                if prev == e.get("name"): warn.append(f"{tag}: same object as the scene before")
            if ty == "icon": icons.add(e.get("name", ""))
            if ty == "level": e.setdefault("n", 1); s.setdefault("camera", "still"); s.setdefault("captions", False)
            if ty == "toon":
                e["at"] = 0; s.setdefault("camera", "still"); e["len"] = round(L, 3); pn, sn = toon_names()
                if e.get("set", "plain") not in sn: err.append(f"{tag}: set '{e.get('set')}' must be one of {sorted(sn)}")
                for q in e.get("props") or []:
                    if q.get("name") not in pn: err.append(f"{tag}: prop '{q.get('name')}' must be one of {sorted(pn)}, or draw it: name svg, src art/thing.svg")
                    if q.get("name") == "svg" and not (P / "public" / q.get("src", "?")).exists(): err.append(f"{tag}: public/{q.get('src')} does not exist")
                    if "cue" in q: q["at"] = when(q, 0, tag + " prop"); beats.append(q["at"])
                for g, c in enumerate(e.get("cast") or []):
                    who = c.get("who", "you"); base = (B.get("cast") or {}).get(who)
                    if base is None and who != "you": err.append(f"{tag}: '{who}' is not in the board's cast")
                    c = e["cast"][g] = {**(base or {}), **c, "who": who}
                    for h, q in enumerate(c.get("poses") or []): q["at"] = when(q, 0, f"{tag} {who} pose {h + 1}"); beats.append(q["at"])
                    for q in [c] + (c.get("poses") or []):
                        if q.get("pose", "stand") not in ACTS: err.append(f"{tag}: pose '{q['pose']}' must be one of {sorted(ACTS)}")
                        if q.get("mood", "calm") not in FEEL: err.append(f"{tag}: mood '{q['mood']}' must be one of {sorted(FEEL)}")
            if ty == "stick":
                if e.get("prop"): icons.add(e["prop"])
                for q in [e] + (e.get("poses") or []):
                    if q.get("pose", "stand") not in POSES: err.append(f"{tag}: pose '{q['pose']}' must be one of {sorted(POSES)}")
                    if q.get("mood", "calm") not in MOODS: err.append(f"{tag}: mood '{q['mood']}' must be one of {sorted(MOODS)}")
            if ty == "walk":
                if not e.get("src"): err.append(f"{tag}: needs src, a picture of the page in public/")
                elif (P / "public" / e["src"]).exists(): i2 = probe(P / "public" / e["src"]); e["ratio"] = round(i2["h"] / max(i2["w"], 1), 4)
                if not e.get("label"): warn.append(f"{tag}: add label \"Real page\" or \"Recreated screen\" so nobody is misled")
            if ty == "chat": icons |= {"square", "file"}
            if ty == "timeline" and not e.get("tracks"):
                q = P / e.get("data", "timeline.json")
                if q.exists(): e.update({k: v for k, v in load(q).items() if k not in e})
                else: err.append(f"{tag}: needs {q.name}; make it with: timeline \"<CapCut project>\" <folder>")
            if ty == "wall":
                if not e.get("srcs"): err.append(f"{tag}: needs srcs, a list of pictures in public/")
            for q in [*(e.get("srcs") or []), *[x["src"] for x in (e.get("swaps") or []) + ((e.get("items") or []) if ty == "chat" else []) if isinstance(x, dict) and x.get("src")]]:
                if not (P / "public" / q).exists(): err.append(f"{tag}: public/{q} does not exist")
            if ty == "cta": icons.update({"bell", "bell-ring", e.get("icon", "bell")})
            if ty in ("image", "footage", "phone", "browser", "walk") and e.get("src") and not re.match("https?:", e["src"]) and not (P / "public" / e["src"]).exists(): err.append(f"{tag}: public/{e['src']} does not exist")
            if ty == "footage" and e.get("src") and (P / "public" / e["src"]).exists() and probe(P / "public" / e["src"])["dur"] < e.get("from", 0) + (L - e["at"]) * e.get("rate", 1) - .1: warn.append(f"{tag}: recording is shorter than the scene; it will freeze or go black")
            if ty == "map" and s.get("spots") and not any(k.get("full") for k in s["spots"]): e.setdefault("behind", True)
            for k in (s.get("spots") or [])[:9]:
                if k.get("full") or k.get("off") or e.get("behind") or e.get("over") or ty in ("map", "orbit", "blob", "ghost", "burst", "arrow", "cursor", "scribble"): continue
                nx = min((q["at"] for q in s["spots"] if q["at"] > k["at"]), default=L)
                if e["at"] < nx and e.get("out", L) > k["at"] + .3 and (c := sp.covers(e, k, fmt)) > .1: warn.append(f"{tag}: covers about {c:.0%} of the speaker; move it, shrink it, or set over: true if you mean it"); break
            if "video" in B and any(k.get("full") and k["at"] < e.get("out", L) - .2 for k in s.get("spots") or []) and not e.get("behind") and not e.get("over") and ty not in ("map", "orbit", "blob", "burst", "arrow", "cursor", "scribble", "footage"):
                T9 = B["video"].get("track") or [[0, B["video"].get("faceX", .5), B["video"].get("faceY", .38), B["video"].get("faceH", .3)]]; q = min(T9, key=lambda q: abs(q[0] - a)); W9, H9 = sp.FRAME[fmt]
                if (c := sp.covers(e, {"x": (q[1] if B["video"]["w"] / B["video"]["h"] < W9 / H9 * 1.15 else .5) * W9, "y": q[2] * H9, "w": q[3] * H9 * .8, "h": q[3] * H9 * 1.15}, fmt)) > .06: warn.append(f"{tag}: covers {c:.0%} of the face; move it to the chest or the side")
            if B.get("captions") and fmt == "16:9" and ty not in ("toon", "level", "map", "orbit", "blob", "ghost", "burst", "arrow", "cursor", "scribble", "footage", "lowerthird") and not e.get("behind"):
                w9, h9 = sp.size(e); low = e.get("y", 50) / 100 * 1080 + h9 / 2
                if h9 and low > 1000: warn.append(f"{tag}: reaches into the caption strip (bottom {low:.0f} of 1080); move it up or shrink it")
            if B.get("captions") and fmt == "9:16" and sp.size(e)[1] and not e.get("behind"):
                y9 = e.get("y", 50) / 100 * 1920; h9 = sp.size(e)[1] / 2
                if y9 + h9 > 1445 and y9 - h9 < 1545: warn.append(f"{tag}: overlaps the captions (they sit at 75-80% of the height); move it up")
            if e.get("behind") and "video" not in B: e["behind"] = ty in ("ghost", "blob", "orbit", "map", "image")
            beats.append(e["at"]); txt = json.dumps({k: v for k, v in e.items() if k not in ("color", "src", "url")}, ensure_ascii=False)
            for bad in re.findall(r"#[0-9a-fA-F]{6}\b|-?\d+°|\blorem\b|\bundefined\b|\bplaceholder\b|\bTODO\b", " ".join(re.findall(r'"(?:t|text|label|title|sub|reply|name)": "([^"]*)"', txt))): err.append(f"{tag}: design note leaked into on-screen text: {bad}")
            snd = e.get("sfx", SFX_E.get(ty))
            if snd and snd != "none": sfx.append({"name": snd if isinstance(snd, str) else snd[0], "at": round(a + e["at"], 3), "volume": .24 if isinstance(snd, str) else snd[1]})
            if ty == "cta": sfx += [{"name": "click", "at": round(a + e["at"] + e.get("press", .9), 3), "volume": .4}, {"name": "ding", "at": round(a + e["at"] + e.get("press", .9) + .08, 3), "volume": .22}]
            if ty == "cursor": sfx += [{"name": "click", "at": round(a + (q["at"] if "at" in q else e["at"] + g * .8), 3), "volume": .4} for g, q in enumerate(e["path"]) if q.get("click")]
        prev = next((e.get("name") for e in E if e.get("type") == "obj3d"), None)
        if a < heavy and "video" in B and not s.get("spots") or a < heavy and "video" not in B:
            if L > 5.2: warn.append(f"{n}: {L:.1f}s in the intro; aim for 1.5-4.5s per scene")
            if len(E) < 2 and not any(e.get("type") in ("toon", "level", "step", "checklist", "compare", "flow") for e in E): warn.append(f"{n}: only {len(E)} element; intro scenes need type plus an object or demo")
            bs = sorted(beats) + [L]; g = max(y - x for x, y in zip(bs, bs[1:])) if len(bs) > 1 else L
            if g > 2: warn.append(f"{n}: nothing new happens for {g:.1f}s")
        sk = s.get("spots") or []; over = sk and all(k.get("full") for k in sk) and (not s.get("spotFrom") or s["spotFrom"].get("full"))
        if any(k["shape"] == "cutout" and not k.get("off") for k in sk) or over and any(e.get("behind") for e in E): s["matteSrc"] = f"matte_{n}.webm"
    looks = {s.get("look", B["look"]) + str(s.get("tint")) + str(s.get("invert")) + str(s.get("accent")) for s in S if s["start"] < heavy}
    if len(S) > 6 and len(looks) == 1 and not any(e.get("type") == "toon" for s in S for e in s["elements"]): warn.append("every intro scene has the same background; use invert or a tint on 1 in 3")
    for x in ["arrow-up", "plus", "check", "x", "sparkle", "sparkles", "user", "circle-dot"]: icons.add(x)
    sets = {}; B["icons"] = {}
    for x in sorted(icons - {""}):
        k = "simple-icons" if x.startswith("logo:") else "lucide"; q = x.split(":")[-1]
        if k not in sets: sets[k] = load(ENGINE / f"node_modules/@iconify-json/{k}/icons.json")
        d = sets[k]; al = d.get("aliases", {}).get(q); ic = d["icons"].get(q) or (al and d["icons"].get(al["parent"]))
        if not ic: err.append(f"icon '{x}' does not exist. Close matches: {', '.join(difflib.get_close_matches(q, d['icons'], 5, .5)) or 'none'}"); continue
        B["icons"][x] = {"body": ic["body"], "w": ic.get("width", d.get("width", 24)), "h": ic.get("height", d.get("height", 24))}
    if any(e.get("type") == "map" for s in S for e in s["elements"]):
        nm = {c["properties"]["name"] for c in load(ENGINE / "node_modules/world-atlas/countries-110m.json")["objects"]["countries"]["geometries"]}
        for s in S:
            for e in s["elements"]:
                for c in ([e["country"]] if isinstance(e.get("country"), str) else e.get("country") or []):
                    if c not in nm: err.append(f"{s['id']}: country '{c}' unknown. Close: {difflib.get_close_matches(c, nm, 3, .4)}")
    # thin the effects out so they never machine-gun; keep the loudest
    keep = []
    for x in sorted(B.get("sfx", []) + sfx, key=lambda x: -x.get("volume", .3)):
        if x["at"] < B["duration"] and all(abs(x["at"] - y["at"]) > (.16 if x["name"] != y["name"] else .4) for y in keep): keep.append(x)
    B["sfx"] = sorted(keep, key=lambda x: x["at"]) if B.get("soundEffects", True) else []
    if B.get("music") and not (P / "public" / B["music"]["src"]).exists(): err.append(f"music file public/{B['music']['src']} does not exist")
    save(P / "compiled.json", B); return B, err, warn

def check(a, quiet=False):
    P = Path(a.dir).resolve(); B, err, warn = compile_(P)
    if not quiet:
        for s in B["scenes"]: print(f"{s['id']:>5} {s['start']:6.2f}-{s['end']:6.2f}  {s.get('look', B['look'])}{'/' + s['tint'] if s.get('tint') else ''}{' inv' if s.get('invert') else ''}  {s.get('transition', 'blur'):7} " + ", ".join(e["type"] + (":" + str(e["name"]) if "name" in e else "") for e in s["elements"]))
    [print("WARN ", w) for w in warn]; [print("ERROR", e) for e in err]; print(f"{len(B['scenes'])} scenes, {B['duration']}s, {len(err)} errors, {len(warn)} warnings")
    if err: sys.exit(1)
    return P, B

def no_cutout(B, n, why):  # never let the speaker disappear: use a normal frame instead
    s = B["scenes"][n]; nx = B["scenes"][n + 1] if n + 1 < len(B["scenes"]) else {}; H9 = sp.FRAME[B["format"]][1]
    print(f"WARN  {s['id']}: {why}, so the speaker gets a rounded frame and graphics go in front"); s.pop("matteSrc", None); [e.pop("behind", 0) for e in s["elements"] if e.get("type") != "map"]
    for k in [*(s.get("spots") or []), nx.get("spotFrom") or {}]:
        if k.get("shape") == "cutout": big = k["h"] > H9 * .5; k.update(shape="rounded", r=56, w=k["w"] * .44, h=k["h"] * .741, y=H9 * .46 if big else k["y"] - 60)
def mattes(P, B):
    for n, s in enumerate(B["scenes"]):
        if not s.get("matteSrc"): continue
        key = f"{s['start']:.3f}-{s['end']:.3f}-{(P / 'public/speaker.mp4').stat().st_mtime}"; out = P / "public" / s["matteSrc"]; k = out.with_suffix(".key"); old = k.read_text(encoding="utf-8") if k.exists() else ""; nobody = "nobody could be cut out of the picture"
        if old == key + " nobody": no_cutout(B, n, nobody); continue
        if out.exists() and old == key: continue
        if sys.platform != "darwin" or not shutil.which("swiftc"): no_cutout(B, n, "cutting out needs a Mac with Xcode's command line tools"); continue
        b = HOME / "matte"
        if not b.exists() or b.stat().st_mtime < (SKILL / "scripts/matte.swift").stat().st_mtime: run(["swiftc", "-O", SKILL / "scripts/matte.swift", "-o", b])
        print(f"Cutting out the speaker for {s['id']}..."); T = P / "matte_tmp"; shutil.rmtree(T, ignore_errors=True); (T / "f").mkdir(parents=True); (T / "m").mkdir(); st = round(s["start"] * 30) / 30
        run(["ffmpeg", "-v", "error", "-ss", f"{st:.4f}", "-i", P / "public/speaker.mp4", "-t", f"{s['end'] - st + .1:.3f}", "-q:v", "2", T / "f/%05d.jpg"]); run([b, T / "f", T / "m"])
        ms = sorted((T / "m").glob("*.png")); tiny = b"".join(subprocess.run(["ffmpeg", "-v", "error", "-i", str(m), "-vf", "scale=32:18,format=gray", "-f", "rawvideo", "-"], capture_output=True).stdout for m in ms[::max(1, len(ms) // 6)])
        if len(ms) < len(list((T / "f").glob("*.jpg"))) or sum(x > 128 for x in tiny) < .04 * max(len(tiny), 1): k.write_text(key + " nobody", encoding="utf-8"); shutil.rmtree(T); no_cutout(B, n, nobody); continue
        run(["ffmpeg", "-v", "error", "-y", "-framerate", "30", "-i", T / "f/%05d.jpg", "-framerate", "30", "-i", T / "m/%05d.png", "-filter_complex", "[1:v]format=gray,gblur=1.2[m];[0:v][m]alphamerge,format=yuva420p", "-c:v", "libvpx-vp9", "-crf", "20", "-b:v", "0", "-auto-alt-ref", "0", "-row-mt", "1", "-cpu-used", "4", out]); k.write_text(key, encoding="utf-8"); shutil.rmtree(T)
    save(P / "compiled.json", B)

def styles(): return load(SKILL / "scripts/styles.json")
def pieces(P):
    pr = load(P / "project.json"); W = load(P / "words.json") if (P / "words.json").exists() else die("run listen first")
    return pr, W, probe(P / "public/voice.wav")["dur"] + .4
def suggest(a):
    P = Path(a.dir).resolve(); pr, W, D = pieces(P); R = director.suggest(W, D, pr["mode"], pr["format"], styles(), memory.load(HOME))
    for i, (sc, s, hit, rec) in enumerate(R[:a.top]): print(f"{i + 1}. {s['name']}  (--style {s['id']}, engine: {s['engine']})\n   {s['see']}\n   Why: {('the script talks about ' + ', '.join(hit)) if hit else 'fits this kind of recording'}{'; used in a recent video, so it ranks lower' if rec else ''}")
def plan(a):
    P = Path(a.dir).resolve(); pr, W, D = pieces(P); f = P / "storyboard.json"; prof = memory.load(HOME)
    if f.exists() and not a.again: die("storyboard.json exists. Add --again to plan afresh; the old one is kept as storyboard_old.json")
    st = next((s for s in styles() if s["id"] == a.style), None) if a.style else next(r[1] for r in director.suggest(W, D, pr["mode"], pr["format"], styles(), prof) if r[1]["engine"] == "storyboard")
    if not st: die("unknown style. Choose from: " + ", ".join(s["id"] for s in styles()))
    if st["engine"] != "storyboard": die(f"'{st['id']}' is drawn by the film engine: run  {st['engine']}  and follow references/{'silver' if 'silver' in st['engine'] else 'film'}.md")
    names = [c["properties"]["name"] for c in load(ENGINE / "node_modules/world-atlas/countries-110m.json")["objects"]["countries"]["geometries"]]
    B = director.plan(W, D, pr["mode"], pr["format"], st, prof, names, (sp.find_face(P, HOME, SKILL) or [None])[0] if pr["mode"] == "headshot" else None)
    if prof["about"].get("accent"): B["accent"] = prof["about"]["accent"]
    if (P / "public/music.wav").exists(): B["music"] = {"src": "music.wav", "volume": 1}
    if f.exists(): shutil.copy(f, P / "storyboard_old.json")
    save(f, B); save(P / "draft.json", B); S = B["scenes"]; print(f"{st['name']}: {len(S)} scenes -> {f}")
    for s in S: print(f"{s['id']}  {s['kind']:8} {s.get('speaker', '-'):20} {'+'.join(e['type'] for e in s['elements']) or 'face only':28} {s['says'][:70]}")
    if prof["rules"]: print("\nRules learned from earlier videos:"); [print(" -", r["rule"]) for r in prof["rules"]]
    print("\nThis is a first cut. Improve it scene by scene, then run check.")
def srt(a):
    P = Path(a.dir).resolve(); W = [w for w in load(P / "words.json") if w["w"]]; G = []
    for w in W:
        if not G or len(" ".join(q["w"] for q in G[-1])) > 38 or re.search(r"[.!?]$", G[-1][-1]["w"]) or w["s"] - G[-1][-1]["e"] > .6: G.append([w])
        else: G[-1].append(w)
    c = lambda t: f"{int(t // 3600):02d}:{int(t // 60 % 60):02d}:{int(t % 60):02d},{int(round(t % 1 * 1000)) % 1000:03d}"
    (P / "captions.srt").write_text("\n".join(f"{i + 1}\n{c(g[0]['s'])} --> {c(max(g[-1]['e'], g[0]['s'] + .3))}\n{' '.join(w['w'] for w in g)}\n" for i, g in enumerate(G)), encoding="utf-8"); print(P / "captions.srt", len(G), "lines")
CHROME = ["/Applications/Google Chrome.app/Contents/MacOS/Google Chrome", "C:/Program Files/Google/Chrome/Application/chrome.exe", "C:/Program Files (x86)/Google/Chrome/Application/chrome.exe"]
def capture(a):  # a public page, exactly as Chrome draws it
    c = next((x for x in CHROME if Path(x).exists()), None) or shutil.which("google-chrome") or shutil.which("chromium") or die("Google Chrome is needed for this")
    P = Path(a.dir).resolve(); o = P / "public" / (a.name + ".png"); t = P / "chrome_tmp"
    try: subprocess.run([c, "--headless=new", "--hide-scrollbars", "--disable-gpu", f"--user-data-dir={t}", "--force-device-scale-factor=2", f"--window-size=1440,{a.height}", "--virtual-time-budget=6000", f"--screenshot={o}", a.url], capture_output=True, timeout=60)
    except subprocess.TimeoutExpired: pass
    shutil.rmtree(t, ignore_errors=True)
    if not o.exists(): die("the page could not be captured")
    i = probe(o); print(f"{o}  {i['w']}x{i['h']}. Look at it before using it: check for cookie banners and private details.")
def voice(a):  # free local voice (Kokoro). Optional, about 340 MB once
    V = HOME / "voice"; py = V / ("Scripts/python.exe" if WIN else "bin/python"); base = "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/"
    if not py.exists():
        exe = next((x for x in ("python3.12", "python3.11", "python3.13", "python3.10", "python3", "python") if shutil.which(x) and subprocess.run([x, "-c", "import sys;sys.exit(not (3,10)<=sys.version_info[:2]<=(3,13))"]).returncode == 0), None)
        if exe: run([exe, "-m", "venv", V])
        elif shutil.which("uv"): run(["uv", "venv", "-q", "--seed", "--python", "3.12", V])
        else: die("the free voice needs Python 3.10 to 3.13")
        run([py, "-m", "pip", "install", "-q", "kokoro-onnx==0.6.1", "numpy"])
    for f in ("kokoro-v1.0.onnx", "voices-v1.0.bin"):
        if not (V / f).exists(): print("Downloading", f); t = V / (f + ".part"); urllib.request.urlretrieve(base + f, t); t.rename(V / f)
    out = Path(a.out).expanduser().resolve(); code = "import sys,wave,re,numpy as np\nfrom kokoro_onnx import Kokoro\nv,t,o,n,s=sys.argv[1:6]\nk=Kokoro(v+'/kokoro-v1.0.onnx',v+'/voices-v1.0.bin');X=[]\nfor l in re.split(r'(?<=[.!?])\\s+|\\n+',open(t,encoding='utf-8').read().strip()):\n  if not l.strip(): continue\n  x,r=k.create(l.strip(),voice=n,speed=float(s),lang='en-gb' if n[0]=='b' else 'en-us');g=np.flatnonzero(abs(x)>.01*abs(x).max());X+=[x[max(0,g[0]-240):g[-1]+900],np.zeros(int(.2*r))]\nx=np.concatenate(X)\nw=wave.open(o,'wb');w.setnchannels(1);w.setsampwidth(2);w.setframerate(r);w.writeframes((np.clip(x,-1,1)*32767).astype('<i2').tobytes());w.close()"
    run([py, "-c", code, V, Path(a.script).expanduser().resolve(), out, a.voice, a.speed]); print(out, f"{probe(out)['dur']:.1f}s")
def learn(a):
    if a.rule or a.about: memory.rule(HOME, a.rule, a.about); print("Saved.")
    if a.liked or a.disliked:
        if not a.dir: die("name the project the scenes belong to")
        P = Path(a.dir).resolve(); [print(x) for x in memory.judge(HOME, P, load(P / "storyboard.json"), a.liked, a.disliked)]
def profile(a):
    if a.forget:
        d = memory.load(HOME); n = len(d["rules"]); d["rules"] = [r for r in d["rules"] if a.forget.lower() not in r["rule"].lower()]; memory.save(HOME, d); return print(n - len(d["rules"]), "rule(s) removed")
    d = memory.load(HOME); print(memory.path(HOME)); print("About:", d["about"] or "nothing yet"); print("Rules:"); [print(" -", r["rule"]) for r in d["rules"]]; print("Layouts that score higher or lower:", {k: v for k, v in d["layouts"].items() if v} or "none yet"); print("Recent videos:", ", ".join(f"{v['date']} {v.get('style') or v['look']}" for v in d["videos"][-6:]) or "none yet")

def rem(cmd, P, out, *x): return run(["node", ENGINE / "node_modules/@remotion/cli/remotion-cli.js", cmd, "src/index.ts", "Main", out, f"--props={P / 'compiled.json'}", f"--public-dir={P / 'public'}", "--log=error", *x], cwd=ENGINE)
def sync():
    if not (ENGINE / "node_modules").exists(): die("run setup first")
    shutil.copytree(SKILL / "engine/src", ENGINE / "src", dirs_exist_ok=True)
def tile(fs, out, B):
    n = len(fs); c = 5 if B["format"] == "9:16" else 3; r = -(-n // c); w = 380 if c == 5 else 640; args = sum((["-i", f] for f in fs), []); fl = ";".join(f"[{i}:v]scale={w}:-2,pad=iw+8:ih+8:4:4:red[a{i}]" for i in range(n))
    if n == 1: shutil.copy(fs[0], out); return
    h = {"9:16": w * 16 // 9, "1:1": w}.get(B["format"], w * 9 // 16); h += h % 2; lay = "|".join(f"{(i % c) * (w + 8)}_{(i // c) * (h + 8)}" for i in range(n)); run(["ffmpeg", "-v", "error", "-y", *args, "-filter_complex", fl + ";" + "".join(f"[a{i}]" for i in range(n)) + f"xstack=inputs={n}:layout={lay}:fill=black", "-frames:v", "1", "-update", "1", out])

def stills(a):
    P, B = check(a, True); sync(); mattes(P, B); O = P / "stills"; O.mkdir(exist_ok=True); [f.unlink() for f in O.glob("*.png")]; pick = [s for s in B["scenes"] if not a.scenes or s["id"] in a.scenes.split(",")]; T = P / "still_tmp"; shutil.rmtree(T, ignore_errors=True)
    fr = [max(0, min(round((s["start"] + (s["end"] - s["start"]) * a.at) * 30), round(s["end"] * 30) - 9)) for s in pick]; js = "import {bundle} from '@remotion/bundler';import {selectComposition,renderStill} from '@remotion/renderer';import fs from 'fs';const [p,pub,out,fr]=process.argv.slice(2);const inputProps=JSON.parse(fs.readFileSync(p));const serveUrl=await bundle({entryPoint:'src/index.ts',publicDir:pub});const o={serveUrl,inputProps,chromiumOptions:{gl:'angle'}};const composition=await selectComposition({...o,id:'Main'});for(const x of fr.split(',')){const [n,f]=x.split('@');await renderStill({...o,composition,frame:+f,output:`${out}/${n}.png`,scale:0.6})}process.exit(0)"
    (ENGINE / "stills.mjs").write_text(js, encoding="utf-8"); run(["node", "stills.mjs", P / "compiled.json", P / "public", O, ",".join(f"{i + 1:03d}_{s['id']}@{f}" for i, (s, f) in enumerate(zip(pick, fr)))], cwd=ENGINE)
    fs = sorted(O.glob("*.png")); per = 15 if B["format"] == "9:16" else 12
    for k in range(0, len(fs), per): q = P / f"storyboard_{k // per + 1}.png"; tile(fs[k:k + per], q, B); print(q)

def render(a):
    P, B = check(a, True); sync(); mattes(P, B); out = P / (a.name + ".mp4"); raw = P / "raw.mp4"; x = ["--crf=17"] if not a.draft else ["--scale=0.5", "--crf=26"]
    if a.range: s, e = [float(t) for t in a.range.split("-")]; x.append(f"--frames={round(s * 30)}-{min(round(e * 30), round(B['duration'] * 30) - 1)}")
    rem("render", P, raw, *x)
    run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-c:v", "copy", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", "48000", "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", out]); raw.unlink(); i = probe(out); print(f"{out}  {i['w']}x{i['h']}  {i['dur']:.1f}s"); a.file = str(out); a.every = max(.5, i["dur"] / 40); sheet(a)
    if not a.draft and not a.range:
        n = memory.after_render(HOME, P, load(P / "storyboard.json") | {"duration": B["duration"]}, out.name); print(f"Learned from {n} layout change(s)." if n else "Logged in your profile.")

def sheet(a):
    f = Path(a.file); i = probe(f); port = i["h"] > i["w"]; o = f.with_name(f.stem + "_sheet.jpg"); n = max(1, round(i["dur"] / a.every)); c = 10 if port else 5
    run(["ffmpeg", "-v", "error", "-y", "-i", f, "-vf", f"fps=1/{a.every},scale={200 if port else 400}:-2,tile={c}x{-(-n // c)}:padding=4:color=red", "-frames:v", "1", "-update", "1", o]); print(o)
    bl = re.findall(r"black_start:([\d.]+) black_end:([\d.]+)", run(["ffmpeg", "-i", f, "-vf", "blackdetect=d=0.2:pix_th=0.02:pic_th=0.995", "-an", "-f", "null", "-"])); print("Black gaps:", bl or "none")

def music(a):  # original music, ducked under the voice
    P = Path(a.dir).resolve(); pub = P / "public"; D = probe(pub / "voice.wav")["dur"] + a.tail; raw = P / "music_raw.wav"
    run(["node", SKILL / "scripts/music.mjs", raw, f"{D:.2f}", a.mood, a.marks, str(a.seed)])
    run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-i", pub / "voice.wav", "-filter_complex", f"[0:a]loudnorm=I={a.level}:TP=-6:LRA=9,aresample=48000,equalizer=f=2200:t=q:w=0.8:g=-4[m];[1:a]aresample=48000,aformat=channel_layouts=stereo,apad=whole_dur={D:.2f},loudnorm=I=-16:TP=-2,aresample=48000[v];[m][v]sidechaincompress=threshold=0.03:ratio=3:attack=25:release=650:knee=6[o]", "-map", "[o]", "-ar", "48000", pub / "music.wav"]); raw.unlink()
    print(f"{pub / 'music.wav'}  {D:.1f}s\nAdd to the storyboard: \"music\": {{\"src\": \"music.wav\", \"volume\": 1}}")

def catalog(a): print("types:", ", ".join(sorted(TYPES)), "\nspeaker places:", ", ".join(sorted(sp.PLACES)), "\nspeaker shapes:", ", ".join(sp.SHAPES), "\nstick poses:", ", ".join(sorted(POSES)), "\nstyles:", ", ".join(x["id"] for x in styles()), "\nobjects:", ", ".join(sorted(OBJ)), "\ncartoon sets:", ", ".join(sorted(toon_names()[1])), "\ncartoon props:", ", ".join(sorted(toon_names()[0])), "\ncartoon poses:", ", ".join(sorted(ACTS)), "| moods:", ", ".join(sorted(FEEL)), "\nlooks:", ", ".join(sorted(LOOKS)), "| tints:", ", ".join(sorted(TINTS)), "\ntransitions:", ", ".join(sorted(TRANS)))

if __name__ == "__main__":
    for o in (sys.stdout, sys.stderr): o.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); s = ap.add_subparsers(dest="c", required=True)
    s.add_parser("setup").set_defaults(fn=setup); s.add_parser("catalog").set_defaults(fn=catalog)
    q = s.add_parser("new"); q.add_argument("media"); q.add_argument("dir"); q.add_argument("--format", choices=["16:9", "9:16", "1:1"]); q.set_defaults(fn=new)
    q = s.add_parser("listen"); q.add_argument("dir"); q.add_argument("--lang", default="en"); q.add_argument("--names", help="brand names to spell right"); q.set_defaults(fn=listen)
    q = s.add_parser("trim"); q.add_argument("dir"); q.add_argument("--gap", type=float, default=.45); q.add_argument("--apply", action="store_true"); q.set_defaults(fn=trim)
    q = s.add_parser("suggest", help="three styles that fit this recording"); q.add_argument("dir"); q.add_argument("--top", type=int, default=3); q.set_defaults(fn=suggest)
    q = s.add_parser("plan", help="write the first storyboard from the transcript"); q.add_argument("dir"); q.add_argument("--style"); q.add_argument("--again", action="store_true"); q.set_defaults(fn=plan)
    q = s.add_parser("srt"); q.add_argument("dir"); q.set_defaults(fn=srt)
    q = s.add_parser("capture", help="photograph a public web page"); q.add_argument("url"); q.add_argument("dir"); q.add_argument("--name", default="page"); q.add_argument("--height", type=int, default=2400); q.set_defaults(fn=capture)
    q = s.add_parser("voice", help="read a script aloud with a free local voice"); q.add_argument("script"); q.add_argument("out"); q.add_argument("--voice", default="am_michael"); q.add_argument("--speed", type=float, default=1.05); q.set_defaults(fn=voice)
    q = s.add_parser("learn", help="remember a preference"); q.add_argument("dir", nargs="?"); q.add_argument("--rule"); q.add_argument("--about", action="append", metavar="key=value"); q.add_argument("--liked", help="scene ids"); q.add_argument("--disliked", help="scene ids"); q.set_defaults(fn=learn)
    q = s.add_parser("profile"); q.add_argument("--forget", help="remove rules containing these words"); q.set_defaults(fn=profile)
    q = s.add_parser("check"); q.add_argument("dir"); q.set_defaults(fn=check)
    q = s.add_parser("stills"); q.add_argument("dir"); q.add_argument("--scenes"); q.add_argument("--at", type=float, default=.8); q.set_defaults(fn=stills)
    q = s.add_parser("render"); q.add_argument("dir"); q.add_argument("--name", default="final"); q.add_argument("--draft", action="store_true"); q.add_argument("--range"); q.set_defaults(fn=render)
    q = s.add_parser("music"); q.add_argument("dir"); q.add_argument("--mood", choices=["upbeat", "calm", "tense"], default="upbeat"); q.add_argument("--marks", default="", help="seconds where a new part starts, e.g. 0,69,148"); q.add_argument("--level", type=float, default=-25); q.add_argument("--seed", type=int, default=7); q.add_argument("--tail", type=float, default=1.2); q.set_defaults(fn=music)
    q = s.add_parser("sheet"); q.add_argument("file"); q.add_argument("--every", type=float, default=1); q.set_defaults(fn=sheet)
    a = ap.parse_args(); a.fn(a)
