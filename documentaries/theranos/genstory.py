"""Build story.json for the 40-minute Theranos documentary from script.txt + timing.json."""
import json, re, sys

P = "/workspace/github__rupeshpro601-oss__-episode-series/documentaries/theranos"

CARDS = [
    {"match": "COLD OPEN", "text": "THE NINE BILLION DOLLAR LIE", "sub": "THERANOS", "hold": 2.6},
    {"match": "CHAPTER ONE", "text": "CHAPTER ONE", "sub": "THE STUDENT", "hold": 2.4},
    {"match": "CHAPTER TWO", "text": "CHAPTER TWO", "sub": "THE PROMISE", "hold": 2.4},
    {"match": "CHAPTER THREE", "text": "CHAPTER THREE", "sub": "THE BOARD", "hold": 2.4},
    {"match": "CHAPTER FOUR", "text": "CHAPTER FOUR", "sub": "THE DEALS", "hold": 2.4},
    {"match": "CHAPTER FIVE", "text": "CHAPTER FIVE", "sub": "THE PERFORMANCE", "hold": 2.4},
    {"match": "CHAPTER SIX", "text": "CHAPTER SIX", "sub": "THE PATIENTS", "hold": 2.4},
    {"match": "CHAPTER SEVEN", "text": "CHAPTER SEVEN", "sub": "THE WHISTLEBLOWERS", "hold": 2.4},
    {"match": "CHAPTER EIGHT", "text": "CHAPTER EIGHT", "sub": "THE REPORTER", "hold": 2.4},
    {"match": "CHAPTER NINE", "text": "CHAPTER NINE", "sub": "THE COLLAPSE", "hold": 2.4},
    {"match": "CHAPTER TEN", "text": "CHAPTER TEN", "sub": "THE TRIAL", "hold": 2.4},
    {"match": "CHAPTER ELEVEN", "text": "CHAPTER ELEVEN", "sub": "THE SENTENCE", "hold": 2.4},
    {"match": "EPILOGUE", "text": "EPILOGUE", "sub": "THE BLOOD LILY", "hold": 2.6},
]

RAW = open(P + "/script.txt", encoding="utf-8").read()

ELIZABETH = {"id": "elizabeth", "skin": "fair", "outfit": "sweater", "color": "#18151A",
             "hair": "long", "hair_col": "#6E4E2E"}
SUNNY = {"id": "sunny", "skin": "olive", "outfit": "suit", "color": "#23262E", "tie": "#6B2737",
         "hair": "short", "hair_col": "#4A453E"}
TYLER = {"id": "tyler", "skin": "light", "outfit": "hoodie", "color": "#4A5A6E",
         "hair": "short", "hair_col": "#C09A5E"}
ERIKA = {"id": "erika", "skin": "tan", "outfit": "dress", "color": "#2E6E64",
         "hair": "long", "hair_col": "#1A1512"}
CARREYROU = {"id": "carreyrou", "skin": "fair", "outfit": "suit", "color": "#3A3F45",
             "tie": "#7A1F2B", "hair": "short", "hair_col": "#8A7A66", "glasses": True}
SHULTZ = {"id": "shultz", "skin": "light", "outfit": "suit", "color": "#4E4A44", "tie": "#B8B2A4",
          "hair": "bald", "glasses": True}
BOARD = {"id": "board", "skin": "light", "outfit": "suit", "color": "#565B63", "tie": "#332F2A",
         "hair": "bald"}
GIBBONS = {"id": "gibbons", "skin": "light", "outfit": "sweater", "color": "#5E5A50",
           "hair": "short", "hair_col": "#B8AF9E", "glasses": True}
BOIES = {"id": "boies", "skin": "light", "outfit": "suit", "color": "#2E2A28", "tie": "#7A1F2B",
         "hair": "bald", "glasses": True}
BILLY = {"id": "billy", "skin": "light", "outfit": "suit", "color": "#6E5A44",
         "hair": "slick", "hair_col": "#4A3826"}
PATIENT = {"id": "patient", "skin": "light", "outfit": "dress", "color": "#8A5A6E",
           "hair": "long", "hair_col": "#3A2A1E"}
PROF = {"id": "prof", "skin": "fair", "outfit": "sweater", "color": "#5E6258",
        "hair": "bun", "hair_col": "#8A8276", "glasses": True}
CAST = {c["id"]: c for c in (ELIZABETH, SUNNY, TYLER, ERIKA, CARREYROU, SHULTZ, BOARD,
                             GIBBONS, BOIES, BILLY, PATIENT, PROF)}

LT = {"elizabeth": ("ELIZABETH HOLMES", "FOUNDER, THERANOS"),
      "sunny": ("SUNNY BALWANI", "PRESIDENT, THERANOS"),
      "tyler": ("TYLER SHULTZ", "WHISTLEBLOWER"),
      "erika": ("ERIKA CHEUNG", "WHISTLEBLOWER"),
      "carreyrou": ("JOHN CARREYROU", "THE WALL STREET JOURNAL"),
      "shultz": ("GEORGE SHULTZ", "BOARD MEMBER"),
      "board": ("THE BOARD", "WASHINGTON"),
      "gibbons": ("IAN GIBBONS", "SENIOR SCIENTIST"),
      "boies": ("DAVID BOIES", "THE LAWYER"),
      "billy": ("BILLY EVANS", "HOTEL HEIR"),
      "patient": ("A PATIENT", "PHOENIX"),
      "prof": ("PHYLLIS GARDNER", "STANFORD")}


def C(idx, x=960, s=1.0, face=-0.2, emotion="neutral", pose="idle", talk=False, enter=None, exit=None, beats=None, walk=None):
    d = {"id": idx, "x": x, "s": s, "face": face, "emotion": emotion, "pose": pose, "talk": talk}
    for k, v in (("enter", enter), ("exit", exit), ("beats", beats), ("walk", walk)):
        if v is not None: d[k] = v
    return d


def L(text, at=None, **kw):
    d = {"text": text}
    if at is not None: d["at"] = at
    d.update(kw); return d


def ICON(name, label, at=None):
    d = {"name": name, "label": label}
    if at is not None: d["at"] = at
    return d


def CNT(to, caption, prefix="", icon=None, compare=None, at=0, suffix=""):
    v = {"from": 0, "to": to, "prefix": prefix, "suffix": suffix, "short": True, "at": at}
    d = {"kind": "counter", "time": "night", "value": v, "caption": caption, "icon": icon}
    if compare: d["compare"] = compare
    return {k: v2 for k, v2 in d.items() if v2 is not None}


PATCHES = [
    # ---- COLD OPEN ----
    ("youngest self made female billionaire", {"kind": "closeup", "who": "elizabeth", "side": "left",
                                               "set": "office", "time": "day", "emotion": "smug", "pose": "present",
                                               "labels": [L("SELF MADE", at="self", color="red", size=130)]}),
    ("worth nine billion dollars", CNT(9000000000, "THERANOS, 2015", prefix="$", icon="moneybag")),
    ("two former secretaries of state", {"kind": "wide", "set": "board", "time": "day",
                                         "chars": [C("shultz", 700, emotion="calm", pose="present"),
                                                   C("board", 1220, emotion="confident", pose="present")],
                                         "tag": "WASHINGTON"}),
    ("no more needles", {"kind": "icon", "icons": [ICON("heart", "NO MORE NEEDLES", at="needles")]}),
    ("one drop of blood from a fingertip", {"kind": "icon", "icons": [ICON("target", "ONE DROP", at="drop")]}),
    ("run two hundred tests", CNT(200, "TESTS, FROM ONE DROP", icon="book")),
    ("joe biden toured the lab", {"kind": "wide", "set": "office", "era": "modern", "wall": "teal", "time": "day",
                                  "chars": [C("board", 700, talk=True, emotion="happy", pose="present",
                                             beats=[{"at": "inspiring", "pose": "celebrate"}]),
                                            C("elizabeth", 1240, emotion="confident", pose="present")]}),
    ("the next steve jobs", {"kind": "closeup", "who": "elizabeth", "side": "right", "set": "office", "time": "night",
                             "emotion": "smug", "lower_third": {"name": "ELIZABETH HOLMES", "sub": "FOUNDER, THERANOS", "at": 0},
                             "labels": [L("THE NEXT JOBS?", at="jobs", color="lime", size=110)]}),
    ("investors handed her nearly a billion dollars", CNT(945000000, "RAISED, IN TOTAL", prefix="$", icon="moneybag")),
    ("the machine never worked", {"kind": "closeup", "who": "elizabeth", "side": "left", "set": "void", "time": "night",
                                  "emotion": "worried", "labels": [L("IT NEVER WORKED", at="never", color="red", size=120)]}),
    ("the number two executive knew", {"kind": "wide", "set": "void", "time": "night",
                                       "chars": [C("elizabeth", 760, emotion="nervous", pose="pockets"),
                                                 C("sunny", 1180, emotion="nervous", pose="arms_crossed")]}),
    ("watered down like juice", {"kind": "icon", "icons": [ICON("chart_down", "DILUTED", at="watered")]}),
    ("tracked their cars", {"kind": "wide", "set": "void", "time": "night",
                            "chars": [C("sunny", 960, emotion="angry", pose="pockets")],
                            "labels": [L("FOLLOWED", at="cars", color="red", size=130)]}),
    ("two employees in their twenties", {"kind": "wide", "set": "street", "shop": "PHOENIX AZ", "time": "day",
                                         "chars": [C("tyler", 720, emotion="worried", pose="pockets"),
                                                   C("erika", 1200, emotion="worried", pose="pockets")]}),
    ("one reporter from the wall street journal", {"kind": "closeup", "who": "carreyrou", "side": "right",
                                                   "set": "office", "time": "night", "emotion": "thinking",
                                                   "lower_third": {"name": "JOHN CARREYROU", "sub": "THE WALL STREET JOURNAL", "at": 0}}),
    ("ninety year old former secretary of state", {"kind": "closeup", "who": "shultz", "side": "left",
                                                   "set": "office", "era": "old", "time": "night", "emotion": "neutral"}),
    ("how did it work for twelve years", {"kind": "icon", "icons": [ICON("hourglass", "12 YEARS", at="twelve")]}),
    # ---- CHAPTER ONE ----
    ("grew up in washington", {"kind": "skyline", "time": "dusk", "tag": "WASHINGTON, D C"}),
    ("discover something new", {"kind": "closeup", "who": "elizabeth", "side": "right", "set": "home", "time": "day",
                                "emotion": "confident", "talk": True,
                                "labels": [L("AGE NINE", at="nine", color="cream", size=90)]}),
    ("learned mandarin", {"kind": "icon", "icons": [ICON("book", "MANDARIN, AT NINE", at="mandarin")]}),
    ("walked into stanford university", {"kind": "walk", "chars": [C("elizabeth", s=0.85, emotion="confident", pose="present")],
                                         "tag": "STANFORD, 2001"}),
    ("she carried one obsession", {"kind": "closeup", "who": "elizabeth", "side": "left", "set": "void", "time": "night",
                                   "emotion": "worried", "labels": [L("NEEDLES", at="needles", color="red", size=150)]}),
    ("fainted during a blood draw", {"kind": "wide", "set": "home", "time": "day",
                                     "chars": [C("elizabeth", 900, 0.85, emotion="tired", pose="stressed")]}),
    ("channing robertson", {"kind": "wide", "set": "office", "era": "old", "wall": "green", "time": "day",
                            "chars": [C("elizabeth", 700, 0.8, emotion="confident", pose="present"),
                                      C("prof", 1240, emotion="happy", pose="explain")]}),
    ("sounds simple and is actually impossible", {"kind": "wide", "set": "void", "time": "night",
                                                  "chars": [C("elizabeth", 760, talk=True, emotion="thinking"),
                                                            C("prof", 1180, emotion="worried", pose="explain",
                                                              beats=[{"at": "impossible", "emotion": "serious"}])],
                                                  "labels": [L("CAN IT BE DONE?", at="impossible", color="cream", size=90)]}),
    ("looked at the physics and told her the truth", {"kind": "closeup", "who": "prof", "side": "left",
                                                      "set": "office", "era": "old", "time": "day", "emotion": "serious",
                                                      "lower_third": {"name": "PHYLLIS GARDNER", "sub": "STANFORD", "at": 0},
                                                      "labels": [L("IMPOSSIBLE", at="impossible", color="red", size=140)]}),
    ("not a matter of effort. it is a matter of chemistry", {"kind": "icon", "icons": [ICON("brain", "CHEMISTRY SAYS NO", at="chemistry")]}),
    ("she filed her first patent", {"kind": "table", "items": [{"type": "contract", "title": "PATENT NO 1"}], "hand": "elizabeth"}),
    ("dropped out of stanford", {"kind": "wide", "set": "street", "shop": "STANFORD", "time": "day",
                                 "chars": [C("elizabeth", 960, 0.9, emotion="confident", pose="present")],
                                 "tag": "MARCH 2003", "labels": [L("AGE NINETEEN", at="nineteen", color="gold", size=100)]}),
    ("real time cures", {"kind": "icon", "icons": [ICON("bulb", "REAL TIME CURES", at="cures")]}),
    ("told her the idea was, quote, crazy", {"kind": "closeup", "who": "prof", "side": "right", "set": "office",
                                             "era": "old", "time": "day", "emotion": "worried", "talk": True,
                                             "labels": [L("CRAZY.", at="crazy", color="red", size=150)]}),
    ("renamed the company theranos", {"kind": "wide", "set": "void", "time": "night",
                                      "chars": [C("elizabeth", 960, 0.9, emotion="smug", pose="present")],
                                      "labels": [L("THERANOS", at="theranos", color="gold", size=160)]}),
    ("slept under her desk", {"kind": "wide", "set": "office", "era": "modern", "wall": "plum",
                              "time": "night", "chars": [C("elizabeth", 900, 0.85, emotion="tired", pose="stressed")],
                              "labels": [L("16 HOUR DAYS", at="sixteen", color="cream", size=90)]}),
    # ---- THE SCIENCE OF THE DROP ----
    ("what a blood test actually is", {"kind": "icon", "icons": [ICON("brain", "THE SCIENCE", at="blood")]}),
    ("needle takes a small tube of blood from a vein", {"kind": "icon", "icons": [ICON("warning", "A REAL BLOOD DRAW", at="vein")]}),
    ("machines the size of refrigerators", {"kind": "icon", "icons": [ICON("laptop", "HOSPITAL ANALYZERS", at="analyzers")]}),
    ("validated with real patient samples", {"kind": "icon", "icons": [ICON("target", "VALIDATED. TWICE.", at="validated")]}),
    ("splitting that one drop two hundred ways", {"kind": "icon", "icons": [ICON("warning", "ONE DROP, 200 WAYS", at="drop")]}),
    ("it clots fast. its chemistry shifts", {"kind": "icon", "icons": [ICON("hourglass", "BLOOD DECAYS", at="clots")]}),
    ("not that it was difficult. that it was impossible", {"kind": "closeup", "who": "prof", "side": "left", "set": "void",
                                                           "time": "night", "emotion": "serious",
                                                           "labels": [L("IMPOSSIBLE", at="impossible", color="red", size=140)]}),
    ("laws of chemistry like morale problems", {"kind": "closeup", "who": "elizabeth", "side": "right",
                                                "set": "void", "time": "night", "emotion": "smug"}),
    ("organized itself around a result it could not produce", {"kind": "crowd", "count": 16, "emotion": "nervous", "highlight": "elizabeth"}),
    # ---- THE FIRST MACHINE ----
    ("it was a patch", {"kind": "icon", "icons": [ICON("book", "THE PATCH", at="patch")]}),
    ("never worked either", {"kind": "closeup", "who": "elizabeth", "side": "right", "set": "void", "time": "night",
                             "emotion": "worried"}),
    ("pivoted to a cartridge", {"kind": "icon", "icons": [ICON("laptop", "THE CARTRIDGE", at="cartridge")]}),
    ("leaked, clogged", {"kind": "icon", "icons": [ICON("warning", "LEAKS. CLOGS.", at="leaked")]}),
    ("existed mostly as a plan", {"kind": "wide", "set": "void", "time": "night",
                                  "chars": [C("elizabeth", 960, 0.9, emotion="thinking", pose="think")],
                                  "labels": [L("MOSTLY A PLAN", at="plan", color="cream", size=100)]}),
    ("including the investors, saw demonstrations", {"kind": "wide", "set": "void", "time": "night",
                                                     "chars": [C("elizabeth", 760, talk=True, emotion="confident", pose="present"),
                                                               C("board", 1180, emotion="happy", pose="present")]}),
    ("first giant retail contract", {"kind": "table", "items": [{"type": "contract", "title": "RETAIL PARTNER", "text": "SIGNED 2010"}],
                                     "hand": "elizabeth"}),
    # ---- THE MONEY MACHINE ----
    ("nearly a billion dollars for a machine that does not work", {"kind": "closeup", "who": "elizabeth", "side": "left",
                                                                   "set": "void", "time": "night", "emotion": "smug",
                                                                   "labels": [L("HOW?", at="how", color="gold", size=160)]}),
    ("part of the secret", {"kind": "closeup", "who": "elizabeth", "side": "right", "set": "void", "time": "night",
                            "emotion": "smug", "labels": [L("SECRECY", at="secret", color="red", size=140)]}),
    ("sued if they pried", {"kind": "table", "items": [{"type": "letter", "title": "FROM THE LAWYERS", "text": "ASK AND WE SUE"}],
                            "hand": "boies"}),
    ("due diligence", {"kind": "icon", "icons": [ICON("lock", "NO DUE DILIGENCE", at="diligence")]}),
    ("preference shares", {"kind": "table", "items": [{"type": "receipt", "title": "PREFERENCE SHARES", "text": "MONEY BACK FIRST"}],
                           "hand": "elizabeth"}),
    ("packed with statesmen, met rarely", {"kind": "wide", "set": "board", "time": "night",
                                           "chars": [C("shultz", 700, emotion="neutral", pose="present"),
                                                     C("board", 1220, emotion="neutral", pose="present")]}),
    ("never saw detailed lab data", {"kind": "closeup", "who": "shultz", "side": "left", "set": "board", "time": "night",
                                     "emotion": "worried", "labels": [L("NO DATA", at="data", color="red", size=130)]}),
    ("every new round raised the valuation", {"kind": "icon", "icons": [ICON("chart_up", "UP AND UP", at="valuation")]}),
]
PATCHES2 = [
    # ---- CHAPTER TWO ----
    ("a small box, later named edison", {"kind": "icon", "icons": [ICON("laptop", "THE EDISON", at="edison")]}),
    ("vial of nail polish", {"kind": "icon", "icons": [ICON("target", "ONE TINY TUBE", at="tube")]}),
    ("the box reports everything", {"kind": "wide", "set": "void", "time": "night",
                                    "chars": [C("elizabeth", 960, 0.9, talk=True, emotion="confident", pose="explain")],
                                    "labels": [L("MINUTES LATER", at="minutes", color="cream", size=90)]}),
    ("biggest inventions in the history of medicine", {"kind": "icon", "icons": [ICON("bulb", "A MIRACLE", at="miracle")]}),
    ("box the size of a toaster", {"kind": "wide", "set": "street", "shop": "PHARMACY", "time": "day",
                                   "chars": [C("elizabeth", 960, 0.8, emotion="confident", pose="present")]}),
    ("terrified of needles, building a machine that ends needles", {"kind": "closeup", "who": "elizabeth", "side": "left",
                                                                    "set": "void", "time": "night", "emotion": "confident"}),
    ("it was too perfect", {"kind": "closeup", "who": "elizabeth", "side": "right", "set": "void", "time": "night",
                            "emotion": "smug", "labels": [L("TOO PERFECT", at="perfect", color="red", size=130)]}),
    ("six million dollars", CNT(6000000, "THERANOS, 2004", prefix="$", icon="moneybag")),
    ("forty five million more", CNT(45000000, "MORE, 2006", prefix="$", icon="coins")),
    ("valuation passed a billion dollars", CNT(1000000000, "VALUATION, 2010", prefix="$", icon="chart_up")),
    ("poured nine hundred forty five million dollars", CNT(945000000, "RAISED IN TOTAL", prefix="$", icon="moneybag")),
    ("shares worth one hundred votes each", {"kind": "wide", "set": "void", "time": "night",
                                             "chars": [C("elizabeth", 960, 0.9, emotion="smug", pose="present")],
                                             "labels": [L("100 VOTES PER SHARE", at="votes", color="gold", size=90)]}),
    ("worth four and a half billion dollars", CNT(4500000000, "HER STAKE, ON PAPER", prefix="$", icon="moneybag")),
    ("know power, not plasma", {"kind": "closeup", "who": "elizabeth", "side": "left", "set": "void", "time": "night",
                                "emotion": "smug", "labels": [L("POWER, NOT PLASMA", at="power", color="cream", size=90)]}),
    ("lining up to sit next to her", {"kind": "crowd", "count": 18, "emotion": "happy", "highlight": "elizabeth"}),
    # ---- CHAPTER THREE ----
    ("try to find a scientist", {"kind": "wide", "set": "board", "time": "day",
                                 "chars": [C("shultz", 640, emotion="neutral"), C("board", 960, emotion="neutral"),
                                           C("boies", 1280, emotion="neutral")],
                                 "labels": [L("ZERO SCIENTISTS", at="scientist", color="red", size=120)]}),
    ("george shultz, former secretary of state", {"kind": "closeup", "who": "shultz", "side": "left", "set": "board",
                                                  "time": "day", "emotion": "calm",
                                                  "lower_third": {"name": "GEORGE SHULTZ", "sub": "BOARD MEMBER", "at": 0}}),
    ("henry kissinger", {"kind": "closeup", "who": "board", "side": "right", "set": "board",
                         "time": "day", "emotion": "neutral",
                         "lower_third": {"name": "HENRY KISSINGER", "sub": "SECRETARY OF STATE", "at": 0}}),
    ("james mattis, a four star general", {"kind": "closeup", "who": "board", "side": "left", "set": "board",
                                           "time": "day", "emotion": "serious",
                                           "lower_third": {"name": "JAMES MATTIS", "sub": "FOUR STAR GENERAL", "at": 0}}),
    ("sam nunn and bill frist, two united states senators", {"kind": "wide", "set": "board", "time": "day",
                                                             "chars": [C("board", 760, emotion="neutral", pose="present"),
                                                                       C("board", 1160, emotion="neutral", pose="present")]}),
    ("gary roughead, a retired admiral", {"kind": "closeup", "who": "board", "side": "right", "set": "board",
                                          "time": "day", "emotion": "neutral",
                                          "lower_third": {"name": "GARY ROUGHEAD", "sub": "RETIRED ADMIRAL", "at": 0}}),
    ("four presidential medals of freedom", {"kind": "icon", "icons": [ICON("trophy", "4 MEDALS OF FREEDOM", at="medals")]}),
    ("she studied them. she learned their histories", {"kind": "closeup", "who": "elizabeth", "side": "left",
                                                       "set": "void", "time": "night", "emotion": "smug", "pose": "think"}),
    ("the family behind walmart put in one hundred fifty million", CNT(150000000, "THE WALMART FAMILY", prefix="$", icon="moneybag")),
    ("rupert murdoch, the media billionaire", CNT(121000000, "RUPERT MURDOCH", prefix="$", icon="moneybag")),
    ("family of the education secretary put in one hundred million", CNT(100000000, "THE DeVOS FAMILY", prefix="$", icon="moneybag")),
    ("murdoch owned the wall street journal", {"kind": "table", "items": [{"type": "newspaper", "title": "THE WALL STREET JOURNAL", "text": "OWNED BY AN INVESTOR"}],
                                               "hand": "carreyrou"}),
    ("mattis visited the labs, and later admitted under oath", {"kind": "closeup", "who": "board", "side": "left",
                                                                "set": "void", "time": "night", "emotion": "serious", "talk": True,
                                                                "labels": [L("NEVER SAW IT WORK", at="never", color="red", size=100)]}),
    ("defended the company like it was his own child", {"kind": "wide", "set": "home", "time": "day",
                                                        "chars": [C("shultz", 760, emotion="calm", pose="present"),
                                                                  C("elizabeth", 1180, emotion="happy", pose="present")]}),
    ("cost these men more than six hundred million dollars", CNT(600000000, "THE BOARD'S LOSS", prefix="$", icon="chart_down")),
    ("two deals every startup dreams about", {"kind": "icon", "icons": [ICON("target", "TWO GIANT DEALS", at="deals")]}),
    # ---- CHAPTER FOUR ----
    ("walgreens, one of the largest pharmacy chains", {"kind": "wide", "set": "street", "shop": "WALGREENS", "time": "day",
                                                       "chars": [C("elizabeth", 960, 0.85, emotion="confident", pose="present")],
                                                       "tag": "2013"}),
    ("walk in for cough drops", {"kind": "walk", "chars": [C("patient", s=0.8, emotion="happy", pose="present")]}),
    ("safeway, a giant grocery chain", {"kind": "wide", "set": "street", "shop": "SAFEWAY", "time": "day",
                                        "chars": [C("board", 960, 0.85, emotion="confident", pose="present")]}),
    ("nicknamed after a giant dinosaur", {"kind": "icon", "icons": [ICON("warning", "PROJECT T REX", at="dinosaur")]}),
    ("three hundred fifty million dollars remodeling", CNT(350000000, "SAFEWAY RENOVATION", prefix="$", icon="house")),
    ("more than eight hundred stores", CNT(800, "STORES REMODELED", icon="house")),
    ("black box in a back room", {"kind": "wide", "set": "void", "time": "night",
                                  "chars": [C("elizabeth", 960, 0.9, emotion="smug", pose="present")],
                                  "labels": [L("A BLACK BOX", at="box", color="red", size=120)]}),
    ("the edison did not work", {"kind": "closeup", "who": "gibbons", "side": "left", "set": "office", "era": "modern",
                                 "time": "night", "emotion": "worried", "talk": True,
                                 "lower_third": {"name": "IAN GIBBONS", "sub": "SENIOR SCIENTIST", "at": 0}}),
    ("different answers an hour apart", {"kind": "icon", "icons": [ICON("warning", "SAME BLOOD, 2 ANSWERS", at="answers")]}),
    ("commercial blood analyzers from siemens", {"kind": "icon", "icons": [ICON("laptop", "SIEMENS MACHINES", at="siemens")]}),
    ("watered down that the readings drifted", {"kind": "icon", "icons": [ICON("chart_down", "DILUTED", at="watered")]}),
    ("ferocious non disclosure agreements", {"kind": "table", "items": [{"type": "contract", "title": "N D A"}], "hand": "sunny"}),
    ("walked out of the building by security", {"kind": "wide", "set": "office", "era": "modern", "wall": "grey", "time": "night",
                                                "chars": [C("prof", 800, emotion="sad", pose="pockets", exit="right"),
                                                          C("board", 1200, emotion="angry", pose="point")]}),
    ("the security team followed employees", {"kind": "wide", "set": "void", "time": "night",
                                              "chars": [C("board", 960, emotion="angry", pose="pockets")],
                                              "labels": [L("WATCHED", at="watched", color="red", size=140)]}),
    ("ian gibbons, who had spent decades", {"kind": "closeup", "who": "gibbons", "side": "right", "set": "office",
                                            "era": "modern", "time": "day", "emotion": "calm", "pose": "present"}),
    ("preparing to give evidence", {"kind": "table", "items": [{"type": "letter", "title": "COURT TESTIMONY", "text": "HE WOULD SPEAK"}],
                                    "hand": "gibbons"}),
    ("he took his own life", {"kind": "wide", "set": "void", "time": "night",
                              "chars": [C("gibbons", 960, 0.9, emotion="sad", pose="pockets")]}),
    ("lawyers contacted her asking for his files", {"kind": "table", "items": [{"type": "letter", "title": "FROM THERANOS", "text": "SEND US HIS FILES"}],
                                                    "hand": "boies"}),
    # ---- THE NUMBER TWO ----
    ("ramesh balwani, who everyone called sunny", {"kind": "closeup", "who": "sunny", "side": "left", "set": "void",
                                                   "time": "night", "emotion": "serious",
                                                   "lower_third": {"name": "SUNNY BALWANI", "sub": "PRESIDENT, THERANOS", "at": 0}}),
    ("met him on a trip to beijing", {"kind": "map", "places": [{"name": "CALIFORNIA"}, {"name": "BEIJING"}], "vehicle": "plane"}),
    ("she was eighteen. he was thirty seven", {"kind": "wide", "set": "void", "time": "night",
                                               "chars": [C("elizabeth", 760, 0.8, emotion="neutral"),
                                                         C("sunny", 1180, 0.9, emotion="confident")],
                                               "labels": [L("HER: 18", at="eighteen", color="cream", size=90),
                                                          L("HIM: 37", at="thirty", color="cream", size=90)]}),
    ("sold a company during the dot com boom", {"kind": "icon", "icons": [ICON("moneybag", "DOT COM MONEY", at="boom")]}),
    ("they fell in love and hid it", {"kind": "wide", "set": "void", "time": "night",
                                      "chars": [C("elizabeth", 780, emotion="neutral", pose="pockets", face=0.6),
                                                C("sunny", 1140, emotion="neutral", pose="pockets", face=-0.6)]}),
    ("he joined the company in two thousand nine", {"kind": "wide", "set": "office", "era": "modern", "wall": "plum",
                                                    "time": "day", "chars": [C("sunny", 960, 0.9, enter="left", emotion="confident", pose="present")]}),
    ("he was the enforcer", {"kind": "closeup", "who": "sunny", "side": "right", "set": "void", "time": "night",
                             "emotion": "angry", "labels": [L("THE ENFORCER", at="enforcer", color="red", size=130)]}),
    ("yelling at scientists in meetings", {"kind": "wide", "set": "office", "era": "modern", "wall": "grey", "time": "day",
                                           "chars": [C("sunny", 700, emotion="angry", pose="point", talk=True),
                                                     C("gibbons", 1180, emotion="nervous", pose="stressed")]}),
    ("he reviewed the data. he set the targets", {"kind": "table", "items": [{"type": "receipt", "title": "TARGETS", "text": "HIS NUMBERS"}], "hand": "sunny"}),
    ("the relationship was controlling and abusive", {"kind": "closeup", "who": "elizabeth", "side": "left", "set": "void",
                                                      "time": "night", "emotion": "sad"}),
    ("convicted on every one of the twelve counts", CNT(12, "COUNTS vs BALWANI", icon="lock")),
    ("the person standing next to elizabeth holmes", {"kind": "wide", "set": "void", "time": "night",
                                                      "chars": [C("elizabeth", 760, emotion="neutral", face=0.4),
                                                                C("sunny", 1160, emotion="serious", face=-0.4)]}),
    # ---- THE SHIP ----
    ("office as a ship at war", {"kind": "wide", "set": "void", "time": "night",
                                 "chars": [C("sunny", 960, 0.95, emotion="angry", pose="arms_crossed")],
                                 "labels": [L("THE SHIP", at="ship", color="red", size=150)]}),
    ("began early. engineers worked in silence", {"kind": "wide", "set": "office", "era": "modern", "wall": "grey", "time": "night",
                                                  "chars": [C("tyler", 800, emotion="tired", pose="stressed"),
                                                            C("erika", 1160, emotion="tired", pose="stressed")]}),
    ("code words. documents lived in safes", {"kind": "icon", "icons": [ICON("lock", "CODE NAMES. SAFES.", at="safes")]}),
    ("entire floors were restricted", {"kind": "wide", "set": "void", "time": "night",
                                       "chars": [C("sunny", 960, emotion="serious", pose="present")],
                                       "labels": [L("RESTRICTED", at="restricted", color="red", size=120)]}),
    ("leaving was treated like betrayal", {"kind": "wide", "set": "office", "era": "modern", "wall": "grey", "time": "night",
                                           "chars": [C("tyler", 800, emotion="sad", pose="pockets", exit="right"),
                                                     C("board", 1200, emotion="serious", pose="point")]}),
    ("the company really did keep dossiers", {"kind": "table", "items": [{"type": "photo", "text": "FILED. WATCHED."}], "hand": "board"}),
    ("the mission kept its grip", {"kind": "crowd", "count": 20, "emotion": "happy", "highlight": "elizabeth"}),
    ("hundreds of good people were afraid", {"kind": "crowd", "count": 20, "emotion": "nervous"}),
    ("decided that enough was enough", {"kind": "closeup", "who": "tyler", "side": "left", "set": "void", "time": "night",
                                        "emotion": "serious", "pose": "present"}),
]
PATCHES3 = [
    # ---- CHAPTER FIVE ----
    ("it sold a performance", {"kind": "closeup", "who": "elizabeth", "side": "right", "set": "void", "time": "night",
                               "emotion": "confident", "pose": "present",
                               "labels": [L("THE PERFORMANCE", at="performance", color="gold", size=110)]}),
    ("not from a fingertip. from the arm", {"kind": "icon", "icons": [ICON("warning", "NOT A FINGERTIP", at="fingertip")]}),
    ("the tube would disappear into a back room", {"kind": "wide", "set": "void", "time": "night",
                                                   "chars": [C("elizabeth", 760, emotion="confident", pose="present", exit="right"),
                                                             C("board", 1180, emotion="happy", pose="present")]}),
    ("beautiful results would appear", {"kind": "table", "items": [{"type": "receipt", "title": "RESULTS", "text": "PERFECT NUMBERS"}],
                                        "hand": "elizabeth"}),
    ("his blood had clotted", {"kind": "closeup", "who": "sunny", "side": "left", "set": "void", "time": "night",
                               "emotion": "smug", "talk": True, "labels": [L("THE EXCUSE", at="clotted", color="cream", size=100)]}),
    ("cleared exactly one theranos test", CNT(1, "FDA CLEARED TESTS", icon="book")),
    ("fortune put her on the front page", {"kind": "table", "items": [{"type": "newspaper", "title": "FORTUNE", "text": "THIS CEO IS OUT FOR BLOOD"}],
                                           "hand": "elizabeth"}),
    ("forbes counted her fortune", {"kind": "icon", "icons": [ICON("chart_up", "FORBES", at="forbes")]}),
    ("glamour named her woman of the year", {"kind": "icon", "icons": [ICON("trophy", "WOMAN OF THE YEAR", at="year")]}),
    ("one hundred most influential people on earth", {"kind": "icon", "icons": [ICON("trophy", "TIME 100", at="hundred")]}),
    ("black turtleneck", {"kind": "closeup", "who": "elizabeth", "side": "left", "set": "void", "time": "night",
                          "emotion": "smug", "labels": [L("THE TURTLENECK", at="turtleneck", color="cream", size=100)]}),
    ("a voice several tones deeper", {"kind": "closeup", "who": "elizabeth", "side": "right", "set": "void",
                                      "time": "night", "emotion": "neutral", "talk": True,
                                      "labels": [L("THE BARITONE", at="voice", color="cream", size=100)]}),
    ("shared a stage with president bill clinton", {"kind": "wide", "set": "board", "time": "day",
                                                    "chars": [C("board", 700, talk=True, emotion="happy"),
                                                              C("elizabeth", 1220, emotion="confident", pose="present")]}),
    ("first they think you are crazy", {"kind": "closeup", "who": "elizabeth", "side": "left", "set": "void", "time": "night",
                                        "emotion": "confident", "talk": True,
                                        "labels": [L("CRAZY. FIGHT. WIN.", at="crazy", color="gold", size=100)]}),
    ("nine hundred forty five million dollars changed hands", CNT(945000000, "CHECKS SIGNED", prefix="$", icon="moneybag")),
    ("rejected by experts became part of the legend", {"kind": "closeup", "who": "elizabeth", "side": "right", "set": "void",
                                                       "time": "night", "emotion": "smug",
                                                       "labels": [L("THEY'RE THREATENED", at="threatened", color="red", size=90)]}),
    # ---- CHAPTER SIX ----
    ("wellness centers opened in phoenix, arizona", {"kind": "skyline", "time": "day", "tag": "PHOENIX, 2014"}),
    ("real people giving real blood", {"kind": "crowd", "count": 24, "emotion": "calm", "highlight": "patient"}),
    ("she was not pregnant at all", {"kind": "closeup", "who": "patient", "side": "left",
                                     "set": "home", "time": "day", "emotion": "shocked",
                                     "lower_third": {"name": "A PATIENT", "sub": "PHOENIX", "at": 0},
                                     "labels": [L("NOT TRUE", at="not", color="red", size=120)]}),
    ("imagine receiving that phone call", {"kind": "icon", "icons": [ICON("phone", "THE PHONE CALL", at="phone")]}),
    ("prostate cancer marker had doubled", {"kind": "wide", "set": "home", "time": "night",
                                            "chars": [C("board", 960, 0.85, emotion="shocked", pose="stressed")],
                                            "labels": [L("2X ERROR", at="doubled", color="red", size=130)]}),
    ("additives and dilutions that were never validated", {"kind": "icon", "icons": [ICON("chart_down", "NEVER VALIDATED", at="validated")]}),
    ("its own quality controls were failing", {"kind": "chart", "board": "chalk", "time": "night",
                                               "chart": {"type": "line", "values": [100, 100, 40, 100, 60, 100, 35],
                                                         "labels": ["QC", "QC", "FAIL", "QC", "FAIL", "QC", "FAIL"],
                                                         "title": "QUALITY CONTROL", "trend": "down", "at": 0},
                                               "who": "gibbons"}),
    ("immediate jeopardy is the phrase regulators use", {"kind": "stamp", "text": "JEOPARDY", "color": "red", "size": 150, "at": "jeopardy"}),
    ("holmes kept selling", {"kind": "closeup", "who": "elizabeth", "side": "left", "set": "office", "time": "day",
                             "emotion": "confident", "pose": "present", "talk": True}),
    ("the lab had a vocabulary for them", {"kind": "icon", "icons": [ICON("warning", "ROUTINE", at="routine")]}),
    ("never received correct answers", {"kind": "closeup", "who": "patient", "side": "right", "set": "void", "time": "night",
                                        "emotion": "sad", "labels": [L("NO PHONE CALL", at="phone", color="red", size=110)]}),
    # ---- CHAPTER SEVEN ----
    ("erika cheung was a young lab associate", {"kind": "closeup", "who": "erika", "side": "left", "set": "office",
                                                "era": "modern", "time": "day", "emotion": "happy", "pose": "present",
                                                "lower_third": {"name": "ERIKA CHEUNG", "sub": "WHISTLEBLOWER", "at": 0}}),
    ("she believed in the mission completely", {"kind": "icon", "icons": [ICON("heart", "SHE BELIEVED", at="believed")]}),
    ("quality control samples fail, over and over", {"kind": "icon", "icons": [ICON("warning", "FAILED. AGAIN.", at="fail")]}),
    ("a test should give the same answer twice", {"kind": "icon", "icons": [ICON("target", "SAME ANSWER TWICE", at="twice")]}),
    ("she raised it. nothing happened", {"kind": "closeup", "who": "erika", "side": "right", "set": "void", "time": "night",
                                         "emotion": "worried", "talk": True}),
    ("she was told she was the problem", {"kind": "closeup", "who": "erika", "side": "left", "set": "office", "era": "modern",
                                          "time": "night", "emotion": "sad",
                                          "labels": [L("YOU'RE THE PROBLEM", at="problem", color="red", size=90)]}),
    ("in late two thousand fourteen she quit", {"kind": "walk", "chars": [C("erika", s=0.85, emotion="sad", pose="pockets")]}),
    ("tyler shultz was twenty three", {"kind": "closeup", "who": "tyler", "side": "right", "set": "office", "era": "modern",
                                       "time": "day", "emotion": "confident", "pose": "present",
                                       "lower_third": {"name": "TYLER SHULTZ", "sub": "WHISTLEBLOWER", "at": 0},
                                       "labels": [L("AGE 23", at="twenty", color="cream", size=90)]}),
    ("he saw the falsified data with his own eyes", {"kind": "table", "items": [{"type": "receipt", "title": "THE DATA", "text": "EDITED"}],
                                                     "hand": "tyler"}),
    ("he emailed elizabeth holmes directly", {"kind": "table", "items": [{"type": "phone", "messages": ["THE RESULTS ARE WRONG", "YOU SHOULD KNOW"]}],
                                              "hand": "tyler"}),
    ("her response was to send lawyers", {"kind": "closeup", "who": "boies", "side": "left", "set": "void", "time": "night",
                                          "emotion": "serious", "pose": "present",
                                          "lower_third": {"name": "DAVID BOIES", "sub": "THE LAWYER", "at": 0}}),
    ("the man who had taken on microsoft", {"kind": "icon", "icons": [ICON("lock", "THE FEARED LAWYER", at="microsoft")]}),
    ("calling his claims baseless", {"kind": "table", "items": [{"type": "letter", "title": "FROM BOIES SCHILLER", "text": "BASELESS"}],
                                     "hand": "boies"}),
    ("spend every dollar to bury you", {"kind": "closeup", "who": "boies", "side": "right",
                                        "set": "void", "time": "night", "emotion": "angry",
                                        "labels": [L("WE WILL BURY YOU", at="bury", color="red", size=100)]}),
    ("the eighty nine year old statesman defended theranos", {"kind": "wide", "set": "home", "time": "day",
                                                              "chars": [C("shultz", 700, talk=True, emotion="calm", pose="present"),
                                                                        C("tyler", 1240, emotion="sad", pose="pockets")]}),
    ("four hundred thousand dollars in legal fees", CNT(400000, "TYLER'S LEGAL FEES", prefix="$", icon="moneybag")),
    ("a twenty three year old kid, against an army", {"kind": "wide", "set": "void", "time": "night",
                                                      "chars": [C("tyler", 700, 0.8, emotion="worried", pose="pockets"),
                                                                C("boies", 1200, 0.9, emotion="angry", pose="arms_crossed")]}),
    ("signed his first statement with his real name", {"kind": "closeup", "who": "tyler", "side": "left", "set": "void",
                                                       "time": "night", "emotion": "serious",
                                                       "labels": [L("HIS REAL NAME", at="real", color="gold", size=100)]}),
    ("a reporter was already pulling the thread", {"kind": "icon", "icons": [ICON("hourglass", "THE THREAD", at="thread")]}),
]
PATCHES4 = [
    # ---- CHAPTER EIGHT ----
    ("john carreyrou had spent his career taking down giants", {"kind": "closeup", "who": "carreyrou", "side": "right",
                                                                "set": "office", "time": "day", "emotion": "confident", "pose": "present",
                                                                "lower_third": {"name": "JOHN CARREYROU", "sub": "THE WALL STREET JOURNAL", "at": 0}}),
    ("a tip reached him", {"kind": "icon", "icons": [ICON("phone", "THE TIP", at="tip")]}),
    ("adam clapper", {"kind": "closeup", "who": "prof", "side": "left", "set": "void", "time": "day", "emotion": "neutral",
                      "labels": [L("A PATHOLOGIST", at="pathologist", color="cream", size=90)]}),
    ("violated the basic physics of blood", {"kind": "icon", "icons": [ICON("brain", "PHYSICS SAYS NO", at="physics")]}),
    ("alan beam told him the truth", {"kind": "closeup", "who": "gibbons", "side": "right", "set": "office", "era": "modern", "time": "day",
                                      "emotion": "worried", "talk": True,
                                      "labels": [L("THE LAB DIRECTOR", at="director", color="cream", size=90)]}),
    ("making a bet", {"kind": "closeup", "who": "gibbons", "side": "left", "set": "void",
                      "time": "night", "emotion": "worried", "talk": True,
                      "labels": [L("MAKING A BET", at="bet", color="red", size=110)]}),
    ("the company responded like a nation state", {"kind": "wide", "set": "void", "time": "night",
                                                   "chars": [C("sunny", 760, emotion="angry", pose="point"),
                                                             C("boies", 1180, emotion="serious", pose="arms_crossed")]}),
    ("lawyers threatened the journal itself", {"kind": "table", "items": [{"type": "letter", "title": "TO THE JOURNAL", "text": "DO NOT PUBLISH"}],
                                               "hand": "boies"}),
    ("private investigators looked into his sources", {"kind": "wide", "set": "void", "time": "night",
                                                       "chars": [C("board", 960, emotion="serious", pose="pockets")],
                                                       "labels": [L("SPIES", at="investigators", color="red", size=130)]}),
    ("tyler shultz was followed", {"kind": "walk", "chars": [C("tyler", s=0.8, emotion="nervous", pose="pockets")], "time": "night"}),
    ("murdoch was asked directly about the story", {"kind": "closeup", "who": "board", "side": "left", "set": "office",
                                                    "era": "old", "time": "day", "emotion": "neutral", "talk": True,
                                                    "lower_third": {"name": "RUPERT MURDOCH", "sub": "OWNER, THE JOURNAL", "at": 0}}),
    ("he never interfered", {"kind": "closeup", "who": "carreyrou", "side": "right", "set": "void", "time": "night",
                             "emotion": "calm", "labels": [L("NO INTERFERENCE", at="never", color="lime", size=100)]}),
    ("sold his entire theranos stake back for about one dollar", CNT(1, "MURDOCH'S EXIT PRICE", prefix="$", icon="coins")),
    ("one hundred twenty one million dollars, traded for a dollar", {"kind": "wide", "set": "void", "time": "night",
                                                                     "chars": [C("board", 960, 0.9, emotion="shocked", pose="pockets")],
                                                                     "labels": [L("$121M FOR $1", at="dollar", color="gold", size=120)]}),
    ("hot startup theranos has struggled with its blood test technology", {"kind": "table",
                                                                           "items": [{"type": "newspaper", "title": "THE WALL STREET JOURNAL",
                                                                                      "text": "THERANOS HAS STRUGGLED WITH ITS BLOOD TEST TECHNOLOGY"}],
                                                                           "hand": "carreyrou"}),
    ("this is what happens when you work to change things", {"kind": "closeup", "who": "elizabeth", "side": "left", "set": "void",
                                                             "time": "night", "emotion": "confident", "talk": True,
                                                             "labels": [L("THEY THINK YOU'RE CRAZY", at="crazy", color="cream", size=90)]}),
    ("she threatened to fight it all the way", {"kind": "closeup", "who": "elizabeth", "side": "right", "set": "void",
                                                "time": "night", "emotion": "smug"}),
    ("the journal did something almost old fashioned", {"kind": "icon", "icons": [ICON("book", "STORY TWO. STORY THREE.", at="second")]}),
    ("the thread would not stop unraveling", {"kind": "icon", "icons": [ICON("hourglass", "UNRAVELING", at="thread")]}),
    ("the empire cracked in a single afternoon", {"kind": "stamp", "text": "CRACKED", "color": "red", "size": 150, "at": "cracked"}),
    # ---- THE SAFEGUARDS ----
    ("the part of the system that was supposed to catch", {"kind": "icon", "icons": [ICON("lock", "THE SAFEGUARDS", at="safeguards")]}),
    ("they are regulated. federal inspectors certify them", {"kind": "wide", "set": "office", "era": "modern", "wall": "green", "time": "day",
                                                             "chars": [C("board", 800, emotion="serious", pose="present"),
                                                                       C("gibbons", 1160, emotion="neutral", pose="present")]}),
    ("theranos had a certified lab. on paper, it passed", {"kind": "table", "items": [{"type": "contract", "title": "CERTIFIED", "text": "ON PAPER"}],
                                                           "hand": "elizabeth"}),
    ("lived in a gray zone", {"kind": "wide", "set": "void", "time": "night",
                              "chars": [C("elizabeth", 960, 0.9, emotion="smug", pose="present")],
                              "labels": [L("THE GRAY ZONE", at="gray", color="red", size=110)]}),
    ("proficiency testing time came", {"kind": "icon", "icons": [ICON("target", "THE SAMPLE TEST", at="proficiency")]}),
    ("run, again, on the commercial machines", {"kind": "icon", "icons": [ICON("laptop", "THE CHEAT", at="commercial")]}),
    ("it failed quietly, in the gap", {"kind": "closeup", "who": "gibbons", "side": "left", "set": "void", "time": "night",
                                       "emotion": "sad", "labels": [L("THE GAP", at="gap", color="red", size=140)]}),
    ("one reporter with a notebook became more important", {"kind": "closeup", "who": "carreyrou", "side": "right", "set": "void",
                                                            "time": "night", "emotion": "serious"}),
    # ---- THE INVESTIGATION ----
    ("federal agents started pulling quietly", {"kind": "wide", "set": "void", "time": "night",
                                                "chars": [C("board", 960, emotion="serious", pose="pockets")],
                                                "labels": [L("THE FEDS", at="agents", color="red", size=140)]}),
    ("inspectors visited the newark laboratory", {"kind": "wide", "set": "office", "era": "modern", "wall": "green", "time": "day",
                                                  "chars": [C("board", 700, enter="left", emotion="serious", pose="present"),
                                                            C("sunny", 1220, emotion="nervous", pose="present")],
                                                  "tag": "NEWARK, CA"}),
    ("documents were missing", {"kind": "table", "items": [{"type": "letter", "title": "REQUESTED", "text": "MISSING"}],
                                "stamp": {"text": "MISSING", "at": "missing"}}),
    ("staff were moved out of rooms", {"kind": "wide", "set": "office", "era": "modern", "wall": "grey", "time": "day",
                                       "chars": [C("gibbons", 800, emotion="nervous", exit="right"),
                                                 C("board", 1180, emotion="serious", pose="present")]}),
    ("opened a criminal investigation", {"kind": "icon", "icons": [ICON("lock", "CRIMINAL CASE", at="criminal")]}),
    ("agents began interviewing former employees", {"kind": "wide", "set": "void", "time": "night",
                                                    "chars": [C("tyler", 760, talk=True, emotion="worried", pose="present"),
                                                              C("board", 1200, emotion="serious", pose="present")]}),
    ("telling everything they knew", {"kind": "closeup", "who": "erika", "side": "left", "set": "void", "time": "night",
                                      "emotion": "serious", "talk": True}),
    ("the grand jury heard the story of the dilution", {"kind": "wide", "set": "board", "time": "night",
                                                        "chars": [C("board", 760, emotion="neutral"),
                                                                  C("board", 1180, emotion="neutral")]}),
    ("ended with two indictments", {"kind": "table", "items": [{"type": "contract", "title": "INDICTMENTS", "text": "TWO DEFENDANTS"}],
                                    "stamp": {"text": "INDICTED", "at": "indictments"}}),
    ("the united states government repeat them in federal court", {"kind": "wide", "set": "board", "time": "day",
                                                                   "chars": [C("elizabeth", 960, 0.85, emotion="nervous", pose="present")]}),
    # ---- CHAPTER NINE ----
    ("the checks came faster than the lawyers could stop them", {"kind": "icon", "icons": [ICON("warning", "IT BEGINS", at="checks")]}),
    ("patients were in immediate jeopardy", {"kind": "table",
                                             "items": [{"type": "letter", "title": "FROM C M S", "text": "IMMEDIATE JEOPARDY"}],
                                             "stamp": {"text": "JEOPARDY", "at": "jeopardy"}}),
    ("banned elizabeth holmes and sunny balwani", {"kind": "wide", "set": "void", "time": "night",
                                                   "chars": [C("elizabeth", 760, emotion="shocked", pose="stressed"),
                                                             C("sunny", 1180, emotion="shocked", pose="stressed")],
                                                   "stamp": {"text": "BANNED", "at": "banned"}}),
    ("thirty one thousand patient reports", CNT(31000, "REPORTS VOIDED", icon="warning")),
    ("suspended the partnership immediately", {"kind": "table", "items": [{"type": "contract", "title": "WALGREENS", "text": "TERMINATED"}],
                                               "stamp": {"text": "OVER", "at": "suspended"}}),
    ("safeway clinics had quietly emptied out", {"kind": "wide", "set": "street", "shop": "SAFEWAY", "time": "dusk",
                                                 "chars": [C("patient", 960, 0.8, emotion="sad", pose="pockets")]}),
    ("valuation became eight hundred million", CNT(800000000, "THE NEW VALUATION", prefix="$", icon="chart_down")),
    ("cut her net worth from four and a half billion to zero", {"kind": "chart", "board": "white", "time": "night",
                                                                "chart": {"type": "bar", "values": [4500, 0], "labels": ["2015", "2018"],
                                                                          "title": "FORBES: NET WORTH", "unit": "$M", "trend": "down", "at": 0}}),
    ("charged her with massive fraud", {"kind": "table", "items": [{"type": "letter", "title": "FROM THE S E C", "text": "MASSIVE FRAUD"}],
                                        "stamp": {"text": "FRAUD", "at": "fraud"}}),
    ("half a million dollars", CNT(500000, "THE SEC SETTLEMENT", prefix="$", icon="coins")),
    ("nearly nineteen million shares surrendered", CNT(19000000, "SHARES SURRENDERED", icon="chart_down")),
    ("ten year ban", {"kind": "icon", "icons": [ICON("lock", "10 YEAR BAN", at="ban")]}),
    ("the company itself was dissolved", {"kind": "stamp", "text": "DISSOLVED", "color": "red", "size": 150, "at": "dissolved"}),
    ("worth less than the pipes in the walls", {"kind": "closeup", "who": "elizabeth", "side": "left", "set": "void",
                                                "time": "night", "emotion": "sad"}),
    ("laid off in waves", {"kind": "crowd", "count": 22, "emotion": "sad", "highlight": "tyler"}),
    ("the walmart family, murdoch, the education secretary's family", {"kind": "wide", "set": "void", "time": "night",
                                                                       "chars": [C("board", 700, emotion="shocked", pose="pockets"),
                                                                                 C("board", 1220, emotion="shocked", pose="pockets")]}),
    ("more than six hundred million dollars, gone", CNT(600000000, "GONE", prefix="$", icon="chart_down")),
    ("what came next was criminal", {"kind": "closeup", "who": "board", "side": "right", "set": "void", "time": "night",
                                     "emotion": "serious", "labels": [L("CRIMINAL", at="criminal", color="red", size=150)]}),
    # ---- CHAPTER TEN ----
    ("a federal grand jury indicted elizabeth holmes and sunny balwani", {"kind": "table",
                                                                          "items": [{"type": "newspaper", "title": "INDICTMENT", "text": "HOLMES AND BALWANI CHARGED"}],
                                                                          "hand": "carreyrou"}),
    ("secretly been in a relationship with since she was eighteen", {"kind": "wide", "set": "void", "time": "night",
                                                                     "chars": [C("elizabeth", 780, emotion="neutral", face=0.6),
                                                                               C("sunny", 1140, emotion="neutral", face=-0.6)]}),
    ("never told a single investor or board member", {"kind": "closeup", "who": "shultz", "side": "left", "set": "void",
                                                      "time": "night", "emotion": "shocked",
                                                      "labels": [L("A SECRET", at="secret", color="red", size=130)]}),
    ("met her on a summer trip to beijing", {"kind": "map", "places": [{"name": "BEIJING"}, {"name": "CALIFORNIA"}], "vehicle": "plane"}),
    ("ran the lab like a naval ship", {"kind": "closeup", "who": "sunny", "side": "right", "set": "void", "time": "night",
                                       "emotion": "angry", "labels": [L("LIKE A WARSHIP", at="ship", color="red", size=110)]}),
    ("accusations of psychological and sexual abuse", {"kind": "closeup", "who": "elizabeth", "side": "left",
                                                       "set": "void", "time": "night", "emotion": "sad"}),
    ("none of that excused a decade of fraud", {"kind": "closeup", "who": "board", "side": "right", "set": "board",
                                                "time": "day", "emotion": "serious", "talk": True,
                                                "labels": [L("A DECADE OF FRAUD", at="decade", color="red", size=90)]}),
    ("her trial began in august, two thousand twenty one", {"kind": "skyline", "time": "day", "tag": "SAN JOSE, 2021"}),
    ("jurors wore masks", {"kind": "crowd", "count": 14, "emotion": "neutral"}),
    ("she gave birth to her first child", {"kind": "icon", "icons": [ICON("heart", "A CHILD, MID TRIAL", at="child")]}),
    ("the jury heard from the patients", {"kind": "closeup", "who": "patient", "side": "left", "set": "void", "time": "night",
                                          "emotion": "sad", "talk": True}),
    ("former safeway chief executive", {"kind": "closeup", "who": "board", "side": "right", "set": "board", "time": "day",
                                        "emotion": "serious", "talk": True,
                                        "lower_third": {"name": "THE SAFEWAY CEO", "sub": "$350,000,000", "at": 0}}),
    ("would not trust the results for their own families", {"kind": "closeup", "who": "gibbons", "side": "left", "set": "void",
                                                            "time": "night", "emotion": "serious", "talk": True,
                                                            "labels": [L("NOT FOR THEIR OWN KIDS", at="families", color="red", size=90)]}),
    ("from elizabeth holmes herself", {"kind": "closeup", "who": "elizabeth", "side": "right", "set": "board", "time": "day",
                                       "emotion": "neutral", "pose": "present", "talk": True}),
    ("more than twenty hours on the witness stand", CNT(20, "HOURS ON THE STAND", suffix="+", icon="clock")),
    ("she blamed balwani", {"kind": "wide", "set": "board", "time": "day",
                            "chars": [C("elizabeth", 760, talk=True, emotion="worried", pose="point", face=0.4),
                                      C("sunny", 1200, emotion="angry", pose="arms_crossed", face=-0.4)]}),
    ("name the tests that actually worked", {"kind": "table", "items": [{"type": "receipt", "title": "TESTS THAT WORKED", "text": "ONE"}],
                                             "hand": "board"}),
    ("noticeably different from her natural voice", {"kind": "wide", "set": "void", "time": "night",
                                                     "chars": [C("elizabeth", 960, 0.9, emotion="nervous", pose="pockets")],
                                                     "labels": [L("THE BARITONE", at="deep", color="cream", size=100),
                                                                L("HER REAL VOICE", at="natural", color="lime", size=100)]}),
    ("guilty on four counts, not guilty on four, deadlocked on three", {"kind": "wide", "set": "board", "time": "night",
                                                                        "chars": [C("elizabeth", 960, 0.9, emotion="shocked", pose="present")],
                                                                        "labels": [L("GUILTY: 4", at="guilty", color="red", size=110),
                                                                                   L("NOT GUILTY: 4", at="guilty", color="lime", size=90),
                                                                                   L("HUNG: 3", at="deadlocked", color="cream", size=90)]}),
    ("when the verdict was read, holmes stood perfectly still", {"kind": "closeup", "who": "elizabeth", "side": "left", "set": "board",
                                                                 "time": "day", "emotion": "shocked"}),
    ("erika cheung testified about the quality control failures", {"kind": "closeup", "who": "erika", "side": "right",
                                                                   "set": "board", "time": "day", "emotion": "sad", "talk": True}),
    ("tyler shultz testified about the falsified data", {"kind": "closeup", "who": "tyler", "side": "left", "set": "board",
                                                         "time": "day", "emotion": "serious", "talk": True}),
    ("destroying evidence of problems in the final days", {"kind": "table", "items": [{"type": "letter", "title": "THE FINAL DAYS", "text": "DESTROYED"}],
                                                           "stamp": {"text": "DESTROYED", "at": "destroying"}}),
    ("sentenced to one hundred thirty five months in federal prison", CNT(135, "MONTHS IN PRISON", icon="lock")),
    ("eleven years and three months", {"kind": "icon", "icons": [ICON("clock", "11 YEARS, 3 MONTHS", at="eleven")]}),
    ("sunny balwani got twelve years and eleven months", {"kind": "icon", "icons": [ICON("clock", "BALWANI: 12 YEARS, 11 MONTHS", at="twelve")]}),
    ("repay four hundred fifty two million dollars to their victims", CNT(452000000, "RESTITUTION", prefix="$", icon="moneybag")),
    ("distilled into a folder of printouts", {"kind": "table", "items": [{"type": "photo", "text": "THE EVIDENCE FOLDER"}],
                                              "hand": "carreyrou"}),
]
PATCHES5 = [
    # ---- THE NUMBERS ----
    ("that was the valuation, built on a machine that never worked", CNT(9000000000, "THE VALUATION", prefix="$", icon="moneybag")),
    ("raised from investors who signed away their right to check", CNT(945000000, "RAISED", prefix="$", icon="moneybag")),
    ("her personal fortune on paper, cut to zero", {"kind": "wide", "set": "void", "time": "night",
                                                    "chars": [C("elizabeth", 960, 0.9, emotion="sad", pose="pockets")],
                                                    "labels": [L("$4.5B TO ZERO", at="zero", color="red", size=130)]}),
    ("two hundred tests promised. one approved", {"kind": "icon", "icons": [ICON("target", "200 PROMISED. 1 APPROVED.", at="promised")]}),
    ("thirty one thousand patient reports, voided", CNT(31000, "VOIDED", icon="warning")),
    ("spent by safeway on empty clinics", {"kind": "wide", "set": "street", "shop": "SAFEWAY", "time": "dusk",
                                           "chars": [C("patient", 960, 0.8, emotion="sad", pose="pockets")],
                                           "labels": [L("$350,000,000", at="hundred", color="red", size=110)]}),
    ("four hundred fifty two million dollars, ordered repaid", CNT(452000000, "OWED", prefix="$", icon="moneybag")),
    ("one hundred thirty five months, for her", {"kind": "icon", "icons": [ICON("lock", "HER: 135 MONTHS", at="hundred")]}),
    ("twelve years and eleven months, for him", {"kind": "icon", "icons": [ICON("lock", "HIM: 12 YEARS, 11 MONTHS", at="twelve")]}),
    ("not one investor ever asked to see the machine prove itself", {"kind": "icon", "icons": [ICON("warning", "NOBODY ASKED", at="asked")]}),
    ("twelve years is how long a lie can run", {"kind": "icon", "icons": [ICON("hourglass", "12 YEARS", at="twelve")]}),
    # ---- CHAPTER ELEVEN ----
    ("prison camp in bryan, texas", {"kind": "map", "places": [{"name": "CALIFORNIA"}, {"name": "BRYAN, TEXAS"}], "vehicle": "car",
                                     "tag": "FPC BRYAN, TEXAS"}),
    ("fellow inmates included a reality television star", {"kind": "wide", "set": "home", "time": "day",
                                                           "chars": [C("elizabeth", 760, 0.8, emotion="neutral", pose="present"),
                                                                     C("patient", 1180, 0.8, emotion="neutral", pose="present")]}),
    ("inmate number two four nine six five", {"kind": "table", "items": [{"type": "photo", "text": "INMATE 24965-118"}], "hand": "elizabeth"}),
    ("her lawyers have fought the conviction ever since", {"kind": "wide", "set": "board", "time": "day",
                                                           "chars": [C("boies", 700, emotion="serious", pose="present"),
                                                                     C("board", 1220, emotion="neutral", pose="present")]}),
    ("a judge cut her sentence by twelve months", CNT(12, "MONTHS CUT, MARCH 2026", icon="clock")),
    ("became ten years and three months", {"kind": "icon", "icons": [ICON("clock", "NOW 10 YEARS, 3 MONTHS", at="ten")]}),
    ("moves to a halfway house in august, two thousand twenty seven", {"kind": "icon", "icons": [{"name": "calendar", "text": "AUG 2027", "top": "HALFWAY HOUSE", "at": "august"}]}),
    ("walks free in february, two thousand thirty", {"kind": "icon", "icons": [{"name": "calendar", "text": "FEB 2030", "top": "RELEASE", "at": "february"}]}),
    ("a hotel heir named billy evans", {"kind": "closeup", "who": "billy", "side": "left", "set": "office", "era": "modern",
                                        "time": "day", "emotion": "confident", "pose": "present",
                                        "lower_third": {"name": "BILLY EVANS", "sub": "HOTEL HEIR", "at": 0}}),
    ("started a new blood testing company", {"kind": "icon", "icons": [ICON("bulb", "A NEW COMPANY", at="company")]}),
    ("haemanthus, the latin name of a flower", {"kind": "wide", "set": "void", "time": "night",
                                                "chars": [C("billy", 960, 0.9, emotion="confident", pose="present")],
                                                "labels": [L("HAEMANTHUS", at="haemanthus", color="gold", size=140),
                                                           L("THE BLOOD LILY", at="lily", color="cream", size=90)]}),
    ("technique called raman spectroscopy", {"kind": "icon", "icons": [ICON("bulb", "LIGHT, NOT NEEDLES", at="light")]}),
    ("shining light instead of chemistry is even harder", {"kind": "closeup", "who": "prof", "side": "right", "set": "void",
                                                           "time": "night", "emotion": "serious", "talk": True}),
    ("running early screening tests", {"kind": "icon", "icons": [ICON("target", "EARLY TESTS", at="screening")]}),
    ("theranos two point oh", {"kind": "stamp", "text": "2.0", "color": "red", "size": 150, "at": "point"}),
    # ---- WHAT BECAME OF THEM ----
    ("did not get rich. they got free", {"kind": "wide", "set": "street", "time": "day",
                                         "chars": [C("tyler", 720, emotion="calm", pose="present"),
                                                   C("erika", 1200, emotion="calm", pose="present")]}),
    ("tyler shultz went on to found a company", {"kind": "wide", "set": "office", "era": "modern", "wall": "teal", "time": "day",
                                                 "chars": [C("tyler", 960, 0.9, emotion="confident", pose="present")]}),
    ("national prize for truth telling", {"kind": "icon", "icons": [ICON("trophy", "THE TRUTH TELLING PRIZE", at="prize")]}),
    ("wrote a book about the case, called bad blood", {"kind": "table", "items": [{"type": "newspaper", "title": "BAD BLOOD", "text": "THE BOOK"}],
                                                       "hand": "carreyrou"}),
    ("taught in business and engineering schools", {"kind": "icon", "icons": [ICON("book", "TAUGHT IN SCHOOLS", at="schools")]}),
    ("film about the story has been in development", {"kind": "icon", "icons": [ICON("trophy", "HOLLYWOOD", at="hollywood")]}),
    ("george shultz lived to see his grandson vindicated", {"kind": "wide", "set": "home", "time": "day",
                                                            "chars": [C("shultz", 760, emotion="calm", pose="present"),
                                                                      C("tyler", 1180, emotion="calm", pose="present")]}),
    ("died in two thousand twenty one, at the age of one hundred", {"kind": "wide", "set": "void", "time": "night",
                                                                    "chars": [C("shultz", 960, 0.9, emotion="calm", pose="present")],
                                                                    "labels": [L("1902 - 2021", at="hundred", color="cream", size=110)]}),
    ("asked that his experience with theranos be studied", {"kind": "closeup", "who": "shultz", "side": "left", "set": "void",
                                                            "time": "night", "emotion": "calm", "talk": True}),
    ("the safeway chief executive who spent three hundred fifty million dollars", {"kind": "wide", "set": "street", "shop": "SAFEWAY", "time": "dusk",
                                                                                   "chars": [C("board", 960, 0.85, emotion="sad", pose="pockets")]}),
    ("ian gibbons is still gone", {"kind": "wide", "set": "void", "time": "night",
                                   "chars": [C("gibbons", 960, 0.9, emotion="calm", pose="present")],
                                   "labels": [L("A TRUE SCIENTIST", at="true", color="cream", size=100)]}),
    ("his widow said he was a true scientist", {"kind": "closeup", "who": "patient", "side": "right", "set": "void", "time": "night",
                                                "emotion": "sad", "talk": True}),
    # ---- EPILOGUE ----
    ("wanted her to be real so badly that it stopped checking", {"kind": "closeup", "who": "elizabeth", "side": "left", "set": "void",
                                                                 "time": "night", "emotion": "smug",
                                                                 "labels": [L("THEY WANTED TO BELIEVE", at="believe", color="gold", size=100)]}),
    ("four presidential medals of freedom, two senators, and zero scientists", {"kind": "wide", "set": "board", "time": "night",
                                                                                "chars": [C("shultz", 640, emotion="neutral"),
                                                                                          C("board", 960, emotion="neutral"),
                                                                                          C("board", 1280, emotion="neutral")],
                                                                                "labels": [L("4 MEDALS. 2 SENATORS.", at="medals", color="cream", size=90),
                                                                                           L("0 SCIENTISTS", at="scientists", color="red", size=130)]}),
    ("not one investor asked to watch the machine run a simple test twice", {"kind": "icon", "icons": [ICON("target", "TWICE. NOBODY ASKED.", at="twice")]}),
    ("the story was flawless. the product gave a healthy woman a fake miscarriage", {"kind": "versus",
                                                                                     "left": {"who": "elizabeth", "title": "THE STORY", "emotion": "smug", "pose": "present", "at": "story"},
                                                                                     "right": {"who": "patient", "title": "THE PRODUCT", "emotion": "sad", "pose": "pockets", "at": "product"}}),
    ("fake it till you make it", {"kind": "icon", "icons": [ICON("warning", "FAKE IT TILL YOU MAKE IT", at="fake")]}),
    ("it works for phones. it works for apps", {"kind": "icon", "icons": [ICON("laptop", "PHONES. APPS.", at="phones")]}),
    ("not for the liquid that carries oxygen", {"kind": "icon", "icons": [ICON("warning", "NOT FOR BLOOD", at="blood")]}),
    ("cost one scientist his life", {"kind": "wide", "set": "void", "time": "night",
                                     "chars": [C("gibbons", 960, 0.9, emotion="sad", pose="present")]}),
    ("cost one grandson his grandfather's trust", {"kind": "wide", "set": "home", "time": "night",
                                                   "chars": [C("tyler", 760, emotion="sad", pose="pockets", face=0.4),
                                                             C("shultz", 1180, emotion="sad", pose="pockets", face=-0.4)]}),
    ("cost a reporter two years of his life", {"kind": "closeup", "who": "carreyrou", "side": "left", "set": "void",
                                               "time": "night", "emotion": "tired"}),
    ("telling the truth was worth more than their careers", {"kind": "wide", "set": "street", "time": "day",
                                                             "chars": [C("tyler", 720, emotion="serious", pose="present"),
                                                                       C("erika", 1200, emotion="serious", pose="present")]}),
    ("they lost jobs, money, and years", {"kind": "icon", "icons": [ICON("hourglass", "JOBS. MONEY. YEARS.", at="jobs")]}),
    ("they still signed their names", {"kind": "table", "items": [{"type": "contract", "title": "THE STATEMENT", "text": "SIGNED"}], "hand": "tyler"}),
    ("the machine was fake. the courage was real", {"kind": "closeup", "who": "tyler", "side": "right", "set": "void",
                                                    "time": "night", "emotion": "serious", "pose": "present",
                                                    "labels": [L("THE MACHINE: FAKE", at="fake", color="red", size=90),
                                                               L("THE COURAGE: REAL", at="real", color="lime", size=100)]}),
    ("the pitch will be beautiful. the board will be famous", {"kind": "closeup", "who": "elizabeth", "side": "left", "set": "void",
                                                               "time": "night", "emotion": "smug", "pose": "present"}),
    ("ask to see the machine work", {"kind": "closeup", "who": "elizabeth", "side": "right", "set": "void", "time": "night",
                                     "emotion": "serious", "talk": True,
                                     "labels": [L("ASK TO SEE IT WORK", at="work", color="gold", size=100)]}),
    ("ask to see it work twice, on a bad day", {"kind": "icon", "icons": [ICON("target", "TWICE. BAD DAY.", at="twice")]}),
    ("a promise that cannot survive that question", {"kind": "closeup", "who": "prof", "side": "left", "set": "void",
                                                     "time": "night", "emotion": "serious"}),
    ("it is a performance", {"kind": "stamp", "text": "A PERFORMANCE", "color": "red", "size": 120, "at": "performance"}),
    # ---- OUTRO ----
    ("if this story pulled you in, subscribe", {"kind": "wide", "set": "street", "shop": "PHARMACY", "time": "day",
                                                "chars": [C("elizabeth", 960, 0.9, emotion="happy", pose="wave")],
                                                "labels": [L("SUBSCRIBE", at="subscribe", color="lime", size=140)]}),
]

PATCHES = PATCHES + PATCHES2 + PATCHES3 + PATCHES4 + PATCHES5

# ---------- parse script into events ----------
sys.path.insert(0, "/workspace/github__rupeshpro601-oss__-episode-series/skill/reachmora-2d-longform")
from engine.timing import sentences as split_sentences

EVENTS = []
SENTS = []
for para in RAW.splitlines():
    para = para.strip()
    if not para:
        continue
    if para.startswith("# "):
        m = para[2:].upper()
        card = next((c for c in CARDS if m.startswith(c["match"])), None)
        EVENTS.append(("card", card))
    else:
        for s in split_sentences(para):
            idx = len(SENTS)
            SENTS.append(s)
            EVENTS.append(("sent", idx))

TIMING = json.load(open(P + "/timing.json", encoding="utf-8"))
ST = {}
for s in TIMING["sentences"]:
    ST[s["i"]] = (s["start"], s["end"])
N = len(SENTS)
assert len(ST) == N, (len(ST), N)
DUR = TIMING["duration"]
print(f"{N} sentences, {DUR:.0f}s voice")

# ---------- word-number parser for auto counters ----------
UNITS = {"one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7, "eight": 8, "nine": 9,
         "ten": 10, "eleven": 11, "twelve": 12, "thirteen": 13, "fourteen": 14, "fifteen": 15, "sixteen": 16,
         "seventeen": 17, "eighteen": 18, "nineteen": 19, "twenty": 20, "thirty": 30, "forty": 40,
         "fifty": 50, "sixty": 60, "seventy": 70, "eighty": 80, "ninety": 90}
MAGS = {"hundred": 100, "thousand": 1000, "million": 10**6, "billion": 10**9}


def parse_number_words(text):
    total, cur = 0, 0
    found = False
    for w in re.findall(r"[a-z]+", text.lower()):
        if w in UNITS:
            cur += UNITS[w]; found = True
        elif w in MAGS:
            if cur == 0: cur = 1
            total += cur * MAGS[w]; cur = 0
        elif total or cur or found:
            break
    return total + cur if found else None


def pick_caption(text):
    ws = [w.strip(".,!?'\"") for w in text.split()]
    ws = [w for w in ws if w.lower() not in STOP and len(w) > 3 and w.isalpha()]
    return " ".join(ws[:2]).upper() if ws else "THE NUMBER"


STOP = set("the a an of to and or but in on for with that this it is are was were be been have has had do does "
           "did not no as at by from they them their he she his her you your we our i me my dollars dollar in "
           "than into out up down over under more most about against between because while when where which "
           "who whom whose what would could should will shall may might must can cannot company her his".split())

ICON_KW = [("money", "moneybag"), ("billion", "moneybag"), ("million", "moneybag"), ("thousand", "coins"),
           ("stock", "chart_up"), ("price", "chart_up"), ("valuation", "chart_up"), ("share", "chart_up"),
           ("machine", "laptop"), ("device", "laptop"), ("lab", "brain"), ("science", "brain"), ("blood", "target"),
           ("test", "target"), ("idea", "bulb"), ("secret", "lock"), ("lawyer", "book"), ("letter", "book"),
           ("book", "book"), ("risk", "warning"), ("warn", "warning"), ("fraud", "warning"), ("lie", "warning"),
           ("time", "clock"), ("year", "clock"), ("month", "clock"), ("day", "clock"), ("hour", "clock"),
           ("love", "heart"), ("office", "house"), ("home", "house"), ("store", "house"), ("clinic", "house"),
           ("prison", "lock"), ("court", "book"), ("trial", "book"), ("jury", "book"), ("data", "chart_up"),
           ("result", "target"), ("report", "book"), ("investor", "moneybag"), ("dollar", "moneybag"),
           ("hundred", "coins"), ("crowd", "money"), ("people", "money"), ("patient", "heart"),
           ("whistleblower", "warning"), ("reporter", "book"), ("journal", "book"), ("newspaper", "book")]
GENERIC_ICONS = ["bulb", "brain", "laptop", "money", "clock", "book", "target", "coins"]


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


def in_group(word, i0, i1):
    t = " ".join(SENTS[i0:i1 + 1]).lower().replace(",", " ")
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


# ---------- group sentences into shots ----------
keys = [k for k, _ in PATCHES]


def is_anchor(text):
    t = text.lower()
    return any(k in t for k in keys)


groups = []
cur = []
for ev, val in EVENTS:
    if ev == "card":
        if cur:
            groups.append({"s": cur, "card": None}); cur = []
        groups.append({"card": val})
        continue
    if is_anchor(SENTS[val]) or not cur:
        if cur:
            groups.append({"s": cur, "card": None})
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
shots = []
last_kinds = []
seen = set()


def lt_for(cid):
    if cid in seen or cid not in LT:
        return None
    seen.add(cid)
    return {"name": LT[cid][0], "sub": LT[cid][1], "at": 0}


gi = 0
for g in groups:
    if g.get("card") is not None or ("card" in g and g.get("card")):
        c = g["card"]
        if c:
            shots.append({"kind": "title", "text": c["text"], "sub": c["sub"], "hold": c["hold"]})
        continue
    if "s" not in g or not g["s"]:
        continue
    i0, i1 = g["s"][0], g["s"][-1]
    gtext = " ".join(SENTS[i0:i1 + 1]).lower()
    spec = None
    used_patch = False
    for key, ov in PATCHES:
        if key in gtext:
            spec = json.loads(json.dumps(ov))
            used_patch = True
            break
    if spec is None:
        num = parse_number_words(gtext)
        if num is not None and num >= 100:
            prefix = "$" if "dollar" in gtext else ""
            if 1900 <= num <= 2099:
                spec = {"kind": "icon", "icons": [ICON("calendar", str(num), at=0)]}
            else:
                cap = pick_caption(gtext)
                spec = CNT(num, cap, prefix=prefix, icon=pick_icon(gtext))
        else:
            used_patch = False
            kd = "icon" if (gi % 3 == 2) else ("closeup" if (gi % 3 == 1 and last_kinds[-1:] == ["wide"]) else "wide")
            if len(last_kinds) >= 2 and last_kinds[-1] == kd and last_kinds[-2] == kd:
                kd = "closeup" if kd != "closeup" else "wide"
            if kd == "wide":
                em = ["neutral", "calm", "confident", "worried", "thinking"][gi % 5]
                who = "elizabeth"
                for cid in ("sunny", "tyler", "erika", "carreyrou", "shultz", "gibbons", "boies", "board", "patient", "prof"):
                    if cid in gtext:
                        who = cid
                        break
                spec = {"kind": "wide", "set": "office", "time": "night" if gi % 2 else "day",
                        "chars": [C(who, 960, pose="present", emotion=em, face=0.2 if gi % 2 else -0.2)]}
                pl = pick_label(gtext) if gi % 2 == 0 else None
                if pl:
                    spec["labels"] = [L(pl, at=0, color="lime" if gi % 2 else "cream", size=100)]
                lt = lt_for(who)
                if lt:
                    spec["lower_third"] = lt
            elif kd == "closeup":
                who = "elizabeth"
                for cid in ("sunny", "tyler", "erika", "carreyrou", "shultz", "gibbons", "boies", "board", "patient", "prof"):
                    if cid in gtext:
                        who = cid
                        break
                spec = {"kind": "closeup", "who": who, "side": "left" if gi % 2 else "right",
                        "set": "office", "time": "night" if gi % 3 else "day",
                        "emotion": ["neutral", "thinking", "worried", "nervous"][gi % 4]}
                pl = pick_label(gtext) if gi % 3 != 2 else None
                if pl:
                    spec["labels"] = [L(pl, at=0, color="cream", size=100)]
                lt = lt_for(who)
                if lt:
                    spec["lower_third"] = lt
            else:
                pl = pick_label(gtext)
                spec = {"kind": "icon",
                        "icons": [{"name": pick_icon(gtext), "label": pl or "THE STORY", "at": 0}]}
    if spec.get("kind") == "stamp":
        st = spec.pop("stamp", None) or {"text": spec.pop("text", "STAMP"), "at": 0}
        st.setdefault("at", 0)
        spec = {"kind": "wide", "set": "void", "time": "night",
                "chars": [C("elizabeth", 960, 0.9, emotion="shocked", pose="present")],
                "stamp": st}
    spec["s"] = [i0, i1]
    spec["patched"] = used_patch
    nfix = fix_at(spec, i0, i1)
    if nfix:
        print(f"  shot {len(shots)}: fixed {nfix} missing cue word(s) ({SENTS[i0][:40]})")
    last_kinds.append(spec["kind"])
    shots.append(spec)
    gi += 1

# ---------- post-process: merge too-short shots, enrich over-long ones ----------
keep = []
for sh in shots:
    if "s" not in sh or sh.get("kind") == "title" or not keep:
        keep.append(sh)
        continue
    prev = keep[-1]
    if "s" not in prev or prev.get("kind") == "title":
        keep.append(sh)
        continue
    pt0, pt1 = ST[prev["s"][0]][0], ST[prev["s"][-1]][1]
    t1 = ST[sh["s"][-1]][1]
    sh_short = t1 - pt1 < 2.0
    prev_short = pt1 - pt0 < 2.0
    if sh_short and t1 - pt0 <= 10.0:
        if prev.get("patched") and not sh.get("patched"):
            prev["s"][1] = sh["s"][-1]
        elif sh.get("patched") and not prev.get("patched"):
            newspec = dict(sh)
            newspec["s"] = [prev["s"][0], sh["s"][-1]]
            keep[-1] = newspec
        else:
            prev["s"][1] = sh["s"][-1]
    elif prev_short and t1 - pt0 <= 10.0 and not sh.get("patched"):
        prev["s"][1] = sh["s"][-1]
    else:
        keep.append(sh)
shots = keep
for sh in shots:
    if "s" not in sh or sh.get("kind") == "title":
        continue
    t0, t1 = ST[sh["s"][0]][0], ST[sh["s"][-1]][1]
    d = t1 - t0
    gtext = " ".join(SENTS[sh["s"][0]:sh["s"][-1] + 1])
    if sh["kind"] == "icon" and d > 10:
        half = gtext[len(gtext) // 2:]
        pl = pick_label(half) or "THE STORY"
        sh["icons"].append({"name": pick_icon(half), "label": pl, "at": 0.55})
    elif sh["kind"] == "counter" and d > 10 and "compare" not in sh:
        sh["compare"] = {"text": pick_label(gtext) or "THE DAMAGE", "icon": pick_icon(gtext), "at": 0.5}
    elif sh["kind"] == "wide" and d > 11:
        sh.setdefault("labels", [])
        if len(sh["labels"]) < 2:
            pl = pick_label(gtext[len(gtext) // 2:])
            if pl:
                sh["labels"].append(L(pl, at=0.55, color="gold", size=100))

# ---------- polaroid ending ----------
last = shots[-1]
last["polaroid"] = {"at": 0.7, "who": "elizabeth", "caption": "the machine never worked"}

story = {"title": "Theranos_The_Nine_Billion_Dollar_Lie", "mood": "dramatic", "cast": CAST, "shots": shots}
json.dump(story, open(P + "/story.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False)
print("shots:", len(shots))
kinds = {}
for s in shots:
    kinds[s.get("kind", "wide")] = kinds.get(s.get("kind", "wide"), 0) + 1
print(kinds)
