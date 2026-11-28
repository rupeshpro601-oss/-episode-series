#!/usr/bin/env python3
"""Leeson trailer v2: continuous narration, no mid-video gaps; title only at the end."""
import json

t = json.load(open("/workspace/leeson-short2/timing.json"))
sents = t["sentences"]; N = len(sents)
CAST = {
 "nick": {"id":"nick","skin":"light","outfit":"shirt","color":"#2E4A5E","tie":"#B23A2E","hair":"short","hair_col":"#4A3A2A"},
 "boss": {"id":"boss","skin":"light","outfit":"suit","color":"#3E4A5E","tie":"#2A4A7A","hair":"grey","hair_col":"#8A8A8A"},
 "japan": {"id":"japan","skin":"tan","outfit":"suit","color":"#3A3A44","tie":"#8A6A1E","hair":"short","hair_col":"#22201E"},
}
# (ns, kind, set, time, chars, label, icon)
PLAN = [
 (2,"closeup","void","night",["nick"],"1995: A TRADER VANISHES",None),
 (1,"wide","board","day",["nick","boss"],"BARINGS: BRITAIN'S OLDEST BANK",None),
 (2,"icon","void","night",[],"SECRET ACCOUNT 88888","lock"),
 (1,"counter","office","day",["nick"],"HE DOUBLED. LONDON PAID.",None),
 (1,"icon","void","night",[],"EARTHQUAKE: CRASH","warning"),
 (1,"table","board","day",["nick","boss"],"SOLD FOR £1","coins"),
]
assert sum(p[0] for p in PLAN) == 8, "PLAN must cover sents 0-7"
shots = []; si = 0
for (ns, kind, st, tm, chars, lab, icon) in PLAN:
    a, b = si, min(si + ns, N - 2); si = b
    sh = {"kind": kind, "s": [a, b - 1], "set": st, "time": tm}
    if kind == "closeup":
        sh["who"] = chars[0]; sh["side"] = "left"; sh["emotion"] = "serious"
    else:
        cs = [{"id": c, "x": 960, "s": 0.85, "face": -0.25 if k == 0 else 0.25, "emotion": "serious", "talk": k == 0} for k, c in enumerate(chars)]
        if cs: sh["chars"] = cs
    if icon:
        sh["icons"] = [{"name": icon, "label": lab.upper(), "x": 960, "y": 470, "s": 1.0, "at": lab.split()[0].split(":")[0].split()[0].lower()}]
    else:
        sh["labels"] = [{"text": lab.upper(), "at": lab.split()[0].lower(), "x": 960, "y": 560, "size": 62, "color": "cream"}]
    shots.append(sh)
# final outro shot: sents N-2, N-1 ("But this is only part..." + "Watch ... Stickora.")
sh = {"kind": "wide", "s": [N - 2, N - 1], "set": "void", "time": "night",
      "chars": [{"id": "nick", "x": 960, "s": 0.85, "face": 0.0, "emotion": "serious", "talk": True}],
      "labels": [{"text": "ONLY PART OF THE STORY", "at": "part", "x": 960, "y": 560, "size": 58, "color": "gold"}]}
shots.append(sh)
# silent title reveal at the VERY END (no mid-video gaps)
shots.append({"kind": "title", "hold": 1.6, "text": "THE TRADER", "sub": "WHO BROKE THE BANK", "size": 120, "bg": "#000000"})

json.dump({"fps": 30, "duration": sents[-1]["end"] + 1.0, "mood": "dramatic", "title": "Leeson Trailer v2",
           "cast": CAST, "shots": shots}, open("/workspace/leeson-short2/story.json", "w"), indent=1)
print("shots", len(shots), "sents", N)
