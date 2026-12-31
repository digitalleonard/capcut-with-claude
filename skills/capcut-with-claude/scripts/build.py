"""edit.json -> CapCut tracks. Every picture, title and sound stays a separate clip with its own keyframes."""
import json, math, re, shutil, subprocess, sys
from bisect import bisect_right
from pathlib import Path
import draft as D

SKILL = Path(__file__).resolve().parent.parent
FONTS = {"bold": SKILL / "fonts/Inter-ExtraBold.otf", "black": SKILL / "fonts/Inter-Black.otf"}
PHOTO = {".png", ".jpg", ".jpeg", ".webp", ".heic", ".bmp"}; FONT_K = 8.92 / 1920   # one step of CapCut's font size, as a share of the frame's width; measured from exports
INS = {"none", "fade", "pop", "zoom", "rise", "drop", "left", "right", "spin", "swing", "whip-left", "whip-right"}
MOVES = {"none", "push", "pull", "pan-left", "pan-right", "pan-up", "pan-down", "float", "sway", "tilt"}
CUTS = {"cut", "dissolve", "slide-left", "slide-right", "slide-up", "slide-down", "whip", "zoom", "black"}
CAPS = {"clean", "box", "highlight", "big", "word"}
NUM = dict(zip("one two three four five six seven eight nine ten".split(), "1 2 3 4 5 6 7 8 9 10".split()))
def norm(s): x = re.sub(r"[^\w$%]", "", s.lower().replace("’", "").replace("'", "")); return NUM.get(x, x)
def probe(f):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", str(f)], capture_output=True, text=True, encoding="utf-8", errors="replace"); d = json.loads(r.stdout or "{}")
    if not d.get("streams"): D.die(f"can't read {f}")
    v = next((s for s in d["streams"] if s["codec_type"] == "video" and not s.get("disposition", {}).get("attached_pic")), None); w = h = 0
    if v:
        w, h = v["width"], v["height"]
        if any(abs(int(x.get("rotation", 0))) in (90, 270) for x in v.get("side_data_list", [])): w, h = h, w
    return {"dur": float(d["format"].get("duration") or 0), "video": bool(v), "sound": any(s["codec_type"] == "audio" for s in d["streams"]), "w": w, "h": h, "photo": Path(f).suffix.lower() in PHOTO}

class Words:
    def __init__(self, W): self.W = W; self.n = [norm(w["w"]) for w in W]
    def at(self, cue, after=0):
        """When a phrase is spoken. "word #2" means the second time."""
        m = re.search(r"\s#(\d+)$", cue); k = int(m[1]) if m else 1; q = [norm(x) for x in (cue[:m.start()] if m else cue).split() if norm(x)]
        for i in range(len(self.n) - len(q) + 1):
            if q and self.n[i:i + len(q)] == q and self.W[i]["s"] >= after - .02:
                k -= 1
                if k == 0: return self.W[i]["s"], self.W[i + len(q) - 1]["e"]

out3 = lambda t: 1 - (1 - t) ** 3
def back(t): c = 1.7; return 1 + (c + 1) * (t - 1) ** 3 + c * (t - 1) ** 2
def entrance(kind, t):
    """t 0..1 -> offsets while arriving: dx, dy (half-frames), scale, rotation, opacity"""
    e = out3(t); r = 1 - e
    return {"none": (0, 0, 1, 0, 1), "fade": (0, 0, 1, 0, t), "pop": (0, 0, max(.01, back(t)), 0, min(1, t * 4)), "zoom": (0, 0, 1 + .35 * r, 0, 1), "rise": (0, -.22 * r, 1, 0, min(1, t * 1.6)), "drop": (0, .22 * r, 1, 0, min(1, t * 1.6)),
            "left": (-2.2 * r, 0, 1, 0, 1), "right": (2.2 * r, 0, 1, 0, 1), "spin": (0, 0, max(.01, e), -120 * r, min(1, t * 3)), "swing": (0, .12 * r, 1, 14 * math.sin(t * 9) * r, min(1, t * 3)), "whip-left": (-2.4 * r, 0, 1 + .1 * r, -4 * r, 1), "whip-right": (2.4 * r, 0, 1 + .1 * r, 4 * r, 1)}[kind]
def moving(kind, t, sec, amt):
    e = t
    return {"none": (0, 0, 1, 0), "push": (0, 0, 1 + .10 * amt * e, 0), "pull": (0, 0, 1 + .10 * amt * (1 - e), 0), "pan-left": (.09 * amt * (1 - 2 * e), 0, 1 + .1 * amt, 0), "pan-right": (-.09 * amt * (1 - 2 * e), 0, 1 + .1 * amt, 0), "pan-up": (0, -.09 * amt * (1 - 2 * e), 1 + .1 * amt, 0), "pan-down": (0, .09 * amt * (1 - 2 * e), 1 + .1 * amt, 0),
            "float": (0, .018 * amt * math.sin(sec * 1.9), 1, 0), "sway": (0, 0, 1, 1.6 * amt * math.sin(sec * 1.5)), "tilt": (0, 0, 1 + .06 * amt * e, amt * (2 * e - 1))}[kind]
def lerp(q, t):
    if t <= q[0][0]: return q[0][1]
    for (a, x), (b, y) in zip(q, q[1:]):
        if t <= b: k = (t - a) / max(b - a, 1e-6); k = k * k * (3 - 2 * k); return x + (y - x) * k
    return q[-1][1]
def thin(q, eps):
    """Drop keyframes that sit on the straight line between their neighbours"""
    if max(v for _, v in q) - min(v for _, v in q) < eps: return []
    o = [q[0]]
    for i in range(1, len(q) - 1):
        (a, x), (t, v), (b, y) = o[-1], q[i], q[i + 1]
        if abs(x + (y - x) * (t - a) / max(b - a, 1e-6) - v) > eps: o.append(q[i])
    return o + [q[-1]]

class Edit:
    def __init__(self, spec, work, d, into=False, keep=(), taste=None):
        self.keep = {str(x) for x in keep}; self.taste = {**{"text": 1, "caption": 1, "captionY": 0, "move": 1, "music": 1, "sfx": 1}, **(taste or {})}; self.sounds = None
        self.s, self.P, self.d, self.M, self.into = spec, Path(work), d, d["materials"], into; c = d["canvas_config"]; self.W, self.H = c["width"], c["height"]; self.fps = d["fps"] or 30; self.err, self.warn = [], []; self.info = {}; self.mats = {}
        f = self.P / "words.json"; self.words = Words(json.loads(f.read_text(encoding="utf-8")) if f.exists() else []); self.lanes = {}; self.items = []; self.media = None
    def path(self, p):
        q = Path(str(p)).expanduser(); q = q if q.is_absolute() else self.P / q
        if not q.exists() and (SKILL / str(p)).exists(): q = SKILL / str(p)
        return q
    def probe(self, p):
        if p not in self.info: self.info[p] = probe(p)
        return self.info[p]
    def when(self, c, tag, key="at", cue="cue", dflt=None, after=0, end=False):
        if cue in c:
            t = self.words.at(str(c[cue]), after)
            if t is None: self.err.append(f"{tag}: \"{c[cue]}\" is not in the transcript{f' after {after:.1f}s' if after else ''}"); return dflt or 0
            return max(0, t[1] if end else t[0] - .06) + c.get("offset", 0) * (not end)
        return c.get(key, dflt)
    def span(self, c, tag, prev=0, total=None):
        a = self.when(c, tag, dflt=prev); z = None
        if "untilCue" in c: z = self.when(c, tag, "until", "untilCue", after=a, end=True)
        elif "until" in c: z = c["until"]
        elif "for" in c: z = a + c["for"]
        return a, z
    # one visible clip -> transform + keyframes
    def pose(self, c, base, dur, tag):
        """base: x, y, s, r, a. Returns the values CapCut stores, with keyframes in microseconds"""
        i, o, m = c.get("in", "none"), c.get("out", "none"), c.get("move", "none"); amt = c.get("amount", 1) * self.taste["move"]
        for v, ok, n in ((i, INS, "in"), (o, INS, "out"), (m, MOVES, "move")):
            if v not in ok: self.err.append(f"{tag}: {n} '{v}' must be one of {sorted(ok)}"); return base, {}
        di = 0 if i == "none" else min(c.get("inTime", .5 if i != "fade" else .3), dur * .45); do = 0 if o == "none" else min(c.get("outTime", .3), dur * .45); T = {0., dur}
        if di: T |= {di * k / 8 for k in range(9)}
        if do: T |= {dur - do * k / 6 for k in range(7)}
        if m in ("float", "sway"): T |= {k * .25 for k in range(int(dur / .25) + 1)}
        K = {"x": [], "y": [], "scale": [], "rotate": [], "opacity": []}
        for k in c.get("keys", []):
            t = k["at"] if "at" in k else None
            if "cue" in k: t = (self.when(k, tag + " key", after=c["_a"]) or 0) - c["_a"]
            if t is None or not -.01 <= t <= dur + .5: self.err.append(f"{tag}: a key falls outside the clip"); continue
            t = max(0, min(t, dur)); g = k.get("glide", .5)
            for p in K:
                if p in k:
                    b0 = {"x": c.get("x", 50), "y": c.get("y", 50), "scale": 1, "rotate": 0, "opacity": 1}[p]; v0 = K[p][-1][1] if K[p] else b0
                    if t > 0: K[p].append((max(K[p][-1][0] + .001 if K[p] else 0, t), v0))
                    K[p].append((min(dur, t + (g if t > 0 else 0)), k[p])); T |= {min(dur, t + g * q / 6) for q in range(7)}
        for p in c.get("punch", []):  # quick push in on a word
            q = {"at": p} if isinstance(p, (int, float)) else p if isinstance(p, dict) else {"cue": p}; t = q["at"] if "at" in q else (self.when(q, tag + " punch", after=c["_a"]) or 0) - c["_a"]; z = q.get("z", 1.15)
            v0 = K["scale"][-1][1] if K["scale"] else 1; hold = q.get("for", 1.2); K["scale"] += [(t, v0), (min(dur, t + .18), v0 * z), (min(dur, t + .18 + hold), v0 * z), (min(dur, t + .5 + hold), v0)]; T |= {min(dur, t + x) for x in (0, .06, .12, .18, .18 + hold, .34 + hold, .5 + hold)}
        Q = {k: [] for k in "xysra"}
        for t in sorted({round(t * self.fps) / self.fps for t in T if t >= 0}):
            t = min(t, dur); x = lerp(K["x"], t) if K["x"] else c.get("x", 50); y = lerp(K["y"], t) if K["y"] else c.get("y", 50)
            v = [x / 50 - 1, 1 - y / 50, base["s"] * (lerp(K["scale"], t) if K["scale"] else 1), base["r"] + (lerp(K["rotate"], t) if K["rotate"] else 0), base["a"] * (lerp(K["opacity"], t) if K["opacity"] else 1)]
            dx, dy, s, r = moving(m, t / max(dur, .01), t, amt); v[0] += dx; v[1] += dy; v[2] *= s; v[3] += r
            for q, on in ((entrance(i, min(1, t / di)) if di else None, di), (entrance(o, min(1, (dur - t) / do)) if do else None, do)):
                if on: v[0] += q[0]; v[1] += q[1]; v[2] *= q[2]; v[3] += q[3]; v[4] *= q[4]
            for k, z in zip("xysra", v): Q[k].append((D.us(t, self.fps), z))
        first = {k: q[0][1] for k, q in Q.items()}; keys = {k: thin(q, e) for (k, q), e in zip(Q.items(), (.0015, .0015, .0015, .12, .01))}
        return first, keys
    def lane(self, kind, layer, a, z):
        """First track of this layer with room between a and z"""
        n = 0
        while True:
            q = self.lanes.setdefault((kind, layer, n), [])
            if all(z <= s["target_timerange"]["start"] or a >= s["target_timerange"]["start"] + s["target_timerange"]["duration"] for s in q): return q, n
            n += 1
    def stage(self, p):
        """Keep a copy inside the project so it never goes missing. On a Mac this is a clone that takes no extra space."""
        if self.media is None or str(p) in self.keep: return p       # already in this project's own media list
        self.media.mkdir(parents=True, exist_ok=True); o = self.media / p.name; k = 2
        while o.exists() and (o.stat().st_size != p.stat().st_size or o.stat().st_mtime_ns != p.stat().st_mtime_ns): o = self.media / f"{p.stem}_{k}{p.suffix}"; k += 1
        if not o.exists():
            if sys.platform != "darwin" or subprocess.run(["cp", "-cp", str(p), str(o)], capture_output=True).returncode: shutil.copy2(p, o)
        return o
    def material(self, p, kind):
        if (p, kind) in self.mats: return self.mats[p, kind]
        i = self.probe(p); q = self.stage(p); m = D.audio_material(q, i["dur"], "") if kind == "audio" else D.video_material(q, i["w"], i["h"], i["dur"], i["photo"], i["sound"])
        self.M["audios" if kind == "audio" else "videos"].append(m); self.mats[p, kind] = m["id"]; return m["id"]

    def pictures(self, total):
        C = [dict(c) for c in self.s.get("clips", [])]; prev = {}; F = 1 / self.fps
        for n, c in enumerate(C):
            tag = c["_t"] = f"clip {n + 1} ({Path(str(c.get('src', '?'))).name})"; L = c.setdefault("layer", 0); c["_a"], c["_z"] = self.span(c, tag, prev.get(L, 0)); p = c["_p"] = self.path(c.get("src", "?"))
            if not p.exists(): self.err.append(f"{tag}: file not found"); c["_bad"] = 1; continue
            i = c["_i"] = self.probe(p)
            if not i["video"]: self.err.append(f"{tag}: not a picture or video"); c["_bad"] = 1; continue
            if c["_z"] is None and not i["photo"]: c["_z"] = c["_a"] + (i["dur"] - c.get("from", 0)) / c.get("speed", 1)
            prev[L] = c["_z"] if c["_z"] is not None else c["_a"]
        C = [c for c in C if "_bad" not in c]
        for c in C:
            if c["_z"] is None:   # a picture lasts until the next one on its layer
                c["_z"] = min((k["_a"] for k in C if k["layer"] == c["layer"] and k["_a"] > c["_a"]), default=total or c["_a"] + 4)
            if c["_z"] - c["_a"] < 2 * F: self.err.append(f"{c['_t']}: starts at {c['_a']:.2f}s and ends at {c['_z']:.2f}s")
        base = sorted([c for c in C if c["layer"] == 0], key=lambda c: c["_a"])
        for a, b in zip(base, base[1:]):
            t = b.get("transition", "cut"); T = b.get("transitionTime", .24 if t == "whip" else .5); t = "slide-left" if t == "whip" else t
            if t.startswith("native:"): b["_native"] = t[7:]; continue
            if t not in CUTS: self.err.append(f"{b['_t']}: transition '{t}' must be one of {sorted(CUTS)} or native:<name>"); continue
            if t == "cut" or abs(b["_a"] - a["_z"]) > .1: continue
            if t in ("dissolve", "slide-left", "slide-right", "slide-up", "slide-down"):
                room = 99 if a["_i"]["photo"] else (a["_i"]["dur"] - a.get("from", 0)) / a.get("speed", 1) - (a["_z"] - a["_a"]); T = min(T, max(0, room))
                if T < .1: T = b.get("transitionTime", .35); a["_out"] = ("fade", T / 2); b["_in"] = ("fade", T / 2); self.warn.append(f"{b['_t']}: the clip before has no spare footage for '{t}', so it dips through black"); continue
                a["_z"] += T; a["_lap"] = T; b["_over"] = (t, T)
            elif t == "black": a["_out"] = ("fade", T / 2); b["_in"] = ("fade", T / 2)
            else: a["_out"] = ("zoom", .16); b["_in"] = ("zoom", .35)
        up = {}; lift = 0
        for c in base: lift = 1 - lift if "_over" in c else lift; up[id(c)] = lift
        for c in C:
            i = c["_i"]; a, z = D.us(c["_a"], self.fps), D.us(c["_z"], self.fps); dur = (z - a) / 1e6; sp = c.get("speed", 1); fit = c.get("fit", "cover" if c["layer"] == 0 else "contain")
            if not i["photo"]:
                left = (i["dur"] - c.get("from", 0)) / sp
                if left < dur - .05: self.warn.append(f"{c['_t']}: only {left:.1f}s of footage for {dur:.1f}s; shortened"); z = a + D.us(left, self.fps); dur = (z - a) / 1e6
                if dur <= 0: self.err.append(f"{c['_t']}: 'from' is past the end of the footage"); continue
            in_w = min(self.W, self.H * i["w"] / i["h"]); in_h = in_w * i["h"] / i["w"]   # size at scale 1
            s = c["w"] / 100 * self.W / in_w if "w" in c else c["h"] / 100 * self.H / in_h if "h" in c else max(self.W / in_w, self.H / in_h) if fit == "cover" else 1
            for k, v in (("in", c.get("_in")), ("out", c.get("_out"))):
                if v: c[k], c[k + "Time"] = v
            for k in ("in", "out"):
                if c["layer"] == 0 and k not in c: c[k] = "none"
            first, keys = self.pose(c, {"s": s * c.get("scale", 1), "r": c.get("rotate", 0), "a": c.get("opacity", 1)}, dur, c["_t"])
            self.lap(c, base, up, first, keys, dur)
            self.items.append({"tag": c["_t"], "a": a / 1e6, "z": z / 1e6, "layer": c["layer"], "p": c["_p"], "i": i, "first": first, "keys": keys, "from": c.get("from", 0), "speed": sp, "in_w": in_w, "in_h": in_h, "up": up.get(id(c), 0), "c": c})
            if "at" in c and c["layer"] and "in" not in c: self.warn.append(f"{c['_t']}: no entrance; add in: pop, rise, left...")
            if c.get("volume", 0 if c["layer"] or self.s.get("audio") else 1) and i["sound"]: vol = c.get("volume", 1)
            else: vol = 0
            mat = self.material(c["_p"], "video"); refs = D.helpers(self.M, "video"); self.M["speeds"][-1]["speed"] = float(sp)
            q, n = self.lane("video", (c["layer"], up.get(id(c), 0)), a, z); src = round(c.get("from", 0) * 1e6)
            q.append(D.segment(mat, refs, a, z - a, src, round((z - a) * sp), sp, vol, first["x"], first["y"], first["s"], first["r"], first["a"], keys))
            if "_native" in c: self.native(c, base)
            c["_seg"] = q[-1]
    def lap(self, c, base, up, first, keys, dur):
        """Overlapping cuts: the upper clip fades or slides, whichever of the two it is"""
        fr = lambda t: D.us(t, self.fps)
        def put(k, q): keys[k] = q + [x for x in keys.get(k, []) if x[0] > q[-1][0]]; first[k] = q[0][1]
        def tail(k, q): keys[k] = [x for x in keys.get(k, []) if x[0] < q[0][0]] + q; first[k] = keys[k][0][1]
        ease = [k / 6 for k in range(7)]
        if "_over" in c:
            t, T = c["_over"]
            if t == "dissolve":
                if up[id(c)]: put("a", [(0, 0), (fr(T), 1)])
            else:
                k, sg = {"slide-left": ("x", 1), "slide-right": ("x", -1), "slide-up": ("y", -1), "slide-down": ("y", 1)}[t]; put(k, [(fr(T * e), first[k] + 2 * sg * (1 - out3(e))) for e in ease])
        if "_lap" in c:
            nx = base[base.index(c) + 1]; t, T = nx["_over"]
            if t == "dissolve":
                if up[id(c)]: tail("a", [(fr(dur - T), 1), (fr(dur), 0)])
            else:
                k, sg = {"slide-left": ("x", -1), "slide-right": ("x", 1), "slide-up": ("y", 1), "slide-down": ("y", -1)}[t]; b0 = (keys.get(k) or [(0, first[k])])[-1][1]; tail(k, [(fr(dur - T + T * e), b0 + 2 * sg * out3(e)) for e in ease])
    def native(self, c, base):
        """One of CapCut's own transitions, if this computer has already downloaded it"""
        n = c["_native"]; lib = library(); t = lib.get(n.lower()); p = base[base.index(c) - 1]
        if not t: return self.err.append(f"{c['_t']}: CapCut transition '{n}' has not been used on this computer. Available: {', '.join(x['name'] for x in lib.values()) or 'none'}")
        m = {**t, "id": D.uid(), "duration": D.us(c.get("transitionTime", t["duration"] / 1e6), self.fps)}; self.M["transitions"].append(m); p["_seg"]["extra_material_refs"].append(m["id"])

    def titles(self, total):
        for n, c in enumerate(self.s.get("text", [])):
            c = dict(c); tag = f"text {n + 1} (\"{str(c.get('text', ''))[:24]}\")"; a, z = self.span(c, tag); z = z if z is not None else min(a + 3, total or a + 3); c["_a"] = a
            if not c.get("text"): self.err.append(f"{tag}: no text"); continue
            if z - a < .1: self.err.append(f"{tag}: starts at {a:.2f}s and ends at {z:.2f}s"); continue
            self.words_on(c, a, z, tag, 60 + c.get("layer", 0))
    def words_on(self, c, a, z, tag, layer, caption=False, parts=None):
        u = min(self.W, self.H) / 1080; px = c.get("size", 90) * (1 if caption else self.taste["text"]); f = c.get("font", "bold"); f = FONTS.get(f) or self.path(f)
        if not Path(f).exists(): return self.err.append(f"{tag}: font not found: {f}")
        T = c["text"]
        if parts is None and "*" in T:   # *word* takes the accent colour
            o, parts, on = "", [], None
            for ch in T:
                if ch == "*":
                    if on is None: on = len(o)
                    else: parts.append((on, len(o), c.get("accent", self.s.get("accent", "#FFD400")))); on = None
                else: o += ch
            T = o
        wide = max(len(l) for l in T.split("\n")) * px * .6 * u
        if wide > self.W * .96 and not caption: self.warn.append(f"{tag}: a line is about {wide / self.W:.0%} of the frame width; break it with a new line or make it smaller")
        A, Z = D.us(a, self.fps), D.us(z, self.fps); st = c.get("stroke"); st = (st, .08) if isinstance(st, str) else st; bx = c.get("box"); bx = (bx, 1.0) if isinstance(bx, str) else bx
        m = D.text_material(T, round(px * u / (FONT_K * self.W), 2), self.stage(Path(f)), c.get("color", "#FFFFFF"), parts, st, bx, c.get("align", "center"), c.get("shadow", False), caption); self.M["texts"].append(m)
        first, keys = self.pose(c, {"s": 1, "r": c.get("rotate", 0), "a": 1}, (Z - A) / 1e6, tag); q, _ = self.lane("text", layer, A, Z)
        q.append(D.segment(m["id"], D.helpers(self.M, "text"), A, Z - A, x=first["x"], y=first["y"], s=first["s"], r=first["r"], a=first["a"], keys=keys, kind="text"))
        self.items.append({"tag": tag, "a": a, "z": z, "layer": layer, "text": T, "px": px * u, "first": first, "keys": keys, "c": c, "caption": caption})
    def captions(self):
        c = self.s.get("captions")
        if not c: return
        c = {"style": c} if isinstance(c, str) else {} if c is True else dict(c); st = c.get("style", "highlight"); port = self.H > self.W; thin = self.H >= self.W; W = self.words.W
        if st not in CAPS: return self.err.append(f"captions: style '{st}' must be one of {sorted(CAPS)}")
        if not W: return self.err.append("captions: run listen first, there is no transcript")
        most = c.get("words", 1 if st == "word" else 3 if st == "big" else 4 if thin else 6); G = []; lim = 15 if st == "big" else 20 if thin else 34
        for w in W:
            if not w["w"]: continue
            if not G or len(G[-1]) >= most or len(" ".join(x["w"] for x in G[-1])) + len(w["w"]) > lim or re.search(r"[.!?,;:]$", G[-1][-1]["w"]) or w["s"] - G[-1][-1]["e"] > .5: G.append([w])
            else: G[-1].append(w)
        look = {"y": 74 if port else 90, "size": {"clean": 56, "box": 52, "highlight": 60, "big": 84 if thin else 96, "word": 120}[st] * (1.12 if port and st != "big" else 1), "font": "black" if st in ("big", "word") else "bold", **c}; hide = [(self.span(x, "captions hide")) for x in c.get("hide", [])]; acc = c.get("accent", self.s.get("accent", "#FFD400"))
        if st == "box": look.setdefault("box", ["#0B0B0F", .78])
        else: look.setdefault("stroke", ["#000000", .09])
        up = c.get("upper", st in ("big", "word")); want = look["size"] = look["size"] * self.taste["caption"]; look["y"] = max(8, min(94, look["y"] + self.taste["captionY"]))
        for k, g in enumerate(G):
            a = max(0, g[0]["s"] - .04); nx = G[k + 1][0]["s"] - .04 if k + 1 < len(G) else 1e9; z = min(nx, g[-1]["e"] + .45)
            if any(p < z and (q or 1e9) > a for p, q in hide): continue
            t = [x["w"].upper() if up else x["w"] for x in g]; T = " ".join(t); room = .84 * self.W / (min(self.W, self.H) / 1080); look["size"] = min(want, room / ((len(T) + .5 * len(re.findall("[WMwm]", T))) * (.72 if up else .6)))   # a long word or line gets smaller, never wider than the frame
            if st in ("clean", "box", "word"): self.words_on({**look, "text": T, "in": "pop" if st == "word" else "none", "inTime": .16, "_a": a}, a, max(z, a + .08), "caption", 90, True, []); continue
            pos = 0
            for j, w in enumerate(g):   # the spoken word takes the accent colour
                s = a if j == 0 else w["s"] - .03; e = g[j + 1]["s"] - .03 if j + 1 < len(g) else z; n = len(t[j].encode("utf-16-le")) // 2
                if e - s >= 1.5 / self.fps: self.words_on({**look, "text": T, "in": "pop" if j == 0 and st == "big" else "none", "inTime": .16, "_a": s}, s, e, "caption", 90, True, [(pos, pos + n, acc)])
                pos += n + 1

    def own_sound(self, name):
        """A name from the folder the person told us about with `sounds <folder>`"""
        if self.sounds is None: f = self.taste.get("folder"); self.sounds = [x for x in Path(f).rglob("*") if x.is_file()] if f and Path(f).is_dir() else []
        n = name.replace("\\", "/").lower(); return next((x for x in self.sounds if x.as_posix().lower().endswith("/" + n) or x.stem.lower() == n), None)
    def sound(self, total):
        speech = []; 
        for w in self.words.W:
            if speech and w["s"] - speech[-1][1] < .7: speech[-1][1] = w["e"]
            else: speech.append([w["s"], w["e"]])
        for n, c in enumerate(self.s.get("audio", [])):
            tag = f"audio {n + 1} ({Path(str(c.get('src', '?'))).name})"; k = c.get("kind", "sfx"); p = self.path(c.get("src", "?"))
            if not p.exists(): q = SKILL / "sfx" / (str(c.get("src")) + ".wav"); p = q if q.exists() else p
            if not p.exists(): p = self.own_sound(str(c.get("src"))) or p
            if not p.exists(): self.err.append(f"{tag}: file not found"); continue
            i = self.probe(p); a, z = self.span(c, tag, 0); src = c.get("from", 0); left = (i["dur"] - src); z = z if z is not None else a + left
            if k == "music" and total: z = min(z if "for" in c or "until" in c else 1e9, total)
            vol = c.get("volume", {"voice": 1, "music": .22, "sfx": .35}.get(k, 1)) * self.taste.get(k, 1); t = a
            while t < z - .05:   # music that is too short repeats
                A, Z = D.us(t, self.fps), D.us(min(z, t + left), self.fps); dur = (Z - A) / 1e6; Q = [(0, vol), (dur, vol)]
                if k == "music" and c.get("duck", True) and speech:
                    Q = []; lo = vol * c.get("under", .4)
                    for s, e in speech:
                        s, e = s - t, e - t
                        if e < 0 or s > dur: continue
                        Q += [(max(0, s - .35), vol if s > .35 else lo), (max(.01, s - .05), lo), (min(dur, e + .1), lo), (min(dur, e + .6), vol if e + .6 < dur else lo)]
                    Q = sorted(Q) or [(0, vol), (dur, vol)]
                fi, fo = c.get("fadeIn", .6 if k == "music" and t == a else 0), c.get("fadeOut", 1.2 if k == "music" and Z >= D.us(z, self.fps) else 0); T = sorted({x for x, _ in Q} | ({0, fi} if fi else set()) | ({dur - fo, dur} if fo else set()))
                lin = lambda x: next((y0 + (y1 - y0) * (x - x0) / max(x1 - x0, 1e-6) for (x0, y0), (x1, y1) in zip(Q, Q[1:]) if x0 <= x <= x1), Q[0][1] if x < Q[0][0] else Q[-1][1]); V = [(D.us(x, self.fps), lin(x) * (min(1, x / fi) if fi else 1) * (min(1, (dur - x) / fo) if fo else 1)) for x in T if 0 <= x <= dur]
                V = list(dict(V).items()); V = thin(V, .004) if len(V) > 1 else []; q, _ = self.lane("audio", {"voice": 0, "music": 1}.get(k, 2), A, Z); refs = D.helpers(self.M, "audio")
                q.append(D.segment(self.material(p, "audio"), refs, A, Z - A, round(src * 1e6), volume=V[0][1] if V else vol, keys={"v": V}, kind="audio")); self.items.append({"tag": tag, "a": A / 1e6, "z": Z / 1e6, "audio": k}); t = Z / 1e6
                if k != "music": break
    def run(self, old=0):
        s = self.s; total = s.get("duration") or old
        if not total:
            E = [self.words.W[-1]["e"] + .5] if self.words.W else [0]
            for c in s.get("audio", []):
                if c.get("kind") == "voice" and self.path(c["src"]).exists(): E.append(c.get("at", 0) + self.probe(self.path(c["src"]))["dur"])
            total = max(E)
        self.pictures(total); self.titles(total); self.captions(); self.sound(total); self.check(total)
        return max([total, *(i["z"] for i in self.items)])
    def tracks(self):
        base = max([s["render_index"] for t in self.d["tracks"] if t["type"] != "audio" for s in t["segments"]] or [-1]) + 1 if self.into else 0; n = len(self.d["tracks"]); out = []
        for i, ((kind, layer, k), q) in enumerate(sorted(((k, q) for k, q in self.lanes.items() if q), key=lambda x: ({"video": 0, "text": 1, "audio": 2}[x[0][0]], x[0][1] if isinstance(x[0][1], tuple) else (x[0][1], 0), x[0][2]))):
            q.sort(key=lambda s: s["target_timerange"]["start"])
            for s in q: s["track_render_index"] = n + i; s["render_index"] = 0 if kind == "audio" else (14000 if kind == "text" else base) + i
            out.append(D.track(kind, q))
        self.d["tracks"] += out; self.d["duration"] = max([s["target_timerange"]["start"] + s["target_timerange"]["duration"] for t in self.d["tracks"] for s in t["segments"]] or [0])
    # ---- checks and preview ----
    def state(self, it, t):
        v = dict(it["first"]); u = (t - it["a"]) * 1e6
        for k, q in it["keys"].items():
            if q: v[k] = q[0][1] if u <= q[0][0] else next((y0 + (y1 - y0) * (u - x0) / max(x1 - x0, 1) for (x0, y0), (x1, y1) in zip(q, q[1:]) if x0 <= u <= x1), q[-1][1])
        return v
    def box(self, it, t):
        v = self.state(it, t); L = it["text"].split("\n") if "text" in it else None; w, h = (max(len(l) for l in L) * it["px"] * .58, len(L) * it["px"] * 1.2) if L else (it["in_w"], it["in_h"]); w, h = w * v["s"], h * v["s"]; x, y = (v["x"] + 1) * self.W / 2, (1 - v["y"]) * self.H / 2; return x - w / 2, y - h / 2, x + w / 2, y + h / 2
    def check(self, total):
        base = sorted([i for i in self.items if i.get("layer") == 0], key=lambda i: i["a"]); t = 0
        if not self.into and base:
            for i in base:
                if i["a"] > t + .06: self.warn.append(f"nothing on the main layer from {t:.2f}s to {i['a']:.2f}s (black)")
                t = max(t, i["z"])
            if total and t < total - .1: self.warn.append(f"the picture ends at {t:.2f}s but the sound runs to {total:.2f}s")
        for i in base:   # a still picture that never moves
            if i["i"]["photo"] and not any(i["keys"].values()) and i["z"] - i["a"] > 1.5: self.warn.append(f"{i['tag']}: a still picture with no movement; add move: push, pan-left, tilt...")
        T = [i for i in self.items if "text" in i]
        for n, i in enumerate(T):
            m = (i["a"] + i["z"]) / 2; b = self.box(i, m)
            if b[0] < -4 or b[2] > self.W + 4 or b[1] < -4 or b[3] > self.H + 4: self.warn.append(f"{i['tag']} at {m:.1f}s: runs off the frame")
            for j in T[n + 1:]:
                if min(i["z"], j["z"]) - max(i["a"], j["a"]) > .15 and not (i.get("caption") and j.get("caption")):
                    c = self.box(j, m); ox, oy = min(b[2], c[2]) - max(b[0], c[0]), min(b[3], c[3]) - max(b[1], c[1])
                    if ox > 8 and oy > 8: self.warn.append(f"{i['tag']} and {j['tag']} overlap at {max(i['a'], j['a']):.1f}s")
        self.warn = list(dict.fromkeys(self.warn))
    def frame(self, t, out, width=640, words=True):
        """A rough picture of the edit at one moment, drawn with ffmpeg. Letters are drawn as plain bars when ffmpeg has no text support."""
        k = width / self.W; W, H = width, round(self.H * k / 2) * 2; I = [i for i in self.items if "audio" not in i and i["a"] <= t < i["z"]]; I.sort(key=lambda i: (i["layer"], i.get("up", 0))); inp, g, last = [], [f"color=c=black:s={W}x{H}:d=1[b0]"], "b0"; n = 0
        for i in I:
            v = self.state(i, t)
            if "text" in i:
                if not words: continue
                x0, y0, x1, y1 = [q * k for q in self.box(i, t)]; col = i["c"].get("color", "#FFFFFF").lstrip("#")
                if i["c"].get("in") and v["a"] < .05: continue
                if HAS_TEXT(): f = self.P / f".t{Path(out).stem}_{n}.txt"; f.write_bytes(i["text"].encode()); g.append(f"[{last}]drawtext=fontfile={esc(FONTS['bold'])}:textfile={esc(f)}:expansion=none:fontsize={max(4, i['px'] * k * v['s']):.1f}:fontcolor=0x{col}:borderw=2:x={(x0 + x1) / 2:.0f}-text_w/2:y={(y0 + y1) / 2:.0f}-text_h/2[b{n + 1}]")
                else: g.append(f"[{last}]drawbox=x={x0:.0f}:y={y0 + (y1 - y0) * .25:.0f}:w={max(2, x1 - x0):.0f}:h={max(2, (y1 - y0) * .5):.0f}:color=0x{col}@0.8:t=fill[b{n + 1}]")
            else:
                w, h = max(2, i["in_w"] * v["s"] * k), max(2, i["in_h"] * v["s"] * k); j = sum(1 for q in inp if q == "-i"); inp += ([] if i["i"]["photo"] else ["-ss", f"{max(0, min(i['from'] + (t - i['a']) * i['speed'], i['i']['dur'] - .1)):.3f}"]) + ["-i", str(i["p"])]
                a = f"rotate={-0 + math.radians(v['r']):.4f}:c=none:ow=rotw({math.radians(v['r']):.4f}):oh=roth({math.radians(v['r']):.4f})," if abs(v["r"]) > .05 else ""
                g.append(f"[{j}:v]scale={w:.0f}:{h:.0f},format=rgba,{'unpremultiply=inplace=1,format=rgba,' if i['c'].get('premultiplied') else ''}{a}colorchannelmixer=aa={max(0, min(1, v['a'])):.3f},setpts=0[c{n}];[{last}][c{n}]overlay=x={(v['x'] + 1) * W / 2:.1f}-w/2:y={(1 - v['y']) * H / 2:.1f}-h/2:eof_action=repeat[b{n + 1}]")
            n += 1; last = f"b{n}"
        r = subprocess.run(["ffmpeg", "-v", "error", "-y", *inp, "-filter_complex", ";".join(g), "-map", f"[{last}]", "-frames:v", "1", "-update", "1", str(out)], capture_output=True, text=True, encoding="utf-8", errors="replace"); [f.unlink() for f in self.P.glob(f".t{Path(out).stem}_*.txt")]
        if r.returncode: D.die("preview failed: " + r.stderr[-600:])
def esc(p):
    """A file path inside an ffmpeg filter: C:\\Users and quotes need care"""
    return "'" + Path(p).as_posix().replace("'", "'\\\\\\''").replace(":", "\\:") + "'"
_ht = None
def HAS_TEXT():
    global _ht
    if _ht is None: _ht = " drawtext " in subprocess.run(["ffmpeg", "-hide_banner", "-filters"], capture_output=True, text=True).stdout
    return _ht
def library():
    """CapCut's own transitions already on this computer, read from the user's projects"""
    L = {}
    for _, _, p, _ in D.projects():
        try: d = json.loads((p / D.MAIN).read_text(encoding="utf-8"))
        except ValueError: continue
        for t in d["materials"].get("transitions", []):
            if t.get("path") and Path(t["path"]).exists(): L.setdefault(t["name"].lower(), {k: v for k, v in t.items() if k != "request_id"})
    return L
