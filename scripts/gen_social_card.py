#!/usr/bin/env python3
"""Generate a 1280x640 GitHub Social Preview (og:image) SVG (and optional PNG).

Zero external Python dependencies (stdlib only).
If `rsvg-convert` or `magick` is installed on the host, also renders a crisp 1280x640 PNG
ready to upload in GitHub Settings -> Social Preview.
"""

from __future__ import annotations

import argparse
import html
import re
import shutil
import subprocess
import textwrap
from pathlib import Path

SANS = '-apple-system, BlinkMacSystemFont, "Segoe UI", Helvetica, Arial, "PingFang SC", "Hiragino Sans", sans-serif'
MONO = 'ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace'
SERIF = 'Georgia, "Times New Roman", serif'

DEFAULT_ACCENTS = {
    "swiss": "#e11d48",
    "terminal": "#10b981",
    "blueprint": "#3b82f6",
    "editorial": "#d97706",
}

SURFACES = {
    "dark": {
        "bg": "#0d1117",
        "panel": "#161b22",
        "fg": "#f3f4f6",
        "muted": "#9ca3af",
        "border": "#30363d",
        "grid": "#1c2128",
    },
    "light": {
        "bg": "#ffffff",
        "panel": "#f8fafc",
        "fg": "#0f172a",
        "muted": "#475569",
        "border": "#e2e8f0",
        "grid": "#f1f5f9",
    },
}


def sanitize_hex(color: str) -> str:
    color = color.strip()
    if re.fullmatch(r"#[0-9a-fA-F]{6}", color):
        return color
    if re.fullmatch(r"#[0-9a-fA-F]{3}", color):
        return "#" + "".join(c * 2 for c in color[1:])
    raise ValueError(f"Invalid hex color: {color!r}. Expected #RRGGBB.")


def render_social_svg(
    name: str,
    tagline: str,
    badge: str,
    command: str,
    style: str,
    accent: str,
    theme: str,
) -> str:
    s = SURFACES[theme]
    esc_name = html.escape(name)
    esc_badge = html.escape(badge)
    esc_cmd = html.escape(command)
    wrapped = textwrap.wrap(tagline, width=44)[:2] if tagline else []
    title_font = SERIF if style == "editorial" else (MONO if style == "terminal" else SANS)
    title_size = 86 if len(name) <= 12 else (68 if len(name) <= 20 else 54)

    bg_decor = ""
    if style == "blueprint":
        bg_decor = f"""  <defs>
    <pattern id="social-grid" width="32" height="32" patternUnits="userSpaceOnUse">
      <path d="M 32 0 L 0 0 0 32" fill="none" stroke="{s['grid']}" stroke-width="1.2"/>
    </pattern>
  </defs>
  <rect width="1280" height="640" fill="url(#social-grid)"/>
  <path d="M 56 88 L 56 56 L 88 56 M 1192 56 L 1224 56 L 1224 88 M 56 552 L 56 584 L 88 584 M 1192 584 L 1224 584 L 1224 552" fill="none" stroke="{accent}" stroke-width="3.5"/>"""
    elif style == "swiss":
        bg_decor = f"""  <rect x="64" y="64" width="12" height="512" rx="6" fill="{accent}"/>
  <rect x="40" y="40" width="1200" height="560" rx="20" fill="none" stroke="{s['border']}" stroke-width="1.5"/>"""
    elif style == "terminal":
        bg_decor = f"""  <rect x="56" y="56" width="1168" height="528" rx="18" fill="{s['panel']}" stroke="{s['border']}" stroke-width="2"/>
  <line x1="56" y1="112" x2="1224" y2="112" stroke="{s['border']}" stroke-width="1.5"/>
  <circle cx="96" cy="84" r="8" fill="{s['muted']}" fill-opacity="0.6"/>
  <circle cx="124" cy="84" r="8" fill="{s['muted']}" fill-opacity="0.4"/>
  <circle cx="152" cy="84" r="8" fill="{s['muted']}" fill-opacity="0.25"/>"""
    else:  # editorial
        bg_decor = f"""  <line x1="96" y1="68" x2="1184" y2="68" stroke="{s['border']}" stroke-width="1.5"/>
  <line x1="96" y1="572" x2="1184" y2="572" stroke="{s['border']}" stroke-width="1.5"/>
  <rect x="104" y="346" width="96" height="5" rx="2.5" fill="{accent}"/>"""

    left_x = 112 if style != "terminal" else 104
    badge_svg = ""
    if badge:
        bw = max(120, len(badge) * 11 + 36)
        badge_y = 148 if style == "terminal" else 112
        badge_svg = f"""  <rect x="{left_x}" y="{badge_y}" width="{bw}" height="38" rx="19" fill="{s['panel']}" stroke="{accent}" stroke-width="1.5"/>
  <text x="{left_x + bw / 2:.1f}" y="{badge_y + 24}" text-anchor="middle" font-family='{MONO}' font-size="16" font-weight="600" fill="{accent}">{esc_badge}</text>"""

    title_y = 292 if style == "terminal" else 284
    if style == "terminal":
        title_svg = f"""  <text x="{left_x}" y="{title_y}" font-family='{MONO}' font-size="{title_size}" font-weight="700" fill="{accent}">$</text>
  <text x="{left_x + 62}" y="{title_y}" font-family='{MONO}' font-size="{title_size}" font-weight="700" letter-spacing="-0.02em" fill="{s['fg']}">{esc_name}</text>"""
    else:
        title_svg = f"""  <text x="{left_x}" y="{title_y}" font-family='{title_font}' font-size="{title_size}" font-weight="800" letter-spacing="-0.03em" fill="{s['fg']}">{esc_name}</text>"""

    tag_start_y = 394 if style == "editorial" else 366
    tagline_lines = []
    for idx, line in enumerate(wrapped):
        tagline_lines.append(
            f"""  <text x="{left_x}" y="{tag_start_y + idx * 46}" font-family='{SANS}' font-size="32" font-weight="400" fill="{s['muted']}">{html.escape(line)}</text>"""
        )

    cmd_svg = ""
    if command:
        cw = min(1040, max(360, len(command) * 14.5 + 72))
        cmd_y = 486
        cmd_svg = f"""  <rect x="{left_x}" y="{cmd_y}" width="{cw:.0f}" height="56" rx="10" fill="{s['panel']}" stroke="{s['border']}" stroke-width="1.5"/>
  <text x="{left_x + 24}" y="{cmd_y + 35}" font-family='{MONO}' font-size="22" font-weight="600" fill="{accent}">$</text>
  <text x="{left_x + 50}" y="{cmd_y + 35}" font-family='{MONO}' font-size="22" fill="{s['fg']}">{esc_cmd}</text>"""

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1280 640" width="1280" height="640" role="img" aria-label="{esc_name} social preview">
  <rect width="1280" height="640" fill="{s['bg']}"/>
{bg_decor}
{badge_svg}
{title_svg}
{chr(10).join(tagline_lines)}
{cmd_svg}
</svg>
"""


def try_render_png(svg_path: Path, png_path: Path) -> bool:
    if shutil.which("rsvg-convert"):
        subprocess.run(
            ["rsvg-convert", "-w", "1280", "-h", "640", str(svg_path), "-o", str(png_path)],
            check=True,
        )
        return True
    if shutil.which("magick"):
        subprocess.run(
            ["magick", "-background", "none", "-size", "1280x640", str(svg_path), str(png_path)],
            check=True,
        )
        return True
    return False


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate a 1280x640 GitHub Social Preview (og:image).")
    parser.add_argument("--name", required=True, help="Repository / project name")
    parser.add_argument("--tagline", default="", help="Concise 1-sentence tagline")
    parser.add_argument("--badge", default="", help="Optional top badge (e.g. 'OPEN SOURCE · MIT')")
    parser.add_argument("--command", default="", help="Optional install one-liner shown in footer pill")
    parser.add_argument("--style", choices=sorted(DEFAULT_ACCENTS.keys()), default="swiss")
    parser.add_argument("--accent", default="", help="Hex accent color (#RRGGBB)")
    parser.add_argument("--theme", choices=["dark", "light"], default="dark")
    parser.add_argument("--out", default="assets/social-preview.svg", help="Output SVG path")
    args = parser.parse_args()

    accent = sanitize_hex(args.accent) if args.accent else DEFAULT_ACCENTS[args.style]
    out_svg = Path(args.out)
    if out_svg.suffix.lower() != ".svg":
        out_svg = out_svg.with_suffix(".svg")
    out_svg.parent.mkdir(parents=True, exist_ok=True)

    svg = render_social_svg(args.name, args.tagline, args.badge, args.command, args.style, accent, args.theme)
    out_svg.write_text(svg, encoding="utf-8")
    print(f"Wrote {out_svg.as_posix()} (1280x640)")

    out_png = out_svg.with_suffix(".png")
    if try_render_png(out_svg, out_png):
        print(f"Also rendered {out_png.as_posix()} (ready for GitHub Settings -> Social Preview)")
    else:
        print("Tip: GitHub Social Preview requires PNG/JPG. Convert with `rsvg-convert -w 1280 -h 640` or open in browser to export PNG.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
