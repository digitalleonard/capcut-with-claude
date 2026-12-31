"""What the editor has learned about this person. Kept in ~/.capcut-with-claude/profile.json on this computer and never sent anywhere."""
import datetime, json, os
from pathlib import Path

EMPTY = {"about": {}, "rules": [], "layouts": {}, "videos": []}
def path(home): return Path(os.environ.get("CAPCUT_CLAUDE_PROFILE") or Path(home) / "profile.json")
def load(home):
    p = path(home)
    try: return {**json.loads(json.dumps(EMPTY)), **json.loads(p.read_text(encoding="utf-8"))}
    except FileNotFoundError: return json.loads(json.dumps(EMPTY))
def save(home, d): Path(home).mkdir(parents=True, exist_ok=True); t = path(home).with_suffix(".tmp"); t.write_text(json.dumps(d, indent=1, ensure_ascii=False), encoding="utf-8"); t.replace(path(home))
def nudge(d, kind, layout, by): k = d["layouts"].setdefault(kind, {}); k[layout] = round(max(-3, min(3, k.get(layout, 0) + by)), 2)

def rule(home, text, about=None):
    d = load(home)
    if text and text not in [r["rule"] for r in d["rules"]]: d["rules"].append({"rule": text, "since": str(datetime.date.today())})
    for q in about or []: k, _, v = q.partition("="); d["about"][k.strip()] = v.strip()
    save(home, d); return d

def after_render(home, project, board, name):
    """Learns by itself: a layout you changed after the first plan scores lower for that kind of line, the one you chose scores higher."""
    d = load(home); f = project / "draft.json"; key = str(project); old = next((v for v in d["videos"] if v["project"] == key), None); n = 0
    fin = {s["id"]: s for s in board["scenes"]}; first = {s["id"]: s for s in json.loads(f.read_text(encoding="utf-8"))["scenes"]} if f.exists() else {}
    done = dict((old or {}).get("learned", {}))
    for i, s in first.items():
        a, b, k = s.get("speaker"), fin.get(i, {}).get("speaker"), s.get("kind")
        if not (a and b and k) or not isinstance(a, str) or not isinstance(b, str) or done.get(i) == b: continue
        if i in done and done[i] != b: nudge(d, k, done[i], -.5)
        if a != b: nudge(d, k, a, -.5); nudge(d, k, b, 1); done[i] = b; n += 1
    row = {"project": key, "file": name, "date": str(datetime.date.today()), "style": board.get("style"), "look": board["look"], "seconds": round(board["duration"]), "scenes": len(fin), "learned": done}
    d["videos"] = [v for v in d["videos"] if v["project"] != key] + [row]; d["videos"] = d["videos"][-60:]; save(home, d); return n

def judge(home, project, board, liked, disliked):
    d = load(home); draft = project / "draft.json"; kinds = {s["id"]: s.get("kind") for s in json.loads(draft.read_text(encoding="utf-8"))["scenes"]} if draft.exists() else {}; out = []
    for ids, by in ((liked, 1), (disliked, -1.5)):
        for i in [x for x in (ids or "").split(",") if x]:
            s = next((s for s in board["scenes"] if s["id"] == i), None)
            if not s: out.append(f"no scene called {i}"); continue
            k = s.get("kind") or kinds.get(i) or "plain"
            if isinstance(s.get("speaker"), str): nudge(d, k, s["speaker"], by); out.append(f"{k} lines: '{s['speaker']}' {'more' if by > 0 else 'less'} often")
    save(home, d); return out
