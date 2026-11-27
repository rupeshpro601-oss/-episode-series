#!/usr/bin/env python3
"""Deterministic storyboard: shots per 1-2 sentences, chapter-driven sets/labels. -> story.json"""
import json, re

P = "/workspace/nvidia-docu"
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
assert len(script_sents) == len(sents)

CAST = {
 "jensen": {"id":"jensen","skin":"light","outfit":"tshirt","color":"#1A1A1A","hair":"short","hair_col":"#3A3A3A"},
 "chris": {"id":"chris","skin":"light","outfit":"tshirt","color":"#3A4A5A","hair":"short","hair_col":"#6A5A44"},
 "curtis": {"id":"curtis","skin":"fair","outfit":"shirt","color":"#4A3A2E","hair":"bald","glasses":True},
 "suitie": {"id":"suitie","skin":"light","outfit":"suit","color":"#3E4A5E","tie":"#7A1F2B","hair":"short","hair_col":"#5A4A3A"},
 "board": {"id":"board","skin":"light","outfit":"suit","color":"#565B63","tie":"#332F2A","hair":"bald"},
 "amd": {"id":"amd","skin":"light","outfit":"suit","color":"#2E3A2E","tie":"#8A6A1E","hair":"short","hair_col":"#4A453E"},
 "spy": {"id":"spy","skin":"olive","outfit":"suit","color":"#26292E","tie":"#5A1A1A","hair":"short","hair_col":"#2A2A2A"},
 "researcher": {"id":"researcher","skin":"light","outfit":"hoodie","color":"#5A5F6E","hair":"short","hair_col":"#8A6A4A"},
}
CH_SET = {
 "COLD OPEN": ("void","night"), "CHAPTER ONE": ("home","day"), "CHAPTER TWO": ("office","day"),
 "CHAPTER THREE": ("office","night"), "CHAPTER FOUR": ("office","day"), "CHAPTER FIVE": ("office","day"),
 "CHAPTER SIX": ("board","day"), "CHAPTER SEVEN": ("street","night"), "CHAPTER EIGHT": ("board","day"),
 "CHAPTER NINE": ("void","night"), "EPILOGUE": ("void","night"), "OUTRO": ("street","day"),
}
CH_ICON = {  # absolute sentence index -> (icon,label,color)
 64: ("bulb","APRIL 5, 1993","lime"),
 118: ("warning","THIRTY DAYS","red"),
 176: ("brain","CUDA","gold"),
 258: ("chart_up","ALEXNET 2012","lime"),
 300: ("moneybag","$4,000,000,000,000","gold"),
 342: ("lock","CHIPS BANNED","red"),
 402: ("target","80%+ SHARE","gold"),
}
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
            shot["icons"] = [{"name": ["clock","moneybag","brain","warning","target","chart_up","lock","book","bulb","phone","hourglass"][k % 11],
                              "label": label_for(text), "x": 960, "y": 470, "s": 1.0, "at": word_at(text, group[0])}]
        elif kind == "closeup":
            shot["who"] = ["jensen","suitie","researcher","jensen","spy","amd","board","jensen"][k % 8]
            shot["side"] = "left" if k % 2 else "right"
            shot["emotion"] = ["confident","serious","smug","worried","sad","calm"][k % 6]
        elif kind == "table":
            shot["chars"] = [{"id": x, "x": X, "s": 0.72, "face": f, "emotion": "serious", "pose": "present"}
                             for x, X, f in [("jensen", 700, 0.35), ("board", 960, 0.0), ("suitie", 1220, -0.35)]]
        elif kind == "counter":
            shot["chars"] = [{"id": ["jensen","suitie","spy","researcher"][k % 4], "x": 960, "s": 0.8, "face": 0.0,
                              "emotion": "serious", "pose": "present", "talk": True}]
        else:
            if k % 3 != 0:
                shot["chars"] = [{"id": ["jensen","spy","amd","researcher","suitie","jensen"][k % 6], "x": 960, "s": 0.8, "face": 0.2,
                                  "emotion": ["confident","serious","smug"][k % 3], "pose": ["present","pockets"][k % 2], "talk": True}]
            else:
                shot["chars"] = [{"id": "jensen", "x": 760, "s": 0.75, "face": 0.3, "emotion": "confident", "pose": "present", "talk": True},
                                 {"id": ["chris","curtis","suitie"][k % 3], "x": 1180, "s": 0.75, "face": -0.3, "emotion": "serious", "pose": "present"}]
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

json.dump({"title": "Nvidia_The_Company_That_Almost_Died", "mood": "dramatic", "cast": CAST, "shots": shots},
          open(f"{P}/story.json", "w"), indent=1)
print(len(shots), "shots")
