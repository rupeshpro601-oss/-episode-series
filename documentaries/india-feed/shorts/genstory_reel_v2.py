#!/usr/bin/env python3
"""India reel v2 — per Stickora Master Short Prompt: scene variety, real environments, beat-matched emotions."""
import json

t = json.load(open("/workspace/india-reel/timing.json"))
sents = t["sentences"]; N = len(sents)
CAST = {
 "ria":   {"id":"ria","skin":"#D9A876","outfit":"dress","color":"#C9586E","hair":"long","hair_col":"#2A1E18"},
 "agent": {"id":"agent","skin":"tan","outfit":"suit","color":"#3A3F4A","tie":"#1E7A74","hair":"slick","hair_col":"#14100E"},
 "cop":   {"id":"cop","skin":"tan","outfit":"suit","color":"#1E2A3E","tie":"#1E2A3E","hair":"short","hair_col":"#1A1410","moustache":True,"hat":"cap","hat_col":"#1E2A3E"},
 "teen":  {"id":"teen","skin":"#C98F5E","outfit":"tshirt","color":"#C89A3E","hair":"curly","hair_col":"#161210","hat":"cap","hat_col":"#24354E"},
}
# (ns, kind, set, time, chars, label, icon, emo)
PLAN = [
 (1,"closeup","home","night",["ria"],"19,000,000 BY MORNING",None,"confident"),
 (1,"icon","board","night",[],"THE MACHINE LEARNED","phone",None),
 (1,"wide","office","night",["ria","agent"],"THE MONEY MOVED",None,"smug"),
 (1,"wide","street","day",["cop","teen"],"POLICE. ARRESTS. OUTRAGE.",None,"worried"),
 (1,"icon","board","day",[],"WHAT HAPPENED NEXT?","hourglass",None),
]
assert sum(p[0] for p in PLAN) == N - 1, (sum(p[0] for p in PLAN), N)
shots = []; si = 0
for (ns, kind, st, tm, chars, lab, icon, emo) in PLAN:
    a, b = si, min(si + ns, N - 1); si = b
    sh = {"kind": kind, "s": [a, b - 1], "set": st, "time": tm}
    if kind == "closeup":
        sh["who"] = chars[0]; sh["side"] = "left"; sh["emotion"] = emo
    else:
        cs = [{"id": c, "x": 960, "s": 0.85, "face": -0.25 if k == 0 else 0.25,
               "emotion": emo or "serious", "talk": k == 0} for k, c in enumerate(chars)]
        if cs: sh["chars"] = cs
    if icon:
        sh["icons"] = [{"name": icon, "label": lab.upper(), "x": 960, "y": 470, "s": 1.0,
                        "at": lab.split()[0].lower().strip(".,?!")}]
    else:
        sh["labels"] = [{"text": lab.upper(), "at": lab.split()[0].lower().strip(".,?!"),
                         "x": 960, "y": 560, "size": 62, "color": "cream"}]
    shots.append(sh)
# CTA outro: wide skyline night, ria turns to camera
shots.append({"kind": "wide", "s": [N - 1, N - 1], "set": "skyline", "time": "night",
      "chars": [{"id": "ria", "x": 960, "s": 0.85, "face": 0.0, "emotion": "serious", "talk": True}],
      "labels": [{"text": "ONLY PART OF THE STORY", "at": "part", "x": 960, "y": 560, "size": 58, "color": "gold"}]})
# title reveal (curiosity gap, no answer)
shots.append({"kind": "title", "hold": 1.4, "text": "THE FEED", "sub": "WHO SILENCED A BILLION PHONES?", "size": 104, "bg": "#000000"})
json.dump({"fps": 30, "duration": sents[-1]["end"] + 1.0, "mood": "dramatic", "title": "The Feed Reel v2",
           "cast": CAST, "shots": shots}, open("/workspace/india-reel/story.json", "w"), indent=1)
print("shots", len(shots), "sents", N)
