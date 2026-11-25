"""Build story.json for the 35-minute documentary from script.txt + timing.json."""
import json, re, sys

P = "/workspace/docu-35m"

CARDS = [
    {"match": "COLD OPEN", "text": "THE CHIP KING", "sub": "TRUE TALL TALES", "hold": 2.4},
    {"match": "CHAPTER ONE", "text": "CHAPTER ONE", "sub": "A FIVE HUNDRED DOLLAR BET", "hold": 2.4},
    {"match": "CHAPTER TWO", "text": "CHAPTER TWO", "sub": "THE CHIP THAT ATE THE WORLD", "hold": 2.4},
    {"match": "CHAPTER THREE", "text": "CHAPTER THREE", "sub": "THE WOMAN FROM BEIJING", "hold": 2.4},
    {"match": "CHAPTER FOUR", "text": "CHAPTER FOUR", "sub": "ELEVEN DAYS, PART ONE", "hold": 2.4},
    {"match": "CHAPTER FIVE", "text": "CHAPTER FIVE", "sub": "THE WAR ROOM", "hold": 2.4},
    {"match": "CHAPTER SIX", "text": "CHAPTER SIX", "sub": "YOUR MONEY", "hold": 2.4},
    {"match": "CHAPTER SEVEN", "text": "CHAPTER SEVEN", "sub": "LESSONS FROM A CRASH", "hold": 2.4},
    {"match": "CHAPTER EIGHT", "text": "CHAPTER EIGHT", "sub": "BACK AT THE DINER", "hold": 2.4},
]
RAW = open(P + "/script.txt", encoding="utf-8").read().splitlines()

JENSEN = {"id": "jensen", "skin": "tan", "outfit": "suit", "color": "#2A2E33", "shirt": "#E8E4DC",
          "tie": "#8FD23F", "hair": "short", "hair_col": "#2A241E", "glasses": True}
ALICE = {"id": "alice", "skin": "fair", "outfit": "dress", "color": "#C8242C", "hair": "long", "hair_col": "#17130F"}
KRESS = {"id": "kress", "skin": "light", "outfit": "suit", "color": "#5B5B66", "tie": "#2F6B4E",
         "hair": "bun", "hair_col": "#9A8F86", "glasses": True}
PRES = {"id": "pres", "skin": "tan", "outfit": "suit", "color": "#3B4660", "tie": "#B03A2E",
        "hair": "slick", "hair_col": "#E8C86A"}
BOARD = {"id": "board", "skin": "light", "outfit": "suit", "color": "#6B5A44", "tie": "#332F2A",
         "hair": "bald"}
CAST = {"jensen": JENSEN, "alice": ALICE, "kress": KRESS, "pres": PRES, "board": BOARD}

def C(idx, x=900, s=1.0, face=-0.2, emotion="neutral", pose="idle", talk=False, enter=None, exit=None, beats=None, walk=None):
    d = {"id": idx, "x": x, "s": s, "face": face, "emotion": emotion, "pose": pose, "talk": talk}
    for k, v in (("enter", enter), ("exit", exit), ("beats", beats), ("walk", walk)):
        if v is not None: d[k] = v
    return d

def L(text, at=None, **kw):
    d = {"text": text}
    if at is not None: d["at"] = at
    d.update(kw); return d

PATCHES = [
    # ---- COLD OPEN ----
    ("taking down a plaque", {"kind": "wide", "set": "street", "shop": "DINER", "time": "dusk",
                              "chars": [C("jensen", 960, 0.8, emotion="calm", pose="pockets", face=0.3)],
                              "tag": "SAN JOSE 2026"}),
    ("grew out of that booth", {"kind": "table", "items": [{"type": "photo", "text": "THE BOOTH, 2023"}],
                                "hand": "jensen"}),
    ("worth more than the country of japan", {"kind": "counter", "time": "night",
                                              "value": {"from": 5600000000000, "to": 5700000000000, "prefix": "$", "short": True, "at": 0},
                                              "caption": "NVIDIA, THIS MONTH", "icon": "chart_up"}),
    ("because of a spy story", {"kind": "closeup", "who": "jensen", "side": "left", "set": "office",
                                "emotion": "worried", "labels": [L("A SPY STORY", at="spy", color="red", size=130)]}),
    ("you probably own a piece", {"kind": "icon", "icons": [{"name": "moneybag", "label": "YOUR MONEY", "at": "own"}]}),
    ("eleven days, two trillion", {"kind": "list", "number": "11", "text": "DAYS", "who": "jensen",
                                   "emotion": "worried", "badge": "red"}),
    ("phone call from the white house", {"kind": "wide", "set": "office", "time": "night",
                                         "chars": [C("pres", 640, talk=True, emotion="confident",
                                                     beats=[{"at": "called", "pose": "point"}]),
                                                  C("board", 1280, emotion="nervous", pose="pockets")]}),
    ("nine hundred fifty billion", {"kind": "counter", "time": "night",
                                    "value": {"from": 0, "to": 950000000000, "prefix": "$", "short": True, "at": 0},
                                    "caption": "IN ONE DAY", "icon": "moneybag",
                                    "compare": {"text": "MORE THAN TESLA", "icon": "car", "at": "tesla"}}),
    ("forty billion dollars an hour", {"kind": "wide", "set": "void", "time": "night",
                                       "chars": [C("jensen", 960, 0.9, emotion="shocked", pose="arms_crossed")],
                                       "labels": [L("$40B / HOUR", at="hour", color="red", size=130)]}),
    ("you have to understand the beginning", {"kind": "closeup", "who": "jensen", "side": "right",
                                              "set": "street", "time": "day", "emotion": "calm",
                                              "labels": [L("WHERE IT STARTED", at="start", color="lime")]}),
    # ---- CHAPTER ONE ----
    ("washes dishes and never gets sick", {"kind": "skyline", "tag": "SAN JOSE 1993"}),
    ("calls him the chip king", {"kind": "closeup", "who": "jensen", "side": "left",
                                 "set": "office", "time": "day", "emotion": "smug",
                                 "lower_third": {"name": "JENSEN HUANG", "sub": "THE CHIP KING", "at": "jensen"},
                                 "labels": [L("THE CHIP KING", at="king", color="lime", size=140)]}),
    ("same black leather jacket", {"kind": "wide", "set": "office", "era": "modern", "wall": "plum",
                                   "time": "day", "chars": [C("jensen", 960, pose="present", emotion="confident")]}),
    ("scrubbed toilets at a denny's", {"kind": "wide", "set": "street", "shop": "DINER", "time": "day",
                                       "chars": [C("jensen", 700, 0.7, emotion="tired", pose="present")]}),
    ("boarding school in kentucky", {"kind": "map", "places": [{"name": "TAIWAN"}, {"name": "KENTUCKY"}],
                                     "vehicle": "plane", "at": "kentucky"}),
    ("thrown into the pool", {"kind": "closeup", "who": "jensen", "side": "left", "set": "home",
                              "emotion": "angry", "labels": [L("DON'T DROWN", at="pool", color="cream")]}),
    ("skipping two grades", {"kind": "icon", "icons": [{"name": "book", "label": "TOP OF THE CLASS", "at": "grades"},
                                                       {"name": "target", "label": "OREGON STATE", "at": "state"}]}),
    ("bottomless coffee", {"kind": "wide", "set": "street", "shop": "DINER", "time": "day",
                           "chars": [C("jensen", 820, 0.85, pose="present", emotion="happy"),
                                     C("board", 1180, 0.85, emotion="happy", pose="present")],
                           "labels": [L("$1.75 COFFEE", at="coffee", color="lime")]}),
    ("puts up about five hundred dollars", {"kind": "counter", "time": "day",
                                            "value": {"from": 0, "to": 500, "prefix": "$", "at": 0},
                                            "caption": "THE STARTING BET", "icon": "moneybag"}),
    ("almost named it nvision", {"kind": "table", "items": [{"type": "letter", "title": "NAME SEARCH",
                                                             "text": "NVISION - TAKEN"}], "hand": "jensen"}),
    ("bet the company that the toy", {"kind": "versus", "left": {"who": "board", "title": "A TOY",
                                                                 "emotion": "smug", "at": "toy"},
                                      "right": {"who": "jensen", "title": "THE FUTURE",
                                                "emotion": "confident", "pose": "point", "at": "future"}}),
    ("one payroll away from dying", {"kind": "counter", "time": "night",
                                     "value": {"from": 30, "to": 30, "prefix": "", "suffix": " DAYS", "at": 0},
                                     "caption": "CASH LEFT", "icon": "hourglass"}),
    ("giant american software company calls", {"kind": "table", "items": [{"type": "contract", "title": "CONSOLE DEAL",
                                                                           "text": "SIGNED"}], "hand": "jensen",
                                               "stamp": {"text": "SAVED", "at": "contract", "color": "red"}}),
    ("sells graphics cards to people", {"kind": "crowd", "count": 16, "emotion": "happy", "set": "street",
                                        "highlight": "jensen", "at": "cards"}),
]

PATCHES += [
    # ---- CHAPTER TWO ----
    ("show you around", {"kind": "wide", "set": "office", "era": "old", "wall": "sand", "time": "day",
                         "chars": [C("jensen", 960, pose="explain", emotion="happy", talk=True)]}),
    ("processor, the brain", {"kind": "icon", "icons": [{"name": "brain", "label": "THE PROCESSOR", "at": "brain"},
                                                        {"name": "laptop", "label": "THE GRAPHICS CHIP", "text": "GPU", "at": "eyes"}]}),
    ("loud, hot, and unprofitable", {"kind": "counter", "time": "day",
                                     "value": {"from": 2000000000, "to": 4000000000, "prefix": "$", "short": True, "at": 0},
                                     "caption": "NVIDIA'S VALUE, 2006", "icon": "chart_up"}),
    ("insane and won't work", {"kind": "closeup", "who": "jensen", "side": "right", "set": "office",
                               "emotion": "determined", "pose": "explain",
                               "labels": [L("IT WON'T WORK", at="insane", color="cream")]}),
    ("call the project cuda", {"kind": "table", "items": [{"type": "letter", "title": "PROJECT MEMO",
                                                           "text": "CUDA"}], "hand": "jensen"}),
    ("sixteen thousand companies are invited", {"kind": "counter", "time": "day",
                                                "value": {"from": 0, "to": 16000, "at": 0},
                                                "caption": "INVITED. ALL SAID NO.", "icon": "calendar"}),
    ("crash of two thousand eight", {"kind": "counter", "time": "night",
                                     "value": {"from": 40, "to": 3, "prefix": "$", "at": 0},
                                     "caption": "SHARE PRICE, 2008", "icon": "chart_down",
                                     "compare": {"text": "DOWN 92%", "icon": "warning", "at": "three"}}),
    ("imagine owning that stock", {"kind": "closeup", "who": "board", "side": "left", "set": "office",
                                   "emotion": "sad", "labels": [L("YOU LOST 92%", at="ninety", color="red")]}),
    ("reading the research on neural networks", {"kind": "table", "items": [{"type": "newspaper",
                                                                             "title": "A RESEARCH PAPER",
                                                                             "text": "TEACHING MACHINES TO SEE"}],
                                                 "hand": "jensen", "ring_at": "neural"}),
    ("three researchers in toronto", {"kind": "map", "places": [{"name": "TORONTO"}, {"name": "SILICON VALLEY"}],
                                      "vehicle": "plane", "at": "toronto"}),
    ("wins the image competition", {"kind": "chart", "board": "chalk", "time": "night",
                                    "chart": {"type": "bar", "values": [74, 85, 63], "labels": ["TEAM A", "TEAM B", "THE GAMING CARDS"],
                                              "title": "THE 2012 CONTEST", "highlight": 2, "at": "margin"}}),
    ("every ai lab on earth starts buying", {"kind": "crowd", "count": 20, "emotion": "excited", "set": "void",
                                             "highlight": "jensen", "at": "buying"}),
    ("not for games, for brains", {"kind": "closeup", "who": "jensen", "side": "right", "set": "office",
                                   "emotion": "smug", "labels": [L("NOT GAMES. BRAINS.", at="brains", color="gold")]}),
    ("carries the first box", {"kind": "walk", "set": "street", "chars": [C("jensen", walk=[300, 1500])],
                               "props": [{"icon": "gift", "x": 1400, "y": 700, "s": 0.7, "at": "box"}],
                               "tag": "SAN FRANCISCO · 2016"}),
    ("that lab becomes openai", {"kind": "wide", "set": "office", "time": "night", "wall": "green",
                                 "chars": [C("board", 760, pose="present", emotion="excited", talk=True),
                                           C("jensen", 1220, pose="present", emotion="happy")],
                                 "labels": [L("OPENAI", at="openai", color="lime", size=130)]}),
    ("releases chatgpt", {"kind": "icon", "icons": [{"name": "laptop", "label": "NOVEMBER 2022",
                                                     "text": "CHATGPT", "at": "chatgpt"}]}),
    ("entire internet suddenly needs", {"kind": "counter", "time": "night",
                                        "value": {"from": 0, "to": 100, "prefix": "", "suffix": "%", "at": 0},
                                        "caption": "OF AI RUNS ON ONE COMPANY", "icon": "chart_up"}),
    ("microsoft buys hundreds of thousands", {"kind": "table", "items": [{"type": "phone",
                                                                          "messages": ["MICROSOFT: WE NEED MORE",
                                                                                       "GOOGLE: US TOO",
                                                                                       "AMAZON: ALL OF THEM"]}],
                                              "hand": "jensen"}),
    ("picks and shovels of the gold rush", {"kind": "icon", "icons": [{"name": "target", "label": "SELL SHOVELS", "at": "gold"}]}),
    ("one trillion dollars in twenty twenty three", {"kind": "chart", "board": "chalk", "time": "night",
                                                     "chart": {"type": "line", "values": [1, 2, 3, 5.7],
                                                               "labels": ["2023", "2024", "2025", "OCT 2026"],
                                                               "title": "NVIDIA'S VALUE", "unit": "$", "suffix": "T",
                                                               "highlight": 3, "show_values": True, "at": "trillion"}}),
    ("peaks at five point seven trillion", {"kind": "counter", "time": "night",
                                            "value": {"from": 5000000000000, "to": 5700000000000, "prefix": "$", "short": True, "at": 0},
                                            "caption": "ALL TIME HIGH, OCT 6", "icon": "chart_up"}),
    ("bigger than the entire stock market", {"kind": "closeup", "who": "jensen", "side": "left",
                                             "set": "office", "time": "night", "emotion": "confident",
                                             "labels": [L("$5.7T", at="seven", color="gold", size=160)]}),
    ("greatest business run in history", {"kind": "wide", "set": "board", "time": "day",
                                          "chars": [C("jensen", 960, pose="celebrate", emotion="excited")],
                                          "stamp": {"text": "RECORD", "at": "record", "color": "lime"}}),
    ("obviously, nothing can go wrong", {"kind": "closeup", "who": "jensen", "side": "right",
                                         "set": "office", "time": "night", "emotion": "smug",
                                         "labels": [L("RIGHT?", at="wrong", color="red")]}),
    # ---- CHAPTER THREE ----
    ("her name is alice huang", {"kind": "closeup", "who": "alice", "side": "right", "set": "office",
                                 "time": "night", "emotion": "calm",
                                 "lower_third": {"name": "ALICE HUANG", "sub": "NO RELATION", "at": "alice"},
                                 "labels": [L("NO RELATION", at="relation", color="cream")]}),
    ("built two careers", {"kind": "versus", "left": {"who": "alice", "title": "TV PRODUCER",
                                                      "emotion": "neutral", "at": "producer"},
                           "right": {"who": "alice", "title": "CHIP COLUMNIST",
                                     "emotion": "smug", "at": "columns"}}),
    ("state broadcaster in beijing", {"kind": "skyline", "tag": "BEIJING", "time": "night"}),
    ("shows up in singapore", {"kind": "map", "places": [{"name": "BEIJING"}, {"name": "SINGAPORE"}],
                               "vehicle": "plane", "at": "singapore"}),
    ("accounting office for asian trade", {"kind": "skyline", "tag": "SINGAPORE", "time": "day"}),
    ("registered as megaspeed", {"kind": "table", "items": [{"type": "contract", "title": "REGISTERED",
                                                             "text": "MEGASPEED"}], "hand": "alice",
                                 "stamp": {"text": "SINGAPORE", "at": "registered", "color": "lime"}}),
    ("husband, kang wei", {"kind": "wide", "set": "street", "shop": "OFFICES", "time": "day",
                           "chars": [C("alice", 760, 0.9, emotion="happy", pose="present"),
                                     C("jensen", 1220, 0.9, emotion="happy", pose="present")],
                           "labels": [L("KANG WEI", at="kang", color="cream", size=100),
                                      L("HUSBAND · DIRECTOR", at="director", color="cream", size=70)]}),
    ("they become friendly", {"kind": "closeup", "who": "alice", "side": "left", "set": "street",
                              "time": "dusk", "emotion": "smug",
                              "labels": [L("FRIENDLY.", at="friendly", color="pink", size=150)]}),
    ("worth four point eight billion", {"kind": "counter", "time": "night",
                                        "value": {"from": 0, "to": 4800000000, "prefix": "$", "short": True, "at": 0},
                                        "caption": "IN DEALS", "icon": "moneybag"}),
    ("america bans the export", {"kind": "table", "items": [{"type": "letter", "title": "EXPORT CONTROLS",
                                                             "text": "TOP CHIPS: BANNED"}],
                                 "hand": "board", "stamp": {"text": "BANNED", "at": "bans", "color": "red"}}),
    ("singapore's chip imports suddenly explode", {"kind": "counter", "time": "day",
                                                   "value": {"from": 18000000000, "to": 37000000000, "prefix": "$", "short": True, "at": 0},
                                                   "caption": "SINGAPORE IMPORTS, 2024", "icon": "chart_up"}),
    ("only about one fifth", {"kind": "icon", "icons": [{"name": "warning", "label": "1 IN 5 STAYS", "at": "fifth"}]}),
    ("singapore arrests several people", {"kind": "table", "items": [{"type": "newspaper",
                                                                      "title": "THE STRAITS PAPER",
                                                                      "text": "FRAUD CASE: SERVERS MISSING"}],
                                          "hand": "board", "stamp": {"text": "ARRESTED", "at": "fraud", "color": "red"}}),
    ("someone is laundering compute", {"kind": "closeup", "who": "board", "side": "left", "set": "office",
                                       "emotion": "angry",
                                       "labels": [L("LAUNDERING", at="laundering", color="red")]})
    ,
    ("asset of china's ministry", {"kind": "versus", "left": {"who": "alice", "title": "BUSINESSWOMAN",
                                                              "emotion": "neutral", "at": "business"},
                                    "right": {"who": "alice", "title": "ASSET?",
                                              "emotion": "worried", "pose": "facepalm", "at": "spy"},
                                    "colors": ["#BFD9F2", "#F6C7B6"]}),
    ("crown jewels", {"kind": "icon", "icons": [{"name": "lock", "label": "THE CROWN JEWELS", "at": "jewels"},
                                                {"name": "target", "label": "THE KING", "at": "king"}]}),
    ("that's the crowbar theory", {"kind": "wide", "set": "void", "time": "night",
                                   "chars": [C("alice", 700, 0.8, emotion="worried", pose="pockets"),
                                             C("jensen", 1220, 0.8, emotion="neutral", pose="present")],
                                   "stamp": {"text": "THE CROWBAR", "at": "crowbar", "color": "red"}}),
    ("no evidence in the public record", {"kind": "closeup", "who": "alice", "side": "right",
                                          "set": "office", "time": "day", "emotion": "calm",
                                          "labels": [L("NO PROOF.", at="proof", color="green", size=140)]}),
    ("access is the currency", {"kind": "table", "items": [{"type": "receipt",
                                                            "rows": [["DINNERS", "4"], ["CALLS", "23"],
                                                                     ["FAVORS", "?"], ["TOTAL", "0 CRIMES"]],
                                                            "text": "THE ACCESS LEDGER"}], "hand": "alice"}),
    ("cnn reports the intelligence doesn't show", {"kind": "table", "items": [{"type": "newspaper",
                                                                               "title": "CNN",
                                                                               "text": "NO PROOF SHE ACTED AS A SPY"}],
                                                    "hand": "board", "ring_at": "proof"}),
    ("fbi case stays open", {"kind": "table", "items": [{"type": "letter", "title": "FEDERAL BUREAU OF INVESTIGATION",
                                                         "text": "CASE STATUS: OPEN"}],
                             "hand": "board", "stamp": {"text": "OPEN", "at": "open", "color": "red"}}),
    ("the stock is sitting at an all time high", {"kind": "counter", "time": "night",
                                                  "value": {"from": 5500000000000, "to": 5700000000000, "prefix": "$", "short": True, "at": 0},
                                                  "caption": "STILL AT THE PEAK", "icon": "chart_up"}),
    ("jensen keeps taking her calls", {"kind": "closeup", "who": "jensen", "side": "left",
                                       "set": "office", "time": "night", "emotion": "nervous",
                                       "props": [{"icon": "phone", "x": 1500, "y": 700, "s": 0.8, "at": "calls"}]}),
]

PATCHES += [
    # ---- CHAPTER FOUR ----
    ("new york times publishes the story", {"kind": "table", "items": [{"type": "newspaper",
                                                                        "title": "THE NEW YORK TIMES",
                                                                        "text": "SPIES WATCHED CHIP KING'S FRIEND"}],
                                            "hand": "board", "ring_at": "spies",
                                            "tag": "OCT 29"}),
    ("on every trading desk", {"kind": "crowd", "count": 18, "emotion": "shocked", "set": "void",
                               "highlight": "jensen", "at": "trading"}),
    ("chart starts to bleed", {"kind": "chart", "board": "chalk", "time": "night",
                               "chart": {"type": "line", "values": [5.7, 5.5, 5.3], "labels": ["OCT 6", "OCT 29"],
                                         "title": "THE BLEED", "unit": "$", "suffix": "T",
                                         "trend": "down", "highlight": 1, "at": "bleed"}}),
    ("loses two hundred billion dollars in a day", {"kind": "counter", "time": "night",
                                                    "value": {"from": 0, "to": 200000000000, "prefix": "$", "short": True, "at": 0},
                                                    "caption": "GONE BY LUNCH", "icon": "chart_down",
                                                    "compare": {"text": "NIKE + McDONALD'S", "icon": "money", "at": "lunch"}}),
    ("boards don't run on press releases", {"kind": "closeup", "who": "board", "side": "left",
                                            "set": "office", "time": "night", "emotion": "angry",
                                            "labels": [L("INVESTIGATE.", at="investigate", color="red")]}),
    ("outside law firm", {"kind": "table", "items": [{"type": "letter", "title": "OUTSIDE COUNSEL",
                                                      "text": "ENGAGED"}], "hand": "board"}),
    ("reported something quieter", {"kind": "table", "items": [{"type": "newspaper",
                                                                "title": "A TRADE PAPER",
                                                                "text": "AN AFFAIR?"}], "hand": "board",
                                    "stamp": {"text": "RUMOR", "at": "rumor", "color": "lime"}}),
    ("november the eighth", {"kind": "table", "items": [{"type": "letter", "title": "INTERNAL MEMO",
                                                         "text": "AN APOLOGY"}], "hand": "jensen",
                             "tag": "NOV 8"}),
    ("apology letter to every nvidia employee", {"kind": "table", "items": [{"type": "letter",
                                                                             "title": "TO ALL EMPLOYEES",
                                                                             "text": "I AM SORRY"}],
                                                 "hand": "jensen", "ring_at": "sorry"}),
    ("he admits the affair", {"kind": "closeup", "who": "jensen", "side": "left", "set": "office",
                              "time": "night", "emotion": "sad", "talk": True,
                              "labels": [L("HE ADMITS IT", at="admits", color="red", size=120)]}),
    ("second call the law firm makes", {"kind": "closeup", "who": "board", "side": "right",
                                        "set": "office", "time": "night", "emotion": "shocked",
                                        "labels": [L("A SECOND ONE?", at="second", color="red")]}),
    ("executive who reported directly", {"kind": "wide", "set": "office", "time": "night", "wall": "teal",
                                         "chars": [C("jensen", 860, emotion="worried", pose="pockets"),
                                                   C("kress", 1240, emotion="shocked", pose="arms_crossed")],
                                         "labels": [L("INSIDE THE COMPANY", at="inside", color="red")]}),
    ("against nvidia's own written ethics rules", {"kind": "table", "items": [{"type": "letter",
                                                                               "title": "CODE OF CONDUCT",
                                                                               "text": "RULE 7: BROKEN"}],
                                                   "hand": "board", "stamp": {"text": "BROKEN", "at": "rules", "color": "red"}}),
    ("one foreign, one internal", {"kind": "versus", "left": {"who": "alice", "title": "ONE FOREIGN",
                                                              "emotion": "worried", "at": "foreign"},
                                   "right": {"who": "kress", "title": "ONE INTERNAL",
                                             "emotion": "angry", "at": "internal"}}),
    ("becomes about power", {"kind": "closeup", "who": "jensen", "side": "left", "set": "void",
                             "time": "night", "emotion": "worried",
                             "labels": [L("POWER.", at="power", color="red", size=170)]}),
    ("hands in his resignation", {"kind": "table", "items": [{"type": "letter", "title": "RESIGNATION",
                                                              "text": "SIGNED"}], "hand": "jensen",
                                  "stamp": {"text": "RESIGNED", "at": "resignation", "color": "red"}}),
    ("they accept it", {"kind": "wide", "set": "board", "time": "night",
                        "chars": [C("board", 760, emotion="serious", pose="present"),
                                  C("board", 1180, emotion="serious", pose="present")],
                        "stamp": {"text": "UNANIMOUS", "at": "unanimously", "color": "red"}}),
    ("he still shows up to work", {"kind": "walk", "set": "street", "chars": [C("jensen", walk=[300, 1450])],
                                   "time": "day", "labels": [L("DAY AFTER", at="morning", color="lime")]}),
    ("nobody has told the employees", {"kind": "crowd", "count": 16, "emotion": "nervous", "set": "void",
                                       "at": "employees"}),
    ("no chief executive", {"kind": "wide", "set": "office", "time": "night", "wall": "grey",
                            "chars": [C("kress", 960, emotion="worried", pose="pockets")],
                            "labels": [L("WHO IS IN CHARGE?", at="charge", color="cream")]}),
    ("lost two point seven trillion dollars", {"kind": "counter", "time": "night",
                                               "value": {"from": 0, "to": 2700000000000, "prefix": "$", "short": True, "at": 0},
                                               "caption": "FROM THE PEAK", "icon": "chart_down",
                                               "compare": {"text": "ONE WHOLE BRITISH ECONOMY", "icon": "house", "at": "british"}}),
    ("one hundred thousand dollars of nvidia at the top", {"kind": "counter", "time": "night",
                                                           "value": {"from": 100000, "to": 53000, "prefix": "$", "at": 0},
                                                           "caption": "YOUR $100K, SIX WEEKS", "icon": "chart_down"}),
    ("your pension felt that", {"kind": "icon", "icons": [{"name": "house", "label": "YOUR PENSION FELT IT", "at": "pension"}]}),
    ("one person becomes the company", {"kind": "closeup", "who": "jensen", "side": "right",
                                        "set": "void", "time": "night", "emotion": "worried",
                                        "labels": [L("ONE MAN = THE COMPANY", at="company", color="cream")]}),
]

PATCHES += [
    # ---- CHAPTER FIVE ----
    ("war room assembles", {"kind": "wide", "set": "office", "time": "night", "wall": "green",
                            "chars": [C("board", 760, emotion="worried", pose="explain"),
                                      C("board", 1180, emotion="nervous", pose="phone")],
                            "labels": [L("THE WAR ROOM", at="war", color="lime")]}),
    ("strangest call of all", {"kind": "table", "items": [{"type": "phone",
                                                           "messages": ["INVESTOR: WE OWN 5%",
                                                                        "SENATOR: KEEP BEATING CHINA"]}],
                               "hand": "board"}),
    ("titled bring jensen back", {"kind": "table", "items": [{"type": "letter", "title": "AN OPEN LETTER",
                                                              "text": "BRING JENSEN BACK"}],
                                  "hand": "board", "ring_at": "bring"}),
    ("one hundred seventy eight thousand", {"kind": "counter", "time": "day",
                                            "value": {"from": 0, "to": 178000, "at": 0},
                                            "caption": "SIGNATURES IN 4 DAYS", "icon": "chart_up",
                                            "compare": {"text": "THREE SOLD-OUT STADIUMS", "icon": "target", "at": "stadiums"}}),
    ("elon musk calls", {"kind": "table", "items": [{"type": "phone",
                                                     "messages": ["MUSK: I'LL VOUCH",
                                                                  "ALTMAN: CALL ME",
                                                                  "NADELLA: RENEW NOW"]}],
                         "hand": "board"}),
    ("colette kress, the finance chief", {"kind": "closeup", "who": "kress", "side": "right",
                                          "set": "office", "time": "day", "emotion": "worried", "talk": True,
                                          "lower_third": {"name": "COLETTE KRESS", "sub": "FINANCE CHIEF", "at": "kress"}}),
    ("cathedral in a hurricane", {"kind": "wide", "set": "office", "time": "day", "wall": "blue",
                                  "chars": [C("kress", 960, pose="explain", emotion="worried")],
                                  "labels": [L("DIPLOMATS. CUSTOMERS. BOARD.", at="diplomats", color="cream")]}),
    ("one affair is survivable", {"kind": "wide", "set": "board", "time": "night",
                                  "chars": [C("kress", 700, emotion="serious", pose="present",
                                              beats=[{"at": "survivable", "pose": "shrug"}]),
                                            C("board", 1240, emotion="serious", pose="arms_crossed",
                                              beats=[{"at": "two", "pose": "point"}])],
                                  "labels": [L("TWO? THAT'S A BOARD MEETING.", at="two", color="red", size=90)]}),
    ("spies are the story the public wants", {"kind": "closeup", "who": "board", "side": "left",
                                              "set": "board", "time": "night", "emotion": "serious",
                                              "labels": [L("THE REAL REASON", at="reason", color="cream")]}),
    ("chips are the new oil", {"kind": "icon", "icons": [{"name": "moneybag", "label": "WHEELS AND REELS", "at": "money"},
                                                         {"name": "laptop", "label": "THE NEW OIL", "at": "oil"}]}),
    ("the president makes a call", {"kind": "skyline", "tag": "WASHINGTON", "time": "dusk"}),
    ("we're a country of second chances", {"kind": "closeup", "who": "pres", "side": "left",
                                           "set": "office", "time": "day", "emotion": "confident", "talk": True,
                                           "labels": [L("SECOND CHANCES", at="second", color="gold", size=130)]}),
    ("patriot and a national treasure", {"kind": "closeup", "who": "pres", "side": "right",
                                         "set": "office", "time": "day", "emotion": "happy",
                                         "labels": [L("A NATIONAL TREASURE", at="treasure", color="lime")]}),
    ("day one,", {"kind": "icon", "icons": [{"name": "calendar", "text": "DAY 1", "top": "DAY", "at": "day"}]}),
    ("day two,", {"kind": "wide", "set": "office", "time": "day", "wall": "plum",
                  "chars": [C("kress", 960, emotion="worried", pose="explain")],
                  "labels": [L("DAY 2", at="two", color="red"), L("50,000 NAMES", at="names", color="lime", size=90)]}),
    ("day three,", {"kind": "closeup", "who": "board", "side": "left", "set": "office", "time": "day",
                    "emotion": "angry", "labels": [L("DAY 3", at="three", color="red")]}),
    ("day four,", {"kind": "table", "items": [{"type": "phone",
                                               "messages": ["CUSTOMER: OUR CONTRACTS ARE WITH YOU"]}],
                   "hand": "board", "labels": [L("DAY 4", at="four", color="red")]}),
    ("day five,", {"kind": "table", "items": [{"type": "newspaper", "title": "A LEAK",
                                               "text": "SPY FILE THINNER THAN HEADLINES"}],
                   "hand": "board", "labels": [L("DAY 5", at="five", color="red")]})
    ,
    ("day six,", {"kind": "closeup", "who": "jensen", "side": "right", "set": "office", "time": "day",
                  "emotion": "tired", "labels": [L("DAY 6", at="six", color="red")]}),
    ("day seven,", {"kind": "crowd", "count": 20, "emotion": "excited", "set": "void", "highlight": "jensen",
                    "at": "hundred", "labels": [L("DAY 7 · 100,000", at="seven", color="lime")]}),
    ("day eight,", {"kind": "wide", "set": "office", "time": "day",
                    "chars": [C("pres", 640, emotion="confident", pose="point"),
                              C("board", 1240, emotion="nervous", pose="pockets")],
                    "labels": [L("DAY 8", at="eight", color="red")]})
    ,
    ("day nine,", {"kind": "closeup", "who": "board", "side": "left", "set": "office", "time": "night",
                   "emotion": "nervous", "labels": [L("DAY 9 · SECURITY CHECK", at="nine", color="cream")]}),
    ("day ten,", {"kind": "table", "items": [{"type": "letter", "title": "FROM WASHINGTON",
                                              "text": "NO SECURITY RISK"}],
                  "hand": "board", "stamp": {"text": "CLEAR", "at": "risk", "color": "lime"},
                  "labels": [L("DAY 10", at="ten", color="red")]}),
    ("day eleven,", {"kind": "wide", "set": "board", "time": "day",
                     "chars": [C("board", 760, emotion="serious", pose="present"),
                               C("jensen", 1220, 0.85, enter="right", emotion="calm", pose="present")],
                     "labels": [L("DAY 11 · THE VOTE", at="eleven", color="gold")]}),
    ("board reinstates jensen", {"kind": "wide", "set": "board", "time": "day",
                                 "chars": [C("board", 700, emotion="happy", pose="present"),
                                           C("jensen", 1220, 0.9, emotion="confident", pose="celebrate")],
                                 "stamp": {"text": "REINSTATED", "at": "reinstates", "color": "red"},
                                 "tag": "NOV 23"}),
    ("gains nine hundred fifty billion", {"kind": "counter", "time": "night",
                                          "value": {"from": 0, "to": 950000000000, "prefix": "$", "short": True, "at": 0},
                                          "caption": "IN ONE DAY", "icon": "moneybag",
                                          "compare": {"text": "MORE THAN TESLA", "icon": "car", "at": "tesla"}}),
    ("biggest single day gain", {"kind": "closeup", "who": "jensen", "side": "left", "set": "void",
                                 "emotion": "shocked", "pose": "celebrate",
                                 "labels": [L("HISTORY.", at="history", color="gold", size=160)]}),
    ("yearly output of switzerland", {"kind": "closeup", "who": "board", "side": "right", "set": "office",
                                      "emotion": "shocked",
                                      "labels": [L("> SWITZERLAND", at="switzerland", color="lime", size=110)]}),
    ("fastest unfire in corporate history", {"kind": "wide", "set": "void", "time": "night",
                                             "chars": [C("jensen", 960, pose="celebrate", emotion="excited")],
                                             "stamp": {"text": "UNFIRED", "at": "unfire", "color": "lime"}}),
    ("eleven days actually cost", {"kind": "closeup", "who": "kress", "side": "left", "set": "office",
                                   "time": "night", "emotion": "tired",
                                   "labels": [L("THE BILL?", at="bill", color="cream")]}),
    ("nobody involved was punished", {"kind": "closeup", "who": "board", "side": "right", "set": "board",
                                      "time": "day", "emotion": "smug",
                                      "labels": [L("NO PUNISHMENT", at="punished", color="red")]}),
    ("bent him back into place", {"kind": "wide", "set": "void", "time": "night",
                                  "chars": [C("jensen", 960, emotion="neutral", pose="idle"),
                                            C("board", 620, 0.7, emotion="smug", pose="point")],
                                  "labels": [L("TOO VALUABLE TO STOP", at="machine", color="gold")]}),
    ("remember that feeling", {"kind": "closeup", "who": "jensen", "side": "left", "set": "void",
                               "time": "night", "emotion": "neutral", "face": 0.2,
                               "labels": [L("REMEMBER THIS", at="feeling", color="cream")]}),
]

PATCHES += [
    # ---- CHAPTER SIX ----
    ("let's talk about you", {"kind": "closeup", "who": "jensen", "side": "right", "set": "void",
                              "time": "night", "emotion": "neutral", "face": 0.2,
                              "labels": [L("NOW, YOU.", at="you", color="lime", size=150)]}),
    ("pension statement", {"kind": "icon", "icons": [{"name": "house", "label": "YOUR PENSION", "at": "pension"},
                                                     {"name": "book", "label": "YOUR STATEMENT", "at": "statement"}]}),
    ("every big index fund owns nvidia", {"kind": "icon", "icons": [{"name": "chart_up", "label": "INDEX FUNDS", "at": "index"}]}),
    ("seven percent of the entire", {"kind": "counter", "time": "day",
                                     "value": {"from": 0, "to": 7, "suffix": "%", "at": 0},
                                     "caption": "OF THE S&P 500", "icon": "chart_up"}),
    ("world's pension funds lost it", {"kind": "crowd", "count": 20, "emotion": "sad", "set": "void",
                                       "at": "world"}),
    ("you didn't sign anything", {"kind": "closeup", "who": "jensen", "side": "left", "set": "void",
                                  "time": "night", "emotion": "smug",
                                  "labels": [L("THAT'S THE TRICK", at="trick", color="red")]}),
    ("your pension bought nvidia", {"kind": "table", "items": [{"type": "receipt",
                                                                "rows": [["YOUR PENSION", "$10,000"],
                                                                         ["INTO NVIA", "$700"],
                                                                         ["INTO MEGASPEED CHIPS", "???"]],
                                                                "text": "FOLLOW THE MONEY"}],
                                   "hand": "jensen"}),
    ("tied, in intelligence files", {"kind": "map", "places": [{"name": "SILICON VALLEY"}, {"name": "SINGAPORE"},
                                                               {"name": "BEIJING"}],
                                     "vehicle": "plane", "at": "files"}),
    ("nobody has proven a leak", {"kind": "closeup", "who": "board", "side": "right", "set": "office",
                                  "time": "day", "emotion": "serious",
                                  "labels": [L("UNPROVEN", at="proven", color="cream")]}),
    ("it's a ledger", {"kind": "icon", "icons": [{"name": "book", "label": "IT'S A LEDGER", "at": "ledger"}]}),
    ("they can't sell", {"kind": "closeup", "who": "board", "side": "left", "set": "office",
                         "time": "day", "emotion": "nervous",
                         "labels": [L("MUST BUY", at="must", color="red")]})
    ,
    ("borrow money to buy chips", {"kind": "wide", "set": "void", "time": "night",
                                   "chars": [C("jensen", 960, pose="explain", emotion="happy")],
                                   "labels": [L("CHIPS", at="chips", color="lime"),
                                              L("PROFITS", at="brilliant", color="gold"),
                                              L("BORROWING", at="borrow", color="cream")]}),
    ("spies, asset, and foreign agency", {"kind": "crowd", "count": 16, "emotion": "nervous", "set": "void",
                                          "at": "panics"}),
    ("loop unwinds in reverse", {"kind": "chart", "board": "chalk", "time": "night",
                                 "chart": {"type": "line", "values": [5.7, 3.0, 5.7], "labels": ["PEAK", "LOW", "NOW"],
                                           "title": "THE LOOP", "unit": "$", "suffix": "T",
                                           "trend": "down", "highlight": 2, "at": "loop"}}),
    ("you just never get the phone call", {"kind": "closeup", "who": "jensen", "side": "right",
                                           "set": "void", "time": "night", "emotion": "neutral",
                                           "labels": [L("NO CALL FOR YOU.", at="call", color="cream")]}),
    # ---- CHAPTER SEVEN (LESSONS) ----
    ("write down what this story teaches", {"kind": "title", "text": None, "sub": None, "hold": 0}),
    ("rule one, image is a balance sheet", {"kind": "list", "number": "1", "text": "IMAGE IS A BALANCE SHEET",
                                            "who": "jensen", "emotion": "serious", "badge": "red"}),
    ("not one chip was broken", {"kind": "closeup", "who": "jensen", "side": "left", "set": "void",
                                 "time": "night", "emotion": "neutral",
                                 "labels": [L("CHIPS: FINE", at="fine", color="lime"),
                                            L("PRICE: -40%", at="forty", color="red")]})
    ,
    ("rule two, the machine is bigger", {"kind": "list", "number": "2", "text": "THE MACHINE > THE MAN",
                                         "who": "board", "emotion": "serious", "badge": "gold"}),
    ("rule three", {"kind": "list", "number": "3", "text": "WATCH YOUR STATEMENT",
                    "who": "jensen", "emotion": "neutral", "badge": "sky"}),
    ("nvidia came back bigger", {"kind": "closeup", "who": "jensen", "side": "right", "set": "office",
                                 "time": "day", "emotion": "confident",
                                 "labels": [L("BIGGER THAN EVER", at="bigger", color="lime")]}),
    ("one friendship, one headline", {"kind": "wide", "set": "void", "time": "night",
                                      "chars": [C("jensen", 760, emotion="worried", pose="pockets"),
                                                C("alice", 1180, emotion="neutral", pose="present")],
                                      "labels": [L("ONE FRIENDSHIP", at="friendship", color="red"),
                                                 L("( $2T )", at="trillion", color="gold", size=100)]}),
    ("you live in it", {"kind": "closeup", "who": "jensen", "side": "left", "set": "void",
                        "time": "night", "emotion": "neutral", "face": 0.1, "talk": True,
                        "labels": [L("AND YOU LIVE IN IT.", at="live", color="cream")]}),
    # ---- CHAPTER EIGHT (DINER) ----
    ("end where we started", {"kind": "wide", "set": "street", "shop": "DINER", "time": "dusk",
                              "chars": [C("jensen", 960, 0.8, emotion="calm", pose="pockets", face=0.3)],
                              "tag": "SAN JOSE · NOW"}),
    ("plaque went up in twenty twenty three", {"kind": "table", "items": [{"type": "photo",
                                                                           "text": "plaque up · 2023"}],
                                               "hand": "jensen"}),
    ("this month, the plaque came down", {"kind": "walk", "set": "street", "chars": [C("jensen", walk=[300, 1500])],
                                          "time": "day", "labels": [L("plaque: GONE", at="plaque", color="red")]}),
    ("coffee is still cheap", {"kind": "closeup", "who": "jensen", "side": "left", "set": "street",
                               "time": "day", "emotion": "happy",
                               "labels": [L("$1.75", at="cheap", color="lime", size=130)]}),
    ("criminal case is still open", {"kind": "table", "items": [{"type": "letter",
                                                                 "title": "federal bureau of investigation",
                                                                 "text": "case status: open"}],
                                     "hand": "board", "stamp": {"text": "open", "at": "open", "color": "red"}}),
    ("only postponed", {"kind": "closeup", "who": "jensen", "side": "right", "set": "void", "time": "night",
                        "emotion": "neutral",
                        "labels": [L("postponed.", at="postponed", color="red", size=150)]}),
    ("maybe she was a businesswoman", {"kind": "closeup", "who": "alice", "side": "left", "set": "office",
                                       "time": "day", "emotion": "neutral",
                                       "labels": [L("MAYBE.", at="maybe", color="cream")]}),
    ("empires don't fall to spies", {"kind": "closeup", "who": "jensen", "side": "left", "set": "void",
                                     "time": "night", "emotion": "neutral", "talk": True,
                                     "labels": [L("THEY FALL TO WHAT THEY NEVER CHECK", at="check", color="gold", size=70)]}),
    ("don't pick the lock", {"kind": "icon", "icons": [{"name": "lock", "label": "DON'T PICK THE LOCK", "at": "lock"}]}),
    ("get introduced to the king", {"kind": "wide", "set": "void", "time": "night",
                                    "chars": [C("jensen", 1220, 0.9, emotion="smug", pose="present"),
                                              C("alice", 700, 0.8, enter="left", emotion="happy", pose="present")],
                                    "labels": [L("MEET THE KING.", at="king", color="red")]})
    ,
    ("if this changed how you see money", {"kind": "wide", "set": "street", "shop": "DINER", "time": "day",
                                           "chars": [C("jensen", 960, 0.9, emotion="happy", pose="wave")],
                                           "labels": [L("SUBSCRIBE", at="subscribe", color="lime", size=130)]}),
]

# ---------- parse script into ordered events ----------
sys.path.insert(0, "/tmp/skill-extract/mora/reachmora-2d-longform")
from engine.timing import sentences as split_sentences

EVENTS = []          # ("card", spec) or ("sent", idx)
SENTS = []           # sentence texts
for line in RAW:
    line = line.rstrip()
    if not line.strip():
        continue
    if line.startswith("# "):
        m = line[2:].upper()
        card = next(c for c in CARDS if m.startswith(c["match"]))
        EVENTS.append(("card", card))
    else:
        idx = len(SENTS)
        SENTS.append(line)
        EVENTS.append(("sent", idx))

TIMING = json.load(open(P + "/timing.json", encoding="utf-8"))
ST = {}
for s in TIMING["sentences"]:
    ST[s["i"]] = (s["start"], s["end"])
N = len(SENTS)
assert len(ST) == N, (len(ST), N)
DUR = TIMING["duration"]
print(f"{N} sentences, {DUR:.0f}s voice")

# ---------- group sentences into shots ----------
keys = [k for k, _ in PATCHES]
def is_anchor(text):
    t = text.lower()
    return any(k in t for k in keys)

groups = []          # list of {"s": [i0, i1], "card": card-or-None}
cur = []
for ev, val in EVENTS:
    if ev == "card":
        if cur:
            groups.append({"s": cur, "card": None}); cur = []
        groups.append({"card": val})
        continue
    txt = SENTS[val].lower()
    if cur and (is_anchor(SENTS[val]) or (ST[val][1] - ST[cur[0]][1 - 1]) and False):
        pass
    if is_anchor(SENTS[val]):
        if cur:
            groups.append({"s": cur, "card": None})
        cur = [val]
        continue
    if not cur:
        cur = [val]
        continue
    t0, t1 = ST[cur[0]][0], ST[val][1]
    if t1 - t0 >= 5.8 or len(cur) >= 3 or t1 - ST[cur[0]][0] > 8.5:
        groups.append({"s": cur, "card": None})
        cur = [val]
    else:
        cur.append(val)
if cur:
    groups.append({"s": cur, "card": None})
print(len(groups), "raw groups")

# ---------- build specs ----------
ICON_KW = [("money", "moneybag"), ("stock", "chart_up"), ("price", "chart_up"), ("value", "chart_up"),
           ("share", "chart_up"), ("chip", "laptop"), ("gpu", "laptop"), ("computer", "laptop"),
           ("spy", "lock"), ("agent", "lock"), ("brain", "brain"), ("ai", "brain"), ("machine", "brain"),
           ("idea", "bulb"), ("crowd", "money"), ("risk", "warning"), ("warn", "warning"),
           ("time", "clock"), ("year", "clock"), ("day", "clock"), ("contract", "book"), ("letter", "book"),
           ("love", "heart"), ("office", "house"), ("home", "house")]
GENERIC_ICONS = ["bulb", "brain", "laptop", "money", "clock", "book", "target", "coins"]
STOP = set("the a an of to and or but in on for with that this it is are was were be been have has had do does did not no as at by from they them their he she his her you your we our i me my".split())

def pick_icon(text):
    t = text.lower()
    for kw, ic in ICON_KW:
        if kw in t:
            return ic
    return GENERIC_ICONS[len(text) % len(GENERIC_ICONS)]

def pick_label(text):
    ws = [w.strip(".,!?'\"") for w in text.split()]
    ws = [w for w in ws if w.lower() not in STOP and len(w) > 3 and w.isalpha()]
    if not ws:
        return None
    return " ".join(ws[:2]).upper()

def words_of(i0, i1):
    w = set()
    for i in range(i0, i1 + 1):
        s = ST and json.dumps(SENTS[i])  # placeholder
    return w

def in_group(word, i0, i1):
    t = " ".join(SENTS[i0:i1 + 1]).lower().replace(",", " ").replace("!", " ")
    return word.lower() in t

def fix_at(obj, i0, i1):
    if isinstance(obj, dict):
        if "at" in obj and isinstance(obj["at"], str) and not obj["at"].startswith("+"):
            if not in_group(obj["at"], i0, i1):
                obj["at"] = 0
                return 1
        return sum(fix_at(v, i0, i1) for v in obj.values())
    if isinstance(obj, list):
        return sum(fix_at(v, i0, i1) for v in obj)
    return 0

shots = []
last_kinds = []
seen = set()
def lt_for(cid, i0, i1):
    names = {"jensen": ("JENSEN HUANG", "FOUNDER, NVIDIA"), "alice": ("ALICE HUANG", "BUSINESSWOMAN"),
             "kress": ("COLETTE KRESS", "FINANCE CHIEF"), "pres": ("THE PRESIDENT", "WASHINGTON"),
             "board": ("THE BOARD", "NVIDIA")}
    if cid in seen or cid not in names:
        return None
    seen.add(cid)
    return {"name": names[cid][0], "sub": names[cid][1], "at": 0}

gi = 0
for g in groups:
    if "card" in g and g.get("card"):
        c = g["card"]
        shots.append({"kind": "title", "text": c["text"], "sub": c["sub"], "hold": c["hold"]})
        continue
    i0, i1 = g["s"][0], g["s"][-1]
    gtext = " ".join(SENTS[i0:i1 + 1]).lower()
    spec = None
    for key, ov in PATCHES:
        if key in gtext:
            spec = dict(ov)
            break
    if spec and spec.get("kind") == "title" and spec.get("text", "x") is None:
        spec = None
    if spec is None:
        kd = "icon" if (gi % 3 == 2) else ("closeup" if (gi % 3 == 1 and last_kinds[-1:] == ["wide"]) else "wide")
        if len(last_kinds) >= 2 and last_kinds[-1] == kd and last_kinds[-2] == kd:
            kd = "closeup" if kd != "closeup" else "wide"
        if kd == "wide":
            em = ["neutral", "calm", "confident", "worried", "thinking"][gi % 5]
            who = "jensen"
            if "board" in gtext or "investors" in gtext: who = "board"
            spec = {"kind": "wide", "set": "office", "time": "night" if gi % 2 else "day",
                    "chars": [C(who, 960, pose="present", emotion=em, face=0.2 if gi % 2 else -0.2)]}
            pl = pick_label(gtext) if gi % 2 == 0 else None
            if pl: spec["labels"] = [L(pl, at=0, color="lime" if gi % 2 else "cream", size=100)]
            lt = lt_for(who, i0, i1)
            if lt: spec["lower_third"] = lt
        elif kd == "closeup":
            who = "jensen"
            for cid in ("alice", "kress", "pres", "board"):
                if cid in gtext: who = cid; break
            spec = {"kind": "closeup", "who": who, "side": "left" if gi % 2 else "right",
                    "set": "office", "time": "night" if gi % 3 else "day",
                    "emotion": ["neutral", "thinking", "worried", "nervous"][gi % 4]}
            pl = pick_label(gtext) if gi % 3 != 2 else None
            if pl: spec["labels"] = [L(pl, at=0, color="cream", size=100)]
            lt = lt_for(who, i0, i1)
            if lt: spec["lower_third"] = lt
        else:
            pl = pick_label(gtext)
            spec = {"kind": "icon",
                    "icons": [{"name": pick_icon(gtext), "label": pl or "THE STORY", "at": 0}]}
    spec["s"] = [i0, i1]
    nfix = fix_at(spec, i0, i1)
    if nfix: print(f"  shot {len(shots)}: fixed {nfix} missing cue word(s) -> 0 ({SENTS[i0][:40]})")
    last_kinds.append(spec["kind"])
    shots.append(spec)
    gi += 1

# ---------- final diner shot + polaroid ----------
last = shots[-1]
last.clear()
last.update({"kind": "wide", "set": "street", "shop": "DINER", "time": "dusk",
             "chars": [C("jensen", 960, 0.85, emotion="calm", pose="pockets", face=0.2)],
             "s": None})
last["s"] = groups[-1]["s"]

# dedupe: replace second 950B counter with comparisons (find by sentence range)
for i, sh in enumerate(shots):
    if sh.get("s") == [511, 512]:
        shots[i] = {"kind": "wide", "set": "void", "time": "night", "s": [511, 512],
                    "chars": [C("board", 960, emotion="shocked", pose="arms_crossed")],
                    "labels": [L("$950B", at=0, color="gold", size=150),
                               L("> TESLA", at="tesla", color="lime", size=100),
                               L("> A YEAR OF SWITZERLAND", at="switzerland", color="cream", size=80)]}

# ---------- polaroid ending ----------
last = shots[-1]
last["polaroid"] = {"at": "written", "who": "jensen", "caption": "the booth still stands"}
if not in_group("written", last["s"][0], last["s"][-1]):
    last["polaroid"]["at"] = 0.7

story = {"title": "The_Chip_King_Who_Fell_for_a_Spy", "mood": "mystery", "cast": CAST, "shots": shots}
json.dump(story, open(P + "/story.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False)
print("shots:", len(shots))
kinds = {}
for s in shots: kinds[s.get("kind", "wide")] = kinds.get(s.get("kind", "wide"), 0) + 1
print(kinds)
