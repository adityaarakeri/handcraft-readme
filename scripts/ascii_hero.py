#!/usr/bin/env python3
# /// script
# requires-python = ">=3.9"
# dependencies = ["uharfbuzz>=0.39"]
# ///
"""Deterministic ASCII Hero SVG composer and compiler for GitHub READMEs.

Works with Python 3.9+ standard library only for built-in wordmarks, box
drawing, geometric blocks, Braille, procedural ASCII fields, and raw .txt art.
Run with `uv run` (or `uharfbuzz` installed) to rasterize or outline arbitrary
SIL OFL .ttf/.otf font files.
"""

from __future__ import annotations

import argparse
import colorsys
import html
import math
import re
import sys
from pathlib import Path
from typing import Callable, Dict, Iterable, List, Optional, Sequence, Tuple

try:
    import uharfbuzz as hb  # type: ignore
except ImportError:  # pragma: no cover - optional dependency
    hb = None


# ---------------------------------------------------------------------------
# Color utilities & default light/dark palettes
# ---------------------------------------------------------------------------

def sanitize_hex(color: str) -> str:
    color = color.strip()
    if re.fullmatch(r"#[0-9a-fA-F]{6}", color):
        return color.lower()
    if re.fullmatch(r"#[0-9a-fA-F]{3}", color):
        return "#" + "".join(c * 2 for c in color[1:].lower())
    raise ValueError(f"Invalid hex color: {color!r}. Expected #RRGGBB.")


def auto_dark_accent(hex_color: str, min_lightness: float = 0.64) -> str:
    """Lift dark accent colors so they stay legible on #0d1117 and #22272e."""
    c = sanitize_hex(hex_color)
    r, g, b = (int(c[i : i + 2], 16) / 255.0 for i in (1, 3, 5))
    h, l, s = colorsys.rgb_to_hls(r, g, b)
    if l < min_lightness:
        l = min_lightness
    nr, ng, nb = colorsys.hls_to_rgb(h, l, s)
    return "#{:02x}{:02x}{:02x}".format(
        max(0, min(255, round(nr * 255))),
        max(0, min(255, round(ng * 255))),
        max(0, min(255, round(nb * 255))),
    )


def make_palettes(
    accent: str = "#e11d48",
    accent2: Optional[str] = None,
    dark_accent: Optional[str] = None,
    dark_accent2: Optional[str] = None,
) -> Dict[str, Dict[str, str]]:
    """Return balanced light and dark role->hex palettes for GitHub themes."""
    light_acc = sanitize_hex(accent)
    dark_acc = sanitize_hex(dark_accent) if dark_accent else auto_dark_accent(light_acc)
    light_acc2 = sanitize_hex(accent2) if accent2 else "#2563eb"
    dark_acc2 = (
        sanitize_hex(dark_accent2)
        if dark_accent2
        else (auto_dark_accent(light_acc2) if accent2 else "#60a5fa")
    )
    return {
        "light": {
            "ink": "#18181b",
            "muted": "#52525b",
            "dim": "#a1a1aa",
            "accent": light_acc,
            "accent2": light_acc2,
        },
        "dark": {
            "ink": "#f4f4f5",
            "muted": "#9ca3af",
            "dim": "#52525b",
            "accent": dark_acc,
            "accent2": dark_acc2,
        },
    }


def num(v: float) -> str:
    out = f"{v:.1f}".rstrip("0").rstrip(".")
    return "0" if out == "-0" else out


# ---------------------------------------------------------------------------
# Built-in 5-row Display Bitmap Font (uppercase + digits + basic symbols)
# ---------------------------------------------------------------------------

DISPLAY_FONT: Dict[str, Tuple[str, ...]] = {
    "A": (".##.", "#..#", "####", "#..#", "#..#"),
    "B": ("###.", "#..#", "###.", "#..#", "###."),
    "C": (".###", "#...", "#...", "#...", ".###"),
    "D": ("###.", "#..#", "#..#", "#..#", "###."),
    "E": ("####", "#...", "###.", "#...", "####"),
    "F": ("####", "#...", "###.", "#...", "#..."),
    "G": (".###", "#...", "#.##", "#..#", ".###"),
    "H": ("#..#", "#..#", "####", "#..#", "#..#"),
    "I": ("###", ".#.", ".#.", ".#.", "###"),
    "J": ("..##", "...#", "...#", "#..#", ".##."),
    "K": ("#..#", "#.#.", "##..", "#.#.", "#..#"),
    "L": ("#...", "#...", "#...", "#...", "####"),
    "M": ("#...#", "##.##", "#.#.#", "#...#", "#...#"),
    "N": ("#...#", "##..#", "#.#.#", "#..##", "#...#"),
    "O": (".##.", "#..#", "#..#", "#..#", ".##."),
    "P": ("###.", "#..#", "###.", "#...", "#..."),
    "Q": (".###.", "#...#", "#.#.#", "#..#.", ".##.#"),
    "R": ("###.", "#..#", "###.", "#.#.", "#..#"),
    "S": (".###", "#...", ".##.", "...#", "###."),
    "T": ("#####", "..#..", "..#..", "..#..", "..#.."),
    "U": ("#..#", "#..#", "#..#", "#..#", ".##."),
    "V": ("#...#", "#...#", "#...#", ".#.#.", "..#.."),
    "W": ("#...#", "#...#", "#.#.#", "##.##", "#...#"),
    "X": ("#...#", ".#.#.", "..#..", ".#.#.", "#...#"),
    "Y": ("#...#", ".#.#.", "..#..", "..#..", "..#.."),
    "Z": ("####", "..#.", ".#..", "#...", "####"),
    "0": (".##.", "#.##", "##.#", "#..#", ".##."),
    "1": (".#.", "##.", ".#.", ".#.", "###"),
    "2": ("###.", "...#", ".##.", "#...", "####"),
    "3": ("###.", "...#", ".##.", "...#", "###."),
    "4": ("#..#", "#..#", "####", "...#", "...#"),
    "5": ("####", "#...", "###.", "...#", "###."),
    "6": (".###", "#...", "###.", "#..#", ".##."),
    "7": ("####", "...#", "..#.", ".#..", ".#.."),
    "8": (".##.", "#..#", ".##.", "#..#", ".##."),
    "9": (".##.", "#..#", ".###", "...#", "###."),
    "-": ("...", "...", "###", "...", "..."),
    "_": ("....", "....", "....", "....", "####"),
    ".": (".", ".", ".", ".", "#"),
    "/": ("..#", "..#", ".#.", "#..", "#.."),
    ":": (".", "#", ".", "#", "."),
    "+": ("...", ".#.", "###", ".#.", "..."),
    " ": ("..", "..", "..", "..", ".."),
}


# ---------------------------------------------------------------------------
# Built-in 5x7 Printable ASCII Monospace Font (0x20 .. 0x7E)
# Each entry is 7 rows of 5 bits (LSB = rightmost column, MSB = leftmost).
# ---------------------------------------------------------------------------

MONO_5X7: Dict[str, Tuple[int, int, int, int, int, int, int]] = {
    " ": (0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00),
    "!": (0x04, 0x04, 0x04, 0x04, 0x04, 0x00, 0x04),
    '"': (0x0A, 0x0A, 0x00, 0x00, 0x00, 0x00, 0x00),
    "#": (0x0A, 0x0A, 0x1F, 0x0A, 0x1F, 0x0A, 0x0A),
    "$": (0x04, 0x0F, 0x14, 0x0E, 0x05, 0x1E, 0x04),
    "%": (0x18, 0x19, 0x02, 0x04, 0x08, 0x13, 0x03),
    "&": (0x0C, 0x12, 0x14, 0x08, 0x15, 0x12, 0x0D),
    "'": (0x04, 0x04, 0x08, 0x00, 0x00, 0x00, 0x00),
    "(": (0x02, 0x04, 0x08, 0x08, 0x08, 0x04, 0x02),
    ")": (0x08, 0x04, 0x02, 0x02, 0x02, 0x04, 0x08),
    "*": (0x00, 0x0A, 0x04, 0x1F, 0x04, 0x0A, 0x00),
    "+": (0x00, 0x04, 0x04, 0x1F, 0x04, 0x04, 0x00),
    ",": (0x00, 0x00, 0x00, 0x00, 0x00, 0x04, 0x08),
    "-": (0x00, 0x00, 0x00, 0x1F, 0x00, 0x00, 0x00),
    ".": (0x00, 0x00, 0x00, 0x00, 0x00, 0x0C, 0x0C),
    "/": (0x01, 0x02, 0x02, 0x04, 0x08, 0x08, 0x10),
    "0": (0x0E, 0x11, 0x13, 0x15, 0x19, 0x11, 0x0E),
    "1": (0x04, 0x0C, 0x04, 0x04, 0x04, 0x04, 0x0E),
    "2": (0x0E, 0x11, 0x01, 0x02, 0x04, 0x08, 0x1F),
    "3": (0x1F, 0x02, 0x04, 0x02, 0x01, 0x11, 0x0E),
    "4": (0x02, 0x06, 0x0A, 0x12, 0x1F, 0x02, 0x02),
    "5": (0x1F, 0x10, 0x1E, 0x01, 0x01, 0x11, 0x0E),
    "6": (0x06, 0x08, 0x10, 0x1E, 0x11, 0x11, 0x0E),
    "7": (0x1F, 0x01, 0x02, 0x04, 0x08, 0x08, 0x08),
    "8": (0x0E, 0x11, 0x11, 0x0E, 0x11, 0x11, 0x0E),
    "9": (0x0E, 0x11, 0x11, 0x0F, 0x01, 0x02, 0x0C),
    ":": (0x00, 0x0C, 0x0C, 0x00, 0x0C, 0x0C, 0x00),
    ";": (0x00, 0x0C, 0x0C, 0x00, 0x0C, 0x04, 0x08),
    "<": (0x02, 0x04, 0x08, 0x10, 0x08, 0x04, 0x02),
    "=": (0x00, 0x00, 0x1F, 0x00, 0x1F, 0x00, 0x00),
    ">": (0x08, 0x04, 0x02, 0x01, 0x02, 0x04, 0x08),
    "?": (0x0E, 0x11, 0x01, 0x02, 0x04, 0x00, 0x04),
    "@": (0x0E, 0x11, 0x17, 0x15, 0x17, 0x10, 0x0E),
    "A": (0x0E, 0x11, 0x11, 0x1F, 0x11, 0x11, 0x11),
    "B": (0x1E, 0x11, 0x11, 0x1E, 0x11, 0x11, 0x1E),
    "C": (0x0E, 0x11, 0x10, 0x10, 0x10, 0x11, 0x0E),
    "D": (0x1C, 0x12, 0x11, 0x11, 0x11, 0x12, 0x1C),
    "E": (0x1F, 0x10, 0x10, 0x1E, 0x10, 0x10, 0x1F),
    "F": (0x1F, 0x10, 0x10, 0x1E, 0x10, 0x10, 0x10),
    "G": (0x0E, 0x11, 0x10, 0x17, 0x11, 0x11, 0x0F),
    "H": (0x11, 0x11, 0x11, 0x1F, 0x11, 0x11, 0x11),
    "I": (0x0E, 0x04, 0x04, 0x04, 0x04, 0x04, 0x0E),
    "J": (0x07, 0x02, 0x02, 0x02, 0x12, 0x12, 0x0C),
    "K": (0x11, 0x12, 0x14, 0x18, 0x14, 0x12, 0x11),
    "L": (0x10, 0x10, 0x10, 0x10, 0x10, 0x10, 0x1F),
    "M": (0x11, 0x1B, 0x15, 0x15, 0x11, 0x11, 0x11),
    "N": (0x11, 0x19, 0x15, 0x13, 0x11, 0x11, 0x11),
    "O": (0x0E, 0x11, 0x11, 0x11, 0x11, 0x11, 0x0E),
    "P": (0x1E, 0x11, 0x11, 0x1E, 0x10, 0x10, 0x10),
    "Q": (0x0E, 0x11, 0x11, 0x11, 0x15, 0x12, 0x0D),
    "R": (0x1E, 0x11, 0x11, 0x1E, 0x14, 0x12, 0x11),
    "S": (0x0F, 0x10, 0x10, 0x0E, 0x01, 0x01, 0x1E),
    "T": (0x1F, 0x04, 0x04, 0x04, 0x04, 0x04, 0x04),
    "U": (0x11, 0x11, 0x11, 0x11, 0x11, 0x11, 0x0E),
    "V": (0x11, 0x11, 0x11, 0x11, 0x11, 0x0A, 0x04),
    "W": (0x11, 0x11, 0x11, 0x15, 0x15, 0x1B, 0x11),
    "X": (0x11, 0x11, 0x0A, 0x04, 0x0A, 0x11, 0x11),
    "Y": (0x11, 0x11, 0x0A, 0x04, 0x04, 0x04, 0x04),
    "Z": (0x1F, 0x01, 0x02, 0x04, 0x08, 0x10, 0x1F),
    "[": (0x0E, 0x08, 0x08, 0x08, 0x08, 0x08, 0x0E),
    "\\": (0x10, 0x08, 0x08, 0x04, 0x02, 0x02, 0x01),
    "]": (0x0E, 0x02, 0x02, 0x02, 0x02, 0x02, 0x0E),
    "^": (0x04, 0x0A, 0x11, 0x00, 0x00, 0x00, 0x00),
    "_": (0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x1F),
    "`": (0x08, 0x04, 0x02, 0x00, 0x00, 0x00, 0x00),
    "a": (0x00, 0x00, 0x0E, 0x01, 0x0F, 0x11, 0x0F),
    "b": (0x10, 0x10, 0x1E, 0x11, 0x11, 0x11, 0x1E),
    "c": (0x00, 0x00, 0x0E, 0x10, 0x10, 0x11, 0x0E),
    "d": (0x01, 0x01, 0x0F, 0x11, 0x11, 0x11, 0x0F),
    "e": (0x00, 0x00, 0x0E, 0x11, 0x1F, 0x10, 0x0E),
    "f": (0x06, 0x09, 0x08, 0x1C, 0x08, 0x08, 0x08),
    "g": (0x00, 0x0F, 0x11, 0x11, 0x0F, 0x01, 0x0E),
    "h": (0x10, 0x10, 0x1E, 0x11, 0x11, 0x11, 0x11),
    "i": (0x04, 0x00, 0x0C, 0x04, 0x04, 0x04, 0x0E),
    "j": (0x02, 0x00, 0x06, 0x02, 0x02, 0x12, 0x0C),
    "k": (0x10, 0x10, 0x12, 0x14, 0x18, 0x14, 0x12),
    "l": (0x0C, 0x04, 0x04, 0x04, 0x04, 0x04, 0x0E),
    "m": (0x00, 0x00, 0x1A, 0x15, 0x15, 0x11, 0x11),
    "n": (0x00, 0x00, 0x1E, 0x11, 0x11, 0x11, 0x11),
    "o": (0x00, 0x00, 0x0E, 0x11, 0x11, 0x11, 0x0E),
    "p": (0x00, 0x00, 0x1E, 0x11, 0x1E, 0x10, 0x10),
    "q": (0x00, 0x00, 0x0F, 0x11, 0x0F, 0x01, 0x01),
    "r": (0x00, 0x00, 0x16, 0x19, 0x10, 0x10, 0x10),
    "s": (0x00, 0x00, 0x0F, 0x10, 0x0E, 0x01, 0x1E),
    "t": (0x08, 0x08, 0x1C, 0x08, 0x08, 0x09, 0x06),
    "u": (0x00, 0x00, 0x11, 0x11, 0x11, 0x13, 0x0D),
    "v": (0x00, 0x00, 0x11, 0x11, 0x11, 0x0A, 0x04),
    "w": (0x00, 0x00, 0x11, 0x11, 0x15, 0x15, 0x0A),
    "x": (0x00, 0x00, 0x11, 0x0A, 0x04, 0x0A, 0x11),
    "y": (0x00, 0x00, 0x11, 0x11, 0x0F, 0x01, 0x0E),
    "z": (0x00, 0x00, 0x1F, 0x02, 0x04, 0x08, 0x1F),
    "{": (0x02, 0x04, 0x04, 0x08, 0x04, 0x04, 0x02),
    "|": (0x04, 0x04, 0x04, 0x04, 0x04, 0x04, 0x04),
    "}": (0x08, 0x04, 0x04, 0x02, 0x04, 0x04, 0x08),
    "~": (0x00, 0x00, 0x08, 0x15, 0x02, 0x00, 0x00),
    "▶": (0x10, 0x18, 0x1C, 0x1E, 0x1C, 0x18, 0x10),
    "◀": (0x01, 0x03, 0x07, 0x0F, 0x07, 0x03, 0x01),
    "▲": (0x00, 0x04, 0x0E, 0x1F, 0x00, 0x00, 0x00),
    "▼": (0x00, 0x00, 0x1F, 0x0E, 0x04, 0x00, 0x00),
    "•": (0x00, 0x00, 0x0E, 0x0E, 0x0E, 0x00, 0x00),
    "→": (0x00, 0x04, 0x02, 0x1F, 0x02, 0x04, 0x00),
    "←": (0x00, 0x04, 0x08, 0x1F, 0x08, 0x04, 0x00),
}


# ---------------------------------------------------------------------------
# Mask builders & converters (ANSI Shadow, Half-block, Braille)
# ---------------------------------------------------------------------------

ANSI_SHADOW_TABLE: Dict[Tuple[int, int, int], Optional[str]] = {
    (0, 0, 0): None,
    (0, 0, 1): "╝",
    (0, 1, 0): "╚",
    (0, 1, 1): "═",
    (1, 0, 0): "╗",
    (1, 0, 1): "║",
    (1, 1, 0): "╔",
    (1, 1, 1): "╔",
}


def text_to_display_mask(
    text: str,
    tracking: int = 1,
    scale_x: int = 1,
    scale_y: int = 1,
) -> List[List[bool]]:
    """Build a 2D boolean mask from the built-in 5-row DISPLAY_FONT."""
    upper = text.upper()
    cols: List[List[bool]] = [[] for _ in range(5 * scale_y)]
    for idx, ch in enumerate(upper):
        glyph = DISPLAY_FONT.get(ch)
        if glyph is None:
            raise ValueError(f"DISPLAY_FONT has no glyph for {ch!r}")
        if idx > 0 and tracking > 0:
            for r in range(5 * scale_y):
                cols[r].extend([False] * tracking)
        for gr in range(5):
            row_bits = [c == "#" for c in glyph[gr] for _ in range(scale_x)]
            for sy in range(scale_y):
                cols[gr * scale_y + sy].extend(row_bits)
    return cols


def mask_to_ansi_shadow(
    mask: Sequence[Sequence[bool]],
    role: str = "ink",
    shadow_role: str = "accent",
) -> List[List[Optional[Tuple[str, str]]]]:
    """Turn a 2D boolean mask into an (H+1)x(W+1) grid of ANSI-shadow cells."""
    h = len(mask)
    w = len(mask[0]) if h else 0
    if h == 0 or w == 0:
        return []

    def solid(r: int, c: int) -> bool:
        return 0 <= r < h and 0 <= c < w and bool(mask[r][c])

    out: List[List[Optional[Tuple[str, str]]]] = []
    for r in range(h + 1):
        row: List[Optional[Tuple[str, str]]] = []
        for c in range(w + 1):
            if solid(r, c):
                row.append(("█", role))
            else:
                key = (int(solid(r, c - 1)), int(solid(r - 1, c)), int(solid(r - 1, c - 1)))
                sh = ANSI_SHADOW_TABLE[key]
                row.append((sh, shadow_role) if sh else None)
        out.append(row)
    return out


def mask_to_halfblocks(
    mask: Sequence[Sequence[bool]],
    role: str = "ink",
) -> List[List[Optional[Tuple[str, str]]]]:
    """Pack every 2 vertical mask rows into ▀ / ▄ / █ cells."""
    h = len(mask)
    w = len(mask[0]) if h else 0
    out: List[List[Optional[Tuple[str, str]]]] = []
    for r in range(0, h, 2):
        row: List[Optional[Tuple[str, str]]] = []
        for c in range(w):
            top = bool(mask[r][c])
            bot = bool(mask[r + 1][c]) if r + 1 < h else False
            if top and bot:
                row.append(("█", role))
            elif top:
                row.append(("▀", role))
            elif bot:
                row.append(("▄", role))
            else:
                row.append(None)
        out.append(row)
    return out


_BRAILLE_MAP = (
    (0, 0, 0x01),
    (0, 1, 0x02),
    (0, 2, 0x04),
    (1, 0, 0x08),
    (1, 1, 0x10),
    (1, 2, 0x20),
    (0, 3, 0x40),
    (1, 3, 0x80),
)


def mask_to_braille(
    mask: Sequence[Sequence[bool]],
    role: str = "ink",
) -> List[List[Optional[Tuple[str, str]]]]:
    """Pack a 2x4 subpixel boolean mask into Unicode Braille characters."""
    h = len(mask)
    w = len(mask[0]) if h else 0
    out: List[List[Optional[Tuple[str, str]]]] = []
    for r in range(0, h, 4):
        row: List[Optional[Tuple[str, str]]] = []
        for c in range(0, w, 2):
            bits = 0
            for dx, dy, bit in _BRAILLE_MAP:
                rr, cc = r + dy, c + dx
                if rr < h and cc < w and mask[rr][cc]:
                    bits |= bit
            row.append((chr(0x2800 | bits), role) if bits else None)
        out.append(row)
    return out


# ---------------------------------------------------------------------------
# Font contour extraction & scanline rasterization (uharfbuzz optional)
# ---------------------------------------------------------------------------

def _require_uharfbuzz():
    if hb is None:
        raise RuntimeError(
            "uharfbuzz is required for font rasterization/outlining. "
            "Run via `uv run` or `pip install uharfbuzz`."
        )


def _shape_polygons(
    font_path: Path,
    text: str,
    axes: Optional[Dict[str, float]] = None,
) -> Tuple[List[List[Tuple[float, float]]], Tuple[float, float, float, float]]:
    """Extract flattened polygon contours (Y-down) for `text` using uharfbuzz."""
    _require_uharfbuzz()
    face = hb.Face(hb.Blob.from_file_path(str(font_path)))
    font = hb.Font(face)
    if axes:
        font.set_variations(axes)
    buf = hb.Buffer()
    buf.add_str(text)
    buf.guess_segment_properties()
    hb.shape(font, buf)

    missing = [text[i.cluster] for i in buf.glyph_infos if i.codepoint == 0]
    if missing:
        raise ValueError(f"Font has no glyph for: {' '.join(sorted(set(missing)))}")

    polygons: List[List[Tuple[float, float]]] = []
    pen_x = 0.0
    for info, pos in zip(buf.glyph_infos, buf.glyph_positions):
        ox = pen_x + pos.x_offset
        oy = -pos.y_offset
        cur_poly: List[Tuple[float, float]] = []
        cx, cy = ox, oy

        def move_to(x, y, _d):
            nonlocal cur_poly, cx, cy
            if len(cur_poly) >= 3:
                polygons.append(cur_poly)
            cx, cy = ox + x, oy - y
            cur_poly = [(cx, cy)]

        def line_to(x, y, _d):
            nonlocal cx, cy
            cx, cy = ox + x, oy - y
            cur_poly.append((cx, cy))

        def quad_to(x1, y1, x2, y2, _d):
            nonlocal cx, cy
            p0x, p0y = cx, cy
            p1x, p1y = ox + x1, oy - y1
            p2x, p2y = ox + x2, oy - y2
            steps = 12
            for k in range(1, steps + 1):
                t = k / steps
                u = 1.0 - t
                cur_poly.append((
                    u * u * p0x + 2 * u * t * p1x + t * t * p2x,
                    u * u * p0y + 2 * u * t * p1y + t * t * p2y,
                ))
            cx, cy = p2x, p2y

        def cubic_to(x1, y1, x2, y2, x3, y3, _d):
            nonlocal cx, cy
            p0x, p0y = cx, cy
            p1x, p1y = ox + x1, oy - y1
            p2x, p2y = ox + x2, oy - y2
            p3x, p3y = ox + x3, oy - y3
            steps = 14
            for k in range(1, steps + 1):
                t = k / steps
                u = 1.0 - t
                cur_poly.append((
                    u**3 * p0x + 3 * u**2 * t * p1x + 3 * u * t**2 * p2x + t**3 * p3x,
                    u**3 * p0y + 3 * u**2 * t * p1y + 3 * u * t**2 * p2y + t**3 * p3y,
                ))
            cx, cy = p3x, p3y

        def close_path(_d):
            nonlocal cur_poly
            if len(cur_poly) >= 3:
                polygons.append(cur_poly)
            cur_poly = []

        funcs = hb.DrawFuncs()
        funcs.set_move_to_func(move_to)
        funcs.set_line_to_func(line_to)
        funcs.set_quadratic_to_func(quad_to)
        funcs.set_cubic_to_func(cubic_to)
        funcs.set_close_path_func(close_path)
        font.draw_glyph(info.codepoint, funcs, None)
        if len(cur_poly) >= 3:
            polygons.append(cur_poly)
        pen_x += pos.x_advance

    xs = [p[0] for poly in polygons for p in poly]
    ys = [p[1] for poly in polygons for p in poly]
    if not xs:
        return [], (0.0, 0.0, 1.0, 1.0)
    return polygons, (min(xs), min(ys), max(xs), max(ys))


def _rasterize_polygons(
    polygons: Sequence[Sequence[Tuple[float, float]]],
    box: Tuple[float, float, float, float],
    cols: int,
    rows: int,
    supersample: int = 3,
) -> List[List[float]]:
    """Scanline even-odd rasterizer returning coverage in [0.0, 1.0] per cell."""
    min_x, min_y, max_x, max_y = box
    bw = max(1e-6, max_x - min_x)
    bh = max(1e-6, max_y - min_y)

    edges: List[Tuple[float, float, float, float]] = []
    for poly in polygons:
        n = len(poly)
        for i in range(n):
            x0, y0 = poly[i]
            x1, y1 = poly[(i + 1) % n]
            if y0 == y1:
                continue
            sx0 = (x0 - min_x) / bw * cols
            sy0 = (y0 - min_y) / bh * rows
            sx1 = (x1 - min_x) / bw * cols
            sy1 = (y1 - min_y) / bh * rows
            if sy0 > sy1:
                sx0, sy0, sx1, sy1 = sx1, sy1, sx0, sy0
            edges.append((sx0, sy0, sx1, sy1))

    acc = [[0] * cols for _ in range(rows)]
    sub_total = supersample * supersample

    for r in range(rows):
        for sr in range(supersample):
            sy = r + (sr + 0.5) / supersample
            xs: List[float] = []
            for x0, y0, x1, y1 in edges:
                if y0 <= sy < y1:
                    t = (sy - y0) / (y1 - y0)
                    xs.append(x0 + t * (x1 - x0))
            if not xs:
                continue
            xs.sort()
            for k in range(0, len(xs) - 1, 2):
                xa, xb = xs[k], xs[k + 1]
                c0 = max(0, int(math.floor(xa)))
                c1 = min(cols - 1, int(math.floor(xb)))
                for c in range(c0, c1 + 1):
                    for sc in range(supersample):
                        sx = c + (sc + 0.5) / supersample
                        if xa <= sx < xb:
                            acc[r][c] += 1

    return [[acc[r][c] / sub_total for c in range(cols)] for r in range(rows)]


# ---------------------------------------------------------------------------
# Geometric SVG path builders (blocks, Braille, box-drawing, shades, glyphs)
# ---------------------------------------------------------------------------

_FULL_BLOCK_BOTTOM_TOUCH = set("█▄▁▂▃▄▅▆▇▖▗▚▞▛▜▙▟")
_FULL_BLOCK_TOP_TOUCH = set("█▀▔▘▝▚▞▛▜▙▟")

# Quarter / eighth / half block rectangles as normalized (x0, y0, w, h) in [0, 1]
_BLOCK_RECTS: Dict[str, Tuple[Tuple[float, float, float, float], ...]] = {
    "█": ((0.0, 0.0, 1.0, 1.0),),
    "▀": ((0.0, 0.0, 1.0, 0.5),),
    "▄": ((0.0, 0.5, 1.0, 0.5),),
    "▌": ((0.0, 0.0, 0.5, 1.0),),
    "▐": ((0.5, 0.0, 0.5, 1.0),),
    "▁": ((0.0, 7 / 8, 1.0, 1 / 8),),
    "▂": ((0.0, 6 / 8, 1.0, 2 / 8),),
    "▃": ((0.0, 5 / 8, 1.0, 3 / 8),),
    "▅": ((0.0, 3 / 8, 1.0, 5 / 8),),
    "▆": ((0.0, 2 / 8, 1.0, 6 / 8),),
    "▇": ((0.0, 1 / 8, 1.0, 7 / 8),),
    "▏": ((0.0, 0.0, 1 / 8, 1.0),),
    "▎": ((0.0, 0.0, 2 / 8, 1.0),),
    "▍": ((0.0, 0.0, 3 / 8, 1.0),),
    "▋": ((0.0, 0.0, 5 / 8, 1.0),),
    "▊": ((0.0, 0.0, 6 / 8, 1.0),),
    "▉": ((0.0, 0.0, 7 / 8, 1.0),),
    "▔": ((0.0, 0.0, 1.0, 1 / 8),),
    "▕": ((7 / 8, 0.0, 1 / 8, 1.0),),
    "▖": ((0.0, 0.5, 0.5, 0.5),),
    "▗": ((0.5, 0.5, 0.5, 0.5),),
    "▘": ((0.0, 0.0, 0.5, 0.5),),
    "▝": ((0.5, 0.0, 0.5, 0.5),),
    "▚": ((0.0, 0.0, 0.5, 0.5), (0.5, 0.5, 0.5, 0.5)),
    "▞": ((0.5, 0.0, 0.5, 0.5), (0.0, 0.5, 0.5, 0.5)),
    "▛": ((0.0, 0.0, 1.0, 0.5), (0.0, 0.5, 0.5, 0.5)),
    "▜": ((0.0, 0.0, 1.0, 0.5), (0.5, 0.5, 0.5, 0.5)),
    "▙": ((0.0, 0.0, 0.5, 0.5), (0.0, 0.5, 1.0, 0.5)),
    "▟": ((0.5, 0.0, 0.5, 0.5), (0.0, 0.5, 1.0, 0.5)),
}

# Box-drawing arm specs: (left, right, up, down) where 0=none, 1=light, 2=heavy, 3=double
_BOX_SPECS: Dict[str, Tuple[int, int, int, int]] = {
    "─": (1, 1, 0, 0),
    "│": (0, 0, 1, 1),
    "┌": (0, 1, 0, 1),
    "┐": (1, 0, 0, 1),
    "└": (0, 1, 1, 0),
    "┘": (1, 0, 1, 0),
    "├": (0, 1, 1, 1),
    "┤": (1, 0, 1, 1),
    "┬": (1, 1, 0, 1),
    "┴": (1, 1, 1, 0),
    "┼": (1, 1, 1, 1),
    "╴": (1, 0, 0, 0),
    "╵": (0, 0, 1, 0),
    "╶": (0, 1, 0, 0),
    "╷": (0, 0, 0, 1),
    "╭": (0, 1, 0, 1),
    "╮": (1, 0, 0, 1),
    "╰": (0, 1, 1, 0),
    "╯": (1, 0, 1, 0),
    "━": (2, 2, 0, 0),
    "┃": (0, 0, 2, 2),
    "┏": (0, 2, 0, 2),
    "┓": (2, 0, 0, 2),
    "┗": (0, 2, 2, 0),
    "┛": (2, 0, 2, 0),
    "┣": (0, 2, 2, 2),
    "┫": (2, 0, 2, 2),
    "┳": (2, 2, 0, 2),
    "┻": (2, 2, 2, 0),
    "╋": (2, 2, 2, 2),
    "═": (3, 3, 0, 0),
    "║": (0, 0, 3, 3),
    "╔": (0, 3, 0, 3),
    "╗": (3, 0, 0, 3),
    "╚": (0, 3, 3, 0),
    "╝": (3, 0, 3, 0),
    "╠": (0, 3, 3, 3),
    "╣": (3, 0, 3, 3),
    "╦": (3, 3, 0, 3),
    "╩": (3, 3, 3, 0),
    "╬": (3, 3, 3, 3),
}


def _rect_cmd(x: float, y: float, w: float, h: float) -> str:
    return f"M{num(x)} {num(y)}h{num(w)}v{num(h)}h{num(-w)}z"


def _box_cell_cmds(ch: str, x0: float, y0: float, cw: float, ch_px: float) -> List[str]:
    """Emit seamless filled-rectangle geometry for box-drawing characters."""
    spec = _BOX_SPECS[ch]
    left, right, up, down = spec
    cx = x0 + cw * 0.5
    cy = y0 + ch_px * 0.5
    t_light = max(1.2, cw * 0.14)
    t_heavy = max(2.2, cw * 0.28)
    d_double = max(t_light * 1.15, cw * 0.19)
    bleed = 0.08
    cmds: List[str] = []

    def arm_h(side: str, weight: int, y_mid: float, t: float, stop_at: float):
        if side == "left":
            xa = x0 - bleed
            xb = stop_at
        else:
            xa = stop_at
            xb = x0 + cw + bleed
        cmds.append(_rect_cmd(xa, y_mid - t * 0.5, xb - xa, t))

    def arm_v(side: str, weight: int, x_mid: float, t: float, stop_at: float):
        if side == "up":
            ya = y0 - bleed
            yb = stop_at
        else:
            ya = stop_at
            yb = y0 + ch_px + bleed
        cmds.append(_rect_cmd(x_mid - t * 0.5, ya, t, yb - ya))

    if 3 not in spec:
        # Single / heavy / rounded (rendered cleanly with rectangular join)
        ht = t_heavy if (left == 2 or right == 2) else t_light
        vt = t_heavy if (up == 2 or down == 2) else t_light
        if left and right:
            cmds.append(_rect_cmd(x0 - bleed, cy - ht * 0.5, cw + 2 * bleed, ht))
        elif left:
            arm_h("left", left, cy, ht, cx + vt * 0.5)
        elif right:
            arm_h("right", right, cy, ht, cx - vt * 0.5)

        if up and down:
            cmds.append(_rect_cmd(cx - vt * 0.5, y0 - bleed, vt, ch_px + 2 * bleed))
        elif up:
            arm_v("up", up, cx, vt, cy + ht * 0.5)
        elif down:
            arm_v("down", down, cx, vt, cy - ht * 0.5)
        return cmds

    # Double-line geometry: parallel bars at ±d_double that join cleanly at corners/tees
    t = t_light
    d = d_double
    if left and right:
        if not up:
            cmds.append(_rect_cmd(x0 - bleed, cy - d - t * 0.5, cw + 2 * bleed, t))
        else:
            arm_h("left", 3, cy - d, t, cx - d + t * 0.5)
            arm_h("right", 3, cy - d, t, cx + d - t * 0.5)
        if not down:
            cmds.append(_rect_cmd(x0 - bleed, cy + d - t * 0.5, cw + 2 * bleed, t))
        else:
            arm_h("left", 3, cy + d, t, cx - d + t * 0.5)
            arm_h("right", 3, cy + d, t, cx + d - t * 0.5)
    elif left:
        if up and down:
            arm_h("left", 3, cy - d, t, cx - d + t * 0.5)
            arm_h("left", 3, cy + d, t, cx - d + t * 0.5)
        elif down:  # ╗
            arm_h("left", 3, cy - d, t, cx + d + t * 0.5)
            arm_h("left", 3, cy + d, t, cx - d + t * 0.5)
        elif up:  # ╝
            arm_h("left", 3, cy - d, t, cx - d + t * 0.5)
            arm_h("left", 3, cy + d, t, cx + d + t * 0.5)
    elif right:
        if up and down:
            arm_h("right", 3, cy - d, t, cx + d - t * 0.5)
            arm_h("right", 3, cy + d, t, cx + d - t * 0.5)
        elif down:  # ╔
            arm_h("right", 3, cy - d, t, cx - d - t * 0.5)
            arm_h("right", 3, cy + d, t, cx + d - t * 0.5)
        elif up:  # ╚
            arm_h("right", 3, cy - d, t, cx + d - t * 0.5)
            arm_h("right", 3, cy + d, t, cx - d - t * 0.5)

    if up and down:
        if not left:
            cmds.append(_rect_cmd(cx - d - t * 0.5, y0 - bleed, t, ch_px + 2 * bleed))
        else:
            arm_v("up", 3, cx - d, t, cy - d + t * 0.5)
            arm_v("down", 3, cx - d, t, cy + d - t * 0.5)
        if not right:
            cmds.append(_rect_cmd(cx + d - t * 0.5, y0 - bleed, t, ch_px + 2 * bleed))
        else:
            arm_v("up", 3, cx + d, t, cy - d + t * 0.5)
            arm_v("down", 3, cx + d, t, cy + d - t * 0.5)
    elif up:
        if left and right:
            arm_v("up", 3, cx - d, t, cy - d + t * 0.5)
            arm_v("up", 3, cx + d, t, cy - d + t * 0.5)
        elif right:  # ╚
            arm_v("up", 3, cx - d, t, cy + d + t * 0.5)
            arm_v("up", 3, cx + d, t, cy - d + t * 0.5)
        elif left:  # ╝
            arm_v("up", 3, cx - d, t, cy - d + t * 0.5)
            arm_v("up", 3, cx + d, t, cy + d + t * 0.5)
    elif down:
        if left and right:
            arm_v("down", 3, cx - d, t, cy + d - t * 0.5)
            arm_v("down", 3, cx + d, t, cy + d - t * 0.5)
        elif right:  # ╔
            arm_v("down", 3, cx - d, t, cy - d - t * 0.5)
            arm_v("down", 3, cx + d, t, cy + d - t * 0.5)
        elif left:  # ╗
            arm_v("down", 3, cx - d, t, cy + d - t * 0.5)
            arm_v("down", 3, cx + d, t, cy - d - t * 0.5)

    return cmds


def _braille_cell_cmds(ch: str, x0: float, y0: float, cw: float, ch_px: float) -> List[str]:
    bits = ord(ch) - 0x2800
    if bits == 0:
        return []
    dw = cw * 0.34
    dh = ch_px * 0.165
    cmds: List[str] = []
    for dx_idx, dy_idx, bit in _BRAILLE_MAP:
        if bits & bit:
            px = x0 + (0.25 + 0.5 * dx_idx) * cw - dw * 0.5
            py = y0 + (0.125 + 0.25 * dy_idx) * ch_px - dh * 0.5
            cmds.append(_rect_cmd(px, py, dw, dh))
    return cmds


def _shade_def_path(ch: str, cw: float, ch_px: float) -> str:
    """Build a crisp 2x4 dither path in local (0..cw, 0..ch_px) for ░▒▓."""
    # 2 cols x 4 rows micro-grid
    if ch == "░":  # 2/8 = 25%
        cells = ((0, 0), (1, 2))
    elif ch == "▒":  # 4/8 = 50% checkerboard
        cells = ((0, 0), (1, 1), (0, 2), (1, 3))
    else:  # ▓ = 6/8 = 75%
        cells = ((0, 0), (1, 0), (0, 1), (0, 2), (1, 2), (1, 3))
    sw = cw * 0.42
    sh = ch_px * 0.21
    cmds = []
    for gx, gy in cells:
        px = gx * cw * 0.5 + cw * 0.04
        py = gy * ch_px * 0.25 + ch_px * 0.02
        cmds.append(_rect_cmd(px, py, sw, sh))
    return "".join(cmds)


def _builtin_glyph_path(ch: str, cw: float, ch_px: float) -> str:
    """Compile a character from MONO_5X7 into a local (0..cw, 0..ch_px) path."""
    rows = MONO_5X7.get(ch)
    if rows is None:
        return ""
    margin_x = cw * 0.09
    margin_y = ch_px * 0.14
    pw = (cw - 2 * margin_x) / 5.0
    ph = (ch_px - 2 * margin_y) / 7.0
    cmds: List[str] = []
    for r, bits in enumerate(rows):
        c = 0
        while c < 5:
            if bits & (1 << (4 - c)):
                end = c + 1
                while end < 5 and (bits & (1 << (4 - end))):
                    end += 1
                cmds.append(
                    _rect_cmd(
                        margin_x + c * pw,
                        margin_y + r * ph,
                        (end - c) * pw,
                        ph + 0.04,
                    )
                )
                c = end
            else:
                c += 1
    return "".join(cmds)


def _uharfbuzz_glyph_path(font_obj, face_upem: int, ch: str, cw: float, ch_px: float) -> str:
    """Outline a single character via uharfbuzz scaled into local (0..cw, 0..ch_px)."""
    buf = hb.Buffer()
    buf.add_str(ch)
    buf.guess_segment_properties()
    hb.shape(font_obj, buf)
    if not buf.glyph_infos or buf.glyph_infos[0].codepoint == 0:
        return _builtin_glyph_path(ch, cw, ch_px)

    info = buf.glyph_infos[0]
    pos = buf.glyph_positions[0]
    scale = (ch_px * 0.78) / face_upem
    ox = (cw - pos.x_advance * scale) * 0.5 + pos.x_offset * scale
    oy = ch_px * 0.76 - pos.y_offset * scale

    cmds: List[str] = []

    def emit(letter: str):
        def fn(*args):
            pts = args[:-1]
            out = []
            for px, py in zip(pts[::2], pts[1::2]):
                out.extend([num(ox + px * scale), num(oy - py * scale)])
            cmds.append(letter + " ".join(out))
        return fn

    funcs = hb.DrawFuncs()
    funcs.set_move_to_func(emit("M"))
    funcs.set_line_to_func(emit("L"))
    funcs.set_quadratic_to_func(emit("Q"))
    funcs.set_cubic_to_func(emit("C"))
    funcs.set_close_path_func(lambda _d: cmds.append("Z"))
    font_obj.draw_glyph(info.codepoint, funcs, None)
    return "".join(cmds)


# ---------------------------------------------------------------------------
# AsciiCanvas composition API
# ---------------------------------------------------------------------------

class AsciiCanvas:
    """2D character + semantic-role grid that compiles to light/dark SVG pairs."""

    def __init__(self, cols: int, rows: int, default_role: str = "ink") -> None:
        if cols <= 0 or rows <= 0:
            raise ValueError("Canvas dimensions must be positive.")
        self.cols = cols
        self.rows = rows
        self.default_role = default_role
        self.grid: List[List[Tuple[str, str]]] = [
            [(" ", default_role) for _ in range(cols)] for _ in range(rows)
        ]

    def in_bounds(self, c: int, r: int) -> bool:
        return 0 <= c < self.cols and 0 <= r < self.rows

    def set(self, c: int, r: int, ch: str, role: Optional[str] = None) -> None:
        if not self.in_bounds(c, r) or not ch:
            return
        self.grid[r][c] = (ch[0], role or self.default_role)

    def get(self, c: int, r: int) -> Tuple[str, str]:
        if not self.in_bounds(c, r):
            return (" ", self.default_role)
        return self.grid[r][c]

    def clear_rect(self, c: int, r: int, w: int, h: int) -> None:
        for rr in range(r, r + h):
            for cc in range(c, c + w):
                if self.in_bounds(cc, rr):
                    self.grid[rr][cc] = (" ", self.default_role)

    def put_text(
        self,
        c: int,
        r: int,
        text: str,
        role: str = "ink",
        transparent: Optional[str] = " ",
    ) -> None:
        for i, ch in enumerate(text):
            if transparent is not None and ch == transparent:
                continue
            self.set(c + i, r, ch, role)

    def put_block(
        self,
        c: int,
        r: int,
        text: str,
        role: str = "ink",
        color_map: Optional[str] = None,
        role_legend: Optional[Dict[str, str]] = None,
        transparent: Optional[str] = " ",
    ) -> Tuple[int, int, int, int]:
        """Stamp multi-line ASCII art onto the canvas, returning (x0, y0, x1, y1)."""
        legend = role_legend or {
            "i": "ink",
            "m": "muted",
            "d": "dim",
            "a": "accent",
            "b": "accent2",
        }
        lines = text.splitlines()
        cmap_lines = color_map.splitlines() if color_map else []
        max_w = max((len(line) for line in lines), default=0)
        for dr, line in enumerate(lines):
            cline = cmap_lines[dr] if dr < len(cmap_lines) else ""
            for dc, ch in enumerate(line):
                if transparent is not None and ch == transparent:
                    continue
                code = cline[dc] if dc < len(cline) else ""
                cell_role = legend.get(code, role) if code else role
                self.set(c + dc, r + dr, ch, cell_role)
        return (c, r, c + max_w, r + len(lines))

    def draw_box(
        self,
        c: int,
        r: int,
        w: int,
        h: int,
        style: str = "single",
        role: str = "muted",
    ) -> None:
        if w < 2 or h < 2:
            return
        styles = {
            "single": ("┌", "┐", "└", "┘", "─", "│"),
            "double": ("╔", "╗", "╚", "╝", "═", "║"),
            "rounded": ("╭", "╮", "╰", "╯", "─", "│"),
            "heavy": ("┏", "┓", "┗", "┛", "━", "┃"),
        }
        tl, tr, bl, br, hz, vt = styles[style]
        self.set(c, r, tl, role)
        self.set(c + w - 1, r, tr, role)
        self.set(c, r + h - 1, bl, role)
        self.set(c + w - 1, r + h - 1, br, role)
        for cc in range(c + 1, c + w - 1):
            self.set(cc, r, hz, role)
            self.set(cc, r + h - 1, hz, role)
        for rr in range(r + 1, r + h - 1):
            self.set(c, rr, vt, role)
            self.set(c + w - 1, rr, vt, role)

    def fill_field(
        self,
        fn: Callable[[int, int, float, float], Optional[Tuple[str, str]]],
    ) -> None:
        """Populate cells procedurally using fn(col, row, u, v) -> (char, role) | None."""
        denom_c = max(1, self.cols - 1)
        denom_r = max(1, self.rows - 1)
        for r in range(self.rows):
            v = r / denom_r
            for c in range(self.cols):
                res = fn(c, r, c / denom_c, v)
                if res is not None:
                    self.set(c, r, res[0], res[1])

    def halo(
        self,
        cells: Sequence[Sequence[Optional[Tuple[str, str]]]],
        x: int,
        y: int,
        pad_x: int = 2,
        pad_y: int = 1,
    ) -> None:
        """Clear a soft buffer around a foreground cell grid before stamping it."""
        h = len(cells)
        w = len(cells[0]) if h else 0
        for r in range(h):
            for c in range(w):
                if cells[r][c] is not None:
                    for dr in range(-pad_y, pad_y + 1):
                        for dc in range(-pad_x, pad_x + 1):
                            if self.in_bounds(x + c + dc, y + r + dr):
                                self.grid[y + r + dr][x + c + dc] = (" ", self.default_role)

    def stamp_cells(
        self,
        cells: Sequence[Sequence[Optional[Tuple[str, str]]]],
        x: Optional[int] = None,
        y: Optional[int] = None,
        clear_halo: bool = False,
        pad_x: int = 2,
        pad_y: int = 1,
        halo_mode: str = "rect",
    ) -> Tuple[int, int, int, int]:
        h = len(cells)
        w = max((len(row) for row in cells), default=0)
        ox = (self.cols - w) // 2 if x is None else x
        oy = (self.rows - h) // 2 if y is None else y
        if clear_halo:
            if halo_mode == "cell":
                self.halo(cells, ox, oy, pad_x=pad_x, pad_y=pad_y)
            else:
                self.clear_rect(ox - pad_x, oy - pad_y, w + 2 * pad_x, h + 2 * pad_y)
        for r, row in enumerate(cells):
            for c, cell in enumerate(row):
                if cell is not None:
                    self.set(ox + c, oy + r, cell[0], cell[1])
        return (ox, oy, ox + w, oy + h)

    def draw_wordmark(
        self,
        text: str,
        style: str = "ansi_shadow",
        x: Optional[int] = None,
        y: Optional[int] = None,
        role: str = "ink",
        shadow_role: str = "accent",
        charset: Optional[str] = None,
        tracking: int = 1,
        scale_x: int = 1,
        scale_y: int = 1,
        clear_halo: bool = False,
        pad_x: int = 2,
        pad_y: int = 1,
    ) -> Tuple[int, int, int, int]:
        """Render a built-in display wordmark centered (or at x, y)."""
        mask = text_to_display_mask(text, tracking=tracking, scale_x=scale_x, scale_y=scale_y)
        if style == "ansi_shadow":
            cells = mask_to_ansi_shadow(mask, role=role, shadow_role=shadow_role)
        elif style == "halfblock":
            cells = mask_to_halfblocks(mask, role=role)
        elif style == "block":
            cells = [[("█", role) if b else None for b in row] for row in mask]
        elif style == "shade":
            cells = [[("▓", role) if b else None for b in row] for row in mask]
        elif style == "custom":
            chars = charset or "#"
            cells = [
                [(chars[(r * len(row) + c) % len(chars)], role) if b else None for c, b in enumerate(row)]
                for r, row in enumerate(mask)
            ]
        else:
            raise ValueError(f"Unknown wordmark style: {style!r}")
        return self.stamp_cells(cells, x=x, y=y, clear_halo=clear_halo, pad_x=pad_x, pad_y=pad_y)

    def draw_font_wordmark(
        self,
        font_path: Path | str,
        text: str,
        mode: str = "halfblock",
        target_rows: int = 8,
        x: Optional[int] = None,
        y: Optional[int] = None,
        role: str = "ink",
        shadow_role: str = "accent",
        ramp: str = " .:-=+*#%@",
        cell_ratio: float = 2.0,
        axes: Optional[Dict[str, float]] = None,
        clear_halo: bool = False,
        pad_x: int = 2,
        pad_y: int = 1,
    ) -> Tuple[int, int, int, int]:
        """Rasterize any TTF/OTF typeface via uharfbuzz onto the ASCII canvas."""
        polygons, box = _shape_polygons(Path(font_path), text, axes=axes)
        if not polygons:
            return (0, 0, 0, 0)
        ink_w = max(1e-6, box[2] - box[0])
        ink_h = max(1e-6, box[3] - box[1])
        aspect = ink_w / ink_h

        if mode == "halfblock":
            sub_h = max(2, target_rows * 2)
            sub_w = max(2, round(sub_h * aspect * (cell_ratio / 2.0)))
            cov = _rasterize_polygons(polygons, box, sub_w, sub_h, supersample=3)
            mask = [[v >= 0.45 for v in row] for row in cov]
            cells = mask_to_halfblocks(mask, role=role)
        elif mode == "braille":
            sub_h = max(4, target_rows * 4)
            sub_w = max(2, round(sub_h * aspect * (cell_ratio / 2.0)))
            if sub_w % 2:
                sub_w += 1
            cov = _rasterize_polygons(polygons, box, sub_w, sub_h, supersample=2)
            mask = [[v >= 0.45 for v in row] for row in cov]
            cells = mask_to_braille(mask, role=role)
        elif mode in ("ansi_shadow", "block", "ramp"):
            sub_h = max(2, target_rows)
            sub_w = max(2, round(sub_h * aspect * cell_ratio))
            cov = _rasterize_polygons(polygons, box, sub_w, sub_h, supersample=3)
            if mode == "ramp":
                n = len(ramp) - 1
                cells = [
                    [
                        (ramp[min(n, max(0, round(v * n)))], role)
                        if ramp[min(n, max(0, round(v * n)))] != " "
                        else None
                        for v in row
                    ]
                    for row in cov
                ]
            else:
                mask = [[v >= 0.45 for v in row] for row in cov]
                if mode == "ansi_shadow":
                    cells = mask_to_ansi_shadow(mask, role=role, shadow_role=shadow_role)
                else:
                    cells = [[("█", role) if b else None for b in row] for row in mask]
        else:
            raise ValueError(f"Unknown font wordmark mode: {mode!r}")

        return self.stamp_cells(cells, x=x, y=y, clear_halo=clear_halo, pad_x=pad_x, pad_y=pad_y)

    def to_text(self) -> str:
        return "\n".join("".join(ch for ch, _ in row).rstrip() for row in self.grid)

    def _resolve_color(self, role: str, palette: Dict[str, str]) -> str:
        if role in palette:
            return palette[role]
        if role.startswith("#"):
            return sanitize_hex(role)
        return palette.get("ink", "#18181b")

    def _compile_inner(
        self,
        palette: Dict[str, str],
        width: int,
        cell_ratio: float,
        pad_x: float,
        pad_y: float,
        font_path: Optional[Path | str] = None,
    ) -> Tuple[int, str]:
        cw = (width - 2.0 * pad_x) / self.cols
        ch = cw * cell_ratio
        height = round(self.rows * ch + 2.0 * pad_y)

        geom_paths: Dict[str, List[str]] = {}
        defs: Dict[str, str] = {}
        def_ids: Dict[str, str] = {}
        uses: Dict[str, List[str]] = {}

        hb_font = None
        hb_upem = 1000
        if font_path is not None:
            _require_uharfbuzz()
            face = hb.Face(hb.Blob.from_file_path(str(font_path)))
            hb_font = hb.Font(face)
            hb_upem = face.upem

        def add_geom(color: str, cmds: Iterable[str]) -> None:
            bucket = geom_paths.setdefault(color, [])
            bucket.extend(cmds)

        def get_def_id(key: str, builder: Callable[[], str]) -> str:
            if key not in def_ids:
                path_d = builder()
                if not path_d:
                    def_ids[key] = ""
                else:
                    gid = f"g{len(defs)}"
                    defs[gid] = path_d
                    def_ids[key] = gid
            return def_ids[key]

        # Track cells consumed by horizontal run-length merging of █, ▀, ▄
        merged = [[False] * self.cols for _ in range(self.rows)]

        for r in range(self.rows):
            y0 = pad_y + r * ch
            c = 0
            while c < self.cols:
                ch_val, role = self.grid[r][c]
                if ch_val == " ":
                    c += 1
                    continue
                color = self._resolve_color(role, palette)
                x0 = pad_x + c * cw

                # 1. Run-length merge █, ▀, ▄ across consecutive same-color cells
                if ch_val in ("█", "▀", "▄") and not merged[r][c]:
                    end = c + 1
                    while end < self.cols:
                        nch, nrole = self.grid[r][end]
                        if nch == ch_val and self._resolve_color(nrole, palette) == color:
                            merged[r][end] = True
                            end += 1
                        else:
                            break
                    run_w = (end - c) * cw
                    # Add tiny vertical bleed when touching a same-color block below
                    has_below = False
                    if ch_val in ("█", "▄") and r + 1 < self.rows:
                        for cc in range(c, end):
                            bch, brole = self.grid[r + 1][cc]
                            if bch in _FULL_BLOCK_TOP_TOUCH and self._resolve_color(brole, palette) == color:
                                has_below = True
                                break
                    bleed_y = 0.08 if has_below else 0.0
                    if ch_val == "█":
                        add_geom(color, [_rect_cmd(x0, y0, run_w, ch + bleed_y)])
                    elif ch_val == "▀":
                        add_geom(color, [_rect_cmd(x0, y0, run_w, ch * 0.5)])
                    else:
                        add_geom(color, [_rect_cmd(x0, y0 + ch * 0.5, run_w, ch * 0.5 + bleed_y)])
                    c = end
                    continue

                # 2. Other block elements
                if ch_val in _BLOCK_RECTS:
                    bleed_y = 0.0
                    if ch_val in _FULL_BLOCK_BOTTOM_TOUCH and r + 1 < self.rows:
                        bch, brole = self.grid[r + 1][c]
                        if bch in _FULL_BLOCK_TOP_TOUCH and self._resolve_color(brole, palette) == color:
                            bleed_y = 0.08
                    cmds = []
                    for rx, ry, rw, rh in _BLOCK_RECTS[ch_val]:
                        extra_h = bleed_y if (ry + rh) >= 0.99 else 0.0
                        cmds.append(_rect_cmd(x0 + rx * cw, y0 + ry * ch, rw * cw, rh * ch + extra_h))
                    add_geom(color, cmds)
                    c += 1
                    continue

                # 3. Braille U+2800..U+28FF
                if 0x2800 <= ord(ch_val) <= 0x28FF:
                    add_geom(color, _braille_cell_cmds(ch_val, x0, y0, cw, ch))
                    c += 1
                    continue

                # 4. Box drawing
                if ch_val in _BOX_SPECS:
                    add_geom(color, _box_cell_cmds(ch_val, x0, y0, cw, ch))
                    c += 1
                    continue

                # 5. Shade blocks ░ ▒ ▓ (deduplicated in <defs>)
                if ch_val in ("░", "▒", "▓"):
                    gid = get_def_id(f"shade:{ch_val}", lambda v=ch_val: _shade_def_path(v, cw, ch))
                    if gid:
                        uses.setdefault(color, []).append(
                            f'<use xlink:href="#{gid}" x="{num(x0)}" y="{num(y0)}"/>'
                        )
                    c += 1
                    continue

                # 6. General printable ASCII/Unicode glyph (deduplicated in <defs>)
                gid = get_def_id(
                    f"glyph:{ch_val}",
                    lambda v=ch_val: (
                        _uharfbuzz_glyph_path(hb_font, hb_upem, v, cw, ch)
                        if hb_font is not None
                        else _builtin_glyph_path(v, cw, ch)
                    ),
                )
                if gid:
                    uses.setdefault(color, []).append(
                        f'<use xlink:href="#{gid}" x="{num(x0)}" y="{num(y0)}"/>'
                    )
                c += 1

        parts: List[str] = []
        if defs:
            parts.append("  <defs>")
            for gid, d_str in defs.items():
                parts.append(f'    <path id="{gid}" d="{d_str}"/>')
            parts.append("  </defs>")

        for color, cmds in geom_paths.items():
            if cmds:
                parts.append(f'  <path fill="{color}" d="{"".join(cmds)}"/>')

        for color, u_list in uses.items():
            if u_list:
                parts.append(f'  <g fill="{color}">')
                parts.extend(f"    {u}" for u in u_list)
                parts.append("  </g>")

        return height, "\n".join(parts)

    def to_svg(
        self,
        palette: Dict[str, str],
        width: int = 840,
        cell_ratio: float = 2.0,
        pad_x: float = 24.0,
        pad_y: float = 20.0,
        font: Optional[Path | str] = None,
        label: str = "",
        bg: Optional[str] = None,
    ) -> str:
        """Compile the ASCII canvas into a GitHub-safe vector SVG string."""
        height, inner = self._compile_inner(
            palette=palette,
            width=width,
            cell_ratio=cell_ratio,
            pad_x=pad_x,
            pad_y=pad_y,
            font_path=font,
        )
        esc_label = html.escape(label or "ASCII Hero", quote=True)
        bg_line = f'  <rect width="{width}" height="{height}" fill="{sanitize_hex(bg)}"/>\n' if bg else ""
        return (
            f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
            f'viewBox="0 0 {width} {height}" width="{width}" height="{height}" '
            f'role="img" aria-label="{esc_label}">\n'
            f"{bg_line}{inner}\n"
            f"</svg>\n"
        )

    def write_pair(
        self,
        out_dir: Path | str,
        prefix: str = "hero",
        light_palette: Optional[Dict[str, str]] = None,
        dark_palette: Optional[Dict[str, str]] = None,
        width: int = 840,
        cell_ratio: float = 2.0,
        pad_x: float = 24.0,
        pad_y: float = 20.0,
        font: Optional[Path | str] = None,
        label: str = "",
        social_out: Optional[Path | str] = None,
        social_bg: str = "#f6f5f2",
    ) -> Tuple[Path, Path, Optional[Path]]:
        """Write <prefix>-light.svg, <prefix>-dark.svg, and optional 1280x640 social preview."""
        palettes = make_palettes()
        lp = light_palette or palettes["light"]
        dp = dark_palette or palettes["dark"]
        out_path = Path(out_dir)
        out_path.mkdir(parents=True, exist_ok=True)

        light_file = out_path / f"{prefix}-light.svg"
        dark_file = out_path / f"{prefix}-dark.svg"
        light_file.write_text(
            self.to_svg(lp, width=width, cell_ratio=cell_ratio, pad_x=pad_x, pad_y=pad_y, font=font, label=label),
            encoding="utf-8",
        )
        dark_file.write_text(
            self.to_svg(dp, width=width, cell_ratio=cell_ratio, pad_x=pad_x, pad_y=pad_y, font=font, label=label),
            encoding="utf-8",
        )

        social_file: Optional[Path] = None
        if social_out is not None:
            social_file = Path(social_out)
            social_file.parent.mkdir(parents=True, exist_ok=True)
            height, inner = self._compile_inner(
                palette=lp,
                width=width,
                cell_ratio=cell_ratio,
                pad_x=pad_x,
                pad_y=pad_y,
                font_path=font,
            )
            scale = min(1140.0 / width, 500.0 / height)
            tx = (1280.0 - width * scale) * 0.5
            ty = (640.0 - height * scale) * 0.5
            esc_label = html.escape(label or "ASCII Hero", quote=True)
            social_svg = (
                f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
                f'viewBox="0 0 1280 640" width="1280" height="640" role="img" aria-label="{esc_label}">\n'
                f'  <rect width="1280" height="640" fill="{sanitize_hex(social_bg)}"/>\n'
                f'  <g transform="translate({num(tx)} {num(ty)}) scale({num(scale)})">\n'
                f"{inner}\n"
                f"  </g>\n"
                f"</svg>\n"
            )
            social_file.write_text(social_svg, encoding="utf-8")

        return light_file, dark_file, social_file


# ---------------------------------------------------------------------------
# CLI entrypoint
# ---------------------------------------------------------------------------

def main() -> int:
    ap = argparse.ArgumentParser(
        description="Compile ASCII art or wordmarks into light & dark transparent GitHub hero SVGs."
    )
    src = ap.add_mutually_exclusive_group(required=True)
    src.add_argument("--in", dest="in_path", help="Path to multi-line ASCII art file (or '-' for stdin)")
    src.add_argument("--text", help="Render a quick built-in or font-rasterized wordmark")
    ap.add_argument("--colors", help="Parallel color-map file (i=ink, m=muted, d=dim, a=accent, b=accent2)")
    ap.add_argument(
        "--style",
        choices=["ansi_shadow", "block", "halfblock", "shade"],
        default="ansi_shadow",
        help="Built-in wordmark style (when --text is used without --font-mode)",
    )
    ap.add_argument("--font", help="Path to SIL OFL .ttf/.otf font for glyph outlining or rasterizing")
    ap.add_argument(
        "--font-mode",
        choices=["halfblock", "braille", "ansi_shadow", "ramp"],
        help="Rasterize --text from --font using uharfbuzz",
    )
    ap.add_argument("--rows", type=int, default=8, help="Target wordmark rows for --font-mode (default: 8)")
    ap.add_argument("--accent", default="#e11d48", help="Light-mode accent hex (#RRGGBB)")
    ap.add_argument("--dark-accent", default="", help="Optional dark-mode accent hex (#RRGGBB)")
    ap.add_argument("--accent2", default="", help="Optional secondary accent hex (#RRGGBB)")
    ap.add_argument("--width", type=int, default=840, help="SVG viewBox width (default: 840)")
    ap.add_argument("--cell-ratio", type=float, default=2.0, help="Cell height / width ratio (default: 2.0)")
    ap.add_argument("--out-dir", default="assets", help="Output directory (default: assets)")
    ap.add_argument("--prefix", default="hero", help="Output prefix (<prefix>-light.svg, <prefix>-dark.svg)")
    ap.add_argument("--label", default="", help="Accessible aria-label / alt text")
    ap.add_argument("--social", default="", help="Optional 1280x640 social preview SVG output path")
    args = ap.parse_args()

    palettes = make_palettes(
        accent=args.accent,
        accent2=args.accent2 or None,
        dark_accent=args.dark_accent or None,
    )

    outline_font: Optional[str] = args.font
    if args.in_path is not None:
        raw = sys.stdin.read() if args.in_path == "-" else Path(args.in_path).read_text(encoding="utf-8")
        lines = raw.splitlines()
        cols = max((len(line) for line in lines), default=1)
        rows = max(1, len(lines))
        canvas = AsciiCanvas(cols, rows)
        cmap = Path(args.colors).read_text(encoding="utf-8") if args.colors else None
        canvas.put_block(0, 0, raw, role="ink", color_map=cmap)
        label = args.label or "ASCII Hero"
    else:
        label = args.label or args.text
        if args.font_mode:
            if not args.font:
                raise SystemExit("--font-mode requires --font PATH")
            polygons, box = _shape_polygons(Path(args.font), args.text)
            ink_w = max(1e-6, box[2] - box[0])
            ink_h = max(1e-6, box[3] - box[1])
            aspect = ink_w / ink_h
            if args.font_mode == "halfblock":
                sub_h = max(2, args.rows * 2)
                w_cols = max(4, round(sub_h * aspect * (args.cell_ratio / 2.0))) + 4
                h_rows = args.rows + 2
            elif args.font_mode == "braille":
                sub_h = max(4, args.rows * 4)
                sub_w = max(2, round(sub_h * aspect * (args.cell_ratio / 2.0)))
                w_cols = (sub_w + 1) // 2 + 4
                h_rows = args.rows + 2
            else:
                extra = 1 if args.font_mode == "ansi_shadow" else 0
                w_cols = max(4, round(args.rows * aspect * args.cell_ratio)) + extra + 4
                h_rows = args.rows + extra + 2
            canvas = AsciiCanvas(w_cols, h_rows)
            canvas.draw_font_wordmark(
                args.font,
                args.text,
                mode=args.font_mode,
                target_rows=args.rows,
                cell_ratio=args.cell_ratio,
            )
            outline_font = None  # already rasterized into blocks/braille
        else:
            mask = text_to_display_mask(args.text)
            mh = len(mask)
            mw = len(mask[0]) if mh else 1
            if args.style == "ansi_shadow":
                canvas = AsciiCanvas(mw + 5, mh + 3)
            elif args.style == "halfblock":
                canvas = AsciiCanvas(mw + 4, (mh + 1) // 2 + 2)
            else:
                canvas = AsciiCanvas(mw + 4, mh + 2)
            canvas.draw_wordmark(args.text, style=args.style)

    light_file, dark_file, social_file = canvas.write_pair(
        out_dir=args.out_dir,
        prefix=args.prefix,
        light_palette=palettes["light"],
        dark_palette=palettes["dark"],
        width=args.width,
        cell_ratio=args.cell_ratio,
        font=outline_font,
        label=label,
        social_out=args.social or None,
    )

    rel_light = light_file.as_posix()
    rel_dark = dark_file.as_posix()
    alt = html.escape(label, quote=True)
    print(f"Wrote {rel_light} ({light_file.stat().st_size} B) and {rel_dark} ({dark_file.stat().st_size} B)")
    if social_file:
        print(f"Wrote {social_file.as_posix()} ({social_file.stat().st_size} B)")
    print("\nPaste into README.md:")
    print(
        f"""<div align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./{rel_dark}" />
    <source media="(prefers-color-scheme: light)" srcset="./{rel_light}" />
    <img alt="{alt}" src="./{rel_light}" width="740" />
  </picture>
</div>"""
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
