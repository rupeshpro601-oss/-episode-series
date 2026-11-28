#!/usr/bin/env python3
"""Deterministic storyboard for Nick Leeson film: shots per 1-2 sentences, chapter-driven sets/labels."""
import json, re

P = "/workspace/leeson-docu"
txt = open(f"{P}/script.txt", encoding="utf-8").read()
T = json.load(open(f"{P}/timing.json"))
sents = T["sentences"]

script_sents, cur = [], "COLD OPEN"
for ln in txt.split("\n"):
    if ln.startswith("# "):
        cur = ln[2:].strip()
    else:
        for x in re.split(r"(?<=[.!?])\s+", ln.strip()):
            if x.strip():
                script_sents.append(cur)
assert len(script_sents) == len(sents), (len(script_sents), len(sents))

# UNIQUE CAST (new characters for this film)
CAST = {
 "nick": {"id":"nick","skin":"light","outfit":"shirt","color":"#2E4A5E","tie":"#B23A2E","hair":"short","hair_col":"#4A3A2A"},
 "lisa": {"id":"lisa","skin":"fair","outfit":"dress","color":"#8A3A5A","hair":"long","hair_col":"#6A4A2E"},
 "boss": {"id":"boss","skin":"light","outfit":"suit","color":"#3E4A5E","tie":"#2A4A7A","hair":"grey","hair_col":"#8A8A8A"},
 "auditor": {"id":"auditor","skin":"light","outfit":"suit","color":"#4A4A52","tie":"#5A5A2A","hair":"short","hair_col":"#5A4A3A"},
 "trader": {"id":"trader","skin":"light","outfit":"jacket","color":"#B23A2E","hair":"short","hair_col":"#3A3A2A"},
 "gov": {"id":"gov","skin":"light","outfit":"suit","color":"#2A2A32","tie":"#7A1F2B","hair":"bald"},
 "japan": {"id":"japan","skin":"tan","outfit":"suit","color":"#3A3A44","tie":"#8A6A1E","hair":"short","hair_col":"#22201E"},
 "cop": {"id":"cop","skin":"light","outfit":"uniform","color":"#26304A","hair":"short","hair_col":"#2A2A2A"},
}
CH_SET = {
 "COLD OPEN": ("void","night"), "CHAPTER ONE: THE BACKGROUND": ("home","day"),
 "CHAPTER TWO: THE ACCOUNT": ("office","day"), "CHAPTER THREE: THE BET": ("board","day"),
 "CHAPTER FOUR: THE PEOPLE WHO LOOKED AWAY": ("office","day"), "CHAPTER FIVE: THE CLIMAX": ("board","day"),
 "CHAPTER SIX: THE AFTERMATH": ("table","day"), "CHAPTER SEVEN: THE LESSON": ("void","night"),
}
CH_ICON = {}  # filled after sentence mapping below
KINDS = ["wide","closeup","wide","icon","wide","table","closeup","wide","counter","wide"]
COLORS = ["cream","gold","red","lime","cream"]
STOP = {"the","a","an","of","to","and","in","that","it","is","was","he","his","her","they","them","for","on","with","at","by","but","so","not","from","this","had","has","have","would","could","one","two","are","did","do"}

def label_for(text):
    words = re.sub(r"[^A-Za-z0-9 $,%.\-]", "", text).split()
    key = [w for w in words if w.lower().strip(".,") not in STOP and len(w) > 2]
    if not key:
        key = words[-3:] or ["..."]
    return " ".join(key[:4]).upper().rstrip(".")[:26]

def word_at(text, s):
    ws = [w["w"].strip(".,!?").lower() for w in s["words"]]
    for cand in text.lower().strip(".,!?").split():
        if cand in ws:
            return cand
    return ws[len(ws)//2] if ws else "the"

# find key icon sentence indices by text
def find_idx(fragment):
    for s in sents:
        if fragment.lower() in s["text"].lower():
            return s["i"]
    return None

CH_ICON = {}
for frag, ic in [
    ("88888", ("lock","ACCOUNT 88888","red")),
    ("Nikkei 225, Japan's stock index, wobbled", ("chart_up","NIKKEI 225","gold")),
    ("straddle", ("money","THE STRADDLE","lime")),
    ("ten percent of the entire bank's profit", ("moneybag","10% OF PROFIT","gold")),
    ("two hundred and eight million pounds of losses", ("warning","-£208,000,000","red")),
    ("Kobe", ("warning","KOBE EARTHQUAKE","red")),
    ("eight hundred million pounds", ("money","£800,000,000 SENT","red")),
    ("insolvent", ("chart_down","BANK DEAD","red")),
    ("For one pound", ("coins","SOLD FOR £1","gold")),
    ("Subscribe to Stickora", ("target","SUBSCRIBE","lime")),
]:
    i = find_idx(frag)
    if i is not None and i not in CH_ICON:
        CH_ICON[i] = ic

shots, k, group = [], 0, []
for s in sents:
    group.append(s)
    last = s["i"] == sents[-1]["i"]
    long_sent = len(s["text"].split()) > 16
    if len(group) == 2 or (len(group) == 1 and (last or long_sent)):
        a, b = group[0]["i"], group[-1]["i"]
        text = " ".join(x["text"] for x in group)
        ch = script_sents[a]
        kind = KINDS[k % len(KINDS)]
        st, tm = CH_SET.get(ch, ("void", "night"))
        shot = {"kind": kind, "s": [a, b]}
        if st:
            shot["set"] = st; shot["time"] = tm
        if kind == "icon":
            shot["icons"] = [{"name": ["clock","moneybag","warning","target","chart_up","chart_down","lock","book","phone","hourglass","coins"][k % 11],
                              "label": label_for(text), "x": 960, "y": 470, "s": 1.0, "at": word_at(text, group[0])}]
        elif kind == "closeup":
            shot["who"] = ["nick","boss","auditor","nick","trader","gov","japan","nick"][k % 8]
            shot["side"] = "left" if k % 2 else "right"
            shot["emotion"] = ["confident","serious","smug","worried","sad","calm"][k % 6]
        elif kind == "table":
            shot["chars"] = [{"id": x, "x": X, "s": 0.72, "face": f, "emotion": "serious", "pose": "present"}
                             for x, X, f in [("nick", 700, 0.35), ("boss", 960, 0.0), ("auditor", 1220, -0.35)]]
        elif kind == "counter":
            shot["chars"] = [{"id": ["nick","boss","auditor","gov"][k % 4], "x": 960, "s": 0.8, "face": 0.0,
                              "emotion": "serious", "pose": "present", "talk": True}]
        else:
            if k % 3 != 0:
                shot["chars"] = [{"id": ["nick","trader","lisa","boss","auditor","gov"][k % 6], "x": 960, "s": 0.8, "face": 0.2,
                                  "emotion": ["confident","serious","smug"][k % 3], "pose": ["present","pockets"][k % 2], "talk": True}]
            else:
                shot["chars"] = [{"id": "nick", "x": 760, "s": 0.75, "face": 0.3, "emotion": "confident", "pose": "present", "talk": True},
                                 {"id": ["lisa","boss","trader"][k % 3], "x": 1180, "s": 0.75, "face": -0.3, "emotion": "serious", "pose": "present"}]
            col = COLORS[k % len(COLORS)]
            lab = label_for(text)
            shot["labels"] = [{"text": lab, "at": word_at(text, group[0]), "x": 480 if k % 2 else 1440,
                               "y": 640, "size": 92 if len(lab) < 12 else 78, "color": col}]
        if a in CH_ICON:
            ic = CH_ICON[a]
            shot["kind"] = "icon"
            shot.pop("chars", None); shot.pop("who", None); shot.pop("labels", None); shot.pop("side", None); shot.pop("emotion", None)
            shot["icons"] = [{"name": ic[0], "label": ic[1], "x": 960, "y": 470, "s": 1.0, "at": word_at(ic[1], group[0])}]
        shots.append(shot)
        k += 1
        group = []

json.dump({"title": "Nick_Leeson_The_Trader_Who_Broke_The_Bank", "mood": "dramatic", "cast": CAST, "shots": shots},
          open(f"{P}/story.json", "w"), indent=1)
print(len(shots), "shots;", len(CH_ICON), "icons")
