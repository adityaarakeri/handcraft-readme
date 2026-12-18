# /// script
# requires-python = ">=3.9"
# dependencies = ["uharfbuzz>=0.39"]
# ///
"""Draws this repo's banner: a hyped headline, marked up by an editor.

    uv run assets/build_hero.py CourierPrime-Bold.ttf ReenieBeanie.ttf

Both fonts are SIL OFL, from github.com/google/fonts. Dots under a word and "stet" are the
proofreader's marks for "let it stand".
"""

import math
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "scripts"))
from outline_text import num, outline  # noqa: E402

TYPE, HAND = sys.argv[1:3]
INK = {"light": ("#1b1a18", "#8b8882", "#d12a1e"), "dark": ("#f1eee6", "#85827b", "#ff6a55")}
rng = random.Random(11)


def pencil(points, width=4.2):
    """A stroke with uneven pressure, as a filled outline through the given points."""
    pts = []
    for i in range(len(points) - 1):  # Catmull-Rom through the points
        p0, p1 = points[max(i - 1, 0)], points[i]
        p2, p3 = points[i + 1], points[min(i + 2, len(points) - 1)]
        steps = max(3, int(math.dist(p1, p2) / 14))
        for k in range(steps):
            t = k / steps
            pts.append(tuple(
                0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t
                       + (3 * b - a - 3 * c + d) * t ** 3)
                for a, b, c, d in zip(p0, p1, p2, p3)))
    pts.append(points[-1])
    left, right = [], []
    for i, (x, y) in enumerate(pts):
        ax, ay = pts[max(i - 1, 0)]
        bx, by = pts[min(i + 1, len(pts) - 1)]
        n = math.hypot(bx - ax, by - ay) or 1
        taper = min(1, 0.35 + i / 4, 0.25 + (len(pts) - 1 - i) / 5)
        w = width / 2 * taper * rng.uniform(0.78, 1.15)
        nx, ny = -(by - ay) / n * w, (bx - ax) / n * w
        left.append((x + nx, y + ny))
        right.append((x - nx, y - ny))
    return "M" + "L".join(f"{num(x)} {num(y)}" for x, y in left + right[::-1]) + "Z"


def strike(x0, x1, y):
    """Cross a word out, ending in the looped delete mark."""
    mid = (x0 + x1) / 2
    return pencil([(x0 - 9, y + 5), (mid, y - 3), (x1 + 4, y - 5), (x1 + 19, y - 17),
                   (x1 + 14, y - 30), (x1 + 4, y - 22), (x1 + 13, y - 8), (x1 + 27, y - 5)])


typed, marks = [], []
for text, x, y in [("blazingly fast,", 22, 52), ("next-gen", 494, 52), ("seamless", 22, 112)]:
    glyphs, box, _ = outline(TYPE, text, 46, x, y)
    typed += glyphs
    marks.append(strike(box[0], box[2], y - 13))

name, box, _ = outline(TYPE, "handcraft-readme", 83, 20, 196)
for i in range(27):
    cx = box[0] + 8 + i * (box[2] - box[0] - 16) / 26
    cy = 219 + rng.uniform(-1.8, 1.8)
    marks.append(pencil([(cx - 3.2, cy + 1), (cx, cy - 0.6), (cx + 3.4, cy)], 5.4))

stet, sbox, _ = outline(HAND, "stet", 74, 694, 116)
marks += stet
cx, cy = (sbox[0] + sbox[2]) / 2, (sbox[1] + sbox[3]) / 2
marks.append(pencil([(cx + 60 * math.cos(a) * (1 + a / 90), cy + 32 * math.sin(a) * (1 + a / 60))
                     for a in [math.radians(d) for d in range(-70, 325, 28)]], 3.6))

W, H = 840, 236
art = lambda ink, faded, red: (
    f'  <path fill="{faded}" d="{"".join(typed)}"/>\n'
    f'  <path fill="{ink}" d="{"".join(name)}"/>\n'
    f'  <path fill="{red}" d="{"".join(marks)}"/>\n')
label = 'role="img" aria-label="handcraft-readme"'
for mode, colors in INK.items():
    (HERE / f"hero-{mode}.svg").write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" {label}>\n'
        f"{art(*colors)}</svg>\n")
(HERE / "social-preview.svg").write_text(
    f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1280 640" width="1280" height="640" {label}>\n'
    f'  <rect width="1280" height="640" fill="#f6f5f2"/>\n'
    f'  <g transform="translate(94 166) scale(1.3)">\n{art(*INK["light"])}  </g>\n</svg>\n')
