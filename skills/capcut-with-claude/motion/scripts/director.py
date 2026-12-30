"""First cut. Reads the words, decides what kind of line each one is, and picks where the speaker goes and what to draw.
It writes a complete storyboard that already renders; Claude then improves it line by line."""
import json, random, re
from pathlib import Path
import speaker as sp

NUM = {w: i for i, w in enumerate("zero one two three four five six seven eight nine ten eleven twelve".split())}
UNITS = set("hours hour days weeks months years minutes seconds people videos steps ways things times dollars percent".split())
STOP = set("a an the and or but so of to in on at for with from by as is are was were be been it its this that these those there here i you we they he she my your our their me us them him her do does did not no if then than just really very can could will would should have has had what when where which who how why about into over out up down all any some more most also only even because like get got go going gonna let lets im youre dont cant thats its ive well now okay".split())
OBJ = [("coin", "money dollar dollars cash price pay paid cost income profit rich earn"), ("lock", "lock locked secure private password safe protect"), ("key", "key secret unlock access rule"), ("hourglass", "wait waiting hours slow patience late years"), ("stopwatch", "fast quick quickly minute minutes seconds speed deadline"), ("gift", "gift free bonus giveaway offer"), ("bulb", "idea ideas think creative tip learn understand realize"),
       ("magnifier", "find search look research check analyze discover question"), ("trophy", "win winner best success goal champion result results"), ("rocket", "launch grow growth start faster boost scale"), ("robot", "ai bot robot claude chatgpt agent automation"), ("chip", "computer code software model technology"), ("gear", "system process works machine settings build tool"), ("candles", "trade trading chart market bitcoin crypto stocks"), ("cash", "budget save savings spend salary business")]
ICON = [("clock", "time day hour morning week"), ("heart", "love heart feel health"), ("users", "people team friends family audience viewers"), ("book-open", "read book learn study write"), ("video", "video videos camera record film"), ("message-circle", "talk say tell comment message"), ("coffee", "coffee break tea"), ("moon", "sleep night tired"), ("map-pin", "place city country home"), ("shopping-cart", "buy sell shop product customer"), ("phone", "phone call app"), ("pencil", "script draw design plan"), ("dumbbell", "gym train exercise body"), ("graduation-cap", "school teacher course student")]
RULES = [ # (kind, pattern). The first match wins
 ("cta", r"\b(subscribe|follow (me|us|for)|hit the bell|like (this|the) video|leave a comment|comment below|link in the|in the description|see you in)\b"),
 ("step", r"^(so |and |now )?(step (\w+)|first(ly)?,|second(ly)?,|third(ly)?,|finally,|next,|the next step|the first (step|thing)|the last (step|thing))"),
 ("compare", r"\b(versus|vs\.?|instead of|rather than|the old way|the new way|better than|worse than|compared (to|with))\b|\bbefore\b.*\bafter\b|\bnot \w+( \w+)?, but\b"),
 ("tool", r"\b(click|type|open|go to|install|download|website|browser|settings|prompt|terminal|dashboard|log in|sign up|log into)\b"),
 ("feeling", r"\b(i (feel|felt|was|cried|lost|almost|realized|remember|promise)|honestly|the truth is|believe me|trust me|i'm sorry|nobody told me)\b"),
 ("question", r"\?\s*$"),
]
LAYOUTS = { # best first. The learned scores and the recent scenes reorder these
 "hook": ["full"], "cta": ["full", "center circle"], "feeling": ["full", "center circle"], "question": ["full", "right hexagon", "left blob"],
 "number": ["left circle", "right circle", "right hexagon", "left cutout"], "list": ["right rounded", "left rounded", "left arch", "right tall"], "step": ["left arch", "right arch", "left square"],
 "compare": ["center circle 0.7", "none", "pip-br circle"], "tool": ["pip-br circle", "pip-bl square", "pip-br hexagon"], "place": ["pip-bl circle", "pip-br circle"],
 "object": ["left blob", "right rounded", "left hexagon", "right square", "right cutout", "left diamond"], "plain": ["full", "right rounded", "left circle", "full", "left rounded", "right arch"],
}
def bare(w): return re.sub(r"[^a-z0-9$%]", "", w.lower().replace("’", "'").replace("'", ""))
def segments(W, D):
    """Scenes of about 2.5 to 6.5 seconds that start and end where the speaker breathes"""
    out, cur = [], []
    for i, w in enumerate(W):
        cur.append(i); nx = W[i + 1]["s"] if i + 1 < len(W) else D; dur = nx - W[cur[0]]["s"]; end = re.search(r"[.!?]$", w["w"]); soft = re.search(r"[,;:]$", w["w"]) or nx - w["e"] > .28
        if i + 1 == len(W) or end and dur > 2.2 or soft and dur > 5 or dur > 7.5 or end and i + 1 < len(W) and bare(W[i + 1]["w"]) in {"step", "instead", "subscribe", "follow", "first", "second", "third", "next", "finally"}: out.append(cur); cur = []
    if len(out) > 1 and (W[out[-1][-1]]["e"] - W[out[-1][0]]["s"]) < .9: tail = out.pop(); out[-1] += tail
    return out
def number(ws):
    for i, w in enumerate(ws):
        m = re.fullmatch(r"([$€£]?)(\d[\d,]*\.?\d*)(%|k|x|m)?[.,!?]?", w["w"].lower())
        if not m and bare(w["w"]) in NUM and NUM[bare(w["w"])] > 1 and i + 1 < len(ws) and bare(ws[i + 1]["w"]) in UNITS: return {"to": NUM[bare(w["w"])], "decimals": 0, "prefix": "", "suffix": "", "label": ws[i + 1]["w"].strip(".,!?"), "word": w["w"]}
        if m and not (re.fullmatch(r"(19|20)\d\d", m.group(2)) and not m.group(1)):
            nx = bare(ws[i + 1]["w"]) if i + 1 < len(ws) else ""; v = float(m.group(2).replace(",", "")); suf = {"k": "K", "m": "M"}.get(m.group(3) or "", m.group(3) or "")
            if nx in ("percent", "million", "billion", "thousand"): suf = {"percent": "%", "million": "M", "billion": "B", "thousand": "K"}[nx]
            if v < 2 and not suf and not m.group(1): continue
            lab = [q["w"].strip(".,!?") for q in ws[i + (2 if nx in ("percent", "million", "billion", "thousand", "dollars") else 1):i + 5]][:3]
            while lab and bare(lab[-1]) in STOP: lab.pop()
            return {"to": int(v) if v == int(v) else v, "decimals": 0 if v == int(v) else 1, "prefix": m.group(1) or ("$" if nx == "dollars" else ""), "suffix": suf, "label": " ".join(lab), "word": w["w"]}
def items(text):
    m = re.search(r"(?:\b(?:need|are|with|like|including|have|get|do|things?|use|includes?)\b:?\s+)?((?:[^,.:!?]{2,34}, ){1,4}(?:and |or )?[^,.!?]{2,34})[.!?]?$", text)
    if not m: return []
    q = [re.sub(r"^(and|or|a|an|the|your|you need|there is|we have)\s+", "", x.strip()) for x in re.split(r", (?:and |or )?| and (?=[^,]+$)", m.group(1))]; q = [x for x in q if x and len(x) < 40]
    return q[:5] if len(q) >= 3 and all(len(x.split()) <= 4 for x in q) else []
def phrase(ws):
    """The two to four words worth putting on screen, and which one is the key word"""
    C = [w["w"].strip(".,!?;:\"") for w in ws]; best = (-1, 0, 1)
    for a in range(len(C)):
        for n in range(1, 5):
            q = C[a:a + n]
            if len(q) < n or bare(q[-1]) in STOP or bare(q[0]) in {"and", "or", "but", "of", "to", "so"} or any(re.search(r"[.!?,]$", w["w"]) for w in ws[a:a + n - 1]): continue
            s = sum(min(len(bare(x)), 9) for x in q if bare(x) not in STOP) - .8 * n
            if s > best[0]: best = (s, a, n)
    q = C[best[1]:best[1] + best[2]]; k = max(range(len(q)), key=lambda i: 0 if bare(q[i]) in STOP else len(bare(q[i])) + i * .1); return q, k, best[1]
def pick(table, ws, used=()):
    T = {bare(w["w"]) for w in ws}
    for n, words in table:
        if n not in used and T & set(words.split()): return n

def choose(kind, last, prof, rng, port):
    c = LAYOUTS[kind]; best = None
    for i, x in enumerate(dict.fromkeys(c + list(prof["layouts"].get(kind, {})))):
        try: n = sp.name(x)
        except ValueError: continue
        s = -i * .35 + prof["layouts"].get(kind, {}).get(x, 0) + rng.random() * .3
        if last and sp.name(last[-1]) == n: s -= 1.6 if n != "full" else 2.2
        if len(last) > 1 and sp.name(last[-2]) == n: s -= .8
        if len(last) > 3 and "full" not in last[-4:] and n == "full" and kind in ("plain", "object", "question"): s += 1.6
        if last and n.split()[0] in ("left", "right") and sp.name(last[-1]).split()[0] == n.split()[0]: s -= .9
        if best is None or s > best[0]: best = (s, x)
    return best[1]

PLACES = [("dishpit", "dishwasher dishes sink plates"), ("prokitchen", "chef restaurant stove cook cooks oven"), ("dining", "waiter waitress dinner table tables menu customers"), ("boardroom", "board meeting ceo investors executives partners"), ("office", "office boss manager desk contract company"), ("cubicles", "cubicle intern spreadsheet emails colleagues"),
 ("classroom", "school class teacher student students exam"), ("hospital", "hospital doctor nurse patient surgery"), ("stage", "stage crowd concert audience fans song singer"), ("shop", "shop store cashier shelves"), ("library", "library books"), ("cell", "prison jail cell guard"), ("serverroom", "server servers hacker code"), ("corridor", "corridor hallway locker door"),
 ("estate", "mansion estate millionaire billionaire"), ("suburb", "house neighborhood street home"), ("street", "city road traffic bus walk walking"), ("park", "park bench"), ("kitchen", "kitchen breakfast fridge"), ("tvroom", "tv television couch"), ("living", "family sofa apartment"), ("bedroom", "bed bedroom sleep wake alarm room")]
MOODS = [("angry", r"\b(angry|yells?|shouts?|furious|hate)\b"), ("scared", r"\b(afraid|scared|fear|danger|panic|nervous)\b"), ("shock", r"\b(suddenly|what\?|never seen|wrong|shocked|gone)\b"), ("sad", r"\b(lost|lose|alone|cry|crying|fired|broke|quit|miss)\b"), ("tired", r"\b(tired|exhausted|hours|night|midnight|sleep|again)\b"), ("proud", r"\b(promoted|decision|decide|own|respect|finally|win|won)\b"), ("happy", r"\b(happy|smile|love|celebrate|laugh|dream|free)\b")]
DOES = [("phone", r"\b(phone|calls?|text)\b"), ("work", r"\b(work|working|wash|scrub|cook|carry|type|clean|build)\b"), ("think", r"\b(think|wonder|maybe|why|decide|decision)\b"), ("cheer", r"\b(win|won|celebrate|promoted)\b"), ("headhands", r"\b(panic|gone|keep coming|too much|disaster)\b"), ("crossed", r"\b(wait|waiting|boss|nobody)\b"), ("give", r"\b(give|gives|hand|pay)\b"), ("shrug", r"\b(don't know|no idea|whatever)\b")]
def plan_life(W, D, fmt, style):
    """Cartoon explainer: a small chapter tag inside the scene when a chapter is named, then a new drawn shot every two or three seconds"""
    segs, cur = [], []
    for i, w in enumerate(W):
        cur.append(i); nx = W[i + 1]["s"] if i + 1 < len(W) else D; d = nx - W[cur[0]]["s"]; t = " ".join(W[j]["w"] for j in cur).lower(); lev = re.match(r"(chapter|part|step|level|rank|stage|day) (\w+)[.,:]?", t)
        if i + 1 == len(W) or re.search(r"[.!?]$", w["w"]) and d > 1.3 and not (lev and len(cur) <= 2) or re.search(r"[,;]$", w["w"]) and d > 2.4 or d > 5: segs.append(cur); cur = []
    if len(segs) > 1 and W[segs[-1][-1]]["e"] - W[segs[-1][0]]["s"] < .9: q = segs.pop(); segs[-1] += q
    S, place, shots, last, lv = [], "bedroom", ["wide", "medium", "close"], None, 0; total = len(re.findall(r"\b(?:chapter|part|step|level|rank|stage) (?:\d+|" + "|".join(list(NUM)[1:]) + r")\b", " ".join(w["w"] for w in W).lower()))
    for k, idx in enumerate(segs):
        ws = [W[i] for i in idx]; text = " ".join(w["w"] for w in ws); says = text.lower().replace("’", "'"); T = {bare(w["w"]) for w in ws}; sc = {"id": f"s{k + 1:02d}", "kind": "toon", "says": text}
        if k: sc["from"] = " ".join(w["w"] for w in ws[:min(5, len(ws))]); sc["transition"] = "cut"
        m = re.match(r"(chapter|part|step|level|rank|stage|day) (\w+)[.,:]?\s*(.*)", says)
        if m and (m.group(2) in NUM or m.group(2).isdigit()):
            lv = NUM.get(m.group(2)) or int(m.group(2)); ti = " ".join(text.split()[2:]).strip(" .,:"); place = next((n for n, q in PLACES if T & set(q.split())), place); last = (place, "wide"); wide = fmt == "16:9"; nm = " ".join(x[:1].upper() + x[1:] for x in ti.split()[:5]); tag = f"{m.group(1).title()} {lv}"; sc.update(elements=[{"type": "toon", "set": place, "time": "night" if lv == 1 else "day", "shot": "wide", "cam": "push", "cast": [{"who": "you", "x": 46, "pose": "stand", "mood": "calm", "walk": 14}]}, {"type": "lowerthird", "title": nm or tag, **({"sub": tag} if nm else {}), "x": 21 if wide else 50, "y": 17, "at": .25, "float": False}]); S.append(sc); continue
        place = next((n for n, q in PLACES if T & set(q.split())), place); late = re.search(r"\b(night|midnight|dark|late|\d+ ?pm|asleep)\b", says); num = number(ws)
        if num and num["prefix"]: E = {"type": "toon", "set": "desktop", "time": "dim", "shot": {"x": 53, "y": 64, "z": 1.35} if fmt == "16:9" else {"x": 50, "y": 64, "z": 1}, "props": [{"name": "paper", "x": 38 if fmt == "16:9" else 50, "y": 800, "s": 1.75 if fmt == "16:9" else 1.2, "title": "YOU GET", "text": f"{num['prefix']}{num['to']:,}{num['suffix']}"}, *([{"name": "wallet", "x": 70, "y": 850, "s": 1.7}] if fmt == "16:9" else [])], "glow": [[960, 560, 760]]}
        elif re.search(r"\b(\d+(:\d\d)? ?(am|pm|a\.m|p\.m|o'clock)|midnight|\d+ at night|\d+ in the morning)\b", says): h = re.search(r"\b(\d{1,2})(?::(\d\d))?", says); E = {"type": "toon", "set": "corridor", "time": "dim", "shot": {"x": 50, "y": 38, "z": 2.3}, "without": ["door", "lockers"], "props": [{"name": "clock", "x": 50, "y": 470, "s": 1.5 if fmt == "16:9" else .8, "hour": int(h.group(1)) % 12 if h else 0, "min": int(h.group(2) or 0) if h else 0}], "glow": [[960, 380, 300]]}
        else:
            shot = "wide" if last is None or last[0] != place else shots[(shots.index(last[1]) + 1) % 3]; mood = next((n for n, r in MOODS if re.search(r, says)), "calm"); pose = next((n for n, r in DOES if re.search(r, says)), "stand"); last = (place, shot)
            E = {"type": "toon", "set": place, "time": "night" if late else "day", "shot": shot, "cam": ["push", "left", "pull", "right"][k % 4], "cast": [{"who": "you", "x": 42 if k % 2 else 56, "pose": pose, "mood": mood, "look": .4 if k % 2 else -.4, **({"hold": "phone"} if pose == "phone" else {})}]}
            if re.search(r"\brain\b", says) and place in ("street", "suburb", "park", "estate"): E["props"] = [{"name": "rain", "x": 50, "y": 1080, "front": True}]; E["time"] = "dim"
            if re.search(r"\b(boss|manager|chef|teacher|doctor|guard|he|she|they)\b", says) and shot == "wide": E["cast"].append({"who": "other", "x": 68 if k % 2 else 32, "pose": "crossed", "mood": "angry" if mood == "angry" else "calm", "look": -.5 if k % 2 else .5})
        sc["elements"] = [E]; S.append(sc)
    S[0].pop("transition", None)
    return {"style": style["id"], "look": style["look"], "accent": "#FF9A55", "captions": True, "introEnd": 0, "cast": {"you": {"hair": "tuft", "hairColor": "#4a2f23", "skin": "#f3cda5", "wear": "hoodie", "top": "#5b8fb0"}, "other": {"hair": "side", "hairColor": "#2a2230", "skin": "#c98a5e", "wear": "suit", "top": "#3d4a6b"}}, "scenes": S}
def plan(W, D, mode, fmt, style, prof, countries, face=None):
    if style["id"] == "life-levels": return plan_life(W, D, fmt, style)
    big = not face or face[3] > .24; low = 77 if fmt != '9:16' else 9  # with a close-up, words go over the chest instead of the forehead
    rng = random.Random(len(W) * 7919 + int(D * 10)); port = fmt == "9:16"; stick = style["id"] == "stick-story"; S, last, used, why = [], [], [], {}
    looks = [style["look"]] + (style["rest"] or [style["look"]]); segs = segments(W, D); n_step = 0; side = 1; one = len(set(looks)) == 1 or style["id"] == "bright-tutorial"; tints = ["#FF3B30", "#0A8F5B", "#2563EB", "#C2570C", "#7C3AED", "#DB2777"]
    for k, idx in enumerate(segs):
        ws = [W[i] for i in idx]; text = " ".join(w["w"] for w in ws); says = text.lower().replace("’", "'"); num = number(ws); li = items(text); found = [c for c in countries if re.search(rf"\b{re.escape(c)}\b", text)]; found.sort(key=text.find); place = found[0] if found else None
        kind = "hook" if k == 0 else next((n for n, r in RULES if re.search(r, says)), None) or ("list" if li else "number" if num else "place" if place else "object" if pick(OBJ, ws, used[-3:]) else "plain")
        if kind in ("tool", "feeling") and li: kind = "list"
        if len(found) > 1: kind = "place"
        if k == len(segs) - 1 and mode == "headshot" and kind in ("plain", "object"): kind = "cta" if re.search(r"subscribe|follow|bye|see you", says) else "feeling"
        lay = choose(kind, last, prof, rng, port) if mode == "headshot" else "none"; lay = "center circle" if kind == "cta" and port and big and lay == "full" else lay; last.append(lay); pos = sp.parse(lay)["at"]
        if mode != "headshot": side = -side
        q, key, off = phrase(ws); cue = ws[off]["w"].strip(".,!?;:\""); wide = mode != "headshot" or pos in ("none", "full")
        # where the graphics can go: opposite the speaker, or above on a phone screen
        if port: X, HY, OY, room = 50, (10 if pos != "right" else 48), (31 if pos != "right" else 62), 900; HY, OY = ((12, 46) if wide else (HY, OY))
        elif pos == "left": X, HY, OY, room = 72, 17, 57, 900
        elif pos == "right": X, HY, OY, room = 28, 17, 57, 900
        elif pos == "center": X, HY, OY, room = 50, 9, 50, 1500
        else: X, HY, OY, room = 50, 13, 53, 1500
        sq = fmt == "1:1"
        if sq: X, room = {50: 50, 72: 75, 28: 25}.get(X, X), 480 if pos in ("left", "right") else 900
        E = []; dist = style["look"] if k % 3 else rng.choice(looks); sc = {"id": f"s{k + 1:02d}", "kind": kind, "says": text}
        if k: sc["from"] = " ".join(w["w"] for w in ws[:min(5, len(ws))])
        if dist != style["look"] and not one: sc["look"] = dist
        if one and style["id"] == "bright-tutorial": sc["accent"] = tints[(k // 3) % 6]
        def head(y=HY, x=X, w=room, **o):
            ln = [" ".join(("*" + t + "*" if i == key else t) for i, t in enumerate(q))]; est = sum((148 * .56 if i == key else 36) * len(t) + 40 for i, t in enumerate(q))
            if est > w * 1.25 and len(q) > 1: ln = [" ".join(q[:key]) if key else "*" + q[0] + "*", " ".join(["*" + q[key] + "*"] + q[key + 1:]) if key else " ".join(q[1:])]; est = max((148 * .56 * len(q[key]) + 36 * sum(map(len, q[key + 1:])) + 60), 36 * sum(map(len, q[:key])))
            return {"type": "headline", "x": x, "y": y, "lines": ln, "size": round(min(1.05, w / max(est, 1)), 2), "cue": cue if sum(bare(z["w"]) == bare(cue) for z in ws[:off]) == 0 else None, **o}
        def hero(w=None, y=OY, x=X):
            o = pick(OBJ, ws, used[-3:]); w = min(w or 340, 340 if room < 900 else 480) if sq else w or (400 if port else 520 if room < 1000 else 640)
            if stick:
                pose = {"question": "think", "number": "point", "feeling": "sad" if re.search(r"lost|sorry|cried|bad|tired|wrong|quit|almost|hard|never", says) else "cheer", "tool": "push", "cta": "up"}.get(kind) or rng.choice(["point", "shrug", "hold", "stand", "up"]); ic = pick(ICON, ws)
                e = {"type": "stick", "x": x, "y": y + 4, "h": w, "pose": "stand", "poses": [{"at": .8, "pose": pose, "mood": "sad" if pose == "sad" else "happy" if pose in ("cheer", "up") else "calm"}], "at": 0}
                if x > 55: e["face"] = "left"  # look at the words, not out of the frame
                if k % 3 == 1: e["walkFrom"] = 112 if x > 55 else -12
                if ic and pose in ("hold", "point", "up"): e["prop"] = ic
                return e
            if o: used.append(o); return {"type": "obj3d", "name": o, "x": x, "y": y, "w": w, "at": 0}
            ic = pick(ICON, ws) or rng.choice(["sparkles", "message-circle", "target", "zap", "layers"]); return {"type": "icon", "name": ic, "x": x, "y": y, "w": round(w * .52), "at": .05}
        if kind == "step":
            m = re.search(r"step (\w+)", says); n_step = NUM.get(m.group(1), int(m.group(1)) if m.group(1).isdigit() else n_step + 1) if m else n_step + 1
            E = [{"type": "chip", "text": f"Step {n_step}", "x": X, "y": HY, "size": 1.1, "at": 0}, head(y=HY + (14 if not port else 8)), *([] if port and pos == "right" else [hero(440 if not port else 360, OY + (9 if not port else 3))])]
        elif kind == "list" and li: E = [{"type": "checklist", "card": True, "x": X, "y": OY - (8 if not port else 4), "size": .95 if room < 1000 else 1.15, "at": 0, "items": [{"text": t, "mark": "x" if re.match(r"no\b", t.lower()) else "check", "cue": t.split()[0] if sum(bare(z["w"]) == bare(t.split()[0]) for z in ws) == 1 else " ".join(t.split()[:2])} for t in li]}]
        elif num and kind in ("number", "feeling", "plain", "object", "question", "hook"):
            c = {"type": "counter", "to": num["to"], "decimals": num["decimals"], "prefix": num["prefix"], "suffix": num["suffix"], "label": num["label"], "x": X, "y": OY - (22 if not port else 14), "size": 1.05 if room < 1000 else 1.3, "cue": num["word"].strip(".,!?")}
            E = [{**c, "x": 66, "y": 42, "size": 1.4}, hero(640, 50, 28)] if stick and mode != "headshot" and not port else [{**c, "x": 16, "y": 48, "size": .85}, hero(330, 50, 84)] if mode == "headshot" and pos == "center" and not port else [c, *([hero(440, OY + 12 if not port else OY + 6)] if pos != "center" else [])] if not (mode == "headshot" and pos == "full") else [{**c, "x": 50, "y": 74 if not port else 68, "size": .9}]
        elif kind == "compare":
            text = re.sub(r"^(?:.*\b)?[Ii]nstead of ([^,]+), (.+)$", r"\1 versus \2", text); m = re.split(r"\b(?:versus|vs\.?|instead of|rather than|better than|worse than|compared to|compared with)\b|, but ", text); A, B = (m + ["", ""])[:2]; short = lambda z: " ".join(phrase([{"w": t} for t in z.split()])[0]) if z.split() else "Then"
            if B.strip(): E = [{"type": "compare", "x": 50, "y": 80 if pos == "center" and not port else 50 if not port else 26, "stack": port, "w": 900 if port or sq else 1240 if mode == "headshot" else 1560, "size": .8 if sq else 1 if port or mode == "headshot" else 1.35, "left": {"title": short(A), "points": []}, "right": {"title": short(B), "points": []}, "at": 0}]
            if B.strip() and pos == "center" and not port: E = [{"type": "icon", "name": "x", "x": 15, "y": 38, "w": 230, "at": .05}, {"type": "chip", "text": short(A), "variant": "outline", "x": 15, "y": 60, "at": .1}, {"type": "icon", "name": "check", "x": 85, "y": 38, "w": 230, "at": .9}, {"type": "chip", "text": short(B), "x": 85, "y": 60, "at": 1}]
            if not E: E = [head(), hero()]
        elif kind == "tool": E = [{"type": "prompt", "text": " ".join(q), "x": 50, "y": OY - 4 if not port else OY - 6, "w": 900 if port or sq else 1100, "at": 0}, head(w=900 if port or sq else 1200)]; sc["better"] = "Show the real page: EDIT capture <url>, then a walk element with stops"
        elif kind == "place" and place: E = [{"type": "map", "country": found if len(found) > 1 else place, "at": 0, **({"light": [{"country": c, "cue": c} for c in found[:4]]} if len(found) > 1 else {})}, *[{"type": "chip", "text": c, "x": 50 + (i - (len(found[:4]) - 1) / 2) * (23 if not port and not sq else 30 if sq else 0), "y": 12 + (i * 7 if port else 0), "cue": c.split()[0]} for i, c in enumerate(found[:4])]]
        elif kind == "cta":
            fol = re.search(r"follow", says); word = "Follow" if fol else "Subscribe"
            E = [{"type": "cta", "text": word, "done": word + ("ing" if fol else "d"), "x": 50 if port or sq and pos != "center" else 85 if pos == "center" else 78, "y": (20 if pos == "center" else 70) if port else 48 if pos == "center" else 76, "at": .2, "press": 1.1}] + ([hero(560, 48, 50 if port else 36)] if mode != "headshot" else []) if re.search(r"subscribe|follow|bell", says) else [head(y=low if pos == "full" else HY, x=50)]
        elif mode == "headshot" and pos == "full": E = [head(y=low if big else 14, x=50, w=1000 if not port and not sq else 860, motion="letters" if k == 0 else "rise", **({} if big else {"behind": k == 0}))] if kind in ("hook", "question") or k % 2 == 0 else []
        elif mode == "headshot" and pos == "center": E = [head(y=8), *([hero(300, 50, 14), hero(300, 50, 86)] if not port else [hero(330, 23, 50)])]
        else:
            if mode != "headshot" and not port and not sq and kind != "hook": E = [{**hero(620, 50, 50 + 22 * side)}, head(y=46, x=50 - 22 * side, w=880)]
            else: E = [hero(), head()]
        E = [{k2: v for k2, v in e.items() if v is not None} for e in E]; fw = sp.FRAME[fmt][0]
        for e in E: # keep everything inside the frame
            if e["type"] in ("map", "headline", "stick"): continue
            ew = sp.size(e)[0]
            cw = 300 if sq else 470
            if e["type"] == "chip" and pos == "center" and not port and ew > cw: e["size"] = round(e.get("size", 1) * cw / ew, 2); ew = cw
            if sq and pos == "center" and e["type"] == "icon": e["w"] = ew = 190
            if ew < fw - 100: e["x"] = round(max((50 + ew / 2) / fw * 100, min(100 - (50 + ew / 2) / fw * 100, e.get("x", 50))), 1)
        if mode == "headshot":
            sc["speaker"] = lay
            if pos == "full":
                sc["zoom"] = [1, 1.1] if k % 2 else [1.12, 1.02]; loud = [w for w in ws[2:] if len(bare(w["w"])) > 5 and bare(w["w"]) not in STOP][:1]
                if loud and ws[-1]["e"] - ws[0]["s"] > 3 and sum(bare(z["w"]) == bare(loud[0]["w"]) for z in ws) == 1: sc["punch"] = [{"cue": loud[0]["w"].strip(".,!?;:"), "z": 1.16}]
            if sc.get("look") and pos != "full" and k and sp.parse(last[-2])["at"] not in ("full", "none"): sc["transition"] = rng.choice(["ribbon", "circle"])
        else: sc["transition"] = rng.choice(["blur", "whip", "whipup", "zoom", "blur"]) if k else "cut"
        if kind in ("cta", "step") and mode != "headshot": sc["transition"] = "ribbon"
        sc["camera"] = rng.choice(["push", "pull", "drift"]) if kind != "tool" else "push"; sc["elements"] = E; S.append(sc)
        if not k: sc.pop("transition", None)
    return {"style": style["id"], "look": style["look"], "captions": True, "scenes": S}

WEAK = set("i you my me one how why day make think better today people he she once free".split())
def suggest(W, D, mode, fmt, styles, prof):
    T = [bare(w["w"]) for w in W]; recent = [v.get("style") for v in prof["videos"][-4:]]; R = []
    for s in styles:
        if mode not in s["media"] or s["engine"].startswith("film") and fmt != "16:9": continue
        hit = sorted({t for t in T if t in s["words"] and t not in WEAK}, key=lambda t: -T.count(t)); dens = sum(T.count(t) for t in hit) / max(len(T), 1) * 100
        sc = min(dens, 6) + .45 * len(hit) + (2.5 if s["id"] == "presenter" else 0) - (4 if s["id"] in recent[-2:] else 1.5 if s["id"] in recent else 0) - (1.2 if s["engine"].startswith("film") else 0)
        R.append((sc, s, [t for t in hit if len(t) > 2][:4], s["id"] in recent))
    return sorted(R, key=lambda r: -r[0])
