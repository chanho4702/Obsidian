# -*- coding: utf-8 -*-
"""AGP-62 character custom parts — matrix source of truth (mirror of spec appendix E).

Base frames are parsed from the shipped alm-front matrices.ts so this file never drifts from
production. Everything new here (bald bases, hair styles, extra accessories, MANAGER accessory,
palettes) is original pixel art.

Composition contract (same as spec section 3):
    frame = base_bald(frame)                      # hair cells H/h -> scalp S
    frame = overlay(frame, HAIR[style][view], dy)
    frame = overlay(frame, EXTRA[acc][view], dy, skin_only=EXTRA_SKIN_ONLY[acc])   # if allowed for role
    frame = overlay(frame, ROLE_ACC[role][view], dy)                               # role wins on top
"""
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
MATRICES_TS = os.environ.get(
    "MATRICES_TS", r"C:\MSA_TEMPLATE\alm-front\src\features\alm\office\matrices.ts")


def load_ts_matrices(path=MATRICES_TS):
    src = open(path, encoding="utf-8").read()
    out = {}
    for m in re.finditer(r"export const (\w+): readonly string\[\] = \[(.*?)\];", src, re.S):
        out[m.group(1)] = re.findall(r'"([^"]*)"', m.group(2))
    return out


TS = load_ts_matrices()
W = 16

# ---------------------------------------------------------------- palettes (theme independent)
# key -> (main, shade, korean label)
SKIN = {
    "d": ("#F8DCCB", "#E2B7A1", "연한 분홍빛"),
    "a": ("#F2C9A0", "#D9A57B", "밝은 살구"),     # existing
    "e": ("#DDB47E", "#BB915D", "올리브 베이지"),
    "b": ("#C98F62", "#A8714A", "황갈"),          # existing
    "f": ("#A96F48", "#875434", "구릿빛"),
    "c": ("#8D5A3B", "#6E432A", "갈색"),          # existing
}
SKIN_ORDER = ["d", "a", "e", "b", "f", "c"]

HAIR_COLOR = {
    "0": ("#3B2A20", "#24180F", "흑갈"),   # existing
    "1": ("#7A4E2A", "#57361B", "밤색"),   # existing
    "2": ("#D6A84A", "#B08434", "금발"),   # existing
    "3": ("#2F3350", "#1E2138", "남흑"),   # existing
    "4": ("#A5482B", "#7E321C", "적갈"),
    "5": ("#B9B6C4", "#8F8C9E", "은회"),
    "6": ("#E394B4", "#C06E90", "벚꽃"),
    "7": ("#3E9C95", "#2A756F", "청록"),
}
HAIR_COLOR_ORDER = ["0", "1", "2", "3", "4", "5", "6", "7"]

SHIRT = {
    "planner": ("#F0B43C", "#C98A1E", "호박"),
    "designer": ("#D9589A", "#A83A72", "자홍"),
    "frontend": ("#3FB8B0", "#23857F", "청록"),
    "backend": ("#5B6CD6", "#3C49A3", "남색"),
    "ops": ("#5DAA4E", "#3E7D33", "초록"),
    "reviewer": ("#D64F4F", "#A33434", "진홍"),
    "manager": ("#8A5CC2", "#66409A", "보라"),     # new role color
    "ivory": ("#EDE6D6", "#C7BDA8", "아이보리"),
    "charcoal": ("#646A7A", "#4A4F5C", "차콜"),
    "sky": ("#7DB8E8", "#5A94C6", "하늘"),
}
SHIRT_ORDER = ["planner", "designer", "frontend", "backend", "ops", "reviewer", "manager", "ivory", "charcoal", "sky"]

ROLE_SHIRT = {"PLANNER": "planner", "DESIGNER": "designer", "FRONTEND": "frontend", "BACKEND": "backend",
              "OPS": "ops", "REVIEWER": "reviewer", "MANAGER": "manager"}
ROLE_LABEL = {"PLANNER": "기획", "DESIGNER": "디자인", "FRONTEND": "프론트엔드", "BACKEND": "백엔드",
              "OPS": "운영", "REVIEWER": "리뷰", "MANAGER": "매니저"}
ROLES = ["PLANNER", "DESIGNER", "FRONTEND", "BACKEND", "OPS", "REVIEWER", "MANAGER"]

ROLE_ACC_COLOR = {
    "PLANNER": ("#FFE08A", "#E0A91E"), "DESIGNER": ("#7A3FB0", "#5A2A86"),
    "FRONTEND": ("#4A5468", "#2E3445"), "BACKEND": ("#2F3A7A", "#222A5A"),
    "OPS": ("#F08A3C", "#C2621E"), "REVIEWER": ("#2B2233", "#2B2233"),
    "MANAGER": ("#FFF8E7", "#8A6A4A"),   # new: clipboard paper / ink lines
}

EXTRA_COLOR = {   # E / e
    "none": ("#000000", "#000000"),
    "glasses": ("#CFEAF5", "#D0453A"),
    "scarf": ("#E0553F", "#B03A28"),
    "bowtie": ("#FFD84A", "#D9A21E"),
    "cap": ("#6FB7E0", "#3F86B5"),
    "flower": ("#F07C8C", "#FFD84A"),
    "blush": ("#F2A0A0", "#E08A8A"),
}
EXTRA_LABEL = {"none": "없음", "glasses": "빨간 테 안경", "scarf": "목도리", "bowtie": "나비 리본",
               "cap": "캡모자", "flower": "꽃핀", "blush": "볼터치"}
EXTRA_ORDER = ["none", "glasses", "scarf", "bowtie", "cap", "flower", "blush"]
HAIR_STYLE_LABEL = {"short": "짧은 머리", "bob": "단발", "long": "긴 머리", "bangs": "일자 앞머리",
                    "curly": "곱슬", "ponytail": "포니테일", "buzz": "짧게 민 머리"}
HAIR_STYLE_ORDER = ["short", "bob", "long", "bangs", "curly", "ponytail", "buzz"]

# slot occupancy of role accessories and extras -> availability
ROLE_SLOTS = {
    "PLANNER": {"HEAD_TOP", "EAR_R"}, "DESIGNER": {"HEAD_TOP", "HAIR_SIDE"}, "FRONTEND": {"HEAD_TOP", "EARS"},
    "BACKEND": {"HEAD_TOP", "HAIR_SIDE"}, "OPS": {"HEAD_TOP", "HAIR_SIDE"}, "REVIEWER": {"EYES"},
    "MANAGER": {"HAND_L"},
}
EXTRA_SLOTS = {"none": set(), "glasses": {"EYES"}, "scarf": {"NECK"}, "bowtie": {"NECK"},
               "cap": {"HEAD_TOP", "HAIR_SIDE"}, "flower": {"HAIR_SIDE"}, "blush": {"CHEEKS"}}
EXTRA_SKIN_ONLY = {"glasses": True, "blush": True}


def extra_allowed(role, acc):
    return not (EXTRA_SLOTS[acc] & ROLE_SLOTS[role])


# ---------------------------------------------------------------- helpers
def pad(layer, h, w=W):
    out = []
    for i in range(h):
        r = layer[i] if i < len(layer) else ""
        out.append((r + "." * w)[:w])
    return out


def overlay(base, layer, dy=0, skin_only=False):
    out = []
    for y, row in enumerate(base):
        ly = y - dy
        lr = layer[ly] if 0 <= ly < len(layer) else ""
        s = []
        for x, b in enumerate(row):
            l = lr[x] if x < len(lr) else "."
            if l != "." and (not skin_only or b in "Ss"):
                s.append(l)
            else:
                s.append(b)
        out.append("".join(s))
    return out


def breathe(frame):
    return ["." * W] + frame[0:17] + frame[18:]


def with_legs(base, walk):
    return base[:18] + walk[18:23] + base[23:]


def bald(frame, rows=range(0, 12)):
    """hair cells -> scalp. The head outline K stays: every style shares the head silhouette."""
    return [r.replace("H", "S").replace("h", "S") if i in rows else r for i, r in enumerate(frame)]


def extract_hair(frame, rows=range(0, 12)):
    return ["".join(c if (c in "Hh" and i in rows) else "." for c in r) for i, r in enumerate(frame)]


def mirror(layer):
    return [r[::-1] for r in layer]


# ---------------------------------------------------------------- bald bases
STAND = TS["AVATAR_STAND"]
BACK = TS["AVATAR_BACK"]
SLUMP = TS["AVATAR_SEAT_SLUMP"]
WALK_A, WALK_B = TS["WALK_A"], TS["WALK_B"]
FACES = {k: TS["FACE_" + k] for k in ["NORMAL", "THINKING", "HAPPY", "TROUBLED", "BLINK"]}

BALD_STAND = bald(STAND)
BALD_BACK = bald(BACK)
BALD_SLUMP = bald(SLUMP, range(0, 13))
BALD_WALK_A, BALD_WALK_B = bald(WALK_A), bald(WALK_B)
BALD_FACES = {k: bald(v) for k, v in FACES.items()}

# ---------------------------------------------------------------- hair styles (front / back), rows from 0
HAIR = {"short": {"front": extract_hair(STAND)[:12], "back": extract_hair(BACK)[:12]}}

HAIR["bob"] = {
    "front": [
        "................",
        "................",
        "...KKHHHHHHKK...",
        "..KHHHHHHHHHHK..",
        ".KHHHHHHHHHHhhK.",
        ".KHHHHHHHHHHhhK.",
        ".KHHHHSSSSHHhhK.",
        ".KHHSSSSSSSSHhK.",
        ".KHH........HhK.",
        ".KHH........HhK.",
        ".KHh........hhK.",
        ".KhK........KhK.",
        "..KK........KK..",
    ],
    "back": [
        "................",
        "................",
        "...KKHHHHHHKK...",
        "..KHHHHHHHHHHK..",
        ".KHHHHHHHHHHhhK.",
        ".KHHHHHHHHHHhhK.",
        ".KHHHHHHHHHHhhK.",
        ".KHHHHHHHHHHhhK.",
        ".KHHHHHHHHHHhhK.",
        ".KHHHHHHHHHHhhK.",
        ".KhhhhhhhhhhhhK.",
        "..KKKKKKKKKKKK..",
    ],
}

HAIR["long"] = {
    "front": HAIR["bob"]["front"][:11] + [
        ".KHK........KHK.",
        ".KHHK......KHHK.",
        ".KHHK......KHHK.",
        ".KHhK......KhHK.",
        "..KKK......KKK..",
    ],
    "back": HAIR["bob"]["back"][:11] + [
        "..KHHHHHHHHHhK..",
        "...KHHHHHHHhK...",
        "...KHHHHHHHhK...",
        "...KhHHHHHhhK...",
        "....KKKKKKKK....",
    ],
}

_bangs = list(HAIR["short"]["front"])
_bangs[6] = "...HHHHHHHHHh..."
_bangs[7] = "...H..H..H..H..."
HAIR["bangs"] = {"front": _bangs, "back": HAIR["short"]["back"]}

HAIR["curly"] = {
    "front": [
        "................",
        "...KKKKKKKKKK...",
        "..KHHhHHHHhHHK..",
        ".KHhHHHhHHHHhHK.",
        ".KHHHhHHHhHHhhK.",
        ".KHhHHHHHHHhHhK.",
        ".KHHHhSSSShHHhK.",
        ".KHhSSSSSSSShHK.",
        ".KHH........HhK.",
        "..Kh........hK..",
    ],
    "back": [
        "................",
        "...KKKKKKKKKK...",
        "..KHHhHHHHhHHK..",
        ".KHhHHHhHHHHhHK.",
        ".KHHHhHHHhHHhhK.",
        ".KHhHHHHHhHHhHK.",
        ".KHHHhHHhHHhHhK.",
        ".KHhHHHHHHhHHhK.",
        ".KHHhHHhHHHHhhK.",
        "..KhHHhHHhHHhK..",
        "...KhhhhhhhhK...",
    ],
}

_pony_f = list(HAIR["short"]["front"])
_pony_f[4] = "KK" + _pony_f[4][2:]
_pony_f[5] = "KhK" + _pony_f[5][3:]
_pony_f[6] = "KHK" + _pony_f[6][3:]
_pony_f[7] = "KHK" + _pony_f[7][3:]
_pony_f[8] = "KhK" + _pony_f[8][3:]
_pony_f[9] = ".KK" + _pony_f[9][3:]
_pony_b = list(HAIR["short"]["back"][:9]) + [
    "...hHHHhhHHHh...",
    "...KhhhKKhhhK...",
    "......KhhK......",
    "......KHHK......",
    "......KHHK......",
    "......KHhK......",
    ".......KK.......",
]
HAIR["ponytail"] = {"front": _pony_f, "back": _pony_b}

HAIR["buzz"] = {
    "front": [
        "................",
        "................",
        "...KKhhhhhhKK...",
        "..KhhhhhhhhhhK..",
        "..KhhhhhhhhhhK..",
        "...h........h...",
    ],
    "back": [r.replace("H", "h") for r in HAIR["short"]["back"]],
}

# ---------------------------------------------------------------- extra accessories (E/e + K)
EXTRA = {"none": {"front": [], "back": []}}
# E = tinted lens, e = red frame. skin-only overlay: eye pixels (K) and hair stay, so every expression shows
# through the lens. Distinct from the REVIEWER role glasses (black frame, clear lens) by frame colour + lens tint.
EXTRA["glasses"] = {"front": pad([], 7) + [
    "....eee..eee....",
    "...eEEEeeEEEe...",
    "...eEEE..EEEe...",
    "....eee..eee....",
], "back": []}
EXTRA["blush"] = {"front": pad([], 10) + ["...EE......EE..."], "back": []}
EXTRA["scarf"] = {"front": pad([], 12) + [
    "...KEEEEEEEEK...",
    "..KeEEEEEEEEeK..",
    "....KEeK........",
    "....KEeK........",
    ".....KK.........",
], "back": pad([], 12) + [
    "...KEEEEEEEEK...",
    "..KeeeeeeeeeeK..",
]}
EXTRA["bowtie"] = {"front": pad([], 12) + [
    "....KEEKKEEK....",
    "....KEe..eEK....",
], "back": []}
EXTRA["cap"] = {"front": [
    "......KKKK......",
    "....KKEEEEKK....",
    "...KEEEEEEEeK...",
    "..KEEEEEEEEEeK..",
    "..KEEEEEEEEEeK..",
    "..KKeeeeeeeeKK..",
    "...KKKKKKKKKK...",
], "back": [
    "......KKKK......",
    "....KKEEEEKK....",
    "...KEEEEEEEeK...",
    "..KEEEEEEEEEeK..",
    "..KEEEEEEEEEeK..",
    "..KEEEK..KEEeK..",
    "..KKKKK..KKKKK..",
]}
EXTRA["flower"] = {"front": pad([], 3) + [
    "....E...........",
    "...EeE..........",
    "....E...........",
]}
EXTRA["flower"]["back"] = mirror(pad(EXTRA["flower"]["front"], 6))

# ---------------------------------------------------------------- role accessories (front / back)
ROLE_ACC = {
    "PLANNER": {"front": TS["ACC_PLANNER"], "back": TS["ACC_BACK_PLANNER"]},
    "DESIGNER": {"front": TS["ACC_DESIGNER"], "back": TS["ACC_DESIGNER"]},
    "FRONTEND": {"front": TS["ACC_FRONTEND"], "back": TS["ACC_FRONTEND"]},
    "BACKEND": {"front": TS["ACC_BACKEND"], "back": TS["ACC_BACKEND"]},
    "OPS": {"front": TS["ACC_OPS"], "back": TS["ACC_OPS"]},
    "REVIEWER": {"front": TS["ACC_REVIEWER"], "back": []},
}
ACC_MANAGER = pad([], 9) + [
    "..K.............",
    "KKKKK...........",
    "KAAAK...........",
    "KAaaK...........",
    "KAAAK...........",
    "KAaaK...........",
    "KKKKK...........",
]
ACC_BACK_MANAGER = pad([], 10) + [
    "............KKKK",
    "............KaaK",
    "............KaaK",
    "............KaaK",
    "............KaaK",
    "............KKKK",
]
ROLE_ACC["MANAGER"] = {"front": ACC_MANAGER, "back": ACC_BACK_MANAGER}

# ---------------------------------------------------------------- frames
# name -> (bald base builder, view, dy)
FRAMES = {
    "standA": (lambda: BALD_STAND, "front", 0),
    "standB": (lambda: breathe(BALD_STAND), "front", 1),
    "seat": (lambda: BALD_STAND[:16], "front", 0),
    "slump": (lambda: BALD_SLUMP, "front", 1),
    "seatFar": (lambda: BALD_STAND[:14], "front", 0),
    "seatBack": (lambda: BALD_BACK[:16], "back", 0),
    "back": (lambda: BALD_BACK, "back", 0),
    "walkA": (lambda: BALD_WALK_A, "front", 0),
    "walkB": (lambda: BALD_WALK_B, "front", 0),
    "walkBackA": (lambda: with_legs(BALD_BACK, WALK_A), "back", 0),
    "walkBackB": (lambda: with_legs(BALD_BACK, WALK_B), "back", 0),
}
for _k in FACES:
    FRAMES["face" + _k.title()] = ((lambda k=_k: BALD_FACES[k]), "front", 0)
FRAME_ORDER = ["standA", "standB", "seat", "slump", "seatFar", "seatBack", "back", "walkA", "walkB",
               "walkBackA", "walkBackB", "faceNormal", "faceThinking", "faceHappy", "faceTroubled", "faceBlink"]


def compose(role, frame, hair_style="short", acc="none"):
    build, view, dy = FRAMES[frame]
    m = list(build())
    m = overlay(m, HAIR[hair_style][view], dy)
    if acc != "none" and extra_allowed(role, acc):
        m = overlay(m, EXTRA[acc][view], dy, skin_only=EXTRA_SKIN_ONLY.get(acc, False))
    m = overlay(m, ROLE_ACC[role][view], dy)
    return m


def legacy(role, frame):
    """current production composition (pixel.ts avatarMatrix) for the regression check."""
    acc = {r: v["front"] for r, v in ROLE_ACC.items()}
    accb = {r: v["back"] for r, v in ROLE_ACC.items()}
    table = {
        "standA": (STAND, acc, 0), "standB": (breathe(STAND), acc, 1), "seat": (STAND[:16], acc, 0),
        "slump": (SLUMP, acc, 1), "seatFar": (STAND[:14], acc, 0), "seatBack": (BACK[:16], accb, 0),
        "back": (BACK, accb, 0), "walkA": (WALK_A, acc, 0), "walkB": (WALK_B, acc, 0),
        "walkBackA": (with_legs(BACK, WALK_A), accb, 0), "walkBackB": (with_legs(BACK, WALK_B), accb, 0),
    }
    for k in FACES:
        table["face" + k.title()] = (FACES[k], acc, 0)
    base, layers, dy = table[frame]
    return overlay(list(base), layers[role], dy)


def self_check():
    for s, v in HAIR.items():
        for view, layer in v.items():
            for i, r in enumerate(layer):
                assert len(r) == W, (s, view, i, r)
            if view == "front":
                # face zone must be untouched by hair: rows 8-11, cols 4-11
                for y in range(8, 12):
                    if y < len(layer):
                        assert layer[y][4:12] == "." * 8, ("face zone", s, y, layer[y])
                # hat zone: hair may not rise above row 1
                assert all(c == "." for c in (layer[0] if layer else "")), ("row0", s)
    for a, v in EXTRA.items():
        for view, layer in v.items():
            for i, r in enumerate(layer):
                assert len(r) == W, (a, view, i, r)
    # default (short, none) must equal production composition for every role except MANAGER
    for role in ROLES[:-1]:
        for f in FRAME_ORDER:
            assert compose(role, f) == legacy(role, f), ("regression", role, f)
    return True


if __name__ == "__main__":
    print("self check:", self_check())
