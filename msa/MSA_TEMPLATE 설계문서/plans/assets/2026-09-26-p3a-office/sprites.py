# -*- coding: utf-8 -*-
"""P3a office sprite matrices + preview renderer (design scratch)."""
from PIL import Image, ImageDraw

PAL_ENV = {
    "light": {
        "ol": "#2B2233", "hi": "#FFF8E7",
        "floor1": "#E8D9B0", "floor2": "#DCCB9C", "floorln": "#C4AE7C",
        "wall1": "#A9C3D1", "wall2": "#8FAABB", "trim": "#5E7689",
        "sky": "#BFE6F2", "sky2": "#9ED3E6",
        "wood1": "#D3955E", "wood2": "#B07442", "wood3": "#80502C",
        "metal1": "#CDD2DB", "metal2": "#959CAD",
        "scroff": "#3D4A5C", "scron": "#7FE0C2", "scron2": "#4FC4A4",
        "cork": "#C9A06A", "cork2": "#AD8450", "paper": "#FFF8E7", "paper2": "#E6DCC4",
        "leaf": "#5DAA4E", "leaf2": "#3E7D33", "pot": "#C0694A",
        "fabric": "#6F8FC9", "fabric2": "#52709F", "rug": "#E3A7A0", "rug2": "#C98980",
        "shadow": "#00000033",
        "alert": "#FFD84A", "alert2": "#E0A91E", "red": "#E0453A", "red2": "#A8281F",
        "zz": "#FFFFFF", "glass": "#BFE6F2",
    },
    "dark": {
        "ol": "#120E18", "hi": "#F4F0E6",
        "floor1": "#3A3450", "floor2": "#342E49", "floorln": "#29243C",
        "wall1": "#2C3A55", "wall2": "#243049", "trim": "#18203A",
        "sky": "#1E2A5A", "sky2": "#F4E9A8",
        "wood1": "#8A5E3E", "wood2": "#6B4630", "wood3": "#4A2F20",
        "metal1": "#8A90A0", "metal2": "#5F6576",
        "scroff": "#1C2433", "scron": "#5CF2C8", "scron2": "#2FBF98",
        "cork": "#7E6444", "cork2": "#66502F", "paper": "#D9D2C0", "paper2": "#B8B09B",
        "leaf": "#3F7A38", "leaf2": "#2A5626", "pot": "#8A4A36",
        "fabric": "#46608F", "fabric2": "#34496D", "rug": "#8F5E5A", "rug2": "#744945",
        "shadow": "#00000055",
        "alert": "#FFD84A", "alert2": "#E0A91E", "red": "#FF5A4E", "red2": "#C23328",
        "zz": "#F4F0E6", "glass": "#8FB8CC",
    },
}
# theme-independent character colors
PAL_CHAR = {
    "skinA": ("#F2C9A0", "#D9A57B"), "skinB": ("#C98F62", "#A8714A"), "skinC": ("#8D5A3B", "#6E432A"),
    "hair0": ("#3B2A20", "#24180F"), "hair1": ("#7A4E2A", "#57361B"), "hair2": ("#D6A84A", "#B08434"), "hair3": ("#2F3350", "#1E2138"),
    "pants": ("#3D4468", "#2B3150"),
    "PLANNER": ("#F0B43C", "#C98A1E"), "DESIGNER": ("#D9589A", "#A83A72"),
    "FRONTEND": ("#3FB8B0", "#23857F"), "BACKEND": ("#5B6CD6", "#3C49A3"),
    "OPS": ("#5DAA4E", "#3E7D33"), "REVIEWER": ("#D64F4F", "#A33434"),
    # accessory colors (A, a)
    "acc_PLANNER": ("#FFE08A", "#E0A91E"),      # pencil
    "acc_DESIGNER": ("#7A3FB0", "#5A2A86"),     # beret
    "acc_FRONTEND": ("#4A5468", "#2E3445"),     # headphones
    "acc_BACKEND": ("#2F3A7A", "#222A5A"),      # beanie
    "acc_OPS": ("#F08A3C", "#C2621E"),          # hard hat
    "acc_REVIEWER": ("#2B2233", "#2B2233"),     # glasses frame
}

# ---------------- avatar base (standing, front) 16x24 ----------------
# K outline, S/s skin, H/h hair, C/c role shirt, P/p pants, . transparent
AVATAR_STAND = [
    "................",  # 0
    ".....KKKKKK.....",  # 1
    "...KKHHHHHHKK...",  # 2
    "..KHHHHHHHHHHK..",  # 3
    "..KHHHHHHHHHhK..",  # 4
    "..KHHHHHHHHHhK..",  # 5
    "..KHHSSSSSSHhK..",  # 6
    "..KHSSSSSSSSHK..",  # 7
    "..KHSKSSSSKSHK..",  # 8
    "..KSSKSSSSKSSK..",  # 9
    "..KSSSSssSSSSK..",  # 10
    "...KSSSSSSSSK...",  # 11
    "....KCCssCCK....",  # 12
    "...KCCCCCCCCK...",  # 13
    "..KCKCCCCCCKCK..",  # 14
    "..KCKCCCCCCKCK..",  # 15
    "..KcKCCCCCCKcK..",  # 16
    "..KSKccccccKSK..",  # 17
    "...KKPPPPPPKK...",  # 18
    "....KPPPPPPK....",  # 19
    "....KPPKKPPK....",  # 20
    "....KPpKKpPK....",  # 21
    "...KKKK..KKKK...",  # 22
    "................",  # 23
]
# idle breathing frame 2: head+torso 1px down (rows 0..17 shifted), legs fixed
def breathe(frame):
    top = ["................"] + frame[0:17]  # 18 rows (0..17)
    return top + frame[18:]

# seated = rows 0..15 of standing (desk covers the rest); arms forward
AVATAR_SEAT = AVATAR_STAND[0:16]
# blocked (slumped): head 1px down, eyes closed
AVATAR_SEAT_SLUMP = ["................"] + [
    r.replace("KSSSSK", "KSSSSK") for r in AVATAR_STAND[0:15]
]
AVATAR_SEAT_SLUMP[9] = "..KHSSSSSSSSHK.."   # eyes row 8 -> open row removed
AVATAR_SEAT_SLUMP[10] = "..KSKKSSSSKKSK.."  # closed eyes (horizontal line)

# role accessory layers (same 16x24 frame, '.' = no paint). A/a accessory, C/c role, K outline
ACC = {
    "PLANNER": [  # hair bun + pencil behind right ear
        "......KKKK......",
        "......KHHK......",
        "", "", "",
        ".............KK.",
        ".............KAK",
        ".............KAK",
        ".............KaK",
        "..............K.",
    ],
    "DESIGNER": [  # beret tilted
        ".......KK.......",
        "....KKKAAKKKK...",
        "..KKAAAAAAAAAKK.",
        ".KAAAAAAAAAAAAK.",
        ".KaaaaaaaaaaaK..",
        "..KK.......KK...",
    ],
    "FRONTEND": [  # headphones band + cups
        "....KKKKKKKK....",
        "...KAaaaaaaAK...",
        "..KA........AK..",
        "", "", "",
        ".KAK........KAK.",
        ".KAK........KAK.",
        ".KaK........KaK.",
        "..K..........K..",
    ],
    "BACKEND": [  # knit beanie with pom
        ".......KK.......",
        ".....KKAAKK.....",
        "...KKAAAAAAKK...",
        "..KAAAAAAAAAAK..",
        "..KaAaAaAaAaAK..",
        "..KKKKKKKKKKKK..",
    ],
    "OPS": [  # hard hat with brim
        "......KKKK......",
        "....KKAAAAKK....",
        "...KAAAaAAAAK...",
        "..KAAAAaAAAAAK..",
        ".KKKKKKKKKKKKKK.",
        ".KaaaaaaaaaaaaK.",
        "..KKKKKKKKKKKK..",
    ],
    "REVIEWER": [  # round glasses
        "", "", "", "", "", "", "",
        "...KKK..KKK.....",
        "...KGKKKKGK.....",
        "...KKK..KKK.....",
    ],
}
# fix reviewer glasses to match eye columns 5 and 10
ACC["REVIEWER"] = ["", "", "", "", "", "", "",
                   "....KKK..KKK....",
                   "....KGKKKKGK....",
                   "....KKK..KKK...."]

# ---------------- furniture ----------------
DESK = [  # 40x16 ; top surface rows 0-5, keyboard at x14-26 rows 2-3, front rows 6-14
    ".KKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKK.",
    "KWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWK",
    "KWWWWWWWWWWWWWKKKKKKKKKKKKKWWWWWWWWWWWWK",
    "KWWWWWWWWWWWWWKMmMmMmMmMmMKWWWWWWWWWWWWK",
    "KWWWWWWWWWWWWWKKKKKKKKKKKKKWWWWWWWWWWWWK",
    "KwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwK",
    "KKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKK",
    "KxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxK",
    "KxxxxxxxxxxxxxxxxxxxxxxxxxKKKKKKKKKKKKxK",
    "KxxxxxxxxxxxxxxxxxxxxxxxxxKxxxxKKxxxxKxK",
    "KxxxxxxxxxxxxxxxxxxxxxxxxxKxxxxxxxxxxKxK",
    "KxxxxxxxxxxxxxxxxxxxxxxxxxKKKKKKKKKKKKxK",
    "KyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyK",
    "KKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKK",
    ".KyK................................KyK.",
    ".KKK................................KKK.",
]
MONITOR_OFF = [  # 12x14, screen faces viewer, 3/4
    "KKKKKKKKKKKK",
    "KmmmmmmmmmmK",
    "KmOOOOOOOOmK",
    "KmOOOOOOOOmK",
    "KmOOOOOOOOmK",
    "KmOOOOOOOOmK",
    "KmOOOOOOOOmK",
    "KmmmmmmmmmmK",
    "KKKKKKKKKKKK",
    "....KMMK....",
    "....KMMK....",
    "..KKKKKKKK..",
    "..KMMMMMMK..",
    "..KKKKKKKK..",
]
def monitor_on(frame):
    m = [r for r in MONITOR_OFF]
    if frame == 0:
        m[2] = "KmGGGGGGGGmK"
        m[3] = "KmGgggGgGGmK"
        m[4] = "KmGGGGGGGGmK"
        m[5] = "KmGggGgggGmK"
        m[6] = "KmGGGGGGGGmK"
    else:
        m[2] = "KmGGGGGGGGmK"
        m[3] = "KmGggGggGGmK"
        m[4] = "KmGGGGGGGGmK"
        m[5] = "KmGgggGgGGmK"
        m[6] = "KmGggGGGGGmK"
    return m
CHAIR = [  # 14x12, back of chair visible above desk
    "..KKKKKKKKKK..",
    ".KFFFFFFFFFFK.",
    "KFFFFFFFFFFFFK",
    "KFffffffffffFK",
    "KFFFFFFFFFFFFK",
    "KFFFFFFFFFFFFK",
    "KFFFFFFFFFFFFK",
    "KffffffffffffK",
    ".KKKKKKKKKKKK.",
    ".....KMMK.....",
    ".....KMMK.....",
    ".....KKKK.....",
]
HAND = [  # 4x3 skin hand on keyboard
    ".KK.",
    "KSSK",
    ".KK.",
]

# ---------------- overlays ----------------
ALERT = [  # 8x11 exclamation badge (gate pending)
    "..KKKK..",
    ".KYYYYK.",
    "KYYKKYYK",
    "KYYKKYYK",
    "KYYKKYYK",
    "KYYKKYYK",
    "KyYYYYyK",
    "KYYKKYYK",
    ".KyyyyK.",
    "..KKKK..",
    "...KK...",
]
ZZ = [  # 11x10 floating Z z (blocked)
    "....KKKKKKK",
    "....KZZZZZK",
    "....KKKZZKK",
    "......KZZK.",
    ".....KZZKKK",
    "KKKKKZZZZZK",
    "KZZZKKKKKKK",
    "KKZKK......",
    "KZZZK......",
    "KKKKK......",
]
HOURGLASS = [  # 7x9 (queued)
    "KKKKKKK",
    "KMMMMMK",
    ".KYYYK.",
    "..KYK..",
    "...K...",
    "..KYK..",
    ".KYYYK.",
    "KMMMMMK",
    "KKKKKKK",
]
MAGNIFIER = [  # 9x9 (review run, placed on desk)
    ".KKKK....",
    "KGGGGK...",
    "KGHGGK...",
    "KGGGGK...",
    "KGGGGK...",
    ".KKKKKK..",
    ".....KMK.",
    "......KMK",
    ".......KK",
]
RED_MARK = [  # 7x7 red blocked badge
    ".KKKKK.",
    "KRRRRRK",
    "KRKRKRK",
    "KRRKRRK",
    "KRKRKRK",
    "KRRRRRK",
    ".KKKKK.",
]

# ---------------- environment ----------------
FLOOR_A = [  # 16x16 wood plank tile
    "aaaaaaaaaaaaaaaa",
    "aaaaaaaaaaaaaaaa",
    "aaaaaaaaaaaaaaaa",
    "llllllllllllllll",
    "aaaaaaaaaaabaaaa",
    "aaaaaaaaaaaaaaaa",
    "aaaaaaaaaaaaaaaa",
    "llllllllllllllll",
    "aaabaaaaaaaaaaaa",
    "aaaaaaaaaaaaaaaa",
    "aaaaaaaaaaaaaaaa",
    "llllllllllllllll",
    "aaaaaaabaaaaaaaa",
    "aaaaaaaaaaaaaaaa",
    "aaaaaaaaaaaaaaaa",
    "llllllllllllllll",
]
WALL = [  # 16x32 (2 tiles): wall + trim
] + ["wwwwwwwwwwwwwwww"] * 3 + ["vwwwwwwwwwwwwwwv"] + ["wwwwwwwwwwwwwwww"] * 20 + \
    ["vvvvvvvvvvvvvvvv"] * 2 + ["tttttttttttttttt"] * 3 + ["KKKKKKKKKKKKKKKK"] * 1 + ["tttttttttttttttt"] * 2
WINDOW = [  # 32x16
    "KKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKK",
    "KMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMK",
    "KMkkkkkkkkkkkkkKKkkkkkkkkkkkkkMK",
    "KMkqkkkkkkkkkkkKKkkkkkkkkkkkkkMK",
    "KMkkqkkkkkkkkkkKKkkkkkkkqkkkkkMK",
    "KMkkkkkkkkkkkkkKKkkkkkkkkqkkkkMK",
    "KMkkkkkkkkkkkkkKKkkkkkkkkkkkkkMK",
    "KMKKKKKKKKKKKKKKKKKKKKKKKKKKKKMK",
    "KMkkkkkkkkkkkkkKKkkkkkkkkkkkkkMK",
    "KMkkkkkkkqkkkkkKKkkkkkkkkkkkkkMK",
    "KMkkkkkkkkkkkkkKKkkkqkkkkkkkkkMK",
    "KMkkkkkkkkkkkkkKKkkkkkkkkkkkkkMK",
    "KMkkkkkkkkkkkkkKKkkkkkkkkkkkkkMK",
    "KMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMK",
    "KKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKK",
    "................................",
]
BOARD = [  # 64x22 bulletin board (cork)
    "KKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKK",
    "KxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxK",
    "KxccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccxK",
    "KxcccRcccccccccccccccccYcccccccccccccccccccBccccccccccccccccccxK",
    "KxccKKKKKKKKKKKccccccKKKKKKKKKKKcccccccccKKKKKKKKKKKccccccccccxK",
    "KxccKppppppppKcccccccKppppppppKccccccccccKppppppppKcccccccccccxK",
    "KxccKpKKKKKKpKcccccccKpKKKKKKpKCcccccccccKpKKKKKKpKccccRcccccxK",
    "KxccKppppppppKcccccccKppppppppKCcccccccccKppppppppKcccKKKKKKccxK",
    "KxccKpKKKKKppKcccccccKpKKKKppppKccccccccKpKKKKKppKcccKppppKccxK",
    "KxccKppppppppKcccccccKppppppppKccccccccccKppppppppKcccKpKKpKccxK",
    "KxccKpKKKKKKpKcccccccKpKKKKKKpKccccccccccKpKKKKKKpKcccKppppKccxK",
    "KxccKppppppppKcccccccKppppppppKccccccccccKppppppppKcccKpKKpKccxK",
    "KxccKpKKKppppKcccccccKpKKKpppppKccccccccKpKKKppppKcccKppppKccxK",
    "KxccKppppppppKcccccccKppppppppKccccccccccKppppppppKcccKKKKKKccxK",
    "KxccKqqqqqqqqKcccccccKqqqqqqqqKccccccccccKqqqqqqqqKcccccccccccxK",
    "KxccKKKKKKKKKKcccccccKKKKKKKKKKccccccccccKKKKKKKKKKcccccccccccxK",
    "KxccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccxK",
    "KxddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddxK",
    "KxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxK",
    "KKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKK",
    "..............KK..................................KK............",
    "..............KK..................................KK............",
]
PLANT = [  # 12x18
    "....KK......",
    "...KLLK.KK..",
    "..KLLlK.KLK.",
    ".KKLlLKKLLK.",
    "KLLKLLKLLlK.",
    "KLlLKLLLlKKK",
    ".KLLLKLLKLLK",
    "..KLlLLLLLlK",
    "...KLLlLLKK.",
    "....KKLLK...",
    "...KKKKKKK..",
    "..KOOOOOOOK.",
    "..KOOOOOOOK.",
    "..KoOOOOOoK.",
    "...KOOOOOK..",
    "...KoOOOoK..",
    "....KKKKK...",
    "............",
]
SOFA = [  # 48x20 (front view)
    "..KKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKK..",
    ".KFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFK.",
    "KFFFFFFFFFFFFFFFFFFFFFKKFFFFFFFFFFFFFFFFFFFFFFFK",
    "KFFFFFFFFFFFFFFFFFFFFFKKFFFFFFFFFFFFFFFFFFFFFFFK",
    "KFFFFFFFFFFFFFFFFFFFFFKKFFFFFFFFFFFFFFFFFFFFFFFK",
    "KFFFFFFFFFFFFFFFFFFFFFKKFFFFFFFFFFFFFFFFFFFFFFFK",
    "KffffffffffffffffffffffffffffffffffffffffffffffK",
    "KKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKK",
    "KFFKFFFFFFFFFFFFFFFFFFFKFFFFFFFFFFFFFFFFFFFKFFFK",
    "KFFKFFFFFFFFFFFFFFFFFFFKFFFFFFFFFFFFFFFFFFFKFFFK",
    "KFFKFFFFFFFFFFFFFFFFFFFKFFFFFFFFFFFFFFFFFFFKFFFK",
    "KFFKffffffffffffffffffKffffffffffffffffffffKFFFK",
    "KFFKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKFFFK",
    "KfffffffffffffffffffffffffffffffffffffffffffffffK",
    "KKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKK",
    ".KMK........................................KMK.",
    ".KKK........................................KKK.",
    "................................................",
    "................................................",
    "................................................",
]
COFFEE = [  # 16x20 coffee machine (on wall base)
    "KKKKKKKKKKKKKKKK",
    "KmmmmmmmmmmmmmmK",
    "KmKKKKmmmmmmmmmK",
    "KmKGGKmmmRmmmmmK",
    "KmKKKKmmmmmmmmmK",
    "KMMMMMMMMMMMMMMK",
    "KKKKKKKKKKKKKKKK",
    "KmK..........KmK",
    "KmK...KMMK...KmK",
    "KmK...KMMK...KmK",
    "KmK..........KmK",
    "KmK...KKKK...KmK",
    "KmK..KWWWWK..KmK",
    "KmK..KWWWWKK.KmK",
    "KmK..KwwwwK..KmK",
    "KmK...KKKK...KmK",
    "KMMMMMMMMMMMMMMK",
    "KmmmmmmmmmmmmmmK",
    "KKKKKKKKKKKKKKKK",
    "................",
]

ENV_MAP = {  # char -> env palette key, per sprite family
    "K": "ol", "W": "wood1", "w": "wood2", "x": "wood2", "y": "wood3", "M": "metal2", "m": "metal1",
    "O": "scroff", "G": "scron", "g": "scron2", "F": "fabric", "f": "fabric2",
    "Y": "alert", "Z": "zz", "R": "red", "H": "hi", "a": "floor1", "b": "floorln", "l": "floorln",
    "v": "wall2", "t": "trim", "k": "sky", "q": "sky2", "c": "cork", "d": "cork2", "p": "paper",
    "C": "red", "B": "fabric", "L": "leaf", "O2": "pot", "o": "pot",
}

def env_color(ch, theme, family):
    pal = PAL_ENV[theme]
    if family == "board":
        m = {"K": "ol", "x": "wood2", "c": "cork", "d": "cork2", "p": "paper", "q": "paper2",
             "R": "red", "Y": "alert", "B": "fabric", "C": "red"}
        return pal[m[ch]]
    if family == "plant":
        m = {"K": "ol", "L": "leaf", "l": "leaf2", "O": "pot", "o": "wood3"}
        return pal[m[ch]]
    if family == "wall":
        m = {"w": "wall1", "v": "wall2", "t": "trim", "K": "ol"}
        return pal[m[ch]]
    if family == "window":
        m = {"K": "ol", "M": "hi", "k": "sky", "q": "sky2"}
        return pal[m[ch]]
    if family == "overlay":
        m = {"K": "ol", "Y": "alert", "y": "alert2", "Z": "zz", "M": "wood2", "R": "red",
             "G": "glass", "H": "hi"}
        return pal[m[ch]]
    if family == "coffee":
        m = {"K": "ol", "m": "metal1", "M": "metal2", "G": "scron", "R": "red", "W": "hi", "w": "paper2"}
        return pal[m[ch]]
    if family == "floor":
        m = {"a": "floor1", "b": "floorln", "l": "floorln"}
        return pal[m[ch]]
    if family == "furn":
        m = {"K": "ol", "W": "wood1", "w": "wood2", "x": "wood2", "y": "wood3", "M": "metal2",
             "m": "metal1", "O": "scroff", "G": "scron", "g": "scron2", "F": "fabric", "f": "fabric2"}
        return pal[m[ch]]
    raise KeyError(family)


def char_color(ch, theme, role, skin="skinA", hair="hair0"):
    pal = PAL_ENV[theme]
    if ch == "K": return pal["ol"]
    if ch == "S": return PAL_CHAR[skin][0]
    if ch == "s": return PAL_CHAR[skin][1]
    if ch == "H": return PAL_CHAR[hair][0]
    if ch == "h": return PAL_CHAR[hair][1]
    if ch == "C": return PAL_CHAR[role][0]
    if ch == "c": return PAL_CHAR[role][1]
    if ch == "P": return PAL_CHAR["pants"][0]
    if ch == "p": return PAL_CHAR["pants"][1]
    if ch == "A": return PAL_CHAR["acc_" + role][0]
    if ch == "a": return PAL_CHAR["acc_" + role][1]
    if ch == "G": return pal["glass"]
    raise KeyError(ch)


def hexa(c):
    c = c.lstrip("#")
    r, g, b = int(c[0:2], 16), int(c[2:4], 16), int(c[4:6], 16)
    a = int(c[6:8], 16) if len(c) == 8 else 255
    return (r, g, b, a)


def blit(img, mat, ox, oy, colorfn, scale):
    d = ImageDraw.Draw(img, "RGBA")
    for y, row in enumerate(mat):
        for x, ch in enumerate(row):
            if ch == "." or ch == " ":
                continue
            col = hexa(colorfn(ch))
            d.rectangle([(ox + x) * scale, (oy + y) * scale, (ox + x + 1) * scale - 1, (oy + y + 1) * scale - 1], fill=col)


def check(name, mat, w, h):
    assert len(mat) == h, f"{name}: {len(mat)} rows != {h}"
    for i, r in enumerate(mat):
        assert len(r) == w, f"{name} row {i}: len {len(r)} != {w}: {r!r}"


def pad_layer(layer, w=16, h=24):
    out = []
    for i in range(h):
        r = layer[i] if i < len(layer) else ""
        out.append((r + "." * w)[:w] if r else "." * w)
    return out


def compose_avatar(role, frame_base):
    layer = pad_layer(ACC[role], 16, len(frame_base))
    out = []
    for br, lr in zip(frame_base, layer):
        out.append("".join(l if l != "." else b for b, l in zip(br, lr)))
    return out

# ======== revisions (v2) ========
_fx = open(__file__.replace("sprites.py", "fixed.txt"), encoding="utf-8").read().split("\n\n")
BOARD = _fx[0].split("\n")[1:]
SOFA = [r for r in _fx[1].split("\n")[1:] if r]
ZZ = [  # 12x11: big Z + small z, drifting up-right
    "......KKKKKK",
    "......KZZZZK",
    "......KKKZKK",
    ".......KZK..",
    "......KZKKK.",
    "KKKKKKKZZZZK",
    "KZZZZZKKKKKK",
    "KKKKZZK.....",
    "..KZZKK.....",
    ".KZZKKKK....",
    "KZZZZZZK....",
]
ZZ.append("KKKKKKKK....")
ACC["REVIEWER"] = ["", "", "", "", "", "", "",
                   "...KKKK..KKKK...",
                   "...K..KKKK..K...",
                   "...K..K..K..K...",
                   "...KKKK..KKKK..."]
FLOOR_A = [
    "aaaaaaaaaaaaaaaa",
    "aaaaaaaaaaaaaaaa",
    "aaaaaaaaaaaaaaaa",
    "aaaaaaaaaaaaaaaa",
    "aaaaaaaaaaaaaaaa",
    "aaaaaaaaaaaaaaaa",
    "aaaaaaaaaaaaaaaa",
    "llllllllllllllll",
    "aaaaaaaaaaalaaaa",
    "aaaaaaaaaaalaaaa",
    "aaaaaaaaaaalaaaa",
    "aaaaaaaaaaalaaaa",
    "aaaaaaaaaaalaaaa",
    "aaaaaaaaaaalaaaa",
    "aaaaaaaaaaalaaaa",
    "llllllllllllllll",
]
# plank seam variant for alternating columns: seam at col 3 on upper plank
FLOOR_B = [
    "aaalaaaaaaaaaaaa" if i < 7 else ("llllllllllllllll" if i in (7, 15) else "aaaaaaaaaaaaaaaa")
    for i in range(16)
]
PAL_ENV["light"]["floorln"] = "#CDB887"
PAL_ENV["dark"]["floorln"] = "#2E2942"
