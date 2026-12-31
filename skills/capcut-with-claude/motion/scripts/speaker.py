"""Where the talking head sits. Turns words such as "left circle" or "pip-tr hexagon" into pixels, and finds the face."""
import json, re, shutil, subprocess, sys
from pathlib import Path

PLACES = {"full", "left", "right", "center", "top", "bottom", "pip", "pip-tl", "pip-tr", "pip-bl", "pip-br", "none"}
SHAPES = {"rounded": (660, 800), "square": (700, 700), "circle": (720, 720), "arch": (620, 800), "hexagon": (800, 700), "diamond": (830, 830), "blob": (790, 750), "wide": (880, 500), "tall": (500, 800), "cutout": (1500, 1080)}
FRAME = {"16:9": (1920, 1080), "9:16": (1080, 1920), "1:1": (1080, 1080)}

def parse(spec):
    """"left circle 1.1", "pip-tr", "full" or {"at": "left", "shape": "circle", "size": 1.1, "tilt": -4, "x": 30, "y": 50, "frame": "none"}"""
    if isinstance(spec, dict): d = dict(spec)
    else:
        d = {}
        for w in str(spec).split():
            if w in PLACES: d["at"] = w
            elif w in SHAPES: d["shape"] = w
            elif re.fullmatch(r"\d*\.?\d+", w): d["size"] = float(w)
            else: raise ValueError(f"'{w}' is not a place {sorted(PLACES)} or a shape {sorted(SHAPES)}")
    d.setdefault("at", "left"); d["at"] = "pip-br" if d["at"] == "pip" else d["at"]
    d.setdefault("shape", "circle" if d["at"].startswith("pip") else "rounded")
    if d["at"] not in PLACES: raise ValueError(f"place '{d['at']}' must be one of {sorted(PLACES)}")
    if d["shape"] not in SHAPES: raise ValueError(f"shape '{d['shape']}' must be one of {sorted(SHAPES)}")
    return d

def spot(spec, fmt, last=None):
    d = parse(spec); W, H = FRAME[fmt]; at, sh = d["at"], d["shape"]
    if at == "full": return {"x": W / 2, "y": H / 2, "w": W, "h": H, "shape": "rounded", "r": 0, "full": True}
    if at == "none": return {**(last or {"x": W / 2, "y": H / 2, "shape": "circle", "r": 1}), "w": 2, "h": 2, "full": False, "off": True}
    w, h = SHAPES[sh]; k = d.get("size", 1)
    if fmt == "9:16" and sh in ("rounded", "tall", "wide"): w, h = 960, 720
    if fmt == "9:16": k *= min(960 / w, 720 / h) if not at.startswith("pip") else 1
    if fmt == "1:1": k *= .62
    if at.startswith("pip"): k *= .44 if fmt != "1:1" else .6
    if at == "center": k *= .84
    if sh == "cutout" and not at.startswith("pip"): k = d.get("size", 1) * (1 if fmt == "16:9" else .62)
    w, h = w * k, h * k; m = 64; low = 60
    if fmt == "9:16":
        at = {"left": "bottom", "right": "top"}.get(at, at); low = 420
        x, y = {"bottom": (W / 2, 1330), "top": (W / 2, 90 + h / 2), "center": (W / 2, H * .5)}.get(at, (0, 0))
    else: x, y = {"left": (m + w / 2, H * .46), "right": (W - m - w / 2, H * .46), "center": (W / 2, H * .52), "top": (W / 2, 40 + h / 2), "bottom": (W / 2, H - 130 - h / 2)}.get(at, (0, 0))
    if at.startswith("pip"): x = m + w / 2 if at[-1] == "l" else W - m - w / 2; y = m + h / 2 if at[-2] == "t" else H - low - h / 2
    if sh == "cutout": y = H - h / 2; x = {"left": .27, "right": .73}.get(at, x / W) * W if fmt != "9:16" else x
    if "x" in d: x = d["x"] / 100 * W
    if "y" in d: y = d["y"] / 100 * H
    return {"x": round(x, 1), "y": round(y, 1), "w": round(w, 1), "h": round(h, 1), "shape": sh, "r": min(56, w * .12), "tilt": d.get("tilt", 0), "frame": d.get("frame", "ring")}

def name(spec):
    d = parse(spec); return d["at"] if d["at"] in ("full", "none") else f"{d['at']} {d['shape']}"

def size(e, u=1):
    """Rough size of an element in pixels, for the overlap check"""
    t = e.get("type"); w = e.get("w"); n = len(e.get("items") or e.get("nodes") or []); k = e.get("size", 1)
    if t == "headline":
        ln = e.get("lines") or []; px = {"small": 72, "key": 148, "huge": 230, "note": 66}
        return max((sum(px.get(q["s"], 72) * k * (len(q["t"]) * (.5 if q["s"] == "small" else .56) + .25) for q in l) for l in ln), default=0), sum(max((px.get(q["s"], 72) for q in l), default=72) * k * 1.08 for l in ln)
    return {"obj3d": ((w or 700) * .72, (w or 700) * .72), "image": (w or 640, e.get("h") or (w or 640) * e.get("ratio", .6)), "icon": (w or 200, (w or 200) * 1.2), "prompt": (w or 1100, 380), "chat": (w or 1300, 480), "timeline": (w or 1640, 560), "wall": (w or 1660, 900), "receipt": (w or 720, 300 + n * 70), "browser": (w or 1240, e.get("h", 720)), "walk": (w or 1240, e.get("h", 720)),
        "phone": (w or 460, (w or 460) * 2.05), "terminal": (w or 1100, 420), "checklist": (760 * k, (n + 1) * 100 * k), "compare": (w or 1240, 460), "bars": (w or 900, 480), "line": (w or 1000, e.get("h", 560)), "price": (w or 1100, e.get("h", 620)), "chip": (len(e.get("text", "")) * 33 * k + 72, 90 * k),
        "counter": ((len(f"{e.get('to', 0):,}" if isinstance(e.get("to"), (int, float)) else "") + len(e.get("prefix", "")) + len(e.get("suffix", ""))) * 112 * k, 280 * k), "flow": ((n * (e.get("nodeW", 250) + e.get("gap", 70))) if not e.get("vertical") else 420, 260 if not e.get("vertical") else n * 200), "progress": (w or 900, 160),
        "step": (1400, 480), "cta": (520, 130), "lowerthird": (560, 130), "stick": (e.get("h", 620) * .5, e.get("h", 620))}.get(t, (0, 0))

def covers(e, box, fmt):
    """How much of the speaker an element hides, 0 to 1"""
    W, H = FRAME[fmt]; w, h = size(e); x, y = e.get("x", 50) / 100 * W, e.get("y", 50) / 100 * H
    if e.get("type") == "headline" and e.get("align") == "left": x += w / 2
    if box.get("shape") == "cutout": box = {**box, "w": box["w"] * .5}
    ox = min(x + w / 2, box["x"] + box["w"] / 2) - max(x - w / 2, box["x"] - box["w"] / 2); oy = min(y + h / 2, box["y"] + box["h"] / 2) - max(y - h / 2, box["y"] - box["h"] / 2)
    return max(0, ox) * max(0, oy) / (box["w"] * box["h"]) if ox > 24 and oy > 24 else 0

def find_face(P, home, skill):
    """faces.json: [[second, x, y, height], ...], smoothed so the crop never jitters. [] when the face can't be found here."""
    v = P / "public/speaker.mp4"; out = P / "faces.json"
    if out.exists() and out.stat().st_mtime > v.stat().st_mtime: return json.loads(out.read_text())
    T = []
    if sys.platform == "darwin" and shutil.which("swiftc"):
        b = home / "face"; s = skill / "scripts/face.swift"
        if not b.exists() or b.stat().st_mtime < s.stat().st_mtime: home.mkdir(parents=True, exist_ok=True); subprocess.run(["swiftc", "-O", str(s), "-o", str(b)], check=True, capture_output=True)
        t = P / "face_tmp"; shutil.rmtree(t, ignore_errors=True); t.mkdir(); subprocess.run(["ffmpeg", "-v", "error", "-i", str(v), "-vf", "fps=1,scale=960:-2", "-q:v", "3", str(t / "%05d.jpg")], check=True)
        for l in subprocess.run([str(b), str(t)], capture_output=True, text=True).stdout.splitlines():
            q = l.split()
            if q[1] != "none": T.append([int(q[0][:5]) - .5, *map(float, q[1:4])])
        shutil.rmtree(t)
    S = []
    for i, k in enumerate(T):
        n = T[max(0, i - 3):i + 4]; S.append([k[0]] + [round(sorted(x[j] for x in n)[len(n) // 2], 4) for j in (1, 2, 3)])
    out.write_text(json.dumps(S)); return S
