#!/usr/bin/env python3
"""The Feed reel v3 — deaths & arrests angle, cliffhanger ending. Scene variety per master short prompt."""
import json

t = json.load(open("/workspace/india-reel3/timing.json"))
sents = t["sentences"]; N = len(sents)
CAST = {
 "ria":   {"id":"ria","skin":"#D9A876","outfit":"dress","color":"#C9586E","hair":"long","hair_col":"#2A1E18"},
 "agent": {"id":"agent","skin":"tan","outfit":"suit","color":"#3A3F4A","tie":"#1E7A74","hair":"slick","hair_col":"#14100E"},
 "cop":   {"id":"cop","skin":"tan","outfit":"suit","color":"#1E2A3E","tie":"#1E2A3E","hair":"short","hair_col":"#1A1410","moustache":True,"hat":"cap","hat_col":"#1E2A3E"},
 "eng":   {"id":"eng","skin":"fair","outfit":"hoodie","color":"#2E6E6A","hair":"short","hair_col":"#101010","glasses":True,"beard":True},
 "teen":  {"id":"teen","skin":"#C98F5E","outfit":"tshirt","color":"#C89A3E","hair":"curly","hair_col":"#161210","hat":"cap","hat_col":"#24354E"},
}
PLAN = [
 (1,"icon","void","night",[],"HER LAST VIDEO","warning",None),      # s0 waterfall death — respectful, no victim depicted
 (1,"icon","board","night",[],"ONE LANGUAGE\: REACTION","phone",None),  # s1
 (1,"wide","office","night",["ria","agent"],"OUTRAGE PAYS",None,"smug"),  # s2
 (1,"wide","street","day",["cop","teen"],"CREATORS ARRESTED",None,"worried"),  # s3
 (1,"icon","board","day",[],"ONE DECISION","hourglass",None),      # s4 cliffhanger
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
        sh["icons"] = [{"name": icon, "label": lab.upper().replace("\\:", ":"), "x": 960, "y": 470, "s": 1.0,
                        "at": lab.split()[0].lower().strip(".,?!").replace("\\", "")}]
    else:
        sh["labels"] = [{"text": lab.upper(), "at": lab.split()[0].lower().strip(".,?!"),
                         "x": 960, "y": 560, "size": 62, "color": "cream"}]
    shots.append(sh)
shots.append({"kind": "wide", "s": [N - 1, N - 1], "set": "skyline", "time": "night",
      "chars": [{"id": "eng", "x": 960, "s": 0.85, "face": 0.0, "emotion": "worried", "talk": True}],
      "labels": [{"text": "ONLY PART OF THE STORY", "at": "part", "x": 960, "y": 560, "size": 58, "color": "gold"}]})
shots.append({"kind": "title", "hold": 1.2, "text": "THE FEED", "sub": "WHAT SILENCED A BILLION PHONES?", "size": 104, "bg": "#000000"})
json.dump({"fps": 30, "duration": sents[-1]["end"] + 1.0, "mood": "dramatic", "title": "The Feed Reel v3",
           "cast": CAST, "shots": shots}, open("/workspace/india-reel3/story.json", "w"), indent=1)
print("shots", len(shots), "sents", N)
