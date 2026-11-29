#!/usr/bin/env python3
"""Deterministic storyboard for 'The Feed' India documentary. Unique cast, chapter-driven sets, beat emotions."""
import json, re

P = "/workspace/india-feed-docu"
txt = open(f"{P}/script.txt", encoding="utf-8").read()
T = json.load(open(f"{P}/timing.json"))
sents = T["sentences"]

script_sents, cur = [], "COLD OPEN"
for ln in txt.split("\n"):
    ln = ln.strip()
    if ln.upper().startswith("CHAPTER ") and ":" in ln or ln == "COLD OPEN":
        cur = ln
    elif ln:
        for x in re.split(r"(?<=[.!?])\s+", ln):
            if x.strip():
                script_sents.append((cur, x.strip()))

def norm(t):
    return re.sub(r"[^a-z0-9]", "", t.lower())

# merge-tolerant chapter mapping: walk engine sentences against script sentences
script_sents_ch = []
j = 0; buf = ""
for s in sents:
    et = norm(s["text"])
    while j < len(script_sents) and norm(script_sents[j][1]) in buf and buf:
        buf = buf.replace(norm(script_sents[j][1]), "", 1); j += 1
    if j < len(script_sents):
        buf += et
    script_sents_ch.append(script_sents[min(j, len(script_sents)-1)][0])
script_sents = script_sents_ch

# UNIQUE CAST — "The Feed" India (never used in any other film)
CAST = {
 "ria":      {"id":"ria","skin":"#D9A876","outfit":"dress","color":"#C9586E","hair":"long","hair_col":"#2A1E18"},
 "agent":    {"id":"agent","skin":"tan","outfit":"suit","color":"#3A3F4A","tie":"#1E7A74","hair":"slick","hair_col":"#14100E"},
 "eng":      {"id":"eng","skin":"fair","outfit":"hoodie","color":"#2E6E6A","hair":"short","hair_col":"#101010","glasses":True,"beard":True},
 "minister": {"id":"minister","skin":"tan","outfit":"suit","color":"#2A3A5E","tie":"#8A2A2A","hair":"grey","hair_col":"#B8B4AC"},
 "teen":     {"id":"teen","skin":"#C98F5E","outfit":"tshirt","color":"#C89A3E","hair":"curly","hair_col":"#161210","hat":"cap","hat_col":"#24354E"},
 "mom":      {"id":"mom","skin":"tan","outfit":"sweater","color":"#8A4A5E","hair":"bun","hair_col":"#3A2A20"},
 "cop":      {"id":"cop","skin":"tan","outfit":"suit","color":"#1E2A3E","tie":"#1E2A3E","hair":"short","hair_col":"#1A1410","moustache":True,"hat":"cap","hat_col":"#1E2A3E"},
}
CH_SET = {
 "COLD OPEN": ("void","night"),
 "CHAPTER ONE: THE VACANT CITY": ("street","day"),
 "CHAPTER TWO: THE MACHINE": ("board","night"),
 "CHAPTER THREE: THE GOLD RUSH": ("office","day"),
 "CHAPTER FOUR: THE DESCENT": ("home","night"),
 "CHAPTER FIVE: WHEN THE FEED KILLS": ("street","day"),
 "CHAPTER SIX: THE BACKLASH": ("board","day"),
 "CHAPTER SEVEN: THE VOTE": ("void","night"),
 "CHAPTER EIGHT: CASE FILES": ("table","day"),
 "CHAPTER NINE: THE MONEY PIPELINE": ("office","night"),
 "CHAPTER TEN: THE SCIENCE OF ATTENTION": ("void","night"),
 "CHAPTER ELEVEN: THE CORRECTION": ("board","day"),
 "CHAPTER TWELVE: THE MIRROR": ("skyline","night"),
}
# per-chapter emotion for ria (primary recurring character)
RIA_EMOTION = {
 "COLD OPEN":"confident","CHAPTER ONE: THE VACANT CITY":"confident","CHAPTER TWO: THE MACHINE":"confident",
 "CHAPTER THREE: THE GOLD RUSH":"confident","CHAPTER FOUR: THE DESCENT":"worried","CHAPTER FIVE: WHEN THE FEED KILLS":"sad",
 "CHAPTER SIX: THE BACKLASH":"worried","CHAPTER SEVEN: THE VOTE":"serious","CHAPTER EIGHT: CASE FILES":"serious",
 "CHAPTER NINE: THE MONEY PIPELINE":"serious","CHAPTER TEN: THE SCIENCE OF ATTENTION":"serious",
 "CHAPTER ELEVEN: THE CORRECTION":"worried","CHAPTER TWELVE: THE MIRROR":"serious",
}
KINDS = ["wide","closeup","wide","icon","wide","table","closeup","wide","counter","wide"]
COLORS = ["cream","gold","red","lime","cream"]
STOP = {"the","a","an","of","to","and","in","that","it","is","was","she","her","his","he","they","them","for","on","with","at","by","but","so","not","from","this","had","has","have","would","could","one","two","are","did","do","case","file"}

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

def find_idx(fragment):
    for s in sents:
        if fragment.lower() in s["text"].lower():
            return s["i"]
    return None

CH_ICON = {}
for frag, ic in [
    ("nineteen point six million views", ("chart_up","19,600,000 VIEWS","gold")),
    ("three hundred and twenty two percent", ("chart_up","+322% CREATORS","lime")),
    ("thirty three hundred crore", ("moneybag","₹3,375 CRORE","gold")),
    ("four hundred ninety and nine hundred ninety nine rupees", ("money","₹390–999/MONTH","gold")),
    ("constant conflict with her over one thing", ("warning","A LIFE OVER REELS","red")),
    ("Mehak and Pari", ("warning","INFLUENCERS ARRESTED","red")),
    ("three hundred feet into a gorge", ("warning","300 FEET","red")),
    ("recommendation system had been specifically tuned", ("target","ALGORITHM RETUNED","lime")),
    ("every view is a vote", ("target","EVERY VIEW = A VOTE","cream")),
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
        ch_emo = RIA_EMOTION.get(ch, "serious")
        if kind == "icon":
            shot["icons"] = [{"name": ["phone","moneybag","warning","target","chart_up","chart_down","lock","book","hourglass","coins"][k % 10],
                              "label": label_for(text), "x": 960, "y": 470, "s": 1.0, "at": word_at(text, group[0])}]
        elif kind == "closeup":
            who = ["ria","agent","eng","ria","minister","mom","teen","ria"][k % 8]
            shot["who"] = who
            shot["side"] = "left" if k % 2 else "right"
            shot["emotion"] = ch_emo if who == "ria" else ["serious","confident","worried","smug"][k % 4]
        elif kind == "table":
            shot["chars"] = [{"id": x, "x": X, "s": 0.72, "face": f, "emotion": e, "pose": "present"}
                             for x, X, f, e in [("ria", 700, 0.35, ch_emo), ("agent", 960, 0.0, "confident"), ("eng", 1220, -0.35, "worried")]]
        elif kind == "counter":
            shot["chars"] = [{"id": ["ria","agent","eng","minister"][k % 4], "x": 960, "s": 0.8, "face": 0.0,
                              "emotion": ch_emo, "pose": "present", "talk": True}]
        else:
            if k % 3 != 0:
                shot["chars"] = [{"id": ["ria","teen","mom","agent","eng","cop"][k % 6], "x": 960, "s": 0.8, "face": 0.2,
                                  "emotion": ch_emo, "pose": ["present","pockets"][k % 2], "talk": True}]
            else:
                shot["chars"] = [{"id": "ria", "x": 760, "s": 0.75, "face": 0.3, "emotion": ch_emo, "pose": "present", "talk": True},
                                 {"id": ["agent","eng","mom"][k % 3], "x": 1180, "s": 0.75, "face": -0.3, "emotion": "serious", "pose": "present"}]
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

json.dump({"title": "The_Feed_How_India's_Internet_Turned_Dark", "mood": "dramatic", "cast": CAST, "shots": shots},
          open(f"{P}/story.json", "w"), indent=1)
print(len(shots), "shots;", len(CH_ICON), "icon beats")
