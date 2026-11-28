#!/usr/bin/env python3
"""Cinematic 30-35s trailer story.json for Nvidia (Stickora rules)."""
import json

t = json.load(open("timing.json"))
sents = t["sentences"] if isinstance(t, dict) else t
N = len(sents)
CAST = {
 "jensen": {"id":"jensen","skin":"light","outfit":"tshirt","color":"#1A1A1A","hair":"short","hair_col":"#2A2A2A"},
 "chris": {"id":"chris","skin":"light","outfit":"shirt","color":"#3A4A5E","hair":"short","hair_col":"#2E2620"},
 "suitie": {"id":"suitie","skin":"fair","outfit":"suit","color":"#2E3440","hair":"short","hair_col":"#3A2E22"},
 "emp": {"id":"emp","skin":"light","outfit":"hoodie","color":"#4A5A6E","hair":"short","hair_col":"#3A2A1A"},
}
# (ns, kind, set, time, chars, labels, icon)
PLAN = [
 (1,"wide","void","night",["jensen"],[("30 DAYS",540)],None),
 (1,"closeup","void","night",["jensen"],[("THAT'S ALL / NVIDIA HAD LEFT",580)],None),
 (1,"table","table","night",["jensen","chris"],[("A DINER BOOTH / $40,000",580)],None),
 (1,"closeup","table","night",["suitie"],[("NOBODY BELIEVED THEM",560)],None),
 (1,"icon","void","night",[],[("FIRST CHIP: FAILED",560)],"warning"),
 (1,"wide","board","day",["suitie"],[("THE CUSTOMER WALKED",560)],None),
 (1,"counter","void","night",[],[("THE MONEY RAN OUT",560)],None),
 (1,"wide","office","day",["emp","jensen"],[("A BET SO CRAZY",560)],None),
 (1,"icon","void","night",[],[("THE MACHINE / THAT RUNS AI",580)],"brain"),
]
assert sum(p[0] for p in PLAN) == 9
shots = []; si = 0
for (ns, kind, st, tm, chars, labels, icon) in PLAN:
    a, b = si, si + ns; si = b
    sh = {"kind": kind, "s": [a, b - 1], "set": st, "time": tm}
    if kind == "closeup":
        sh["who"] = chars[0]; sh["side"] = "left"; sh["emotion"] = "serious"
    else:
        cs = [{"id": c, "x": 960, "s": 0.85, "face": -0.25 if k == 0 else 0.25, "emotion": "serious", "talk": k == 0} for k, c in enumerate(chars)]
        if cs: sh["chars"] = cs
    if icon: sh["icons"] = [{"name": icon, "x": 960, "y": 420, "s": 1.1}]
    if labels:
        sh["labels"] = [{"text": tx.upper(), "at": tx.split()[0].lower(), "x": 960, "y": y, "size": 68, "color": "cream"} for tx, y in labels]
    shots.append(sh)
# silent title reveal
shots.append({"kind": "title", "hold": 2.6, "text": "NVIDIA", "sub": "THE COMPANY THAT ALMOST DIED", "size": 150, "bg": "#000000"})
# final dramatic scene over outro lines 9-10
sh = {"kind": "wide", "s": [9, N - 1], "set": "void", "time": "night",
      "chars": [{"id": "jensen", "x": 960, "s": 0.85, "face": 0.0, "emotion": "confident", "talk": True}],
      "labels": [{"text": "ONLY PART OF THE STORY", "at": "part", "x": 960, "y": 560, "size": 60, "color": "gold"}]}
shots.append(sh)

json.dump({"fps": 30, "duration": sents[-1]["end"] + 1.0, "mood": "dramatic", "title": "NVIDIA Trailer", "cast": CAST, "shots": shots}, open("story.json","w"), indent=1)
print("shots", len(shots), "sents", N)
