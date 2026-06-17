#!/usr/bin/env python3
"""
make-takopi.py — Generate the Takopi character spritesheets (char_0..char_4).

The cute, short-legged base art lives in scripts/takopi-base.png (112×96, the
"preview_1" design). char_0 IS that base; char_1..char_4 are the same base with a
face change and/or a small accessory stamped on top, so every Takopi shares the
exact same body and only the personality differs.

The base bobs up/down by 1–2px per animation frame, so every overlay is aligned
PER FRAME: the original eye row is detected and the new face / accessory is shifted
to match (otherwise faces break on the typing / book frames).

Outputs: webview-ui/public/assets/characters/char_<N>.png
  - 112×96 px, 7 frames (16px) × 3 rows (32px): row0 down, row1 up, row2 right

Variants:
  char_0 — base ㅇ3ㅇ Takopi
  char_1 — 🌹 flower on the head
  char_2 — /3\\ smiling face
  char_3 — 😢 crying  (>3< scrunched eyes + tears)
  char_4 — 😴 tired   (half-closed eyes + floating lightning)

Requires Pillow:  pip3 install Pillow
"""

import os
from PIL import Image

# ── palette (sampled from takopi-base.png) ──────────────────────────────────
BODY    = (255, 156, 196, 255)  # main pink (fallback erase colour)
EYE     = ( 54,  30,  44, 255)  # eyes + mouth
LID     = (150,  95, 120, 255)  # soft eyelid for the tired look

PETAL   = (235,  55,  70, 255)  # 🌹 flower petals (red)
FCENTER = (255, 205,  70, 255)  # 🌼 flower center (yellow)
LEAF    = (120, 200, 130, 255)  # 🌿 flower leaf
HEART   = (235,  60,  95, 255)  # 💗 belly heart
HEARTHI = (255, 150, 180, 255)  # 💗 heart highlight
TEAR    = (120, 200, 255, 255)  # 😢 teardrop
TEARHI  = (210, 240, 255, 255)  # 😢 teardrop highlight
BOLT    = (255, 210,  70, 255)  # ⚡ tired lightning mark

# ── geometry ────────────────────────────────────────────────────────────────
FRAME_W, FRAME_H = 16, 32
FRAMES_PER_ROW   = 7
VIEWS            = ["down", "up", "right"]   # row order in the sheet

# eye columns per view (each eye is 2 cols wide); baseline eye rows are y14..16
EYE_COLS = {"down": (4, 5, 9, 10), "right": (6, 7, 10, 11)}
EYE_Y    = (14, 15, 16)

HERE     = os.path.dirname(os.path.abspath(__file__))
BASE_PNG = os.path.join(HERE, "takopi-base.png")


def put(px, ox, oy, x, y, color):
    if 0 <= x < FRAME_W and 0 <= y < FRAME_H:
        px[ox + x, oy + y] = color


def _is_dark(c):
    r, g, b, a = c
    return a > 40 and r < 110 and g < 90 and b < 100


# ── per-frame vertical alignment ─────────────────────────────────────────────
def eye_dy(px, ox, oy, view):
    """How far (px) this frame's eyes sit below the y14 baseline (0/1/2)."""
    cols = EYE_COLS.get(view)
    if not cols:
        return 0
    ys = [y for y in range(13, 20) for x in cols if _is_dark(px[ox + x, oy + y])]
    return (min(ys) - 14) if ys else 0


def body_dy(px, ox, oy):
    """How far (px) this frame's head-top sits below the y8 baseline."""
    ys = [y for y in range(0, 14) for x in range(2, 14) if _is_dark(px[ox + x, oy + y])]
    return (min(ys) - 8) if ys else 0


# ── face edits (dy = per-frame vertical offset) ──────────────────────────────
def _erase_eyes(px, ox, oy, view, dy):
    """Paint the original eyes out with the body colour just above them."""
    for ex in EYE_COLS[view]:
        src = px[ox + ex, oy + 13 + dy]
        if src[3] < 40:
            src = BODY
        for ey in EYE_Y:
            put(px, ox, oy, ex, ey + dy, src)


def face_cry(px, ox, oy, view, dy):
    """>3< scrunched eyes with tears (base '3' mouth kept)."""
    _erase_eyes(px, ox, oy, view, dy)
    if view == "down":
        eyes  = [(4, 14), (5, 15), (4, 16), (10, 14), (9, 15), (10, 16)]
        tears = [(4, 17), (4, 18), (4, 19), (10, 17), (10, 18), (10, 19)]
        hi    = [(4, 17), (10, 17)]
    else:  # right
        eyes  = [(6, 14), (7, 15), (6, 16), (11, 14), (10, 15), (11, 16)]
        tears = [(6, 17), (6, 18), (11, 17), (11, 18)]
        hi    = [(6, 17)]
    for x, y in eyes:
        put(px, ox, oy, x, y + dy, EYE)
    for x, y in tears:
        put(px, ox, oy, x, y + dy, TEAR)
    for x, y in hi:
        put(px, ox, oy, x, y + dy, TEARHI)


def face_beady(px, ox, oy, view, dy):
    """Small, fully-filled round eyes (no glint highlight)."""
    _erase_eyes(px, ox, oy, view, dy)
    for ex in EYE_COLS[view]:
        put(px, ox, oy, ex, 15 + dy, EYE)
        put(px, ox, oy, ex, 16 + dy, EYE)


# ── accessories (dy = per-frame head/body offset) ────────────────────────────
def acc_flower(px, ox, oy, view, dy):
    """🌹 a big, rounded blossom worn on top of the head."""
    cx, cy = 10, 10
    petals = [
        (-1, -2), (1, -2),
        (-2, -1), (-1, -1), (0, -1), (1, -1), (2, -1),
        (-2, 0), (-1, 0), (1, 0), (2, 0),
        (-2, 1), (-1, 1), (0, 1), (1, 1), (2, 1),
        (-1, 2), (1, 2),
    ]
    for ddx, ddy in petals:
        put(px, ox, oy, cx + ddx, cy + ddy + dy, PETAL)
    put(px, ox, oy, cx, cy + dy, FCENTER)
    put(px, ox, oy, cx + 2, cy + 2 + dy, LEAF)


def acc_heart(px, ox, oy, view, dy):
    """💗 a red heart on the belly."""
    for x in (6, 8):
        put(px, ox, oy, x, 18 + dy, HEART)
    for x in (5, 6, 7, 8, 9):
        put(px, ox, oy, x, 19 + dy, HEART)
    for x in (6, 7, 8):
        put(px, ox, oy, x, 20 + dy, HEART)
    put(px, ox, oy, 7, 21 + dy, HEART)
    put(px, ox, oy, 6, 19 + dy, HEARTHI)


def acc_cheek_heart(px, ox, oy, view, dy):
    """💗 small hearts on the cheeks (base face kept)."""
    if view == "up":
        return
    spots = [(2, 17), (11, 17)]   # both cheeks, every facing view
    for hx, hy in spots:
        for x, y in [(0, 0), (2, 0), (0, 1), (1, 1), (2, 1), (1, 2)]:
            put(px, ox, oy, hx + x, hy + y + dy, HEART)


def acc_bolt(px, ox, oy, view, dy):
    """⚡ jagged yellow 'exhausted' marks floating above the head."""
    for x, y in [(13, 1), (12, 2), (13, 3), (12, 4), (13, 5), (12, 6)]:
        put(px, ox, oy, x, y + dy, BOLT)
    for x, y in [(10, 3), (9, 4), (10, 5)]:
        put(px, ox, oy, x, y + dy, BOLT)


# ── variants ─────────────────────────────────────────────────────────────────
VARIANTS = [
    {"n": 0, "name": "base",     "face": None,       "acc": None},
    {"n": 1, "name": "flower 🌹", "face": None,       "acc": acc_flower},
    {"n": 2, "name": "cheek 💗",  "face": None,       "acc": acc_cheek_heart},
    {"n": 3, "name": "crying 😢", "face": face_cry,   "acc": None},
    {"n": 4, "name": "bolt ⚡",   "face": face_beady, "acc": acc_bolt},
]


def render(base, variant):
    sheet = base.copy()
    px = sheet.load()
    for row, view in enumerate(VIEWS):
        for frame in range(FRAMES_PER_ROW):
            ox, oy = frame * FRAME_W, row * FRAME_H
            if variant["face"] and view != "up":
                variant["face"](px, ox, oy, view, eye_dy(px, ox, oy, view))
            if variant["acc"]:
                variant["acc"](px, ox, oy, view, body_dy(px, ox, oy))
    return sheet


SPARK_FROM = (255, 240, 170, 255)  # baked-in yellow typing sparkle
SPARK_TO   = (255, 255, 255, 255)  # → white twinkle (visible on pink, shows while working)


def recolor(img, frm, to):
    px = img.load()
    for y in range(img.height):
        for x in range(img.width):
            if px[x, y] == frm:
                px[x, y] = to
    return img


def main():
    base = recolor(Image.open(BASE_PNG).convert("RGBA"), SPARK_FROM, SPARK_TO)
    out_dir = os.path.normpath(
        os.path.join(HERE, "..", "webview-ui", "public", "assets", "characters")
    )
    os.makedirs(out_dir, exist_ok=True)
    for v in VARIANTS:
        out = os.path.join(out_dir, f"char_{v['n']}.png")
        render(base, v).save(out)
        print(f"✅ char_{v['n']} ({v['name']:<10}) → {out}")


if __name__ == "__main__":
    main()
