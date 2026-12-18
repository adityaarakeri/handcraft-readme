#!/usr/bin/env python3
# /// script
# requires-python = ">=3.9"
# dependencies = ["uharfbuzz>=0.39"]
# ///
"""Turn text set in any font file into an SVG <path>.

GitHub will not load web fonts inside an SVG, so <text> falls back to whatever the
reader's system has. Outlining keeps the typeface you chose, with its kerning.

    uv run scripts/outline_text.py --font Face.ttf --text mytool --size 90 --x 20 --y 110

The <path> goes to stdout. Its ink box and advance width go to stderr, for layout.
Use a font whose license allows this (the SIL OFL does).
"""

from __future__ import annotations

import argparse
import html
import sys

import uharfbuzz as hb


def num(v: float) -> str:
    out = f"{v:.1f}".rstrip("0").rstrip(".")
    return "0" if out == "-0" else out


def outline(font_path, text, size, x=0.0, y=0.0, anchor="start", tracking=0.0, axes=None):
    """Return (list of per-glyph path strings, ink box, advance width)."""
    face = hb.Face(hb.Blob.from_file_path(font_path))
    font = hb.Font(face)
    if axes:
        font.set_variations(axes)
    buf = hb.Buffer()
    buf.add_str(text)
    buf.guess_segment_properties()
    hb.shape(font, buf)

    missing = [text[i.cluster] for i in buf.glyph_infos if i.codepoint == 0]
    if missing:
        raise SystemExit(f"Font has no glyph for: {' '.join(sorted(set(missing)))}")

    s = size / face.upem
    advance = sum(p.x_advance * s + tracking for p in buf.glyph_positions) - tracking
    pen_x = x - {"start": 0, "middle": advance / 2, "end": advance}[anchor]
    xs, ys, glyphs = [], [], []

    for info, pos in zip(buf.glyph_infos, buf.glyph_positions):
        cmds = []
        ox, oy = pen_x + pos.x_offset * s, y - pos.y_offset * s

        def emit(letter):
            def fn(*args):
                pts = args[:-1]  # last argument is user data
                out = []
                for px, py in zip(pts[::2], pts[1::2]):
                    gx, gy = ox + px * s, oy - py * s
                    xs.append(gx)
                    ys.append(gy)
                    out += [num(gx), num(gy)]
                cmds.append(letter + " ".join(out))
            return fn

        funcs = hb.DrawFuncs()
        funcs.set_move_to_func(emit("M"))
        funcs.set_line_to_func(emit("L"))
        funcs.set_quadratic_to_func(emit("Q"))
        funcs.set_cubic_to_func(emit("C"))
        funcs.set_close_path_func(lambda _data: cmds.append("Z"))
        font.draw_glyph(info.codepoint, funcs, None)
        glyphs.append("".join(cmds))
        pen_x += pos.x_advance * s + tracking

    box = (min(xs), min(ys), max(xs), max(ys)) if xs else (x, y, x, y)
    return glyphs, box, advance


def main() -> int:
    ap = argparse.ArgumentParser(description="Outline text from a font file into an SVG <path>.")
    ap.add_argument("--font", required=True, help="Path to a .ttf or .otf file")
    ap.add_argument("--text", required=True)
    ap.add_argument("--size", type=float, default=90)
    ap.add_argument("--x", type=float, default=0)
    ap.add_argument("--y", type=float, default=0, help="Baseline")
    ap.add_argument("--anchor", choices=["start", "middle", "end"], default="start")
    ap.add_argument("--tracking", type=float, default=0, help="Extra px between glyphs")
    ap.add_argument("--axes", default="", help="Variable font axes, e.g. wght=800,wdth=75")
    ap.add_argument("--fill", default="currentColor")
    ap.add_argument("--split", action="store_true", help="One <path> per glyph, to cut, shift, or recolor letters")
    args = ap.parse_args()

    axes = {k: float(v) for k, v in (a.split("=") for a in args.axes.split(",") if a)}
    glyphs, box, advance = outline(
        args.font, args.text, args.size, args.x, args.y, args.anchor, args.tracking, axes
    )
    fill = html.escape(args.fill, quote=True)
    for d in glyphs if args.split else ["".join(glyphs)]:
        if d:
            print(f'<path fill="{fill}" d="{d}"/>')
    print("ink x {:.1f}..{:.1f}  y {:.1f}..{:.1f}  advance {:.1f}".format(
        box[0], box[2], box[1], box[3], advance), file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
