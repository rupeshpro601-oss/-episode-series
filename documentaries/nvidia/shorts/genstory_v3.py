#!/usr/bin/env python3
"""Vertical-safe story.json for Nvidia Short v3 (Jensen rules)."""
import json

t = json.load(open("timing.json"))
sents = t["sentences"] if isinstance(t, dict) else t
N = len(sents)
dur = sents[-1]["end"] + 1.0 if sents else 80.0

CAST = {
 "jensen": {"id":"jensen","skin":"light","outfit":"tshirt","color":"#1A1A1A","hair":"short","hair_col":"#2A2A2A"},
 "suitie": {"id":"suitie","skin":"fair","outfit":"suit","color":"#2E3440","hair":"short","hair_col":"#3A2E22"},
 "emp": {"id":"emp","skin":"light","outfit":"hoodie","color":"#4A5A6E","hair":"short","hair_col":"#3A2A1A"},
}
CH = [("void","night"),("office","day"),("board","day"),("home","night"),("street","day")]

# (ns, kind, set_idx, chars, labels, icon)
PLAN = [
 (1,"wide",0,["jensen"],[("WHY NVIDIA NEEDS / THIS ONE MAN",560)]),
 (1,"closeup",0,["jensen"],[("1997: ALMOST FIRED",560)]),
 (1,"wide",2,["jensen"],[("$4 TRILLION",560)]),
 (1,"table",1,[],[("RULE 1: NO 1-ON-1s",600)]),
 (1,"wide",1,["jensen","suitie","emp"],[("50+ DIRECT REPORTS",580)]),
 (1,"wide",1,["jensen","suitie","emp"],[("EVERYTHING / IN FRONT OF EVERYONE",600)]),
 (1,"closeup",1,["jensen"],[("NO POLITICS",560)]),
 (1,"counter",2,[],[("RULE 2: EMAIL THE TOP",600)]),
 (1,"icon",1,[],[("ANY EMPLOYEE / TO JENSEN",560)],"laptop"),
 (1,"closeup",1,["emp"],[("NO FILTERED BAD NEWS",560)]),
 (1,"icon",1,[],[("5 WORDS = TROUBLE",560)],"warning"),
 (1,"table",2,[],[("RULE 3: TOP OF THE ORG",600)]),
 (1,"counter",2,["suitie"],[("30 LAYERS / NOT 60",580)]),
 (1,"icon",2,[],[("ONE HOP, NOT SIX",560)],"clock"),
 (1,"wide",1,["jensen"],[("FASTER / THAN STARTUPS",600)]),
 (1,"closeup",0,["jensen"],[("THE LEATHER JACKET",560)]),
 (1,"icon",1,[],[("15 YEARS / SAME JACKET",560)],"calendar"),
 (1,"counter",1,[],[("ONE DECISION / REMOVED FOREVER",580)]),
 (1,"wide",4,["jensen"],[("2023: BACK TO DENNY'S",600)]),
 (1,"closeup",0,["jensen"],[("PAIN AND SUFFERING",560)]),
 (1,"wide",1,["jensen"],[("REMOVE JENSEN = / REMOVE THE BETS",600)]),
 (1,"icon",1,[],[("NO CUDA",560)],"lock"),
 (1,"icon",1,[],[("NO AI CHIPS",560)],"brain"),
 (1,"icon",1,[],[("NO NVIDIA",560)],"chart_down"),
 (1,"closeup",0,["jensen"],[("FULL FILM / ON MY CHANNEL",600)]),
]
assert sum(p[0] for p in PLAN) == N, (sum(p[0] for p in PLAN), N)
si = 0; shots = []
for (ns, kind, sidx, chars, labels, *icon) in PLAN:
    a, b = si, min(si + ns, N); si = b
    sh = {"kind": kind, "s": [a, b - 1], "set": CH[sidx % len(CH)][0], "time": CH[sidx % len(CH)][1]}
    if kind == "closeup":
        sh["who"] = chars[0]; sh["side"] = "left"; sh["emotion"] = "serious"
    else:
        cs = [{"id": c, "x": 960, "s": 0.8, "face": -0.25 if k == 0 else 0.25, "emotion": "serious", "talk": k == 0} for k, c in enumerate(chars)]
        if cs: sh["chars"] = cs
    if icon: sh["icons"] = [{"name": icon[0], "x": 960, "y": 420, "s": 1.1}]
    lbs = [{"text": tx.upper(), "at": tx.split()[0].lower(), "x": 960, "y": y, "size": 64, "color": "cream"} for tx, y in labels]
    if lbs: sh["labels"] = lbs
    shots.append(sh)

json.dump({"fps": 30, "duration": dur, "mood": "dramatic", "title": "NVIDIA Short v3", "cast": CAST, "shots": shots}, open("story.json","w"), indent=1)
print("shots", len(shots), "sents", N, "dur", round(dur,1))
