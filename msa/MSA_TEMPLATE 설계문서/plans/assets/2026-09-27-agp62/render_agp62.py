# -*- coding: utf-8 -*-
"""AGP-62 render sheets — python render_agp62.py  (Python 3 + Pillow, Windows Malgun font for labels)."""
import os
from PIL import Image, ImageDraw, ImageFont
import parts_agp62 as P

OUT = P.HERE
FONT = ImageFont.truetype(r"C:\Windows\Fonts\malgun.ttf", 13)
FONT_S = ImageFont.truetype(r"C:\Windows\Fonts\malgun.ttf", 11)

THEME = {
    "light": {"ol": "#2B2233", "bg": "#E8D9B0", "bg2": "#CDB887", "text": "#2B2233", "sub": "#6B6272", "glass": "#BFE6F2",
              "pants": ("#3D4468", "#2B3150"), "void": "#F4EFE2",
              "furn": {"K": "#2B2233", "W": "#D3955E", "w": "#B07442", "x": "#B07442", "y": "#80502C", "M": "#959CAD",
                       "m": "#CDD2DB", "O": "#3D4A5C", "G": "#7FE0C2", "g": "#4FC4A4", "F": "#6F8FC9", "f": "#52709F"}},
    "dark": {"ol": "#120E18", "bg": "#3A3450", "bg2": "#2E2942", "text": "#F4F0E6", "sub": "#A8A0B4", "glass": "#8FB8CC",
             "pants": ("#3D4468", "#2B3150"), "void": "#17131F",
             "furn": {"K": "#120E18", "W": "#8A5E3E", "w": "#6B4630", "x": "#6B4630", "y": "#4A2F20", "M": "#5F6576",
                      "m": "#8A90A0", "O": "#1C2433", "G": "#5CF2C8", "g": "#2FBF98", "F": "#46608F", "f": "#34496D"}},
}


def hexa(c):
    c = c.lstrip("#")
    return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4)) + ((int(c[6:8], 16),) if len(c) == 8 else (255,))


def colorfn(theme, cfg):
    t = THEME[theme]
    skin = P.SKIN[cfg.get("skinTone", "a")]
    hair = P.HAIR_COLOR[cfg.get("hairColor", "0")]
    shirt = P.SHIRT[cfg.get("shirtColor") or P.ROLE_SHIRT[cfg["role"]]]
    acc = P.ROLE_ACC_COLOR[cfg["role"]]
    ex = P.EXTRA_COLOR[cfg.get("accessory", "none")]
    m = {"K": t["ol"], "S": skin[0], "s": skin[1], "H": hair[0], "h": hair[1], "C": shirt[0], "c": shirt[1],
         "P": t["pants"][0], "p": t["pants"][1], "A": acc[0], "a": acc[1], "G": t["glass"], "E": ex[0], "e": ex[1]}
    return lambda ch: m[ch]


def blit(img, mat, ox, oy, fn, k):
    d = ImageDraw.Draw(img, "RGBA")
    for y, row in enumerate(mat):
        for x, ch in enumerate(row):
            if ch in ". ":
                continue
            d.rectangle([ox + x * k, oy + y * k, ox + (x + 1) * k - 1, oy + (y + 1) * k - 1], fill=hexa(fn(ch)))


def floor(img, x, y, w, h, theme, k):
    t = THEME[theme]
    d = ImageDraw.Draw(img)
    d.rectangle([x, y, x + w - 1, y + h - 1], fill=hexa(t["bg"]))
    for yy in range(y + 15 * k, y + h, 16 * k):
        d.rectangle([x, yy, x + w - 1, yy + k - 1], fill=hexa(t["bg2"]))


def avatar(cfg, frame):
    return P.compose(cfg["role"], frame, cfg.get("hairStyle", "short"), cfg.get("accessory", "none"))


FRAME_LABEL = {"standA": "서기A", "standB": "서기B", "seat": "앉음", "slump": "엎드림", "seatFar": "먼좌석",
               "seatBack": "뒷좌석", "back": "뒷모습", "walkA": "걷기A", "walkB": "걷기B", "walkBackA": "뒤걷기A",
               "walkBackB": "뒤걷기B", "faceNormal": "평소", "faceThinking": "생각", "faceHappy": "기쁨",
               "faceTroubled": "곤란", "faceBlink": "깜빡"}

# 14 representative combos — every hair style, skin, hair color, shirt, accessory and role appears at least once
COMBOS = [
    {"role": "PLANNER", "skinTone": "d", "hairStyle": "bob", "hairColor": "4", "accessory": "flower"},
    {"role": "DESIGNER", "skinTone": "c", "hairStyle": "curly", "hairColor": "0", "accessory": "blush"},
    {"role": "FRONTEND", "skinTone": "e", "hairStyle": "ponytail", "hairColor": "2", "accessory": "glasses", "shirtColor": "ivory"},
    {"role": "BACKEND", "skinTone": "b", "hairStyle": "buzz", "hairColor": "3", "accessory": "scarf"},
    {"role": "OPS", "skinTone": "f", "hairStyle": "long", "hairColor": "6", "accessory": "bowtie"},
    {"role": "REVIEWER", "skinTone": "a", "hairStyle": "bangs", "hairColor": "5", "accessory": "cap"},
    {"role": "MANAGER", "skinTone": "a", "hairStyle": "short", "hairColor": "1", "accessory": "none"},
    {"role": "MANAGER", "skinTone": "c", "hairStyle": "long", "hairColor": "7", "accessory": "scarf"},
    {"role": "REVIEWER", "skinTone": "f", "hairStyle": "curly", "hairColor": "4", "accessory": "flower", "shirtColor": "sky"},
    {"role": "FRONTEND", "skinTone": "d", "hairStyle": "long", "hairColor": "0", "accessory": "blush"},
    {"role": "DESIGNER", "skinTone": "b", "hairStyle": "ponytail", "hairColor": "6", "accessory": "bowtie", "shirtColor": "charcoal"},
    {"role": "OPS", "skinTone": "e", "hairStyle": "bob", "hairColor": "7", "accessory": "glasses"},
    {"role": "PLANNER", "skinTone": "c", "hairStyle": "buzz", "hairColor": "2", "accessory": "scarf", "shirtColor": "manager"},
    {"role": "BACKEND", "skinTone": "d", "hairStyle": "bangs", "hairColor": "1", "accessory": "blush"},
]


def combo_label(c):
    shirt = c.get("shirtColor")
    return (f"{P.ROLE_LABEL[c['role']]} · {P.HAIR_STYLE_LABEL[c['hairStyle']]} {P.HAIR_COLOR[c['hairColor']][2]} · "
            f"피부 {P.SKIN[c['skinTone']][2]} · {P.EXTRA_LABEL[c['accessory']]}" + (f" · 셔츠 {P.SHIRT[shirt][2]}" if shirt else ""))


def sheet_combos(theme, k=4):
    t = THEME[theme]
    cell = 16 * k + 10
    left = 12
    head = 26
    rowh = 24 * k + 30
    w = left + cell * len(P.FRAME_ORDER) + 10
    h = head + rowh * len(COMBOS) + 8
    img = Image.new("RGBA", (w, h), hexa(t["void"]))
    d = ImageDraw.Draw(img)
    for i, f in enumerate(P.FRAME_ORDER):
        d.text((left + i * cell + 4, 6), FRAME_LABEL[f], font=FONT_S, fill=hexa(t["sub"]))
    for r, c in enumerate(COMBOS):
        y0 = head + r * rowh
        d.text((left, y0), f"{r + 1:02d}. {combo_label(c)}", font=FONT_S, fill=hexa(t["text"]))
        fn = colorfn(theme, c)
        for i, f in enumerate(P.FRAME_ORDER):
            x = left + i * cell
            floor(img, x, y0 + 16, 16 * k, 24 * k, theme, k)
            blit(img, avatar(c, f), x, y0 + 16, fn, k)
    img.save(os.path.join(OUT, f"agp62_combos_{theme}.png"))


def sheet_hair(theme, k=5):
    """7 styles x (hatless REVIEWER front/back/seat, DESIGNER beret, OPS helmet, FRONTEND headphones, PLANNER bun) in 3 hair colors."""
    t = THEME[theme]
    cols = [("REVIEWER", "standA"), ("REVIEWER", "back"), ("REVIEWER", "seat"), ("DESIGNER", "standA"),
            ("BACKEND", "standA"), ("OPS", "standA"), ("FRONTEND", "standA"), ("PLANNER", "standA"),
            ("MANAGER", "seat"), ("OPS", "back")]
    cell = 16 * k + 8
    left, head, rowh = 110, 24, 24 * k + 12
    img = Image.new("RGBA", (left + cell * len(cols) + 8, head + rowh * len(P.HAIR_STYLE_ORDER) + 8), hexa(t["void"]))
    d = ImageDraw.Draw(img)
    for i, (role, f) in enumerate(cols):
        d.text((left + i * cell + 2, 4), f"{P.ROLE_LABEL[role]} {FRAME_LABEL[f]}", font=FONT_S, fill=hexa(t["sub"]))
    colors = ["0", "2", "4", "6", "7", "5", "3"]
    skins = ["a", "c", "d", "b", "e", "f", "a"]
    for r, s in enumerate(P.HAIR_STYLE_ORDER):
        y0 = head + r * rowh
        d.text((8, y0 + 40), f"{P.HAIR_STYLE_LABEL[s]}\n{s}", font=FONT, fill=hexa(t["text"]))
        for i, (role, f) in enumerate(cols):
            cfg = {"role": role, "hairStyle": s, "hairColor": colors[(r + i) % 7], "skinTone": skins[(r + i) % 7]}
            x = left + i * cell
            floor(img, x, y0, 16 * k, 24 * k, theme, k)
            blit(img, avatar(cfg, f), x, y0, colorfn(theme, cfg), k)
    img.save(os.path.join(OUT, f"agp62_hair_{theme}.png"))


def sheet_extras(theme, k=5):
    t = THEME[theme]
    cell = 16 * k + 8
    left, head, rowh = 96, 24, 16 * k + 22
    img = Image.new("RGBA", (left + cell * (len(P.ROLES) + 2) + 8, head + rowh * len(P.EXTRA_ORDER) + 8), hexa(t["void"]))
    d = ImageDraw.Draw(img)
    for i, role in enumerate(P.ROLES):
        d.text((left + i * cell + 2, 4), P.ROLE_LABEL[role], font=FONT_S, fill=hexa(t["sub"]))
    d.text((left + len(P.ROLES) * cell + 2, 4), "뒷모습", font=FONT_S, fill=hexa(t["sub"]))
    d.text((left + (len(P.ROLES) + 1) * cell + 2, 4), "기쁨 표정", font=FONT_S, fill=hexa(t["sub"]))
    for r, a in enumerate(P.EXTRA_ORDER):
        y0 = head + r * rowh
        d.text((8, y0 + 24), f"{P.EXTRA_LABEL[a]}\n{a}", font=FONT, fill=hexa(t["text"]))
        for i, role in enumerate(P.ROLES + ["REVIEWER", "FRONTEND"]):
            x = left + i * cell
            frame = "seat" if i < len(P.ROLES) else ("back" if i == len(P.ROLES) else "faceHappy")
            if i == len(P.ROLES):
                role = "MANAGER" if a in ("cap",) else "PLANNER"
            if i == len(P.ROLES) + 1:
                role = "MANAGER" if a == "glasses" else ("REVIEWER" if a in ("cap",) else "FRONTEND")
            cfg = {"role": role, "accessory": a, "hairColor": "1", "skinTone": "a", "hairStyle": "short"}
            floor(img, x, y0, 16 * k, 16 * k, theme, k)
            mat = avatar(cfg, frame)[:16]
            blit(img, mat, x, y0, colorfn(theme, cfg), k)
            if not P.extra_allowed(role, a):
                d.line([x, y0, x + 16 * k - 1, y0 + 16 * k - 1], fill=hexa("#E0453A"), width=3)
                d.text((x + 2, y0 + 16 * k + 2), "선택 불가", font=FONT_S, fill=hexa("#E0453A"))
    img.save(os.path.join(OUT, f"agp62_extras_{theme}.png"))


def desk_cell(img, x0, y0, cfg, theme, k, typing=0):
    """P3a cell: chair -> seated avatar -> desk -> monitor -> hands."""
    furn = THEME[theme]["furn"]
    ff = lambda ch: furn[ch]
    floor(img, x0 * k, y0 * k, 64 * k, 48 * k, theme, k)
    blit(img, P.TS["CHAIR"], (x0 + 17) * k, (y0 + 6) * k, ff, k)
    blit(img, avatar(cfg, "seat"), (x0 + 16) * k, y0 * k, colorfn(theme, cfg), k)
    blit(img, P.TS["DESK"], (x0 + 4) * k, (y0 + 16) * k, ff, k)
    blit(img, P.TS["MONITOR_ON_A"], (x0 + 5) * k, (y0 + 6) * k, ff, k)
    hand = P.TS["HAND"]
    fn = colorfn(theme, cfg)
    blit(img, hand, (x0 + 19) * k, (y0 + 17 - (typing == 0)) * k, fn, k)
    blit(img, hand, (x0 + 27) * k, (y0 + 17 - (typing == 1)) * k, fn, k)


def sheet_desk(theme, k=3):
    t = THEME[theme]
    n = len(COMBOS)
    per = 7
    img = Image.new("RGBA", (per * 64 * k + 16, ((n + per - 1) // per) * (48 * k + 20) + 8), hexa(t["void"]))
    d = ImageDraw.Draw(img)
    for i, c in enumerate(COMBOS):
        cx, cy = i % per, i // per
        x0 = cx * 64 + 2
        y0 = cy * (48 + 7) + 2
        desk_cell(img, x0, y0, c, theme, k, typing=i % 2)
        d.text((x0 * k + 4, (y0 + 34) * k), f"{i + 1:02d} {P.ROLE_LABEL[c['role']]}", font=FONT_S, fill=hexa(t["text"]))
    img.save(os.path.join(OUT, f"agp62_desk_{theme}.png"))


def sheet_manager(theme, k=6):
    t = THEME[theme]
    cfg = {"role": "MANAGER", "skinTone": "b", "hairStyle": "short", "hairColor": "0"}
    frames = P.FRAME_ORDER
    cell = 16 * k + 8
    img = Image.new("RGBA", (cell * 8 + 16, 2 * (24 * k + 28) + 8), hexa(t["void"]))
    d = ImageDraw.Draw(img)
    for i, f in enumerate(frames):
        x = 8 + (i % 8) * cell
        y = 4 + (i // 8) * (24 * k + 28)
        d.text((x, y), FRAME_LABEL[f], font=FONT_S, fill=hexa(t["sub"]))
        floor(img, x, y + 16, 16 * k, 24 * k, theme, k)
        blit(img, avatar(cfg, f), x, y + 16, colorfn(theme, cfg), k)
    img.save(os.path.join(OUT, f"agp62_manager_{theme}.png"))


def sheet_roles_default(theme, k=6):
    """7 roles, default parts, seated portrait + standing — MANAGER now distinct from PLANNER."""
    t = THEME[theme]
    cell = 16 * k + 12
    img = Image.new("RGBA", (cell * 7 + 16, 24 * k + 16 * k + 60), hexa(t["void"]))
    d = ImageDraw.Draw(img)
    for i, role in enumerate(P.ROLES):
        cfg = {"role": role, "skinTone": "a", "hairColor": "0"}
        x = 8 + i * cell
        d.text((x, 4), P.ROLE_LABEL[role], font=FONT, fill=hexa(t["text"]))
        floor(img, x, 24, 16 * k, 24 * k, theme, k)
        blit(img, avatar(cfg, "standA"), x, 24, colorfn(theme, cfg), k)
        floor(img, x, 32 + 24 * k, 16 * k, 16 * k, theme, k)
        blit(img, avatar(cfg, "seat"), x, 32 + 24 * k, colorfn(theme, cfg), k)
    img.save(os.path.join(OUT, f"agp62_roles_{theme}.png"))


def lum(hx):
    r, g, b, _ = hexa(hx)
    f = lambda c: (c / 255) / 12.92 if c / 255 <= 0.03928 else ((c / 255 + 0.055) / 1.055) ** 2.4
    return 0.2126 * f(r) + 0.7152 * f(g) + 0.0722 * f(b)


def contrast(a, b):
    la, lb = sorted([lum(a), lum(b)], reverse=True)
    return (la + 0.05) / (lb + 0.05)


def sheet_swatches(theme):
    """DS-free preview of the swatch chips: dot chip + Korean name — the chip text is the accessible name."""
    t = THEME[theme]
    groups = [("피부톤", P.SKIN_ORDER, P.SKIN), ("머리색", P.HAIR_COLOR_ORDER, P.HAIR_COLOR), ("셔츠색", P.SHIRT_ORDER, P.SHIRT)]
    img = Image.new("RGBA", (900, 330), hexa(t["void"]))
    d = ImageDraw.Draw(img)
    y = 10
    for title, order, pal in groups:
        d.text((10, y), title, font=FONT, fill=hexa(t["text"]))
        y += 22
        x = 10
        for key in order:
            main, shade, name = pal[key]
            chip = Image.new("RGBA", (20, 20), hexa(t["ol"]))
            dd = ImageDraw.Draw(chip)
            dd.rectangle([2, 2, 17, 17], fill=hexa(main))
            dd.rectangle([10, 10, 17, 17], fill=hexa(shade))
            img.alpha_composite(chip, (x, y))
            d.text((x + 26, y + 1), name, font=FONT_S, fill=hexa(t["text"]))
            x += 26 + int(d.textlength(name, font=FONT_S)) + 18
        y += 36
    d.text((10, y), "대비(외곽선 K 대비 — 눈·윤곽 가독, 라이트 테마 외곽선 #2B2233 기준)", font=FONT_S, fill=hexa(t["sub"]))
    y += 18
    x = 10
    for key in P.SKIN_ORDER:
        d.text((x, y), f"{P.SKIN[key][2]} {contrast(P.SKIN[key][0], '#2B2233'):.1f}:1", font=FONT_S, fill=hexa(t["text"]))
        x += 130
    img.save(os.path.join(OUT, f"agp62_swatches_{theme}.png"))


def contrast_report():
    rows = []
    for key in P.SKIN_ORDER:
        rows.append(("skin", key, P.SKIN[key][2], contrast(P.SKIN[key][0], "#2B2233"), contrast(P.SKIN[key][0], "#120E18")))
    for key in P.HAIR_COLOR_ORDER:
        rows.append(("hair", key, P.HAIR_COLOR[key][2], contrast(P.HAIR_COLOR[key][0], "#2B2233"), contrast(P.HAIR_COLOR[key][0], "#120E18")))
    for key in P.SHIRT_ORDER:
        rows.append(("shirt", key, P.SHIRT[key][2], contrast(P.SHIRT[key][0], "#2B2233"), contrast(P.SHIRT[key][0], "#3D4468")))
    with open(os.path.join(OUT, "agp62_contrast.txt"), "w", encoding="utf-8") as fh:
        fh.write("group\tkey\tname\tvs_ol_light\tvs_ol_dark|pants\n")
        for r in rows:
            fh.write(f"{r[0]}\t{r[1]}\t{r[2]}\t{r[3]:.2f}\t{r[4]:.2f}\n")
    return rows


if __name__ == "__main__":
    assert P.self_check()
    for th in ("light", "dark"):
        sheet_combos(th)
        sheet_hair(th)
        sheet_extras(th)
        sheet_desk(th)
        sheet_manager(th)
        sheet_roles_default(th)
        sheet_swatches(th)
    for r in contrast_report():
        print(*r[:3], f"{r[3]:.2f}", f"{r[4]:.2f}")
