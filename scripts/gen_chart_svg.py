#!/usr/bin/env python3
"""Generate uv/ruff-style horizontal benchmark comparison bar-chart SVGs (light & dark).

Zero external dependencies (Python 3 stdlib only).
Transparent backgrounds for GitHub Light, Dark Default, and Dark Dimmed compatibility.
"""

from __future__ import annotations

import argparse
import html
import json
import re
from pathlib import Path

SANS = '-apple-system, BlinkMacSystemFont, "Segoe UI", Helvetica, Arial, sans-serif'
MONO = 'ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace'

PALETTES = {
    "light": {
        "fg": "#111827",
        "muted": "#4b5563",
        "bar": "#cbd5e1",
        "grid": "#e5e7eb",
        "border": "#d1d5db",
        "badge_bg": "#f3f4f6",
    },
    "dark": {
        "fg": "#f3f4f6",
        "muted": "#9ca3af",
        "bar": "#374151",
        "grid": "#1f2937",
        "border": "#30363d",
        "badge_bg": "#21262d",
    },
}


def sanitize_hex(color: str) -> str:
    color = color.strip()
    if re.fullmatch(r"#[0-9a-fA-F]{6}", color):
        return color
    if re.fullmatch(r"#[0-9a-fA-F]{3}", color):
        return "#" + "".join(c * 2 for c in color[1:])
    raise ValueError(f"Invalid hex color: {color!r}. Expected #RRGGBB.")


def load_data(raw: str) -> list[dict]:
    path = Path(raw)
    if path.exists() and path.is_file():
        data = json.loads(path.read_text(encoding="utf-8"))
    else:
        data = json.loads(raw)
    if not isinstance(data, list) or not data:
        raise ValueError("Benchmark data must be a non-empty JSON list of {label, value, highlight?} objects.")
    cleaned = []
    for item in data:
        label = str(item["label"]).strip()
        value = float(item["value"])
        if value < 0:
            raise ValueError(f"Benchmark values must be non-negative: {item}")
        cleaned.append(
            {
                "label": label,
                "value": value,
                "highlight": bool(item.get("highlight", False)),
            }
        )
    return cleaned


def fmt_value(val: float, unit: str) -> str:
    if val >= 100:
        num = f"{val:,.0f}"
    elif val >= 10:
        num = f"{val:.1f}".rstrip("0").rstrip(".")
    else:
        num = f"{val:.2f}".rstrip("0").rstrip(".")
    return f"{num}{unit}"


def compute_callout(rows: list[dict], direction: str) -> str:
    highlighted = [r for r in rows if r["highlight"]]
    others = [r for r in rows if not r["highlight"] and r["value"] > 0]
    if not highlighted or not others:
        return ""
    primary = highlighted[0]["value"]
    if primary <= 0:
        return ""
    if direction == "lower":
        nearest = min(r["value"] for r in others)
        if nearest > primary:
            ratio = nearest / primary
            return f"{ratio:.1f}x faster vs runner-up" if ratio < 10 else f"{ratio:.0f}x faster vs runner-up"
    else:
        nearest = max(r["value"] for r in others)
        if primary > nearest and nearest > 0:
            ratio = primary / nearest
            return f"{ratio:.1f}x higher vs runner-up" if ratio < 10 else f"{ratio:.0f}x higher vs runner-up"
    return ""


def render_chart(
    rows: list[dict],
    title: str,
    subtitle: str,
    unit: str,
    direction: str,
    accent: str,
    mode: str,
) -> str:
    p = PALETTES[mode]
    width = 760
    pad_x = 28
    max_label_chars = max(len(r["label"]) for r in rows)
    label_col_w = max(116, min(200, max_label_chars * 8 + 24))
    value_col_w = 96
    bar_x = pad_x + label_col_w
    bar_max_w = width - bar_x - value_col_w - pad_x

    max_val = max(r["value"] for r in rows) or 1.0
    row_h = 38
    bar_h = 22
    header_h = 74 if subtitle else 58
    footer_h = 28
    height = header_h + len(rows) * row_h + footer_h

    callout = compute_callout(rows, direction)
    callout_svg = ""
    if callout:
        badge_w = len(callout) * 7.2 + 22
        callout_svg = f"""
  <rect x="{width - pad_x - badge_w:.1f}" y="20" width="{badge_w:.1f}" height="24" rx="12" fill="{p['badge_bg']}" stroke="{accent}" stroke-width="1"/>
  <text x="{width - pad_x - badge_w / 2:.1f}" y="36" text-anchor="middle" font-family='{MONO}' font-size="11.5" font-weight="600" fill="{accent}">{html.escape(callout)}</text>"""

    sub_svg = ""
    if subtitle:
        sub_svg = f"""
  <text x="{pad_x}" y="54" font-family='{SANS}' font-size="12.5" fill="{p['muted']}">{html.escape(subtitle)}</text>"""

    # Subtle vertical reference gridlines (25%, 50%, 75%, 100%)
    grid_lines = []
    for frac in (0.25, 0.5, 0.75, 1.0):
        gx = bar_x + bar_max_w * frac
        grid_lines.append(
            f'  <line x1="{gx:.1f}" y1="{header_h - 6}" x2="{gx:.1f}" y2="{height - footer_h + 4}" stroke="{p["grid"]}" stroke-width="1" stroke-dasharray="3 3"/>'
        )

    bar_rows = []
    for idx, row in enumerate(rows):
        y_center = header_h + idx * row_h + row_h / 2
        y_bar = y_center - bar_h / 2
        w_bar = max(6.0, (row["value"] / max_val) * bar_max_w)
        fill = accent if row["highlight"] else p["bar"]
        weight = "700" if row["highlight"] else "500"
        lbl_fill = p["fg"] if row["highlight"] else p["muted"]
        val_fill = accent if row["highlight"] else p["muted"]
        val_txt = html.escape(fmt_value(row["value"], unit))
        lbl_txt = html.escape(row["label"])

        bar_rows.append(
            f"""  <text x="{bar_x - 14}" y="{y_center + 4.5:.1f}" text-anchor="end" font-family='{MONO}' font-size="13.5" font-weight="{weight}" fill="{lbl_fill}">{lbl_txt}</text>
  <rect x="{bar_x}" y="{y_bar:.1f}" width="{w_bar:.1f}" height="{bar_h}" rx="4" fill="{fill}"/>
  <text x="{bar_x + w_bar + 10:.1f}" y="{y_center + 4.5:.1f}" font-family='{MONO}' font-size="13" font-weight="{weight}" fill="{val_fill}">{val_txt}</text>"""
        )

    dir_note = "Lower is better" if direction == "lower" else "Higher is better"

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}" role="img" aria-label="{html.escape(title)}">
  <rect x="8" y="8" width="{width - 16}" height="{height - 16}" rx="10" fill="none" stroke="{p['border']}" stroke-width="1"/>
  <text x="{pad_x}" y="36" font-family='{SANS}' font-size="16.5" font-weight="700" fill="{p['fg']}">{html.escape(title)}</text>{sub_svg}{callout_svg}
{chr(10).join(grid_lines)}
  <line x1="{bar_x}" y1="{header_h - 6}" x2="{bar_x}" y2="{height - footer_h + 4}" stroke="{p['border']}" stroke-width="1.2"/>
{chr(10).join(bar_rows)}
  <text x="{width - pad_x}" y="{height - 14}" text-anchor="end" font-family='{SANS}' font-size="11" fill="{p['muted']}">{html.escape(dir_note)}</text>
</svg>
"""


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate light & dark benchmark bar-chart SVGs.")
    parser.add_argument("--title", required=True, help="Chart title")
    parser.add_argument("--subtitle", default="", help="Optional hardware/workload note")
    parser.add_argument("--data", required=True, help="JSON array string or path to JSON file")
    parser.add_argument("--unit", default="s", help="Unit suffix (e.g. 's', 'ms', ' req/s', ' MB')")
    parser.add_argument("--direction", choices=["lower", "higher"], default="lower", help="Whether lower or higher is better")
    parser.add_argument("--accent", default="#e11d48", help="Highlight bar hex color (#RRGGBB)")
    parser.add_argument("--out-dir", default="assets", help="Output directory")
    parser.add_argument("--prefix", default="benchmark", help="Filename prefix")
    parser.add_argument("--width", type=int, default=720, help="Display width in Markdown snippet")
    args = parser.parse_args()

    accent = sanitize_hex(args.accent)
    rows = load_data(args.data)
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    light_path = out_dir / f"{args.prefix}-light.svg"
    dark_path = out_dir / f"{args.prefix}-dark.svg"

    light_path.write_text(
        render_chart(rows, args.title, args.subtitle, args.unit, args.direction, accent, "light"),
        encoding="utf-8",
    )
    dark_path.write_text(
        render_chart(rows, args.title, args.subtitle, args.unit, args.direction, accent, "dark"),
        encoding="utf-8",
    )

    rel_light = light_path.as_posix()
    rel_dark = dark_path.as_posix()
    print(f"Wrote {rel_light} and {rel_dark}\n")
    print("Paste into README.md:")
    print(
        f"""<div align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./{rel_dark}" />
    <source media="(prefers-color-scheme: light)" srcset="./{rel_light}" />
    <img alt="{html.escape(args.title)}" src="./{rel_light}" width="{args.width}" />
  </picture>
</div>"""
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
