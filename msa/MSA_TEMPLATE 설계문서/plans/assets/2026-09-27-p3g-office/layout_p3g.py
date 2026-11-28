# -*- coding: utf-8 -*-
"""P3g layout preview + walk-grid / path / scene checks. Run from this folder: python layout_p3g.py"""
import heapq
import math
import os
import sys

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "2026-09-27-p3e-office"))
from sprites_p3g import *  # noqa: E402,F401,F403
import sprites_p3g as G  # noqa: E402
import layout_p3e as L  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))  # re-set: star import overwrote it

S = 4
SS = 6  # scene preview scale = real CSS px per scene px at k=2
ROOM_W = 464
COLS = ROOM_W // 16          # 29
ROLES = ["PLANNER", "DESIGNER", "FRONTEND", "BACKEND", "OPS", "REVIEWER", "PLANNER",
         "DESIGNER", "FRONTEND", "BACKEND", "OPS", "REVIEWER"]
SKINS = ["skinA", "skinB", "skinA", "skinC", "skinB", "skinA", "skinC", "skinB", "skinA", "skinC", "skinB", "skinA"]
HAIRS = ["hair1", "hair0", "hair2", "hair3", "hair0", "hair1", "hair2", "hair3", "hair0", "hair1", "hair2", "hair3"]
DOORMAT_X = 112
SPAWN_TX = 7

try:
    FONT = ImageFont.truetype("C:/Windows/Fonts/malgun.ttf", 22)
    FONT_S = ImageFont.truetype("C:/Windows/Fonts/malgun.ttf", 16)
except OSError:
    FONT = FONT_S = ImageFont.load_default()


# ---------------------------------------------------------------- walk grid (spec §2.2 — the contract)
def obstacles(n, h):
    """floor footprints (x, y, w, h) in art px. Desks exist for every persona (inactive too)."""
    obs = []
    for i in range(n):
        x0, y0 = L.cell(i)
        obs.append(("desk", x0 + 4, y0 + 16, 40, 16))
        obs.append(("chair", x0 + 17, y0 + 6, 14, 12))
    obs += [("plant", 4, h - 32, 12, 18), ("plant", 242, 156, 12, 18), ("plant", 448, h - 22, 12, 18),
            ("sofa", 280, h - 28, 48, 18),
            ("table", 360, 98, 100, 26), ("host_chair", 403, 82, 14, 14)]
    for sx in (362, 382, 422, 442):
        obs.append(("far_chair", sx + 1, 90, 14, 12))
    for sx in (378, 402, 426):
        obs.append(("near_chair", sx + 1, 124, 14, 7))
    gap0, gap1 = h - 58, h - 26
    obs.append(("partition", 352, 32, 4, gap0 - 32))
    obs.append(("partition", 352, gap1, 4, h - gap1))
    return obs


def foot_box(tx, ty):
    return (16 * tx + 2, 16 * ty + 8, 16 * tx + 13, 16 * ty + 15)


def hit(box, o):
    _, x, y, w, hh = o
    return not (box[2] < x or x + w - 1 < box[0] or box[3] < y or y + hh - 1 < box[1])


def walk_grid(n, h):
    rows = h // 16
    obs = obstacles(n, h)
    g = [[True] * COLS for _ in range(rows)]
    for ty in range(rows):
        for tx in range(COLS):
            if ty < 2 or any(hit(foot_box(tx, ty), o) for o in obs):
                g[ty][tx] = False
    return g


def avatar_xy(tx, ty):
    """user sprite top-left for a tile — feet (row 23) land on the tile's bottom row"""
    return 16 * tx, 16 * ty - 8


def reachable(g, start):
    rows, cols = len(g), len(g[0])
    seen = {start}
    stack = [start]
    while stack:
        x, y = stack.pop()
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nx, ny = x + dx, y + dy
            if 0 <= nx < cols and 0 <= ny < rows and g[ny][nx] and (nx, ny) not in seen:
                seen.add((nx, ny))
                stack.append((nx, ny))
    return seen


def astar(g, start, goal, soft=frozenset()):
    """4-neighbour A*; cost 1/tile, +4 on soft tiles (standing bots), +0.01 per turn (straighter paths)"""
    rows, cols = len(g), len(g[0])
    openq = [(0, 0, start, None)]
    best = {(start, None): 0}
    came = {}
    while openq:
        f, cost, cur, d = heapq.heappop(openq)
        if cur == goal:
            path = [cur]
            key = (cur, d)
            while key in came:
                key = came[key]
                path.append(key[0])
            return path[::-1]
        for nd in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nx, ny = cur[0] + nd[0], cur[1] + nd[1]
            if not (0 <= nx < cols and 0 <= ny < rows and g[ny][nx]):
                continue
            c = cost + 1 + (4 if (nx, ny) in soft else 0) + (0.01 if d and d != nd else 0)
            key = ((nx, ny), nd)
            if c < best.get(key, 1e9):
                best[key] = c
                came[key] = (cur, d)
                hgt = abs(goal[0] - nx) + abs(goal[1] - ny)
                heapq.heappush(openq, (c + hgt, c, (nx, ny), nd))
    return None


def nearest_reachable(g, reach, tile):
    """click on a blocked / unreachable tile -> nearest reachable tile (Manhattan, then smaller y, then x)"""
    return min(reach, key=lambda t: (abs(t[0] - tile[0]) + abs(t[1] - tile[1]), t[1], t[0]))


def door_rows(h):
    gap0, gap1 = h - 58, h - 26
    return [ty for ty in range(h // 16) if gap0 <= 16 * ty + 8 and 16 * ty + 15 < gap1]


# ---------------------------------------------------------------- personas / positions
def persona_pos(i, st, meeting):
    """(kind, sprite x, sprite y) — mirrors P3a/P3e rules"""
    x0, y0 = L.cell(i)
    if meeting and i in meeting:
        return ("meeting", None, None)
    if st in ("RUNNING", "WAITING_APPROVAL", "BLOCKED"):
        return ("desk", x0 + 16, y0)
    if st == "QUEUED":
        return ("stand", x0 + 44, y0 + 10)
    if st == "IDLE":
        sx, sy = L.idle_spot(i)
        return ("stand", sx, sy)
    return ("none", None, None)


def standing_feet(states, meeting):
    feet = {}
    for i, st in enumerate(states):
        k, x, y = persona_pos(i, st, meeting)
        if k == "stand":
            feet[i] = ((x + 8) // 16, (y + 22) // 16)
    return feet


def talk_spot(i, states, meeting, g, reach, h):
    """(tile, facing) where the user stops to talk to persona i — spec §2.4"""
    k, x, y = persona_pos(i, states[i], meeting)
    if k == "desk":
        x0, y0 = L.cell(i)
        return ((4 * (i % 4) + 3, (y0 + 8) // 16), "left")
    if k == "meeting":
        return ((21, max(door_rows(h))), "right")
    if k == "stand":
        feet = standing_feet(states, meeting)
        fx, fy = feet[i]
        others = {v for j, v in feet.items() if j != i}
        for (dx, dy, face) in ((0, 1, "up"), (1, 0, "left"), (-1, 0, "right"), (0, -1, "down")):
            t = (fx + dx, fy + dy)
            if 0 <= t[1] < len(g) and 0 <= t[0] < COLS and g[t[1]][t[0]] and t in reach and t not in others:
                return (t, face)
    return (None, None)


# ---------------------------------------------------------------- room render
BOXES = L.BOXES


def cf_for(i, theme):
    return lambda c, r=ROLES[i], sk=SKINS[i], hr=HAIRS[i]: char_color(c, theme, r, sk, hr)


CUR = [S]


def put(img, mat, x, y, colorfn, label=None, scale=None):
    blit(img, mat, x, y, colorfn, scale or CUR[0])
    if label:
        BOXES.append((label, x, y, x + len(mat[0]) - 1, y + len(mat) - 1))


def room(theme, states, meeting=None, user=None, pin=None, path=None, talk=None, overlay=False,
         name="x", pin_frame="A", show_label=True):
    BOXES.clear()
    n = len(states)
    h = L.room_h(n)
    img = Image.new("RGBA", (ROOM_W * S, h * S), (0, 0, 0, 0))
    pal = L.background(img, theme, h, bool(meeting), 0)
    put(img, DOORMAT, DOORMAT_X, h - 14, famg("mat", theme), label="doormat")
    L.window(img, 112, 6, theme, 14)
    L.window(img, 176, 6, theme, 21)
    put(img, BOARD, 258, 4, L.fam("board", theme), label="board")
    put(img, COFFEE, 328, 12, L.fam("coffee", theme), label="coffee")
    put(img, WHITEBOARD_ACTIVE if meeting else WHITEBOARD_IDLE, 386, 3, L.fam("wb", theme))
    put(img, MEETING_LAMP_ON if meeting else MEETING_LAMP_OFF, 362, 9, L.fam("lamp", theme))
    put(img, PLANT, 242, 156, L.fam("plant", theme))
    put(img, PLANT, 4, h - 32, L.fam("plant", theme))
    put(img, PLANT, 448, h - 22, L.fam("plant", theme))
    put(img, SOFA, 280, h - 28, L.fam("furn", theme), label="sofa")
    L.partition(img, theme, h)
    put(img, CAT_SLEEP_A, 285, h - 32, L.fam("cat", theme))
    in_meet = set(meeting or [])
    for i, st in enumerate(states):
        x0, y0 = L.cell(i)
        put(img, CHAIR, x0 + 17, y0 + 6, L.fam("furn", theme))
        k, ax, ay = persona_pos(i, st, meeting)
        if k == "desk":
            put(img, compose_avatar(ROLES[i], AVATAR_SEAT_SLUMP if st == "BLOCKED" else AVATAR_SEAT), ax, ay, cf_for(i, theme))
        put(img, DESK, x0 + 4, y0 + 16, L.fam("furn", theme), label=f"desk{i}")
        put(img, monitor_on(0) if (k == "desk" and st == "RUNNING") else MONITOR_OFF, x0 + 5, y0 + 6, L.fam("furn", theme))
        if i in in_meet:
            put(img, POSTIT, x0 + 8, y0 + 8, L.fam("note", theme))
        if k == "desk" and st == "RUNNING":
            put(img, HAND, x0 + 19, y0 + 16, cf_for(i, theme))
            put(img, HAND, x0 + 27, y0 + 17, cf_for(i, theme))
    seats = L.meeting_seats(meeting) if meeting else []
    for kk, sx in enumerate(L.TOP_SLOTS):
        put(img, CHAIR_HOST if kk == 2 else CHAIR, sx + 1, 82 if kk == 2 else 90, L.fam("furn2" if kk == 2 else "furn", theme))
    for (i, side, sx) in seats:
        if side == "T":
            put(img, compose_avatar(ROLES[i], AVATAR_SEAT), sx, 84, cf_for(i, theme))
    put(img, MEETING_TABLE, 360, 98, L.fam("furn2", theme))
    for (i, side, sx) in seats:
        if side == "B":
            put(img, compose_back(ROLES[i], AVATAR_BACK[:16]), sx, 112, cf_for(i, theme))
    for sx in L.BOT_SLOTS:
        put(img, CHAIR_BACK, sx + 1, 124, L.fam("furn2", theme))
    # destination pin (floor level, under standing sprites)
    if pin:
        px, py = 16 * pin[0] + 4, 16 * pin[1] + 6
        put(img, PIN_A if pin_frame == "A" else PIN_B, px, py, famg("pin", theme), label="pin")
    if path:
        d = ImageDraw.Draw(img, "RGBA")
        for (tx, ty) in path[1:-1]:
            cx, cy = (16 * tx + 8) * S, (16 * ty + 12) * S
            d.rectangle([cx - S, cy - S, cx + S - 1, cy + S - 1], fill=(43, 34, 51, 150))
    # standing sprites sorted by feet y (idle / queued bots + the user)
    stand = []
    for i, st in enumerate(states):
        k, ax, ay = persona_pos(i, st, meeting)
        if k == "stand":
            stand.append((ay + 22, "bot", i, ax, ay))
    if user:
        (tx, ty), facing, frame = user
        ux, uy = avatar_xy(tx, ty)
        stand.append((uy + 23, "user", facing, frame, (ux, uy)))
    for item in sorted(stand, key=lambda t: t[0]):
        if item[1] == "bot":
            _, _, i, ax, ay = item
            put(img, compose_avatar(ROLES[i], AVATAR_STAND), ax, ay, cf_for(i, theme), label=f"stand{i}")
        else:
            _, _, facing, frame, (ux, uy) = item
            mat = USER_STAND[facing] if frame == "stand" else USER_WALK[facing][0 if frame == "A" else 1]
            put(img, mat, ux, uy, user_color(theme), label="user")
            if facing == "down" and frame == "stand":
                put(img, CUP, ux + 12, uy + 14, L.fam("item", theme))   # the human's mug
    # talk mark over the target bot
    if talk is not None:
        k, ax, ay = persona_pos(talk, states[talk], meeting)
        if k == "desk":
            put(img, TALK_MARK, ax + 3, ay - 8, L.fam("mb", theme), label="talkmark")
        elif k == "stand":
            put(img, TALK_MARK, ax + 3, ay - 7, L.fam("mb", theme), label="talkmark")
    # HTML placeholders: nameplates, P3a bubbles (hidden for the talk target), meeting sign, user label
    d = ImageDraw.Draw(img, "RGBA")
    for i, st in enumerate(states):
        x0, y0 = L.cell(i)
        d.rectangle([x0 * S, (y0 + 33) * S, (x0 + 48) * S - 1, (y0 + 41) * S - 1], fill=hexa(pal["ol"]))
        k, _, _ = persona_pos(i, st, meeting)
        if st != "IDLE" and i not in in_meet and i != talk and k in ("desk", "stand"):
            d.rectangle([(x0 + 2) * S, (y0 - 22) * S, (x0 + 62) * S - 1, (y0 - 4) * S - 1],
                        fill=hexa(pal["hi"]), outline=hexa(pal["ol"]), width=S)
            BOXES.append((f"speech{i}", x0 + 2, y0 - 22, x0 + 61, y0 - 4))
    d.rectangle([370 * S, 25 * S, 450 * S - 1, 33 * S - 1], fill=hexa(pal["alert"] if meeting else pal["ol"]))
    if user and show_label:
        (tx, ty), _, _ = user
        ux, uy = avatar_xy(tx, ty)
        lx0, ly0, lx1, ly1 = ux + 2, uy - 9, ux + 13, uy - 1     # "나" tag above the head (HTML)
        d.rectangle([lx0 * S, ly0 * S, (lx1 + 1) * S - 1, (ly1 + 1) * S - 1],
                    fill=hexa(pal["hi"]), outline=hexa(pal["ol"]), width=S // 2)
        d.text(((lx0 + 2) * S, (ly0 - 1) * S), "나", fill=hexa(pal["ol"]), font=FONT_S)
        BOXES.append(("user_label", lx0, ly0, lx1, ly1))
    if overlay:
        g = walk_grid(n, h)
        spawn = (SPAWN_TX, h // 16 - 1)
        reach = reachable(g, spawn)
        for ty in range(h // 16):
            for tx in range(COLS):
                x, y = 16 * tx * S, 16 * ty * S
                if not g[ty][tx]:
                    d.rectangle([x, y, x + 16 * S - 1, y + 16 * S - 1], fill=(224, 69, 58, 70))
                elif (tx, ty) not in reach:
                    d.rectangle([x, y, x + 16 * S - 1, y + 16 * S - 1], fill=(120, 120, 120, 90))
                d.rectangle([x, y, x + 16 * S - 1, y + 16 * S - 1], outline=(43, 34, 51, 60))
        for i in range(n):
            t, face = talk_spot(i, states, meeting, g, reach, h)
            if t:
                x, y = 16 * t[0] * S, 16 * t[1] * S
                d.rectangle([x + 2, y + 2, x + 16 * S - 3, y + 16 * S - 3], outline=(46, 160, 67, 255), width=S)
                d.text((x + 6, y + 4), f"{i}{ {'left': '←', 'right': '→', 'up': '↑', 'down': '↓'}[face]}", fill=(20, 90, 30), font=FONT_S)
        for ty in door_rows(h):
            x, y = 22 * 16 * S, 16 * ty * S
            d.rectangle([x + 2, y + 2, x + 16 * S - 3, y + 16 * S - 3], outline=(60, 110, 220, 255), width=S)
        x, y = spawn[0] * 16 * S, spawn[1] * 16 * S
        d.rectangle([x + 2, y + 2, x + 16 * S - 3, y + 16 * S - 3], outline=(224, 169, 30, 255), width=S)
    img.save(os.path.join(HERE, f"{name}.png"))
    return img, h


# ---------------------------------------------------------------- checks
def check_grid(n, states, meeting=None, tag=""):
    h = L.room_h(n)
    g = walk_grid(n, h)
    spawn = (SPAWN_TX, h // 16 - 1)
    errs = []
    if not g[spawn[1]][spawn[0]]:
        errs.append("spawn blocked")
    reach = reachable(g, spawn)
    if not door_rows(h):
        errs.append("no door row in partition")
    elif not any((22, r) in reach for r in door_rows(h)):
        errs.append("meeting door unreachable")
    feet = standing_feet(states, meeting)
    lens = []
    for i in range(n):
        if states[i] == "INACTIVE":
            continue
        t, face = talk_spot(i, states, meeting, g, reach, h)
        if t is None:
            errs.append(f"persona {i}: no talk spot")
            continue
        if t not in reach:
            errs.append(f"persona {i}: talk spot {t} unreachable")
        if t in feet.values():
            errs.append(f"persona {i}: talk spot on a bot's feet")
        ux, uy = avatar_xy(*t)
        if uy - 9 < 0 or uy + 23 >= h:
            errs.append(f"persona {i}: user sprite/label leaves room at {t}")
        p = astar(g, spawn, t, frozenset(feet.values()))
        if not p:
            errs.append(f"persona {i}: no path")
        else:
            lens.append(len(p) - 1)
    # every reachable tile: user sprite + label inside the room
    for (tx, ty) in reach:
        ux, uy = avatar_xy(tx, ty)
        if uy - 9 < 0 or uy + 23 >= h:
            errs.append(f"tile {(tx, ty)} puts user outside room")
    walk = sum(1 for row in g for c in row if c)
    print(f"[grid {tag}] n={n} room {ROOM_W}x{h} tiles {COLS}x{h // 16} walkable {walk} reachable {len(reach)} "
          f"door rows {door_rows(h)} path len min/max {min(lens) if lens else '-'}/{max(lens) if lens else '-'} "
          f"errors: {errs or 'none'}")
    return errs


def dump_grid(n):
    h = L.room_h(n)
    g = walk_grid(n, h)
    spawn = (SPAWN_TX, h // 16 - 1)
    reach = reachable(g, spawn)
    lines = []
    for ty in range(h // 16):
        row = ""
        for tx in range(COLS):
            if (tx, ty) == spawn:
                row += "@"
            elif not g[ty][tx]:
                row += "#"
            elif (tx, ty) not in reach:
                row += "x"
            elif tx == 22:
                row += "D"
            else:
                row += "."
        lines.append(f"{ty:2d} {row}")
    return "   " + "".join(str(c % 10) for c in range(COLS)) + "\n" + "\n".join(lines)


# ---------------------------------------------------------------- dialog scene (scene px = 2 room ap)
SW, SH = 156, 70
SCENE = {  # (x, y, w, h) in scene px — the contract in spec §4.2 (1 scene px = 3 room ap at k=2)
    "wall": (0, 0, 156, 20), "window": (54, 1, 32, 16), "clock": (30, 8, 10, 10),
    "plant": (6, 12, 12, 18), "rug": (18, 44, 116, 26),
    "bot_chair": (65, 28, 14, 12), "bot": (64, 22, 16, 16), "table": (44, 38, 56, 18),
    "laptop": (84, 31, 14, 11), "mug": (54, 37, 5, 5), "user_bust": (22, 32, 30, 26),
    "think": (78, 11, 14, 11), "sweat": (81, 23, 4, 5),
    # HTML
    "header": (2, 1, 48, 6), "tools": (118, 1, 36, 6), "menu": (108, 8, 45, 40),
    "form": (3, 8, 60, 40), "dialog": (3, 50, 150, 18), "nametag": (8, 45, 30, 6),
}


def scene(theme, role_i=3, face="NORMAL", laptop="on", with_menu=True, with_form=False, name="x"):
    BOXES.clear()
    CUR[0] = SS
    L.S = SS
    img = Image.new("RGBA", (SW * SS, SH * SS), (0, 0, 0, 0))
    pal = PAL_ENV[theme]
    d = ImageDraw.Draw(img, "RGBA")
    for tx in range(0, SW, 16):
        put(img, WALL, tx, -12, L.fam("wall", theme))
    for ty in range(20, SH, 16):
        for tx in range(0, SW, 16):
            put(img, FLOOR_A if ((tx + ty) // 16) % 2 == 0 else FLOOR_B, tx, ty, L.fam("floor", theme))
    rx, ry, rw, rh = SCENE["rug"]
    d.rectangle([rx * SS, ry * SS, (rx + rw) * SS - 1, (ry + rh) * SS - 1], fill=hexa(pal["ol"]))
    d.rectangle([(rx + 1) * SS, (ry + 1) * SS, (rx + rw - 1) * SS - 1, (ry + rh - 1) * SS - 1], fill=hexa(pal["rug"]))
    d.rectangle([(rx + 3) * SS, (ry + 3) * SS, (rx + rw - 3) * SS - 1, (ry + rh - 3) * SS - 1], outline=hexa(pal["rug2"]), width=S)
    L.window(img, *SCENE["window"][:2], theme, 14)
    put(img, WALL_CLOCK, *SCENE["clock"][:2], famg("clock", theme))
    put(img, PLANT, *SCENE["plant"][:2], L.fam("plant", theme))
    put(img, CHAIR, *SCENE["bot_chair"][:2], L.fam("furn", theme))
    role = ROLES[role_i]
    base = FACE[face]
    layer = pad_layer(ACC[role], 16, 16)
    bot = ["".join(l if l != "." else b for b, l in zip(br, lr)) for br, lr in zip(base, layer)]
    put(img, bot, *SCENE["bot"][:2], cf_for(role_i, theme), label="bot")
    put(img, TABLE_SMALL, *SCENE["table"][:2], L.fam("furn2", theme))
    tx_, ty_ = SCENE["table"][:2]
    BOXES.append(("table_top", tx_, ty_, tx_ + 55, ty_ + 8))   # the top must stay visible; apron/legs may sit under the dialog box
    put(img, {"on": LAPTOP_ON_A, "off": LAPTOP_OFF}[laptop], *SCENE["laptop"][:2], famg("laptop", theme), label="laptop")
    put(img, CUP, *SCENE["mug"][:2], L.fam("item", theme), label="mug")
    put(img, USER_BACK_BUST, *SCENE["user_bust"][:2], user_color(theme), label="user_bust")
    if face == "THINKING":
        put(img, micro_bubble("DOTS"), *SCENE["think"][:2], L.fam("mb", theme), label="think")
    if face == "TROUBLED":
        put(img, FX_SWEAT, *SCENE["sweat"][:2], L.fam("fx", theme), label="sweat")

    def box(key, fill, outline, text=None, label=True):
        x, y, w, hh = SCENE[key]
        d.rectangle([x * SS, y * SS, (x + w) * SS - 1, (y + hh) * SS - 1], fill=fill, outline=outline, width=SS // 2)
        if text:
            for k, line in enumerate(text.split("\n")):
                d.text(((x + 2) * SS, (y + 1) * SS + k * 28), line, fill=hexa(pal["ol"]), font=FONT)
        if label:
            BOXES.append((key, x, y, x + w - 1, y + hh - 1))

    bub = hexa(pal["bubble"])
    ol = hexa(pal["ol"])
    box("dialog", bub, ol, "지금은 ALM-123 결제 API 수정하고 있어요.\n14분 전부터 했고, 방금 코멘트를 남겼어요. ▼")
    box("nametag", hexa(pal["ol"]), ol)
    nx, ny, _, _ = SCENE["nametag"]
    d.text(((nx + 2) * SS, (ny) * SS - 2), "백엔드봇", fill=hexa(pal["hi"]), font=FONT)
    box("header", (255, 255, 255, 200), None, None)
    d.text((3 * SS, 1 * SS), "[⌨ 작업 중] Lozenge", fill=(40, 40, 60), font=FONT_S)
    box("tools", (255, 255, 255, 200), None, None)
    d.text((119 * SS, 1 * SS), "기록·오피스·닫기", fill=(40, 40, 60), font=FONT_S)
    if with_menu:
        box("menu", bub, ol, "▶ 지금 뭐 해?\n   지시하기\n   이 이슈 맡아줘\n   그냥 얘기하자\n   잘 가")
    if with_form:
        box("form", (255, 255, 255, 235), (120, 120, 140, 255),
            "[DS TextField] 이슈 검색\nALM-12 결제 모듈…\nALM-30 온보딩…\n[맡기기] [취소]")
    img.save(os.path.join(HERE, f"{name}.png"))
    CUR[0] = S
    L.S = S
    return img


def check_scene(tag):
    by = {b[0]: b for b in BOXES}
    errs = []
    L.BOXES[:] = BOXES
    for a in ("bot", "laptop", "think", "sweat", "table_top", "mug"):
        if a in by:
            for htmlbox in ("dialog", "menu", "header", "tools", "nametag"):
                if htmlbox in by and L.overlaps(by[a], by[htmlbox]):
                    errs.append(f"{a} under {htmlbox}")
    if "form" in by and "bot" in by and L.overlaps(by["bot"], by["form"]):
        errs.append("form covers bot face")
    for b in BOXES:
        if b[1] < 0 or b[2] < 0 or b[3] >= SW or b[4] >= SH:
            errs.append(f"{b[0]} outside scene {b}")
    print(f"[scene {tag}] errors: {errs or 'none'}")
    return errs


# ---------------------------------------------------------------- sheets
def sheet(theme, fname, scale=8, cols=6):
    items = []
    for name, mat, fam, _ in G.ASSETS:
        if fam == "user":
            cf = user_color(theme)
        elif fam == "char":
            cf = lambda c: char_color(c, theme, "BACKEND", "skinB", "hair0")
            mat = ["".join(l if l != "." else b for b, l in zip(br, lr))
                   for br, lr in zip(mat, pad_layer(ACC["BACKEND"], 16, 16))]
        else:
            cf = famg(fam, theme) if fam in G.FAMILIES_G else L.fam(fam, theme)
        items.append((name, mat, cf))
    pad = 8
    tw = max(len(m[0]) for _, m, _ in items if len(m[0]) <= 32) * scale + pad * 2
    th = max(len(m) for _, m, _ in items if len(m[0]) <= 32) * scale + pad * 2 + 18
    narrow = [t for t in items if len(t[1][0]) <= 32]
    wide = [t for t in items if len(t[1][0]) > 32]
    rows = math.ceil(len(narrow) / cols)
    W = max(cols * tw, max(len(t[1][0]) * scale + pad * 2 for t in wide))
    H = rows * th + sum(len(t[1]) * scale + pad * 2 + 18 for t in wide)
    bg = (232, 226, 214, 255) if theme == "light" else (40, 36, 52, 255)
    fg = (40, 30, 50) if theme == "light" else (230, 225, 210)
    img = Image.new("RGBA", (W, H), bg)
    d = ImageDraw.Draw(img)
    for n, (name, mat, cf) in enumerate(narrow):
        ox, oy = (n % cols) * tw, (n // cols) * th
        d.text((ox + pad, oy + 2), name, fill=fg)
        blit(img, mat, 0, 0, cf, 1) if False else None
        for y, row in enumerate(mat):
            for x, c in enumerate(row):
                if c not in ". ":
                    d.rectangle([ox + pad + x * scale, oy + 18 + pad + y * scale,
                                 ox + pad + (x + 1) * scale - 1, oy + 18 + pad + (y + 1) * scale - 1], fill=hexa(cf(c)))
    oy = rows * th
    for name, mat, cf in wide:
        d.text((pad, oy + 2), name, fill=fg)
        for y, row in enumerate(mat):
            for x, c in enumerate(row):
                if c not in ". ":
                    d.rectangle([pad + x * scale, oy + 18 + pad + y * scale,
                                 pad + (x + 1) * scale - 1, oy + 18 + pad + (y + 1) * scale - 1], fill=hexa(cf(c)))
        oy += len(mat) * scale + pad * 2 + 18
    img.save(os.path.join(HERE, fname))


def faces_sheet(theme, fname, scale=8):
    roles = ["PLANNER", "DESIGNER", "FRONTEND", "BACKEND", "OPS", "REVIEWER"]
    kinds = ["NORMAL", "THINKING", "HAPPY", "TROUBLED", "BLINK"]
    cw, ch = 16 * scale + 16, 16 * scale + 28
    bg = (232, 226, 214, 255) if theme == "light" else (40, 36, 52, 255)
    fg = (40, 30, 50) if theme == "light" else (230, 225, 210)
    img = Image.new("RGBA", (cw * len(kinds) + 90, ch * len(roles) + 24), bg)
    d = ImageDraw.Draw(img)
    for c, k in enumerate(kinds):
        d.text((90 + c * cw + 4, 4), k, fill=fg)
    for r, role in enumerate(roles):
        d.text((4, 24 + r * ch + 60), role, fill=fg)
        for c, k in enumerate(kinds):
            mat = ["".join(l if l != "." else b for b, l in zip(br, lr))
                   for br, lr in zip(FACE[k], pad_layer(ACC[role], 16, 16))]
            cf = lambda ch_, rr=role, i=r: char_color(ch_, theme, rr, SKINS[i], HAIRS[i])
            for y, row in enumerate(mat):
                for x, cc in enumerate(row):
                    if cc not in ". ":
                        ox, oy = 90 + c * cw + 8 + x * scale, 24 + r * ch + 8 + y * scale
                        d.rectangle([ox, oy, ox + scale - 1, oy + scale - 1], fill=hexa(cf(cc)))
    img.save(os.path.join(HERE, fname))


def walk_sheet(theme, fname, scale=8):
    dirs = ["down", "up", "left", "right"]
    cw, ch = 16 * scale + 16, 24 * scale + 28
    bg = (232, 226, 214, 255) if theme == "light" else (40, 36, 52, 255)
    fg = (40, 30, 50) if theme == "light" else (230, 225, 210)
    img = Image.new("RGBA", (cw * 3 + 70, ch * 4 + 24), bg)
    d = ImageDraw.Draw(img)
    for c, k in enumerate(["stand", "walk A", "walk B"]):
        d.text((70 + c * cw + 4, 4), k, fill=fg)
    cf = user_color(theme)
    for r, dd in enumerate(dirs):
        d.text((4, 24 + r * ch + 90), dd, fill=fg)
        for c, mat in enumerate([USER_STAND[dd], USER_WALK[dd][0], USER_WALK[dd][1]]):
            for y, row in enumerate(mat):
                for x, cc in enumerate(row):
                    if cc not in ". ":
                        ox, oy = 70 + c * cw + 8 + x * scale, 24 + r * ch + 8 + y * scale
                        d.rectangle([ox, oy, ox + scale - 1, oy + scale - 1], fill=hexa(cf(cc)))
    img.save(os.path.join(HERE, fname))


def transition_strip(theme, room_png, scene_png, fname):
    """dot blinds wipe: 8 bands, even bands from the left, odd from the right, steps(8) — 4 sample frames"""
    a = Image.open(os.path.join(HERE, room_png)).convert("RGBA")
    b = Image.open(os.path.join(HERE, scene_png)).convert("RGBA")
    W, H = a.size
    b = b.resize((W, int(b.height * W / b.width)), Image.NEAREST)
    canvas_b = Image.new("RGBA", (W, H), hexa(PAL_ENV[theme]["ol"]))
    canvas_b.paste(b, (0, H - b.height))
    void = hexa({"light": "#8A9BA8", "dark": "#0E0B14"}[theme])
    frames = []
    for step, src in ((3, a), (8, a), (5, canvas_b), (0, canvas_b)):
        f = src.copy()
        d = ImageDraw.Draw(f)
        bh = H / 8
        cover = W * step / 8
        for k in range(8):
            y0, y1 = int(k * bh), int((k + 1) * bh) - 1
            if k % 2 == 0:
                d.rectangle([0, y0, int(cover) - 1, y1], fill=void) if cover else None
            else:
                d.rectangle([W - int(cover), y0, W - 1, y1], fill=void) if cover else None
        frames.append(f.resize((W // 3, H // 3), Image.NEAREST))
    out = Image.new("RGBA", (sum(f.width for f in frames) + 30, frames[0].height), (255, 255, 255, 0))
    x = 0
    for f in frames:
        out.paste(f, (x, 0))
        x += f.width + 10
    out.save(os.path.join(HERE, fname))


if __name__ == "__main__":
    ALL = []
    # grids: typical 7 (6 roles + manager), minimum 6, 8, 12
    ST7 = ["RUNNING", "IDLE", "RUNNING", "IDLE", "QUEUED", "IDLE", "WAITING_APPROVAL"]
    ALL += check_grid(7, ST7, tag="7 mixed")
    ALL += check_grid(7, ["IDLE"] * 7, tag="7 all idle")
    ALL += check_grid(7, ["IDLE", "IDLE", "IDLE", "RUNNING", "IDLE", "IDLE", "IDLE"], meeting=[6, 0, 1, 4, 5], tag="7 meeting")
    ALL += check_grid(6, ["QUEUED"] * 6, tag="6 all queued")
    ALL += check_grid(8, ["IDLE"] * 8, tag="8 all idle")
    ALL += check_grid(12, ["IDLE"] * 12, tag="12 all idle")
    ALL += check_grid(12, ["RUNNING"] * 12, tag="12 all running")
    # path sample: spawn -> desk bot 2 (RUNNING)
    h7 = L.room_h(7)
    g7 = walk_grid(7, h7)
    spawn7 = (SPAWN_TX, h7 // 16 - 1)
    r7 = reachable(g7, spawn7)
    feet7 = standing_feet(ST7, None)
    t2, f2 = talk_spot(2, ST7, None, g7, r7, h7)
    p2 = astar(g7, spawn7, t2, frozenset(feet7.values()))
    print("path spawn->bot2", spawn7, "->", t2, f2, len(p2) - 1, "tiles")
    t1, f1 = talk_spot(1, ST7, None, g7, r7, h7)
    p1 = astar(g7, spawn7, t1, frozenset(feet7.values()))
    print("path spawn->bot1(idle)", t1, f1, len(p1) - 1, "tiles")
    # click on a desk (blocked) resolves to nearest reachable
    print("click desk tile (5,4) ->", nearest_reachable(g7, r7, (5, 4)),
          "; click meeting top band (25,3) ->", nearest_reachable(g7, r7, (25, 3)))
    open(os.path.join(HERE, "walkgrid_n7.txt"), "w", encoding="utf-8").write(dump_grid(7) + "\n")
    open(os.path.join(HERE, "walkgrid_n12.txt"), "w", encoding="utf-8").write(dump_grid(12) + "\n")

    for th in ("light", "dark"):
        room(th, ST7, user=((SPAWN_TX, h7 // 16 - 1), "up", "stand"), name=f"p3g_entry_{th}")
        mid = p2[len(p2) // 2]
        nxt = p2[len(p2) // 2 + 1]
        facing = {(1, 0): "right", (-1, 0): "left", (0, 1): "down", (0, -1): "up"}[(nxt[0] - mid[0], nxt[1] - mid[1])]
        room(th, ST7, user=(mid, facing, "A"), pin=t2, path=p2, talk=2, name=f"p3g_walk_{th}")
        room(th, ST7, user=(t2, "left", "stand"), talk=2, name=f"p3g_arrive_desk_{th}", show_label=False)
        room(th, ST7, user=(t1, "up", "stand"), talk=1, name=f"p3g_arrive_idle_{th}", show_label=False)
    room("light", ST7, user=(spawn7, "up", "stand"), overlay=True, name="p3g_walkgrid_n7_light")
    room("light", ["IDLE"] * 12, user=((SPAWN_TX, L.room_h(12) // 16 - 1), "up", "stand"), overlay=True,
         name="p3g_walkgrid_n12_light")
    room("light", ["IDLE", "IDLE", "IDLE", "RUNNING", "IDLE", "IDLE", "IDLE"], meeting=[6, 0, 1, 4, 5],
         user=((21, max(door_rows(h7))), "right", "stand"), talk=None, name="p3g_arrive_meeting_light", show_label=False)

    for th in ("light", "dark"):
        scene(th, 3, "NORMAL", "on", with_menu=True, name=f"p3g_scene_menu_{th}")
        ALL += check_scene(f"menu {th}")
        BOXES.clear()
        scene(th, 3, "THINKING", "on", with_menu=False, with_form=True, name=f"p3g_scene_form_{th}")
        ALL += check_scene(f"form {th}")
        BOXES.clear()
    for k, lap in (("HAPPY", "off"), ("TROUBLED", "off")):
        scene("light", 5, k, lap, with_menu=False, name=f"p3g_scene_{k.lower()}_light")
        ALL += check_scene(k)
        BOXES.clear()
    sheet("light", "p3g_sprites_light.png")
    sheet("dark", "p3g_sprites_dark.png")
    faces_sheet("light", "p3g_faces_light.png")
    faces_sheet("dark", "p3g_faces_dark.png")
    walk_sheet("light", "p3g_user_walk_light.png")
    walk_sheet("dark", "p3g_user_walk_dark.png")
    transition_strip("light", "p3g_arrive_desk_light.png", "p3g_scene_menu_light.png", "p3g_transition_light.png")
    print("ALL:", ALL or "errors: none")
