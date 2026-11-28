# -*- coding: utf-8 -*-
"""P3g office dialog — new sprite matrices (originals) + color families.

Base sprites/palette come from the P3e script (which imports P3a).
Every matrix here is the source of truth for spec appendix C (dump with `python sprites_p3g.py --dump`).
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
P3E = os.path.join(os.path.dirname(HERE), "2026-09-27-p3e-office")
sys.path.insert(0, P3E)
from sprites_p3e import *  # noqa: E402,F401,F403
import sprites_p3e as P  # noqa: E402

OUT = os.path.dirname(os.path.abspath(__file__))  # star import above overwrites HERE with the P3e folder

# ---------------- palette additions ----------------
# theme-independent (character palette block) — the human user
PAL_USER = {
    "top": "#6E7489", "top2": "#535870",        # slate hoodie
    "jeans": "#5B80B4", "jeans2": "#44628C",    # light jeans (bots wear navy slacks)
    "strap": "#D64545",                          # ID lanyard
    "card": "#FFFFFF", "card2": "#9FB4CC",       # ID badge + photo
    "sole": "#F4F1EA",                           # white sneakers
}


def _chk(name, mat, w, h):
    assert len(mat) == h, f"{name}: {len(mat)} rows != {h}"
    for i, r in enumerate(mat):
        assert len(r) == w, f"{name} row {i}: {len(r)} != {w}: {r!r}"
    return mat


# ================= the human user (4 directions) =================
# family `user`: K ol, S/s skin, H/h hair, U/u hoodie, J/j jeans, R strap, W card, w card photo, E sole
_HEAD_FRONT = [
    ".........KK.....",   # 0 cowlick (humans only)
    ".....KKKKHK.....",   # 1
    "...KKHHHHHHKK...",
    "..KHHHHHHHHHHK..",
    "..KHHHHHHHHHhK..",
    "..KHHHHHHHHHhK..",
    "..KHHHHHSSSShK..",   # 6 side-swept bangs (bots: symmetric)
    "..KHHSSSSSSSHK..",
    "..KHSKSSSSKSHK..",   # 8 eyes (same columns as bots)
    "..KSSKSSSSKSSK..",
    "..KSSSSssSSSSK..",
    "...KSSSSSSSSK...",
]
_LEGS_STAND = [
    "...KKJJJJJJKK...",
    "....KJJJJJJK....",
    "....KJJKKJJK....",
    "....KJjKKjJK....",
    "...KEEK..KEEK...",   # 22 white sneakers
    "...KKKK..KKKK...",   # 23 humans are 1ap taller than bots (feet on row 23)
]
USER_FRONT = _chk("USER_FRONT", _HEAD_FRONT + [
    "...KUuRssRuUK...",   # 12 hood collar + lanyard
    "...KUUURRUUUK...",
    "..KUKUUWWUUKUK..",   # 14 ID badge
    "..KUKUUwWUUKUK..",
    "..KuKUUWWUUKuK..",
    "..KSKuuuuuuKSK..",
] + _LEGS_STAND, 16, 24)

USER_BACK = _chk("USER_BACK", [
    ".........KK.....",
    ".....KKKKHK.....",
    "...KKHHHHHHKK...",
    "..KHHHHHHHHHHK..",
    "..KHHHHHHHHHHK..",
    "..KHHHHHHHHHhK..",
    "..KHHHHHHHHHhK..",
    "..KHHHHHHHHHhK..",
    "..KSHHHHHHHHSK..",
    "..KShHHHHHHhSK..",
    "...KhhhhhhhhK...",
    "....KUUUUUUK....",   # 11 hood bunched behind the neck
    "...KUuUUUUuUK...",
    "..KUKUuuuuUKUK..",
    "..KUKUUUUUUKUK..",
    "..KUKUUUUUUKUK..",
    "..KuKUUUUUUKuK..",
    "..KSKuuuuuuKSK..",
] + _LEGS_STAND, 16, 24)

USER_SIDE_R = _chk("USER_SIDE_R", [
    "........KK......",
    "......KKKHK.....",
    "....KKHHHHHK....",
    "...KHHHHHHHHK...",
    "...KHHHHHHHHK...",
    "...KHHHHHHHHK...",
    "...KHHHHHHHHSK..",
    "...KHHHHHHSSSK..",
    "...KHhsSSSKSSK..",   # 8 ear(s) + eye
    "...KHhsSSSKSSSK.",   # 9 nose
    "...KhSSSSSSSSK..",
    "....KKSSSSSSK...",
    "....KUUUssK.....",   # 12 hood at the back, neck
    "...KUUUUURRK....",
    "...KUKuuKUWK....",   # 14 arm (shaded, 2px) + badge in front
    "...KUKuuKUwK....",
    "...KuKuuKUWK....",
    "...KuKSSKuuK....",
    "....KJJJJJJK....",
    "....KJJJJJJK....",
    ".....KJJjJK.....",
    ".....KJJjJK.....",
    ".....KEEEEEK....",
    ".....KKKKKKK....",
], 16, 24)

_LEGS_A_FB = ["...KKJJJJJJKK...", "....KJJJJJJK....", "....KJJKKJJK....",
              "....KJjK.KEEK...", "...KEEK..KKKK...", "...KKKK........."]
_LEGS_B_FB = ["...KKJJJJJJKK...", "....KJJJJJJK....", "....KJJKKJJK....",
              "...KEEK.KjJK....", "...KKKK..KEEK...", ".........KKKK..."]
_LEGS_A_SIDE = ["....KJJJJJJK....", "....KJJJJJJK....", "....KJJKKJJK....",
                "...KJJK..KJJK...", "..KEEEK..KEEEK..", "..KKKKK..KKKKK.."]


def _legs(base, legs):
    return base[:18] + legs


def mirror(mat):
    return [r[::-1] for r in mat]


USER_WALK = {
    "down": (_chk("USER_FRONT_WALK_A", _legs(USER_FRONT, _LEGS_A_FB), 16, 24),
             _chk("USER_FRONT_WALK_B", _legs(USER_FRONT, _LEGS_B_FB), 16, 24)),
    "up": (_chk("USER_BACK_WALK_A", _legs(USER_BACK, _LEGS_A_FB), 16, 24),
           _chk("USER_BACK_WALK_B", _legs(USER_BACK, _LEGS_B_FB), 16, 24)),
    # side: A = legs apart, B = passing (= standing legs)
    "right": (_chk("USER_SIDE_WALK_A", _legs(USER_SIDE_R, _LEGS_A_SIDE), 16, 24), USER_SIDE_R),
}
USER_WALK["left"] = (mirror(USER_WALK["right"][0]), mirror(USER_WALK["right"][1]))
USER_STAND = {"down": USER_FRONT, "up": USER_BACK, "right": USER_SIDE_R, "left": mirror(USER_SIDE_R)}

# foreground bust for the dialog scene (over-the-shoulder, seen from behind) — 30x26
USER_BACK_BUST = _chk("USER_BACK_BUST", [
    "...............KK.............",
    "...........KKKKHK.............",
    ".........KKHHHHHHKK...........",
    "........KHHHHHHHHHHK..........",
    ".......KHHHHHHHHHHHHK.........",
    "......KHHHHHHHHHHHHHHK........",
    "......KHHHHHHHHHHHHHhK........",
    "......KHHHHHHHHHHHHHhK........",
    "......KHHHHHHHHHHHHHhK........",
    "....KsKHHHHHHHHHHHHHhKsK......",
    "....KsKHHHHHHHHHHHHHhKsK......",
    ".....KKhHHHHHHHHHHHhhKK.......",
    "......KhhhhhhhhhhhhhhK........",
    ".......KRSSSSSSSSSSRK.........",   # 13 neck + lanyard
    ".....KKUUUUUUUUUUUUUUKK.......",
    "....KUUuUUUUUUUUUUUUuUUK......",
    "...KUUUuuUUUUUUUUUUuuUUUK.....",
    "..KUUUUUuuuuuuuuuuuuUUUUUK....",
    ".KUUUUUUUUUUUUUUUUUUUUUUUK....",
    "KUUUUUUUUUUUUUUUUUUUUUUUUUK...",
    "KUUUUUUUUUUUUUUUUUUUUUUUUUuK..",
    "KUUUUUUUUUUUUUUUUUUUUUUUUUuK..",
    "KUUUUUUUUUUUUUUUUUUUUUUUUuuK..",
    "KUUUUUUUUUUUUUUUUUUUUUUUUuuK..",
    "KUUUUUUUUUUUUUUUUUUUUUUUuuuK..",
    "KUUUUUUUUUUUUUUUUUUUUUUUuuuK..",
], 30, 26)

# ================= bot expressions (seated 16x16, rows 7..11 patched; accessory goes on top) =================
_SEAT = list(AVATAR_STAND[:16])


def _face(patch):
    m = list(_SEAT)
    for r, row in patch.items():
        m[r] = row
    return m


FACE = {
    "NORMAL": _chk("FACE_NORMAL", _face({}), 16, 16),
    "THINKING": _chk("FACE_THINKING", _face({   # eyes glance up-right (1px), + DOTS micro bubble in scene
        8: "..KHSSKSSSSKHK..",
        9: "..KSSSSSSSSSSK..",
    }), 16, 16),
    "HAPPY": _chk("FACE_HAPPY", _face({         # ^ ^ eyes + U smile (nose shade dropped)
        8: "..KHSKSSSSKSHK..",
        9: "..KSKSKSSKSKSK..",
        10: "..KSSSKSSKSSSK..",
        11: "...KSSSKKSSSK...",
    }), 16, 16),
    "TROUBLED": _chk("FACE_TROUBLED", _face({    # downcast 1px eyes + wide flat mouth, + FX_SWEAT in scene
        8: "..KHSSSSSSSSHK..",
        11: "...KSSKKKKSSK...",
    }), 16, 16),
    "BLINK": _chk("FACE_BLINK", _face({          # NORMAL's blink frame (120ms)
        8: "..KHSSSSSSSSHK..",
        9: "..KSKKSSSSKKSK..",
    }), 16, 16),
}

# ================= room props =================
def _doormat():
    w, h = 32, 12
    g = []
    for y in range(h):
        if y in (0, h - 1):
            g.append("." + "K" * (w - 2) + ".")
            continue
        row = ["K"] + ["F"] * (w - 2) + ["K"]
        if y in (1, h - 2):
            row = ["K"] + ["f"] * (w - 2) + ["K"]
        else:
            row[1] = row[w - 2] = "f"
        if y in (4, 7):
            for x in range(3, w - 3):
                row[x] = "f"
        g.append("".join(row))
    return g


DOORMAT = _chk("DOORMAT", _doormat(), 32, 12)

PIN_A = _chk("PIN_A", [
    ".KKKKK.",
    "KRRRRRK",
    "KRHRRRK",
    "KRRRRRK",
    ".KRRRK.",
    "..KRK..",
    "..KRK..",
    "...K...",
    ".KK.KK.",
    "..KKK..",
], 7, 10)
PIN_B = _chk("PIN_B", PIN_A[1:8] + ["......."] + PIN_A[8:], 7, 10)   # pin 1ap up, ground ring stays
PIN_NO = _chk("PIN_NO", [
    "KK...KK",
    "KRK.KRK",
    ".KRKRK.",
    "..KRK..",
    ".KRKRK.",
    "KRK.KRK",
    "KK...KK",
], 7, 7)
TALK_MARK = _chk("TALK_MARK", [   # "in a conversation" mark over the bot (no unicode emoji — P3a rule)
    ".KKKKKKK.",
    "KBBBBBBBK",
    "KBKBKBKBK",
    "KBBBBBBBK",
    ".KBBKKKK.",
    ".KBK.....",
    ".KK......",
], 9, 7)

# ================= dialog scene props (scene px = 2 room ap) =================
def _small_table():
    w = 56
    rows = ["." + "K" * (w - 2) + "."]
    rows += ["K" + "W" * (w - 2) + "K" for _ in range(7)]
    rows += ["K" + "w" * (w - 2) + "K", "K" * w]
    rows += ["K" + "x" * (w - 2) + "K" for _ in range(4)]
    rows += ["K" + "y" * (w - 2) + "K", "K" * w]
    legs = ["."] * w
    for x in (2, 4, w - 5, w - 3):
        legs[x] = "K"
    legs[3] = legs[w - 4] = "M"
    rows += ["".join(legs), "".join(legs)]
    return rows


TABLE_SMALL = _chk("TABLE_SMALL", _small_table(), 56, 18)

_LAPTOP_FRAME = [
    "KKKKKKKKKKKK..",
    "KmmmmmmmmmmK..",
    "KmOOOOOOOOmK..",
    "KmOOOOOOOOmK..",
    "KmOOOOOOOOmK..",
    "KmOOOOOOOOmK..",
    "KmmmmmmmmmmK..",
    ".KKKKKKKKKKKKK",
    "KMmMmMmMmMmMmK",
    "KMMMMMMMMMMMMK",
    "KKKKKKKKKKKKKK",
]
LAPTOP_OFF = _chk("LAPTOP_OFF", _LAPTOP_FRAME, 14, 11)


def _laptop_on(lines):
    m = list(_LAPTOP_FRAME)
    for i, ln in enumerate(lines):
        m[2 + i] = "Km" + ln + "mK.."
    return m


LAPTOP_ON_A = _chk("LAPTOP_ON_A", _laptop_on(["GGGGGGGG", "GggGgggG", "GGGGGGGG", "GgggGGGG"]), 14, 11)
LAPTOP_ON_B = _chk("LAPTOP_ON_B", _laptop_on(["GGGGGGGG", "GgggGggG", "GGGGGGGG", "GggGgggG"]), 14, 11)

WALL_CLOCK = _chk("WALL_CLOCK", [
    "...KKKK...",
    ".KKMMMMKK.",
    ".KMppppMK.",
    "KMpppKppMK",
    "KMpppKppMK",
    "KMpppKKKMK",
    "KMppppppMK",
    ".KMppppMK.",
    ".KKMMMMKK.",
    "...KKKK...",
], 10, 10)

CHOICE_CURSOR = _chk("CHOICE_CURSOR", ["K....", "KK...", "KBK..", "KBBK.", "KBK..", "KK...", "K...."], 5, 7)
NEXT_ARROW = _chk("NEXT_ARROW", ["KKKKKKK", ".KBBBK.", "..KBK..", "...K..."], 7, 4)

# ================= color families =================
FAMILIES_G = dict(P.FAMILIES)
FAMILIES_G.update({
    "user": {"K": "ol", "S": ("char", "skin"), "s": ("char", "skin2"), "H": ("char", "hair"), "h": ("char", "hair2"),
             "U": ("user", "top"), "u": ("user", "top2"), "J": ("user", "jeans"), "j": ("user", "jeans2"),
             "R": ("user", "strap"), "W": ("user", "card"), "w": ("user", "card2"), "E": ("user", "sole")},
    "pin": {"K": "ol", "R": "red", "H": "hi"},
    "mat": {"K": "ol", "F": "fabric", "f": "fabric2"},
    "laptop": {"K": "ol", "m": "metal1", "M": "metal2", "O": "scroff", "G": "scron", "g": "scron2"},
    "clock": {"K": "ol", "M": "metal2", "p": "paper"},
})


def user_color(theme, skin="skinB", hair="hair0"):
    def f(ch):
        v = FAMILIES_G["user"][ch]
        if isinstance(v, tuple):
            grp, key = v
            if grp == "user":
                return PAL_USER[key]
            base = {"skin": PAL_CHAR[skin][0], "skin2": PAL_CHAR[skin][1],
                    "hair": PAL_CHAR[hair][0], "hair2": PAL_CHAR[hair][1]}
            return base[key]
        return PAL_ENV[theme][v]
    return f


def famg(family, theme):
    if family in FAMILIES_G:
        tab = FAMILIES_G[family]

        def f(ch):
            v = tab[ch]
            if isinstance(v, tuple):
                return PAL_CAT[v[1]]
            return PAL_ENV[theme][v]
        return f
    return lambda c: env_color(c, theme, family)


ASSETS = [  # (name, matrix, family, note) — dumped to spec appendix C in this order
    ("USER_FRONT", USER_FRONT, "user", "사람 정면 서기 16×24 — 아호게(0~1행)·옆가르마·후드·사원증(14~16행)·청바지·흰 운동화, 봇보다 1ap 큼(발 23행)"),
    ("USER_BACK", USER_BACK, "user", "사람 뒷모습 16×24 — 목 뒤 후드(11~13행)"),
    ("USER_SIDE_R", USER_SIDE_R, "user", "사람 옆모습(오른쪽) 16×24 — 왼쪽은 좌우 반전. 사람만 옆모습이 있다(봇은 P3e 규칙대로 정면/뒷모습)"),
    ("USER_FRONT_WALK_A", USER_WALK["down"][0], "user", "정면 걷기 A(18~23행만 다름)"),
    ("USER_FRONT_WALK_B", USER_WALK["down"][1], "user", "정면 걷기 B"),
    ("USER_BACK_WALK_A", USER_WALK["up"][0], "user", "뒷모습 걷기 A — 다리 행은 정면과 같다"),
    ("USER_BACK_WALK_B", USER_WALK["up"][1], "user", "뒷모습 걷기 B"),
    ("USER_SIDE_WALK_A", USER_WALK["right"][0], "user", "옆 걷기 A(다리 벌림). B = USER_SIDE_R 그대로(다리 모음)"),
    ("USER_BACK_BUST", USER_BACK_BUST, "user", "대화 장면 전경 — 사람 뒷모습 상반신 30×26(어깨 너머 구도). 아래는 대화창이 가린다"),
    ("FACE_NORMAL", FACE["NORMAL"], "char", "봇 표정: 평소 = P3a 앉음 프레임 그대로"),
    ("FACE_THINKING", FACE["THINKING"], "char", "봇 표정: 생각 중 — 눈 1px 위·오른쪽(8~9행). 장면에서 머리 오른쪽 위에 P3e `MB_DOTS` 말풍선"),
    ("FACE_HAPPY", FACE["HAPPY"], "char", "봇 표정: 기쁨 — ^ ^ 눈(8~9행) + ∪ 웃는 입(10~11행, 코 음영 생략)"),
    ("FACE_TROUBLED", FACE["TROUBLED"], "char", "봇 표정: 곤란 — 내리깐 1px 눈(8행 비움) + 넓은 일자 입(11행). 장면에서 P3e `FX_SWEAT`"),
    ("FACE_BLINK", FACE["BLINK"], "char", "평소 표정의 눈 깜빡임 프레임(8~9행)"),
    ("DOORMAT", DOORMAT, "mat", "입구 발판 32×12 — 방 맨 아래 타일 줄, 사람 입장 위치"),
    ("PIN_A", PIN_A, "pin", "목적지 핀 7×10 프레임 A"),
    ("PIN_B", PIN_B, "pin", "목적지 핀 프레임 B — 핀만 1ap 위(바닥 고리는 그대로)"),
    ("PIN_NO", PIN_NO, "pin", "갈 수 없음 표시 7×7(600ms)"),
    ("TALK_MARK", TALK_MARK, "mb", "대화 중 표시 9×7 — 봇 머리 위(유니코드 💬 대신)"),
    ("TABLE_SMALL", TABLE_SMALL, "furn2", "대화 장면 작은 테이블 56×18(장면 px)"),
    ("LAPTOP_OFF", LAPTOP_OFF, "laptop", "대화 장면 봇의 노트북 14×11 — 작업 없음"),
    ("LAPTOP_ON_A", LAPTOP_ON_A, "laptop", "노트북 켜짐 A — 봇의 run이 RUNNING이면 대화 중에도 켜져 있다(연출≠실제 분리의 표지)"),
    ("LAPTOP_ON_B", LAPTOP_ON_B, "laptop", "노트북 켜짐 B"),
    ("WALL_CLOCK", WALL_CLOCK, "clock", "대화 장면 벽시계 10×10(장식)"),
    ("CHOICE_CURSOR", CHOICE_CURSOR, "mb", "선택지 커서 ▶ 5×7(HTML 인라인 SVG)"),
    ("NEXT_ARROW", NEXT_ARROW, "mb", "대화창 넘김 ▼ 7×4(HTML 인라인 SVG)"),
]


if __name__ == "__main__" and "--dump" in sys.argv:
    out = []
    for name, mat, fam, note in ASSETS:
        out.append(f"#### `{name}` — {len(mat[0])}×{len(mat)} — 계열 `{fam}` — {note}\n\n```text\n" + "\n".join(mat) + "\n```\n")
    open(os.path.join(OUT, "appendix_c.md"), "w", encoding="utf-8").write("\n".join(out))
    print("dumped", len(ASSETS))
