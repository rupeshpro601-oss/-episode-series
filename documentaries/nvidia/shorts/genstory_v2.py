#!/usr/bin/env python3
"""Vertical-safe story.json for Nvidia Short v2 (smuggling)."""
import json, random

t = json.load(open("timing.json"))
sents = t["sentences"] if isinstance(t, dict) else t
N = len(sents)
dur = sents[-1]["end"] + 1.0 if sents else 90.0

CAST = {
    "jensen": {"outfit": "tshirt", "color": "#1A1A1A"},
    "suitie": {},
    "spy": {},
    "cop": {},
}

CH_SET = [("void","night"),("street","day"),("office","day"),("board","day"),("home","night")]

def lbl(i, text, x=960, y=None, size=72, color="cream"):
    return {"text": text.upper(), "at": text.split()[0], "x": x, "y": y or (560 if i%2 else 640),
            "size": size, "color": color}

random.seed(11)
shots = []
i = 0
# shot plan: (n_sents, kind, set_idx, chars, labels, icon)
PLAN = [
    (1,"wide",0,["jensen"],[("THE US BANNED THESE CHIPS",560)]),
    (1,"closeup",0,["jensen"],[("OCTOBER 2022",560)]),
    (1,"icon",2,[],[("NO A100 / NO H100",560)],"brain"),
    (1,"wide",3,["suitie"],[("$77.5 BILLION",560)]),
    (1,"counter",2,[],[("HERE'S HOW",560)],"brain"),
    (2,"table",2,["suitie"],[("STEP 1: FAKE PAPERWORK",600)]),
    (1,"wide",1,["spy"],[("MALAYSIA / SINGAPORE / VIETNAM",620)]),
    (2,"closeup",1,["spy"],[("PAPER SAYS: ASIA",600)]),
    (1,"icon",1,[],[("REALITY: SHENZHEN",560)],"gift"),
    (1,"table",4,["spy"],[("STEP 2: THE HOUSE FARM",600)]),
    (1,"wide",4,["spy"],[("A QUIET SUBURBAN HOUSE",560)]),
    (1,"closeup",4,["spy"],[("INDUSTRIAL POWER",560)]),
    (2,"icon",4,[],[("BANNED GPUs INSIDE",560)],"laptop"),
    (1,"counter",3,[],[("STEP 3: THE MIDDLEMEN",600)]),
    (1,"wide",3,["suitie","spy"],[("HONG KONG MENU",560)]),
    (1,"closeup",3,["suitie"],[("2X THE PRICE",560)]),
    (1,"table",2,["suitie"],[("2025: FRONTIER MODELS",600)]),
    (1,"icon",2,[],[("DEEPSEEK SHOCK",560)],"brain"),
    (2,"counter",3,["jensen"],[("-$593,000,000,000 / ONE DAY",580)]),
    (1,"wide",3,["jensen"],[("THE BIGGEST LOSS / IN HISTORY",600)]),
    (1,"closeup",0,["jensen"],[("THE BAN TIGHTENS",560)]),
    (1,"icon",1,[],[("THE CHIPS STILL FLOW",560)],"laptop"),
    (2,"wide",0,["jensen"],[("ONE BRAIN / EVERYONE PAYS",600)]),
    (1,"closeup",0,["jensen"],[("FULL STORY / ON MY CHANNEL",600)]),
]
assert sum(p[0] for p in PLAN) >= N, (sum(p[0] for p in PLAN), N)
si = 0
for pt in PLAN:
    ns, kind, sidx, chars, labels = pt[:5]
    icon = pt[5] if len(pt) > 5 else None
    a, b = si, min(si + ns, N)
    if a >= N: break
    si = b
    sh = {"kind": kind, "s": [a, b - 1], "set": CH_SET[sidx % len(CH_SET)][0],
          "time": CH_SET[sidx % len(CH_SET)][1]}
    cs = []
    for k, cid in enumerate(chars):
        c = {"id": cid, "x": 960, "s": 0.8, "face": -0.25 if k == 0 else 0.25,
             "emotion": "serious", "talk": k == 0}
        if cid in CAST and CAST[cid]:
            c.update(CAST[cid])
        cs.append(c)
    if kind == "closeup":
        sh["who"] = chars[0]; sh["side"] = "left"; sh["emotion"] = "serious"
    elif cs: sh["chars"] = cs
    if icon: sh["icons"] = [{"name": icon, "x": 960, "y": 420, "s": 1.1}]
    lbs = []
    for j,(text,y) in enumerate(labels):
        l = lbl(i+j, text, 960, y, 66)
        lbs.append(l)
    if lbs: sh["labels"] = lbs
    shots.append(sh)
    i += ns

CAST = {'jensen': {'id': 'jensen', 'skin': 'light', 'outfit': 'tshirt', 'color': '#1A1A1A', 'hair': 'short', 'hair_col': '#2A2A2A'}, 'suitie': {'id': 'suitie', 'skin': 'fair', 'outfit': 'suit', 'color': '#2E3440', 'hair': 'short', 'hair_col': '#3A2E22'}, 'spy': {'id': 'spy', 'skin': 'light', 'outfit': 'hoodie', 'color': '#4A3B2A', 'hair': 'short', 'hair_col': '#22201C'}}
json.dump({"fps": 30, "duration": dur, "mood": "dramatic", "title": "NVIDIA Short v2", "cast": CAST, "shots": shots}, open("story.json","w"), indent=1)
print("shots", len(shots), "sents", N, "dur", round(dur,1))
