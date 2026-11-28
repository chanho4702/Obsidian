# -*- coding: utf-8 -*-
"""P3e office liveliness — new sprite matrices (originals) + color families.

Base sprites/palette come from the P3a script (../2026-09-26-p3a-office/sprites.py).
Every matrix here is the source of truth for spec appendix B (dump with `python sprites_p3e.py --dump`).
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
P3A = os.path.join(os.path.dirname(HERE), "2026-09-26-p3a-office")
sys.path.insert(0, P3A)
_cwd = os.getcwd()
os.chdir(P3A)  # sprites.py reads fixed.txt relative to its own file path
from sprites import *  # noqa: E402,F401,F403
import sprites as _base  # noqa: E402
os.chdir(_cwd)

# ---------------- palette additions (--office-* new pairs) ----------------
NEW_ENV = {
    "light": {"carpet": "#B9C7D6", "carpet2": "#A3B3C5", "cloud": "#FFFFFF", "cloud2": "#DDF1F8"},
    "dark": {"carpet": "#2F3A52", "carpet2": "#27314A", "cloud": "#FFFFFF", "cloud2": "#DDF1F8"},
}
for th in ("light", "dark"):
    PAL_ENV[th].update(NEW_ENV[th])
    PAL_ENV[th]["bubble"] = {"light": "#FFF8E7", "dark": "#E9E4D6"}[th]
# theme-independent (character-like) — the cat
PAL_CAT = {"cat": "#E89A4A", "cat2": "#C0762E", "belly": "#FFF8E7", "nose": "#E3A7A0"}


def _chk(name, mat, w, h):
    assert len(mat) == h, f"{name}: {len(mat)} rows != {h}"
    for i, r in enumerate(mat):
        assert len(r) == w, f"{name} row {i}: {len(r)} != {w}: {r!r}"
    return mat


# ================= meeting room =================
# back view (seen from behind) — meeting near-side seats, walking up, pouring coffee
AVATAR_BACK = _chk("AVATAR_BACK", [
    "................",
    ".....KKKKKK.....",
    "...KKHHHHHHKK...",
    "..KHHHHHHHHHHK..",
    "..KHHHHHHHHHHK..",
    "..KHHHHHHHHHhK..",
    "..KHHHHHHHHHhK..",
    "..KHHHHHHHHHhK..",
    "..KSHHHHHHHHSK..",
    "..KShHHHHHHhSK..",
    "...KhhhhhhhhK...",
    "....KKSSSSKK....",
    "....KCCCCCCK....",
    "...KCCCCCCCCK...",
    "..KCKCCCCCCKCK..",
    "..KCKCCccCCKCK..",
    "..KcKCCccCCKcK..",
    "..KSKccccccKSK..",
    "...KKPPPPPPKK...",
    "....KPPPPPPK....",
    "....KPPKKPPK....",
    "....KPpKKpPK....",
    "...KKKK..KKKK...",
    "................",
], 16, 24)
# back-view accessory layers: symmetric hats reuse the front layer, the planner's pencil mirrors, reviewer's glasses hide
ACC_BACK = {
    "PLANNER": [
        "......KKKK......",
        "......KHHK......",
        "", "", "",
        ".KK.............",
        "KAK.............",
        "KAK.............",
        "KaK.............",
        ".K..............",
    ],
    "DESIGNER": ACC["DESIGNER"],
    "FRONTEND": ACC["FRONTEND"],
    "BACKEND": ACC["BACKEND"],
    "OPS": ACC["OPS"],
    "REVIEWER": [],
}

# walking — only legs change (rows 18..22), 2 frames x (front, back)
_LEGS_A = ["...KKPPPPPPKK...", "....KPPPPPPK....", "....KPPKKPPK....", "....KPpK.KKK....", "...KKKK........."]
_LEGS_B = ["...KKPPPPPPKK...", "....KPPPPPPK....", "....KPPKKPPK....", "....KKK.KpPK....", ".........KKKK..."]


def walk(base, which):
    legs = _LEGS_A if which == "A" else _LEGS_B
    return base[0:18] + legs + base[23:]


WALK_A = _chk("WALK_A", walk(AVATAR_STAND, "A"), 16, 24)
WALK_B = _chk("WALK_B", walk(AVATAR_STAND, "B"), 16, 24)
WALK_BACK_A = _chk("WALK_BACK_A", walk(AVATAR_BACK, "A"), 16, 24)
WALK_BACK_B = _chk("WALK_BACK_B", walk(AVATAR_BACK, "B"), 16, 24)


def compose_back(role, base):
    layer = pad_layer(ACC_BACK[role], 16, len(base)) if ACC_BACK[role] else ["." * 16] * len(base)
    return ["".join(l if l != "." else b for b, l in zip(br, lr)) for br, lr in zip(base, layer)]


# meeting table 100x26 (furn family + p/q paper, c coffee)
def _table():
    w, h = 100, 26
    rows = []
    rows.append("." + "K" * (w - 2) + ".")
    for r in range(1, 16):
        rows.append("K" + "W" * (w - 2) + "K")
    rows.append("K" + "w" * (w - 2) + "K")          # 16 edge shade
    rows.append("K" * w)                             # 17
    for r in range(18, 23):
        rows.append("K" + "x" * (w - 2) + "K")       # 18..22 apron
    rows.append("K" + "y" * (w - 2) + "K")           # 23
    rows.append("K" * w)                             # 24
    legs = ["."] * w
    for x in (2, 3, 4, w - 5, w - 4, w - 3):
        legs[x] = "K"
    legs[3] = "M"
    legs[w - 4] = "M"
    rows.append("".join(legs))                       # 25
    g = [list(r) for r in rows]

    def put(x, y, pat):
        for dy, pr in enumerate(pat):
            for dx, ch in enumerate(pr):
                if ch != ".":
                    g[y + dy][x + dx] = ch

    paper = ["KKKKKKK", "KpppppK", "KpKKKpK", "KpppppK", "KqqqqqK", "KKKKKKK"]
    # papers in front of the 5 far-side seats (seat centers local 10,30,50,70,90)
    for cx in (10, 30, 50, 70, 90):
        put(cx - 3, 3, paper)
    # mugs between seats
    mug = ["KKKK.", "KccKK", "KppKK", "KppK.", ".KK.."]
    put(19, 9, mug)
    put(77, 9, mug)
    return ["".join(r) for r in g]


MEETING_TABLE = _chk("MEETING_TABLE", _table(), 100, 26)

CHAIR_HOST = _chk("CHAIR_HOST", [  # 14x14, taller back + gold trim (A) — host seat
    "..KKKKKKKKKK..",
    ".KAAAAAAAAAAK.",
    "KAFFFFFFFFFFAK",
    "KAFFFFFFFFFFAK",
    "KAFffffffffFAK",
    "KAFFFFFFFFFFAK",
    "KAFFFFFFFFFFAK",
    "KAFFFFFFFFFFAK",
    "KAffffffffffAK",
    "KAAAAAAAAAAAAK",
    ".KKKKKKKKKKKK.",
    ".....KMMK.....",
    ".....KMMK.....",
    ".....KKKK.....",
], 14, 14)

CHAIR_BACK = _chk("CHAIR_BACK", [  # 14x7, chair back seen from behind (near side seats)
    ".KKKKKKKKKKKK.",
    "KFFFFFFFFFFFFK",
    "KFFFFFFFFFFFFK",
    "KFFFFFFFFFFFFK",
    "KffffffffffffK",
    ".KKKKKKKKKKKK.",
    ".....KMMK.....",
], 14, 7)


def _whiteboard(active):
    w, h = 48, 22
    g = [["." for _ in range(w)] for _ in range(h)]
    for y in range(h - 3):
        for x in range(w):
            if y == 0 or y == h - 4 or x == 0 or x == w - 1:
                g[y][x] = "K"
            elif y == 1 or y == h - 5 or x == 1 or x == w - 2:
                g[y][x] = "m"
            else:
                g[y][x] = "H"
    # marker tray
    for x in range(6, w - 6):
        g[h - 3][x] = "K"
        g[h - 2][x] = "M"
    g[h - 2][5] = "K"
    g[h - 2][w - 6] = "K"
    for x in range(5, w - 5):
        g[h - 1][x] = "K"
    g[h - 2][10] = "F"
    g[h - 2][11] = "F"
    g[h - 2][14] = "R"
    g[h - 2][15] = "R"

    def put(x, y, pat):
        for dy, pr in enumerate(pat):
            for dx, ch in enumerate(pr):
                if ch != ".":
                    g[y + dy][x + dx] = ch

    if active:
        put(4, 3, ["FFFFFFFFFFFF", "............", "FFFFFFFF...."])
        put(4, 8, ["FFFFFFFFFF", "..........", "FFFFFFFFFFFFF", "..........", "FFFFFF...."])
        # bar chart
        put(28, 3, ["...........R",
                    "......Y....R",
                    "......Y....R",
                    ".L....Y....R",
                    ".L....Y....R",
                    ".L....Y....R",
                    ".L....Y....R",
                    ".L....Y....R",
                    ".L....Y....R",
                    ".L....Y....R",
                    "FFFFFFFFFFFFFF"])
        # widen bars to 2 cols
        cells = [(x, y, g[y][x]) for y in range(3, 13) for x in range(28, 42) if g[y][x] in "LYR"]
        for x, y, ch in cells:
            g[y][x + 1] = ch
    else:
        put(5, 4, ["mmmmmmmm", "........", "mmmmm..."])
        put(30, 12, ["mmmmmmmmm"])
    return ["".join(r) for r in g]


WHITEBOARD_IDLE = _chk("WHITEBOARD_IDLE", _whiteboard(False), 48, 22)
WHITEBOARD_ACTIVE = _chk("WHITEBOARD_ACTIVE", _whiteboard(True), 48, 22)

MEETING_LAMP_ON = _chk("MEETING_LAMP_ON", [  # 8x7 "회의 중" door lamp on the wall
    ".KKKKKK.",
    "KRRRRRRK",
    "KRHRRRRK",
    "KRRRRRRK",
    ".KKKKKK.",
    "...KK...",
    "..KMMK..",
], 8, 7)
MEETING_LAMP_OFF = [r.replace("R", "m").replace("H", "m") for r in MEETING_LAMP_ON]

POSTIT = _chk("POSTIT", [  # 5x5 — "회의 중" sticky note on an empty desk's monitor
    "KKKKK",
    "KYYYK",
    "KyyYK",
    "KYYYK",
    "KKKKK",
], 5, 5)

# carpet tile for the meeting room floor
def _carpet():
    g = [["a"] * 16 for _ in range(16)]
    for (x, y) in [(2, 2), (10, 2), (6, 6), (14, 6), (2, 10), (10, 10), (6, 14), (14, 14)]:
        g[y][x] = "b"
    return ["".join(r) for r in g]


FLOOR_CARPET = _chk("FLOOR_CARPET", _carpet(), 16, 16)

# ================= micro bubbles (meeting chatter) =================
MB_FRAME = _chk("MB_FRAME", [  # 14x11, glyph layer 10x7 goes at (2,1)
    "..KKKKKKKKKK..",
    ".KBBBBBBBBBBK.",
    "KBBBBBBBBBBBBK",
    "KBBBBBBBBBBBBK",
    "KBBBBBBBBBBBBK",
    "KBBBBBBBBBBBBK",
    "KBBBBBBBBBBBBK",
    ".KBBBBBBBBBBK.",
    "..KBBKKKKKKK..",
    "..KBK.........",
    "..KK..........",
], 14, 11)
MB_GLYPH = {
    "DOTS": ["..........", "..........", ".KK.KK.KK.", ".KK.KK.KK.", "..........", "..........", ".........."],
    "BULB": ["...KKKK...", "..KYYYYK..", "..KYHYYK..", "..KYYYYK..", "...KYYK...", "...KMMK...", "....KK...."],
    "QUESTION": ["...KKKK...", "..KK..KK..", "......KK..", "....KKK...", "....KK....", "..........", "....KK...."],
    "CHECK": ["..........", ".......LL.", "......LL..", ".LL..LL...", "..LLLL....", "...LL.....", ".........."],
    "CHART": ["..........", ".......RR.", "....YY.RR.", "....YY.RR.", ".FF.YY.RR.", ".FF.YY.RR.", ".KKKKKKKK."],
    "STAR": [".....K....", "....KYK...", ".KKKYYYKKK", "..KYYYYYK.", "...KYYYK..", "..KYK.KYK.", "..KK...KK."],
    "DOC": ["..........", "...KKKKK..", "...KpppKK.", "...KpKKpK.", "...KppppK.", "...KKKKKK.", ".........."],
    "SWEAT": [".....K....", "....KGK...", "...KGGGK..", "...KGHGK..", "....KKK...", "..........", ".........."],
}
for _k, _v in MB_GLYPH.items():
    _chk("MB_" + _k, _v, 10, 7)


def micro_bubble(kind):
    out = [list(r) for r in MB_FRAME]
    for dy, gr in enumerate(MB_GLYPH[kind]):
        for dx, ch in enumerate(gr):
            if ch != ".":
                out[1 + dy][2 + dx] = ch
    return ["".join(r) for r in out]


MB_PUFF = _chk("MB_PUFF", [  # 7x7 pop-in / pop-out puff ("뽁")
    ".K...K.",
    "K.....K",
    "...B...",
    "..BBB..",
    "...B...",
    "K.....K",
    ".K...K.",
], 7, 7)

# ================= work effects (next to a RUNNING bot's head) =================
FX_SWEAT = _chk("FX_SWEAT", [".K..", "KGK.", "KGGK", "KHGK", ".KK."], 4, 5)
FX_BULB = _chk("FX_BULB", [
    ".KKKKK.",
    "KYYYYYK",
    "KYHYYYK",
    "KYYYYYK",
    ".KYYYK.",
    "..KMK..",
    "..KMK..",
    "...K...",
], 7, 8)
FX_NOTE = _chk("FX_NOTE", [
    "...KKKK",
    "...KFFK",
    "...K..K",
    "...K...",
    ".KKK...",
    "KFFK...",
    "KFFK...",
    ".KK....",
], 7, 8)

# ================= coffee run =================
CUP = _chk("CUP", ["KKKK.", "KccKK", "KppKK", "KppK.", ".KK.."], 5, 5)
STEAM_A = _chk("STEAM_A", [".H...", "..H..", ".H...", "..H.H", ".H.H.", "..H.."], 5, 6)
STEAM_B = _chk("STEAM_B", ["..H..", ".H...", "..H.H", ".H.H.", "..H..", ".H..."], 5, 6)

# ================= sky =================
CLOUD = _chk("CLOUD", [
    "....WWW.....",
    "..WWWWWWW...",
    ".WWWWWWWWWW.",
    "WWWWWWWWWWWW",
    ".wwwwwwwwww.",
], 12, 5)
METEOR = _chk("METEOR", [
    ".....qq",
    "..qqq..",
    "HH.....",
], 7, 3)

# ================= plant sway =================
PLANT_SWAY = [("." + r[:-1]) if i <= 4 else r for i, r in enumerate(PLANT)]
_chk("PLANT_SWAY", PLANT_SWAY, 12, 18)

# ================= office cat (proposal) =================
CAT_SLEEP_A = _chk("CAT_SLEEP_A", [
    "................",
    "................",
    "................",
    "................",
    "..K...K.........",
    ".KOK.KOK........",
    ".KOOKOOOKKKKKK..",
    "KOOOOOOOOOOOOOK.",
    "KOKKOKKOOOoOOoK.",
    "KOOOPOOOOoOOoOK.",
    ".KWWWKOOOOOOOK..",
    "..KKKKKKKKKKK...",
], 16, 12)
CAT_SLEEP_B = _chk("CAT_SLEEP_B", [
    "................",
    "................",
    "................",
    "................",
    "................",
    "..K...K.........",
    ".KOK.KOKKKKKK...",
    "KOOOKOOOOOOOOKK.",
    "KOKKOKKOOOoOOoK.",
    "KOOOPOOOOoOOoOK.",
    ".KWWWKOOOOOOOK..",
    "..KKKKKKKKKKK...",
], 16, 12)
CAT_STRETCH = _chk("CAT_STRETCH", [
    "................",
    "................",
    "............KK..",
    "...........KOOK.",
    "..........KOoOK.",
    "..K...K..KOOOK..",
    ".KOK.KOKKOOOOK..",
    "KOOOKOOOOOoOK...",
    "KOKOOKOKOOOOK...",
    "KOOOPOOKKOOOK...",
    "KWWKWWK..KOOK...",
    "KKKKKKK..KKKK...",
], 16, 12)
CAT_AWAKE = _chk("CAT_AWAKE", [
    "................",
    "....K...K.......",
    "...KOK.KOK......",
    "...KOOKOOK......",
    "..KOOOOOOOK.....",
    "..KOKOOOKOK.....",
    "..KOOOPOOOK.....",
    "...KOWWWOK......",
    "...KOWWWOK..K...",
    "..KOOWWWOOK.KOK.",
    "..KOOOOOOOKKOK..",
    "...KKKKKKKKKK...",
], 16, 12)

# ================= color families =================
FAMILIES = {
    # family: char -> env palette key (or ("cat", key))
    "furn2": {"K": "ol", "W": "wood1", "w": "wood2", "x": "wood2", "y": "wood3", "M": "metal2", "m": "metal1",
              "F": "fabric", "f": "fabric2", "A": "alert", "p": "paper", "q": "paper2", "c": "wood3",
              "G": "scron", "g": "scron2"},
    "wb": {"K": "ol", "m": "metal1", "M": "metal2", "H": "hi", "F": "fabric2", "R": "red", "Y": "alert2", "L": "leaf2"},
    "lamp": {"K": "ol", "R": "red", "H": "hi", "m": "metal2", "M": "metal2"},
    "note": {"K": "ol", "Y": "alert", "y": "alert2"},
    "carpet": {"a": "carpet", "b": "carpet2"},
    "mb": {"K": "ol", "B": "bubble", "Y": "alert", "H": "hi", "M": "metal2", "L": "leaf2", "R": "red",
           "F": "fabric", "p": "paper", "G": "glass"},
    "puff": {"K": "ol", "B": "bubble"},
    "fx": {"K": "ol", "G": "glass", "H": "hi", "Y": "alert", "M": "metal2", "F": "fabric"},
    "item": {"K": "ol", "c": "wood3", "p": "paper", "H": "hi"},
    "sky": {"W": "cloud", "w": "cloud2", "q": "sky2", "H": "hi"},
    "cat": {"K": "ol", "O": ("cat", "cat"), "o": ("cat", "cat2"), "W": ("cat", "belly"), "P": ("cat", "nose")},
}


def fam_color(family):
    def f(ch, theme):
        v = FAMILIES[family][ch]
        if isinstance(v, tuple):
            return PAL_CAT[v[1]]
        return PAL_ENV[theme][v]
    return f


ASSETS = [  # (name, matrix, family, note) — dumped to spec appendix B in this order
    ("AVATAR_BACK", AVATAR_BACK, "char", "뒷모습 서기 16×24 — 회의 앞줄(0~15행)·위로 걷기·커피 따르기"),
    ("ACC_BACK.PLANNER", pad_layer(ACC_BACK["PLANNER"], 16, 10), "char", "뒷모습 액세서리 — 연필이 왼쪽(거울). DESIGNER/FRONTEND/BACKEND/OPS는 앞모습 레이어 그대로, REVIEWER는 없음"),
    ("WALK_A", WALK_A, "char", "걷기 A — AVATAR_STAND의 18~22행만 교체(왼발 디딤)"),
    ("WALK_B", WALK_B, "char", "걷기 B — 오른발 디딤. 뒷모습 걷기는 AVATAR_BACK에 같은 다리 행을 덮는다"),
    ("MEETING_TABLE", MEETING_TABLE, "furn2", "회의 테이블 100×26 — 먼 쪽 5석 앞 서류·머그 2"),
    ("CHAIR_HOST", CHAIR_HOST, "furn2", "진행자 의자 14×14 — 높은 등받이 + 금색 테두리(A)"),
    ("CHAIR_BACK", CHAIR_BACK, "furn2", "앞줄 의자 등받이(뒤에서 본 모습) 14×7 — 아바타 위에 칠한다"),
    ("WHITEBOARD_IDLE", WHITEBOARD_IDLE, "wb", "화이트보드 48×22 — 회의 없을 때(옅은 줄)"),
    ("WHITEBOARD_ACTIVE", WHITEBOARD_ACTIVE, "wb", "화이트보드 — 회의 중(글줄 + 막대 차트)"),
    ("MEETING_LAMP_ON", MEETING_LAMP_ON, "lamp", "회의 중 램프 8×7(빨강). OFF는 R·H → m"),
    ("POSTIT", POSTIT, "note", "빈 책상 모니터의 '회의 중' 포스트잇 5×5"),
    ("FLOOR_CARPET", FLOOR_CARPET, "carpet", "회의실 카펫 타일 16×16"),
    ("MB_FRAME", MB_FRAME, "mb", "미니 말풍선 틀 14×11 — 글리프 10×7을 (2,1)에 덮어씀"),
] + [("MB_" + k, v, "mb", "미니 말풍선 글리프 10×7") for k, v in MB_GLYPH.items()] + [
    ("MB_PUFF", MB_PUFF, "puff", "뽁 퍼프 7×7 — 말풍선 등장·소멸 1프레임"),
    ("FX_SWEAT", FX_SWEAT, "fx", "땀방울 4×5 — 재시도(attempt≥2) 작업 중에 주로"),
    ("FX_BULB", FX_BULB, "fx", "전구 7×8"),
    ("FX_NOTE", FX_NOTE, "fx", "음표 7×8(흥얼)"),
    ("CUP", CUP, "item", "커피 컵 5×5 — 손에 든 채 복귀"),
    ("STEAM_A", STEAM_A, "item", "김 5×6 프레임 A(커피 머신 위)"),
    ("STEAM_B", STEAM_B, "item", "김 프레임 B"),
    ("CLOUD", CLOUD, "sky", "구름 12×5 — 라이트 창밖"),
    ("METEOR", METEOR, "sky", "별똥별 7×3 — 다크 창밖"),
    ("PLANT_SWAY", PLANT_SWAY, "plant", "화분 흔들림 프레임 — PLANT 0~4행을 1ap 오른쪽으로"),
    ("CAT_SLEEP_A", CAT_SLEEP_A, "cat", "(제안) 고양이 자는 중 A 16×12"),
    ("CAT_SLEEP_B", CAT_SLEEP_B, "cat", "(제안) 자는 중 B — 숨쉬기(등 1ap 아래)"),
    ("CAT_STRETCH", CAT_STRETCH, "cat", "(제안) 기지개"),
    ("CAT_AWAKE", CAT_AWAKE, "cat", "(제안) 깸 — 클릭 시 '야옹'과 함께"),
]


if __name__ == "__main__" and "--dump" in sys.argv:
    out = []
    for name, mat, fam, note in ASSETS:
        h = len(mat)
        w = len(mat[0])
        out.append(f"#### `{name}` — {w}×{h} — 계열 `{fam}` — {note}\n\n```text\n" + "\n".join(mat) + "\n```\n")
    open(os.path.join(HERE, "appendix_b.md"), "w", encoding="utf-8").write("\n".join(out))
    print("dumped", len(ASSETS))
