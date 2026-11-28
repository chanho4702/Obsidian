# -*- coding: utf-8 -*-
import sys
from PIL import Image, ImageDraw
from sprites import *

def lens(name, mat):
    ws = {len(r) for r in mat}
    print(f"{name}: {len(mat)} rows, widths {sorted(ws)}")

for n in ["AVATAR_STAND", "DESK", "MONITOR_OFF", "CHAIR", "HAND", "ALERT", "ZZ", "HOURGLASS",
          "MAGNIFIER", "RED_MARK", "FLOOR_A", "FLOOR_B", "WALL", "WINDOW", "BOARD", "PLANT", "SOFA", "COFFEE"]:
    lens(n, globals()[n])
lens("SLUMP", AVATAR_SEAT_SLUMP)

S = 4
ROLES = ["PLANNER", "DESIGNER", "FRONTEND", "BACKEND", "OPS", "REVIEWER"]
SKINS = ["skinA", "skinB", "skinA", "skinC", "skinB", "skinA"]
HAIRS = ["hair1", "hair0", "hair2", "hair3", "hair0", "hair1"]
STATES = ["RUNNING", "QUEUED", "RUNNING", "WAITING_APPROVAL", "BLOCKED", "IDLE"]

def scene(theme, frame=0):
    W, H = 352, 192
    img = Image.new("RGBA", (W * S, H * S), (0, 0, 0, 0))
    # floor
    for ty in range(2, 12):
        for tx in range(22):
            blit(img, FLOOR_A if (tx + ty) % 2 == 0 else FLOOR_B, tx * 16, ty * 16, lambda c: env_color(c, theme, "floor"), S)
    # rug in lounge
    d = ImageDraw.Draw(img, "RGBA")
    pal = PAL_ENV[theme]
    d.rectangle([266 * S, 50 * S, 346 * S - 1, 146 * S - 1], fill=hexa(pal["ol"]))
    d.rectangle([267 * S, 51 * S, 345 * S - 1, 145 * S - 1], fill=hexa(pal["rug"]))
    d.rectangle([270 * S, 54 * S, 342 * S - 1, 142 * S - 1], outline=hexa(pal["rug2"]), width=S)
    # wall
    for tx in range(22):
        blit(img, WALL, tx * 16, 0, lambda c: env_color(c, theme, "wall"), S)
    blit(img, WINDOW, 112, 6, lambda c: env_color(c, theme, "window"), S)
    blit(img, WINDOW, 176, 6, lambda c: env_color(c, theme, "window"), S)
    blit(img, BOARD, 258, 4, lambda c: env_color(c, theme, "board"), S)
    blit(img, COFFEE, 328, 12, lambda c: env_color(c, theme, "coffee"), S)
    blit(img, PLANT, 242, 156, lambda c: env_color(c, theme, "plant"), S)
    blit(img, PLANT, 4, 160, lambda c: env_color(c, theme, "plant"), S)
    blit(img, SOFA, 280, 164, lambda c: env_color(c, theme, "furn"), S)
    # divider line between work/lounge (rug edge suffices)
    idle_spots = [(270, 52), (294, 52), (318, 52), (270, 84), (294, 84), (318, 84), (270, 116), (294, 116), (318, 116)]
    for i, role in enumerate(ROLES):
        x0 = (i % 4) * 64
        y0 = 40 + (i // 4) * 64
        st = STATES[i]
        cf = lambda c, r=role, sk=SKINS[i], hr=HAIRS[i]: char_color(c, theme, r, sk, hr)
        seated = st in ("RUNNING", "WAITING_APPROVAL", "BLOCKED")
        blit(img, CHAIR, x0 + 17, y0 + 6, lambda c: env_color(c, theme, "furn"), S)
        if seated:
            base = AVATAR_SEAT_SLUMP if st == "BLOCKED" else AVATAR_SEAT
            blit(img, compose_avatar(role, base), x0 + 16, y0 + 0, cf, S)
        blit(img, DESK, x0 + 4, y0 + 16, lambda c: env_color(c, theme, "furn"), S)
        mon = monitor_on(frame) if st == "RUNNING" else MONITOR_OFF
        blit(img, mon, x0 + 5, y0 + 6, lambda c: env_color(c, theme, "furn"), S)
        if st == "RUNNING":
            dl = -1 if frame == 0 else 0
            dr = 0 if frame == 0 else -1
            blit(img, HAND, x0 + 19, y0 + 17 + dl, cf, S)
            blit(img, HAND, x0 + 27, y0 + 17 + dr, cf, S)
        if role == "REVIEWER" or (role == "FRONTEND"):
            pass
        if st == "WAITING_APPROVAL":
            blit(img, ALERT, x0 + 31, y0 + 0 - (frame), lambda c: env_color(c, theme, "overlay"), S)
        if st == "BLOCKED":
            blit(img, ZZ, x0 + 30, y0 + 0 - frame, lambda c: env_color(c, theme, "overlay"), S)
            blit(img, RED_MARK, x0 + 36, y0 + 22, lambda c: env_color(c, theme, "overlay"), S)
        if st == "QUEUED":
            base = AVATAR_STAND if frame == 0 else breathe(AVATAR_STAND)
            blit(img, compose_avatar(role, base), x0 + 44, y0 + 10, cf, S)
            blit(img, HOURGLASS, x0 + 56, y0 + 2 - frame, lambda c: env_color(c, theme, "overlay"), S)
        if st == "IDLE":
            sx, sy = idle_spots[i]
            base = AVATAR_STAND if frame == 0 else breathe(AVATAR_STAND)
            blit(img, compose_avatar(role, base), sx, sy, cf, S)
    d = ImageDraw.Draw(img, "RGBA")
    for i, role in enumerate(ROLES):
        x0 = (i % 4) * 64; y0 = 40 + (i // 4) * 64; st = STATES[i]
        # nameplate (under desk), 8 art px tall, max 56 wide
        d.rectangle([(x0+24-24)*S, (y0+33)*S, (x0+24+24)*S-1, (y0+41)*S-1], fill=hexa(pal["ol"]))
        if st != "IDLE":
            ax = x0+24 if st != "QUEUED" else x0+52
            bw = 60; bx = x0+2; bot = y0-1; bh = 18
            d.rectangle([bx*S, (bot-bh-3)*S, (bx+bw)*S-1, (bot-3)*S-1], fill=hexa(pal["hi"]), outline=hexa(pal["ol"]), width=S)
            d.polygon([((ax-2)*S,(bot-3)*S),((ax+2)*S,(bot-3)*S),(ax*S,bot*S)], fill=hexa(pal["ol"]))
    # review magnifier on FRONTEND desk demo (pretend REVIEW run) -> put on desk index 2
    x0, y0 = 128, 40
    blit(img, MAGNIFIER, x0 + 32, y0 + 14, lambda c: env_color(c, theme, "overlay"), S)
    return img

for th in ["light", "dark"]:
    for f in (0, 1):
        scene(th, f).save(f"layout_{th}_{f}.png")

# sprite sheet of 6 roles standing, big
sheet = Image.new("RGBA", (6 * 20 * 8, 28 * 8), (255, 255, 255, 255))
for i, role in enumerate(ROLES):
    blit(sheet, compose_avatar(role, AVATAR_STAND), i * 20 + 2, 2, lambda c, r=role, sk=SKINS[i], hr=HAIRS[i]: char_color(c, "light", r, sk, hr), 8)
sheet.save("roles.png")
print("ok")
