#!/usr/bin/env python3
"""Cinematic trailer story.json for Nick Leeson (Stickora rules, 30-35s)."""
import json

t = json.load(open("/workspace/leeson-short/timing.json"))
sents = t["sentences"]; N = len(sents)
CAST = {
 "nick": {"id":"nick","skin":"light","outfit":"shirt","color":"#2E4A5E","tie":"#B23A2E","hair":"short","hair_col":"#4A3A2A"},
 "lisa": {"id":"lisa","skin":"fair","outfit":"dress","color":"#8A3A5A","hair":"long","hair_col":"#6A4A2E"},
 "boss": {"id":"boss","skin":"light","outfit":"suit","color":"#3E4A5E","tie":"#2A4A7A","hair":"grey","hair_col":"#8A8A8A"},
}
# (ns, kind, set, time, chars, label, icon)
PLAN = [
 (1,"closeup","void","night",["nick"],"THE NOTE: I'M SORRY",None),          # hook
 (1,"icon","void","night",[],"ACCOUNT 88888","lock"),                        # mystery
 (1,"wide","board","day",["nick","boss"],"THE KING OF SINGAPORE",None),
 (1,"closeup","board","day",["boss"],"NOBODY ASKED WHY",None),
 (1,"icon","void","night",[],"JAPAN SHOOK","warning"),                       # escalation
 (1,"counter","void","night",[],"£800,000,000 SECRET LOSSES",None),
 (1,"icon","void","night",[],"SOLD FOR £1","coins"),                         # climax beat
]
assert sum(p[0] for p in PLAN) == 7
shots = []; si = 0
for (ns, kind, st, tm, chars, lab, icon) in PLAN:
    a, b = si, si + ns; si = b
    sh = {"kind": kind, "s": [a, b - 1], "set": st, "time": tm}
    if kind == "closeup":
        sh["who"] = chars[0]; sh["side"] = "left"; sh["emotion"] = "serious"
    else:
        cs = [{"id": c, "x": 960, "s": 0.85, "face": -0.25 if k == 0 else 0.25, "emotion": "serious", "talk": k == 0} for k, c in enumerate(chars)]
        if cs: sh["chars"] = cs
    if icon: sh["icons"] = [{"name": icon, "label": lab.upper(), "x": 960, "y": 470, "s": 1.0, "at": lab.split()[0].lower()}]
    else:
        sh["labels"] = [{"text": lab.upper(), "at": lab.split()[0].lower(), "x": 960, "y": 560, "size": 64, "color": "cream"}]
    shots.append(sh)
# silent title reveal (climax structure)
shots.append({"kind": "title", "hold": 2.0, "text": "THE TRADER", "sub": "WHO BROKE THE BANK", "size": 130, "bg": "#000000"})
# outro over dramatic scene (sents 7..N-1)
sh = {"kind": "wide", "s": [7, N - 1], "set": "void", "time": "night",
      "chars": [{"id": "nick", "x": 960, "s": 0.85, "face": 0.0, "emotion": "serious", "talk": True}],
      "labels": [{"text": "ONLY PART OF THE STORY", "at": "part", "x": 960, "y": 560, "size": 60, "color": "gold"}]}
shots.append(sh)

json.dump({"fps": 30, "duration": sents[-1]["end"] + 1.0, "mood": "dramatic", "title": "Leeson Trailer",
           "cast": CAST, "shots": shots}, open("/workspace/leeson-short/story.json", "w"), indent=1)
print("shots", len(shots), "sents", N)
