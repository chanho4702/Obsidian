# -*- coding: utf-8 -*-
"""P3e layout preview + overlap checks. Run from this folder: python layout_p3e.py"""
import math
import os
from PIL import Image, ImageDraw, ImageFont
from sprites_p3e import *  # noqa: F401,F403
import sprites_p3e as P

HERE = os.path.dirname(os.path.abspath(__file__))
S = 4  # preview scale

ROOM_W = 464
MEET_X0, MEET_X1 = 356, 463          # meeting interior (inclusive)
PART_X = 352                          # partition 352..355
TOP_SLOTS = [362, 382, 402, 422, 442]  # far side (front-facing), host = index 2
BOT_SLOTS = [378, 402, 426]           # near side (back view)
TOP_Y, TABLE_Y, BOT_Y = 84, 98, 112
TABLE_X = 360
FILL_ORDER = [("T", 2), ("T", 1), ("T", 3), ("B", 1), ("B", 0), ("B", 2), ("T", 0), ("T", 4)]
WB_X, WB_Y = 386, 3
LAMP_X, LAMP_Y = 362, 9
COFFEE_SPOT = (328, 18)
CORRIDOR_Y = 26

ROLES7 = ["PLANNER", "DESIGNER", "FRONTEND", "BACKEND", "OPS", "REVIEWER", "PLANNER"]  # 7th = MANAGER (drawn as planner)
SKINS = ["skinA", "skinB", "skinA", "skinC", "skinB", "skinA", "skinC"]
HAIRS = ["hair1", "hair0", "hair2", "hair3", "hair0", "hair1", "hair2"]


def room_h(n):
    R = max(1, math.ceil(n / 4))
    J = max(1, math.ceil(n / 3))
    h = max(192, 40 + 64 * R + 16, 52 + 32 * J + 52)
    return int(math.ceil(h / 16) * 16)


def cell(i):
    return 64 * (i % 4), 40 + 64 * (i // 4)


def idle_spot(i):
    return 270 + 24 * (i % 3), 52 + 32 * (i // 3)


def fam(family, theme):
    if family in P.FAMILIES:
        f = P.fam_color(family)
        return lambda c: f(c, theme)
    return lambda c: env_color(c, theme, family)


BOXES = []  # (label, x0, y0, x1, y1) in art px, for overlap checks


def put(img, mat, x, y, colorfn, label=None):
    blit(img, mat, x, y, colorfn, S)
    if label:
        BOXES.append((label, x, y, x + len(mat[0]) - 1, y + len(mat) - 1))


def background(img, theme, h, meeting_active, frame):
    pal = PAL_ENV[theme]
    d = ImageDraw.Draw(img, "RGBA")
    for ty in range(2, h // 16):
        for tx in range(ROOM_W // 16):
            if tx >= 22:
                put(img, FLOOR_CARPET, tx * 16, ty * 16, fam("carpet", theme))
            else:
                put(img, FLOOR_A if (tx + ty) % 2 == 0 else FLOOR_B, tx * 16, ty * 16, fam("floor", theme))
    # rug
    J = math.ceil(7 / 3)
    rh = max(96, 32 * J + 4)
    d.rectangle([266 * S, 50 * S, 346 * S - 1, (50 + rh) * S - 1], fill=hexa(pal["ol"]))
    d.rectangle([267 * S, 51 * S, 345 * S - 1, (49 + rh) * S - 1], fill=hexa(pal["rug"]))
    d.rectangle([269 * S, 53 * S, 343 * S - 1, (47 + rh) * S - 1], outline=hexa(pal["rug2"]), width=S)
    for tx in range(ROOM_W // 16):
        put(img, WALL, tx * 16, 0, fam("wall", theme))
    return pal


def window(img, x, y, theme, sky_phase):
    """glass -> sky effect (clipped) -> frame, same order the SVG must use"""
    glass = [r.replace("K", ".").replace("M", ".") for r in WINDOW]
    frame = [r.replace("k", ".").replace("q", ".") for r in WINDOW]
    put(img, glass, x, y, fam("window", theme))
    if theme == "light":
        # cloud clipped to top panes (x+2..x+29, y+2..y+6)
        cx = x + 2 - 12 + sky_phase
        cl = []
        for r in CLOUD:
            cl.append(r)
        for dy, row in enumerate(cl):
            for dx, ch in enumerate(row):
                px, py = cx + dx, y + 2 + dy
                if ch != "." and x + 2 <= px <= x + 29 and y + 2 <= py <= y + 6:
                    blit(img, [ch], px, py, fam("sky", theme), S)
    else:
        mx, my = x + 12 - sky_phase // 3, y + 2 + sky_phase // 6
        for dy, row in enumerate(METEOR):
            for dx, ch in enumerate(row):
                px, py = mx + dx, my + dy
                if ch != "." and x + 2 <= px <= x + 29 and y + 2 <= py <= y + 12:
                    blit(img, [ch], px, py, fam("sky", theme), S)
    put(img, frame, x, y, fam("window", theme), label="window")


def partition(img, theme, h):
    pal = PAL_ENV[theme]
    d = ImageDraw.Draw(img, "RGBA")
    gap0, gap1 = h - 58, h - 26
    for y in range(32, h):
        if gap0 <= y < gap1:
            continue
        for dx, key in enumerate(["ol", "hi", "glass", "ol"]):
            d.rectangle([(PART_X + dx) * S, y * S, (PART_X + dx + 1) * S - 1, (y + 1) * S - 1], fill=hexa(pal[key]))
    for y in (gap0 - 1, gap1):
        d.rectangle([PART_X * S, y * S, (PART_X + 4) * S - 1, (y + 1) * S - 1], fill=hexa(pal["ol"]))
    BOXES.append(("partition", PART_X, 32, PART_X + 3, h - 1))


def cf_for(i, theme):
    return lambda c, r=ROLES7[i], sk=SKINS[i], hr=HAIRS[i]: char_color(c, theme, r, sk, hr)


def meeting_seats(attendees):
    """attendees: persona indexes, [0] = host. returns list of (i, side, sx)"""
    seats = []
    for n, i in enumerate(attendees[:8]):
        side, k = FILL_ORDER[n]
        seats.append((i, side, TOP_SLOTS[k] if side == "T" else BOT_SLOTS[k]))
    return seats


def scene(theme, meeting, states, strolling=None, effects=(), bubbles=(), cat="sleepA", sway=False,
          sky_phase=10, name="x", extras=()):
    BOXES.clear()
    n = len(ROLES7)
    h = room_h(n)
    img = Image.new("RGBA", (ROOM_W * S, h * S), (0, 0, 0, 0))
    pal = background(img, theme, h, bool(meeting), 0)
    window(img, 112, 6, theme, sky_phase)
    window(img, 176, 6, theme, sky_phase + 7)
    put(img, BOARD, 258, 4, fam("board", theme), label="board")
    put(img, COFFEE, 328, 12, fam("coffee", theme), label="coffee")
    put(img, WHITEBOARD_ACTIVE if meeting else WHITEBOARD_IDLE, WB_X, WB_Y, fam("wb", theme), label="whiteboard")
    put(img, MEETING_LAMP_ON if meeting else MEETING_LAMP_OFF, LAMP_X, LAMP_Y, fam("lamp", theme), label="lamp")
    put(img, PLANT_SWAY if sway else PLANT, 242, 156, fam("plant", theme), label="plant1")
    put(img, PLANT, 4, h - 32, fam("plant", theme), label="plant2")
    put(img, PLANT, 448, h - 22, fam("plant", theme), label="plant3")
    put(img, SOFA, 280, h - 28, fam("furn", theme), label="sofa")
    partition(img, theme, h)

    in_meeting = set(meeting[:8]) if meeting else set()
    stroll_i = strolling[0] if strolling else None
    # desks
    for i in range(n):
        x0, y0 = cell(i)
        st = states[i]
        cf = cf_for(i, theme)
        put(img, CHAIR, x0 + 17, y0 + 6, fam("furn", theme))
        if st in ("RUNNING", "WAITING_APPROVAL", "BLOCKED") and i not in in_meeting:
            put(img, compose_avatar(ROLES7[i], AVATAR_SEAT_SLUMP if st == "BLOCKED" else AVATAR_SEAT), x0 + 16, y0, cf)
        put(img, DESK, x0 + 4, y0 + 16, fam("furn", theme), label=f"desk{i}")
        put(img, monitor_on(0) if (st == "RUNNING" and i not in in_meeting) else MONITOR_OFF, x0 + 5, y0 + 6, fam("furn", theme))
        if i in in_meeting:
            put(img, POSTIT, x0 + 8, y0 + 8, fam("note", theme), label=f"postit{i}")
        if st == "RUNNING" and i not in in_meeting:
            put(img, HAND, x0 + 19, y0 + 16, cf)
            put(img, HAND, x0 + 27, y0 + 17, cf)
        if st == "IDLE" and i not in in_meeting and i != stroll_i:
            sx, sy = idle_spot(i)
            put(img, compose_avatar(ROLES7[i], AVATAR_STAND), sx, sy, cf, label=f"idle{i}")
    # meeting room furniture + people
    seats = meeting_seats(meeting) if meeting else []
    occupied = {(s, x) for (_, s, x) in seats}
    for k, sx in enumerate(TOP_SLOTS):
        if k == 2:
            put(img, CHAIR_HOST, sx + 1, TOP_Y - 2, fam("furn2", theme), label="host_chair")
        else:
            put(img, CHAIR, sx + 1, TOP_Y + 6, fam("furn", theme))
    for (i, side, sx) in seats:
        if side == "T":
            put(img, compose_avatar(ROLES7[i], AVATAR_SEAT), sx, TOP_Y, cf_for(i, theme), label=f"seatT{i}")
    put(img, MEETING_TABLE, TABLE_X, TABLE_Y, fam("furn2", theme), label="table")
    for (i, side, sx) in seats:
        if side == "B":
            put(img, compose_back(ROLES7[i], AVATAR_BACK[:16]), sx, BOT_Y, cf_for(i, theme), label=f"seatB{i}")
    for sx in BOT_SLOTS:
        put(img, CHAIR_BACK, sx + 1, BOT_Y + 12, fam("furn2", theme))
    for j, i in enumerate(extras):
        ex, ey = 362 + 20 * (j % 5), 140 + 28 * (j // 5)
        put(img, compose_avatar(ROLES7[i], AVATAR_STAND), ex, ey, cf_for(i, theme), label=f"standee{i}")
    # stroll
    if strolling is not None:
        i, pose, x, y, cup = strolling
        base = {"backA": compose_back(ROLES7[i], WALK_BACK_A), "back": compose_back(ROLES7[i], AVATAR_BACK),
                "frontA": compose_avatar(ROLES7[i], WALK_A), "frontB": compose_avatar(ROLES7[i], WALK_B)}[pose]
        put(img, base, x, y, cf_for(i, theme), label="stroller")
        if cup:
            put(img, CUP, x + 12, y + 14, fam("item", theme))
        if pose == "back":
            put(img, STEAM_A, 333, 5, fam("item", theme), label="steam")
        strolling = i
    # work effects
    for (i, kind) in effects:
        x0, y0 = cell(i)
        mat, dx, dy = {"sweat": (FX_SWEAT, 31, 4), "bulb": (FX_BULB, 31, 0), "note": (FX_NOTE, 31, 0)}[kind]
        put(img, mat, x0 + dx, y0 + dy, fam("fx", theme), label=f"fx{i}")
    # micro bubbles over meeting
    for (i, kind, rise) in bubbles:
        for (pi, side, sx) in seats:
            if pi == i:
                by = (TOP_Y - 12 if side == "T" else BOT_Y - 12) - rise
                mat = MB_PUFF if kind == "PUFF" else micro_bubble(kind)
                put(img, mat, sx + 2, by, fam("puff" if kind == "PUFF" else "mb", theme), label=f"mb{i}")
    # cat
    if cat:
        m = {"sleepA": CAT_SLEEP_A, "sleepB": CAT_SLEEP_B, "stretch": CAT_STRETCH, "awake": CAT_AWAKE}[cat]
        put(img, m, 285, h - 32, fam("cat", theme), label="cat")

    # HTML layer placeholders (boxes): desk nameplates, speech bubbles, meeting sign, coffee pop
    d = ImageDraw.Draw(img, "RGBA")
    for i in range(n):
        x0, y0 = cell(i)
        d.rectangle([(x0 + 0) * S, (y0 + 33) * S, (x0 + 48) * S - 1, (y0 + 41) * S - 1], fill=hexa(pal["ol"]))
        st = states[i]
        if st != "IDLE" and i not in in_meeting:
            d.rectangle([(x0 + 2) * S, (y0 - 22) * S, (x0 + 62) * S - 1, (y0 - 4) * S - 1],
                        fill=hexa(pal["hi"]), outline=hexa(pal["ol"]), width=S)
            BOXES.append((f"speech{i}", x0 + 2, y0 - 22, x0 + 61, y0 - 4))
    # meeting sign (HTML nameplate) under the whiteboard
    d.rectangle([(410 - 40) * S, 25 * S, (410 + 40) * S - 1, 33 * S - 1],
                fill=hexa(pal["alert"] if meeting else pal["ol"]))
    BOXES.append(("meeting_sign", 370, 25, 449, 32))
    img.save(os.path.join(HERE, f"{name}.png"))
    return img, h


def overlaps(a, b):
    return not (a[3] < b[1] or b[3] < a[1] or a[4] < b[2] or b[4] < a[2])


def check_rules(h, tag):
    errs = []
    by = {b[0]: b for b in BOXES}
    for b in BOXES:
        lab = b[0]
        if lab.startswith(("seat", "mb", "standee", "host_chair", "table", "whiteboard")):
            if b[1] < MEET_X0 or b[3] > MEET_X1:
                errs.append(f"{lab} leaves meeting interior x: {b}")
        if lab.startswith("mb"):
            if b[2] < 34:
                errs.append(f"{lab} rises into wall: {b}")
            if overlaps(b, by["meeting_sign"]):
                errs.append(f"{lab} hits meeting sign")
        if lab.startswith("fx"):
            for o in BOXES:
                if o[0].startswith("speech") and overlaps(b, o):
                    errs.append(f"{lab} under speech bubble {o[0]}")
        if lab == "stroller":
            if overlaps(b, by["board"]):
                errs.append("stroller over board")
        if lab == "cat" and not overlaps(b, by["sofa"]):
            errs.append("cat not on sofa")
    for b in BOXES:
        if b[3] >= ROOM_W or b[4] >= h:
            errs.append(f"{b[0]} outside room {b}")
    print(f"[{tag}] room {ROOM_W}x{h}, boxes {len(BOXES)}, errors: {errs or 'none'}")
    return errs


def stroll_path_check(h):
    errs = []
    for i in range(7):
        sx, sy = idle_spot(i)
        legs = [((sx, sy), (sx, CORRIDOR_Y)), ((sx, CORRIDOR_Y), (COFFEE_SPOT[0], CORRIDOR_Y)),
                ((COFFEE_SPOT[0], CORRIDOR_Y), COFFEE_SPOT)]
        for (a, b) in legs:
            x0, x1 = sorted((a[0], b[0]))
            y0, y1 = sorted((a[1], b[1]))
            sweep = ("sweep", x0, y0, x1 + 15, y1 + 23)
            if overlaps(sweep, ("board", 258, 4, 321, 25)) and not (a == (COFFEE_SPOT[0], CORRIDOR_Y)):
                errs.append(f"idle{i} leg {a}->{b} sweeps board")
            if sweep[3] >= PART_X:
                errs.append(f"idle{i} leg crosses partition")
        dist = abs(sy - CORRIDOR_Y) + abs(COFFEE_SPOT[0] - sx) + (CORRIDOR_Y - COFFEE_SPOT[1])
        print(f"  stroll idle{i} from {sx},{sy}: {dist}ap one way = {dist / 16:.1f}s at 16ap/s")
    print(f"[stroll] errors: {errs or 'none'}")


if __name__ == "__main__":
    ST = ["RUNNING", "IDLE", "RUNNING", "IDLE", "IDLE", "IDLE", "RUNNING"]
    meet = [6, 0, 1, 3, 5]  # host = manager(6), attendees planner, designer, backend, reviewer
    for th in ("light", "dark"):
        _, h = scene(th, meet, ST, strolling=(4, "back", 328, 18, False),
                     effects=[(2, "sweat")],
                     bubbles=[(6, "BULB", 0), (1, "DOTS", 4), (3, "QUESTION", 2)],
                     cat="sleepA", sky_phase=14, name=f"p3e_meeting_{th}")
        check_rules(h, f"meeting {th}")
        _, h = scene(th, None, ["RUNNING", "IDLE", "RUNNING", "WAITING_APPROVAL", "IDLE", "IDLE", "IDLE"],
                     strolling=(4, "frontA", 318, 26, True), effects=[(0, "bulb"), (2, "note")],
                     cat="stretch" if th == "light" else "awake", sway=True, sky_phase=22,
                     name=f"p3e_quiet_{th}")
        check_rules(h, f"quiet {th}")
    stroll_path_check(208)
    # max-seat check: 8 seated + 3 standees
    _, h = scene("light", [6, 0, 1, 2, 3, 4, 5], ["IDLE"] * 7, name="p3e_meeting_full_light", extras=(0, 1, 2),
                 bubbles=[(0, "CHART", 6), (4, "STAR", 0), (2, "PUFF", 8)])
    check_rules(h, "full")


def sprite_sheet(theme, fname, names=None, scale=8, cols=6):
    items = [a for a in P.ASSETS if names is None or a[0] in names]
    cellw = max(len(m[0]) for _, m, _, _ in items) if len(items) <= cols else 0
    cw, ch = 0, 0
    tiles = []
    for name, mat, family, _ in items:
        if family == "char":
            if name.startswith("ACC_BACK"):
                mat = compose_back("PLANNER", AVATAR_BACK)
            colorfn = lambda c: char_color(c, theme, "OPS", "skinB", "hair0")
        elif name.startswith("MB_") and name not in ("MB_FRAME", "MB_PUFF"):
            mat = micro_bubble(name[3:])
            colorfn = fam("mb", theme)
        elif name == "MB_FRAME":
            colorfn = fam("mb", theme)
        else:
            colorfn = fam(family, theme)
        tiles.append((name, mat, colorfn))
    pad = 6
    tw = max(len(m[0]) for _, m, _ in tiles if len(m[0]) <= 48) * scale + pad * 2
    th = max(len(m) for _, m, _ in tiles) * scale + pad * 2 + 14
    wide = [t for t in tiles if len(t[1][0]) > 48]
    narrow = [t for t in tiles if len(t[1][0]) <= 48]
    rows = math.ceil(len(narrow) / cols)
    W = max(cols * tw, max([len(t[1][0]) * scale + pad * 2 for t in wide] or [0]))
    H = rows * th + sum(len(t[1]) * scale + pad * 2 + 14 for t in wide)
    bg = (232, 226, 214, 255) if theme == "light" else (40, 36, 52, 255)
    img = Image.new("RGBA", (W, H), bg)
    d = ImageDraw.Draw(img)
    fg = (40, 30, 50) if theme == "light" else (230, 225, 210)
    for n, (name, mat, colorfn) in enumerate(narrow):
        ox, oy = (n % cols) * tw, (n // cols) * th
        d.text((ox + pad, oy + 2), name, fill=fg)
        for y, row in enumerate(mat):
            for x, c in enumerate(row):
                if c in ". ":
                    continue
                d.rectangle([ox + pad + x * scale, oy + 14 + pad + y * scale,
                             ox + pad + (x + 1) * scale - 1, oy + 14 + pad + (y + 1) * scale - 1], fill=hexa(colorfn(c)))
    oy = rows * th
    for name, mat, colorfn in wide:
        d.text((pad, oy + 2), name, fill=fg)
        for y, row in enumerate(mat):
            for x, c in enumerate(row):
                if c in ". ":
                    continue
                d.rectangle([pad + x * scale, oy + 14 + pad + y * scale,
                             pad + (x + 1) * scale - 1, oy + 14 + pad + (y + 1) * scale - 1], fill=hexa(colorfn(c)))
        oy += len(mat) * scale + pad * 2 + 14
    img.save(os.path.join(HERE, fname))


def crop(src, box, fname, factor=1):
    im = Image.open(os.path.join(HERE, src))
    x0, y0, x1, y1 = [v * S for v in box]
    c = im.crop((x0, y0, x1, y1))
    if factor != 1:
        c = c.resize((c.width * factor, c.height * factor), Image.NEAREST)
    c.save(os.path.join(HERE, fname))


if __name__ == "__main__":
    sprite_sheet("light", "p3e_sprites_light.png")
    sprite_sheet("dark", "p3e_sprites_dark.png")
    crop("p3e_meeting_light.png", (340, 0, 464, 208), "p3e_meeting_room_light_x2.png", 2)
    crop("p3e_meeting_dark.png", (340, 0, 464, 208), "p3e_meeting_room_dark_x2.png", 2)
    crop("p3e_meeting_full_light.png", (340, 0, 464, 208), "p3e_meeting_room_full_light_x2.png", 2)
    print("sheets ok")
