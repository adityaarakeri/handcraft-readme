#!/usr/bin/env python3
"""Generate crisp, GitHub-CSP-safe light & dark hero banner SVGs.

Zero external dependencies (Python 3 stdlib only).
All outputs use transparent backgrounds so they adapt cleanly across
GitHub Light, Dark Default (#0d1117), and Dark Dimmed (#22272e).
"""

from __future__ import annotations

import argparse
import html
import re
from pathlib import Path

SANS = '-apple-system, BlinkMacSystemFont, "Segoe UI", Helvetica, Arial, "PingFang SC", "Hiragino Sans", "Noto Sans CJK SC", sans-serif'
MONO = 'ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, "Liberation Mono", monospace'
SERIF = 'Georgia, "Times New Roman", "Songti SC", "Hiragino Mincho ProN", serif'

DEFAULT_ACCENTS = {
    "swiss": "#e11d48",
    "terminal": "#10b981",
    "blueprint": "#2563eb",
    "editorial": "#b45309",
}

PALETTES = {
    "light": {
        "fg": "#111827",
        "muted": "#4b5563",
        "subtle": "#9ca3af",
        "line": "#d1d5db",
        "grid": "#e5e7eb",
        "surface": "#f9fafb",
        "surface_alpha": "0.82",
        "pill_bg": "#f3f4f6",
    },
    "dark": {
        "fg": "#f3f4f6",
        "muted": "#9ca3af",
        "subtle": "#6b7280",
        "line": "#374151",
        "grid": "#1f2937",
        "surface": "#161b22",
        "surface_alpha": "0.78",
        "pill_bg": "#21262d",
    },
}


def sanitize_hex(color: str) -> str:
    color = color.strip()
    if re.fullmatch(r"#[0-9a-fA-F]{6}", color):
        return color
    if re.fullmatch(r"#[0-9a-fA-F]{3}", color):
        return "#" + "".join(c * 2 for c in color[1:])
    raise ValueError(f"Invalid hex color: {color!r}. Expected #RRGGBB.")


def pick_title_size(name: str, base: int = 56, min_size: int = 30) -> int:
    n = len(name)
    if n <= 12:
        return base
    if n <= 18:
        return max(min_size, base - 10)
    if n <= 26:
        return max(min_size, base - 18)
    return min_size


def render_swiss(name: str, subtitle: str, tag: str, accent: str, mode: str) -> str:
    p = PALETTES[mode]
    t_size = pick_title_size(name, base=58, min_size=32)
    esc_name = html.escape(name)
    esc_sub = html.escape(subtitle)
    esc_tag = html.escape(tag)
    h = 196 if subtitle else 164
    tag_block = ""
    if tag:
        tag_w = max(72, len(tag) * 8 + 26)
        tag_block = f"""
  <rect x="{840 - tag_w - 36}" y="34" width="{tag_w}" height="24" rx="12" fill="{p['pill_bg']}" stroke="{p['line']}" stroke-width="1"/>
  <text x="{840 - tag_w / 2 - 36:.1f}" y="50" text-anchor="middle" font-family='{MONO}' font-size="11.5" font-weight="600" fill="{p['muted']}">{esc_tag}</text>"""

    sub_block = ""
    if subtitle:
        sub_block = f"""
  <text x="64" y="156" font-family='{SANS}' font-size="18.5" font-weight="400" fill="{p['muted']}">{esc_sub}</text>"""

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 840 {h}" width="840" height="{h}" role="img" aria-label="{esc_name}">
  <rect x="20" y="20" width="800" height="{h - 40}" rx="12" fill="none" stroke="{p['line']}" stroke-width="1.2"/>
  <rect x="44" y="44" width="6" height="{h - 88}" rx="3" fill="{accent}"/>{tag_block}
  <text x="64" y="112" font-family='{SANS}' font-size="{t_size}" font-weight="800" letter-spacing="-0.03em" fill="{p['fg']}">{esc_name}</text>{sub_block}
</svg>
"""


def render_terminal(name: str, subtitle: str, tag: str, accent: str, mode: str) -> str:
    p = PALETTES[mode]
    t_size = pick_title_size(name, base=46, min_size=28)
    esc_name = html.escape(name)
    esc_sub = html.escape(subtitle)
    esc_tag = html.escape(tag or "tty0")
    h = 212 if subtitle else 182
    sub_block = ""
    if subtitle:
        sub_block = f"""
  <text x="54" y="168" font-family='{MONO}' font-size="15.5" fill="{p['muted']}"># {esc_sub}</text>"""

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 840 {h}" width="840" height="{h}" role="img" aria-label="{esc_name}">
  <rect x="16" y="16" width="808" height="{h - 32}" rx="12" fill="{p['surface']}" fill-opacity="{p['surface_alpha']}" stroke="{p['line']}" stroke-width="1.2"/>
  <line x1="16" y1="52" x2="824" y2="52" stroke="{p['line']}" stroke-width="1"/>
  <circle cx="40" cy="34" r="5.5" fill="{p['subtle']}" fill-opacity="0.65"/>
  <circle cx="58" cy="34" r="5.5" fill="{p['subtle']}" fill-opacity="0.45"/>
  <circle cx="76" cy="34" r="5.5" fill="{p['subtle']}" fill-opacity="0.30"/>
  <text x="802" y="38" text-anchor="end" font-family='{MONO}' font-size="11.5" fill="{p['subtle']}">{esc_tag}</text>
  <text x="54" y="124" font-family='{MONO}' font-size="{t_size}" font-weight="700" fill="{accent}">$</text>
  <text x="92" y="124" font-family='{MONO}' font-size="{t_size}" font-weight="700" letter-spacing="-0.02em" fill="{p['fg']}">{esc_name}</text>{sub_block}
</svg>
"""


def render_blueprint(name: str, subtitle: str, tag: str, accent: str, mode: str) -> str:
    p = PALETTES[mode]
    t_size = pick_title_size(name, base=52, min_size=30)
    esc_name = html.escape(name)
    esc_sub = html.escape(subtitle)
    esc_tag = html.escape(tag or "SPEC // ARCH")
    h = 204 if subtitle else 176
    sub_block = ""
    if subtitle:
        sub_block = f"""
  <text x="420" y="158" text-anchor="middle" font-family='{SANS}' font-size="17" fill="{p['muted']}">{esc_sub}</text>"""

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 840 {h}" width="840" height="{h}" role="img" aria-label="{esc_name}">
  <defs>
    <pattern id="bp-grid-{mode}" width="24" height="24" patternUnits="userSpaceOnUse">
      <path d="M 24 0 L 0 0 0 24" fill="none" stroke="{p['grid']}" stroke-width="1"/>
    </pattern>
  </defs>
  <rect x="20" y="20" width="800" height="{h - 40}" rx="8" fill="url(#bp-grid-{mode})" stroke="{p['line']}" stroke-width="1.2"/>
  <path d="M 20 38 L 20 20 L 38 20 M 802 20 L 820 20 L 820 38 M 20 {h - 38} L 20 {h - 20} L 38 {h - 20} M 802 {h - 20} L 820 {h - 20} L 820 {h - 38}" fill="none" stroke="{accent}" stroke-width="2.2"/>
  <text x="420" y="54" text-anchor="middle" font-family='{MONO}' font-size="11.5" font-weight="600" letter-spacing="0.14em" fill="{accent}">{esc_tag}</text>
  <text x="420" y="118" text-anchor="middle" font-family='{SANS}' font-size="{t_size}" font-weight="800" letter-spacing="-0.025em" fill="{p['fg']}">{esc_name}</text>{sub_block}
</svg>
"""


def render_editorial(name: str, subtitle: str, tag: str, accent: str, mode: str) -> str:
    p = PALETTES[mode]
    t_size = pick_title_size(name, base=56, min_size=32)
    esc_name = html.escape(name)
    esc_sub = html.escape(subtitle)
    esc_tag = html.escape(tag)
    h = 196 if subtitle else 164
    tag_block = ""
    if tag:
        tag_block = f"""
  <text x="420" y="42" text-anchor="middle" font-family='{MONO}' font-size="11" letter-spacing="0.16em" fill="{accent}">{esc_tag.upper()}</text>"""

    sub_block = ""
    if subtitle:
        sub_block = f"""
  <text x="420" y="160" text-anchor="middle" font-family='{SANS}' font-size="17.5" fill="{p['muted']}">{esc_sub}</text>"""

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 840 {h}" width="840" height="{h}" role="img" aria-label="{esc_name}">
  <line x1="60" y1="20" x2="780" y2="20" stroke="{p['line']}" stroke-width="1"/>
  <line x1="60" y1="{h - 18}" x2="780" y2="{h - 18}" stroke="{p['line']}" stroke-width="1"/>{tag_block}
  <text x="420" y="106" text-anchor="middle" font-family='{SERIF}' font-size="{t_size}" font-weight="700" letter-spacing="-0.015em" fill="{p['fg']}">{esc_name}</text>
  <rect x="384" y="122" width="72" height="3" rx="1.5" fill="{accent}"/>{sub_block}
</svg>
"""


RENDERERS = {
    "swiss": render_swiss,
    "terminal": render_terminal,
    "blueprint": render_blueprint,
    "editorial": render_editorial,
}


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate light & dark transparent hero banner SVGs for GitHub READMEs.")
    parser.add_argument("--name", required=True, help="Project name / wordmark")
    parser.add_argument("--subtitle", default="", help="Optional short subtitle (prefer keeping hero language-agnostic for multilingual repos)")
    parser.add_argument("--tag", default="", help="Optional tiny metadata pill/kicker (e.g. 'v2.0', 'RUST · CLI')")
    parser.add_argument("--style", choices=sorted(RENDERERS.keys()), default="swiss", help="Visual grammar")
    parser.add_argument("--accent", default="", help="Hex accent color (#RRGGBB); defaults to style accent")
    parser.add_argument("--out-dir", default="assets", help="Output directory")
    parser.add_argument("--prefix", default="hero", help="Filename prefix (<prefix>-light.svg, <prefix>-dark.svg)")
    parser.add_argument("--width", type=int, default=740, help="Display width in printed Markdown snippet")
    args = parser.parse_args()

    accent = sanitize_hex(args.accent) if args.accent else DEFAULT_ACCENTS[args.style]
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    renderer = RENDERERS[args.style]
    light_path = out_dir / f"{args.prefix}-light.svg"
    dark_path = out_dir / f"{args.prefix}-dark.svg"

    light_path.write_text(renderer(args.name, args.subtitle, args.tag, accent, "light"), encoding="utf-8")
    dark_path.write_text(renderer(args.name, args.subtitle, args.tag, accent, "dark"), encoding="utf-8")

    rel_light = light_path.as_posix()
    rel_dark = dark_path.as_posix()
    alt = html.escape(f"{args.name} — {args.subtitle}" if args.subtitle else args.name)

    print(f"Wrote {rel_light} and {rel_dark}\n")
    print("Paste into README.md:")
    print(
        f"""<div align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./{rel_dark}" />
    <source media="(prefers-color-scheme: light)" srcset="./{rel_light}" />
    <img alt="{alt}" src="./{rel_light}" width="{args.width}" />
  </picture>
</div>"""
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
