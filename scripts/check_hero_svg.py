#!/usr/bin/env python3
"""Check a light/dark hero SVG pair and build a contact sheet to look at.

    python3 scripts/check_hero_svg.py assets/hero-light.svg assets/hero-dark.svg --sheet /tmp/sheet.svg

Errors are things GitHub breaks. Warnings are template tells: fix them or have a reason.
The sheet shows the pair on GitHub Light, Dark Default and Dark Dimmed, at desktop and
phone width. A PNG is written next to it if rsvg-convert is installed.
Python standard library only. Exits 1 on any error.
"""

from __future__ import annotations

import argparse
import base64
import re
import shutil
import subprocess
import xml.etree.ElementTree as ET
from pathlib import Path

PAGES = [("light", "#ffffff"), ("dark", "#0d1117"), ("dark", "#22272e")]
DESKTOP, PHONE = 740, 358


def prop(el, key, default=None):
    """An attribute, or the same property from style="", which wins."""
    m = re.search(rf"(?:^|;)\s*{key}\s*:\s*([^;]+)", el.get("style", ""))
    return m.group(1).strip() if m else el.get(key, default)


def f(el, key, default=0.0):
    m = re.fullmatch(r"\s*(-?[\d.]+)(?:px)?\s*", str(prop(el, key, default)))
    return float(m.group(1)) if m else default  # percentages and other units


def walk(el, scale=1.0, size=16.0):
    """Yield (element, scale, font size), following scale() and inherited font-size."""
    for m in re.finditer(r"scale\(\s*(-?[\d.]+)", el.get("transform", "")):
        scale *= abs(float(m.group(1)))
    size = f(el, "font-size", size)
    yield el, scale, size
    for child in el:
        yield from walk(child, scale, size)


def check(path: Path):
    errors, warnings = [], []
    try:
        root = ET.fromstring(path.read_text(encoding="utf-8"))
    except (OSError, ET.ParseError) as exc:
        return [f"Cannot read it as SVG: {exc}"], warnings, None
    try:
        _, _, w, h = (float(v) for v in root.get("viewBox", "").replace(",", " ").split())
    except ValueError:
        return ["No usable viewBox, so it cannot scale."], warnings, None

    circles = []
    for el, scale, size in walk(root):
        tag = el.tag.split("}")[-1]
        if tag in ("script", "foreignObject"):
            errors.append(f"<{tag}> does not work in an SVG shown through <img>.")
        for key, val in el.attrib.items():
            if key.split("}")[-1] in ("href", "src") and not val.startswith(("#", "data:")):
                errors.append(f"External reference will not load: {val[:60]}")
        css = " ".join([*el.attrib.values(), (el.text or "") if tag == "style" else ""])
        if "@import" in css:
            errors.append("@import will not load on GitHub.")
        for url in re.findall(r"url\(\s*['\"]?([^'\")]+)", css):
            if not url.startswith(("#", "data:")):
                errors.append(f"External reference will not load: {url[:60]}")
        if tag == "text":
            px = size * scale * PHONE / w
            warnings.append(f"Live <text> {''.join(el.itertext())[:30]!r} uses the reader's system font. Outline it.")
            if px < 9:
                warnings.append(f"That text is {px:.1f}px on a phone. Make it bigger or cut it.")
        if tag == "rect":
            rw = w if el.get("width") == "100%" else f(el, "width")
            rh = h if el.get("height") == "100%" else f(el, "height")
            if rw >= w * 0.85 and rh >= h * 0.6:
                if rw >= w and rh >= h and prop(el, "fill") != "none":
                    warnings.append("Full background rectangle: shows as a box on Dark Dimmed.")
                else:
                    warnings.append("Card or frame around the whole banner.")
            elif 0 < rw <= 10 and rh >= h * 0.35:
                warnings.append("Vertical accent bar.")
        if tag == "pattern":
            warnings.append("Repeating <pattern>, often a decorative grid. Keep it only if it means something.")
        if tag in ("linearGradient", "radialGradient"):
            warnings.append("Gradient. Keep it only if the subject has one.")
        if tag == "circle":
            circles.append((f(el, "cy"), f(el, "r")))
    if any(circles.count(c) == 3 and c[1] < 10 for c in circles):
        warnings.append("Three small dots in a row: fake window chrome.")
    if path.stat().st_size > 60_000:
        warnings.append(f"{path.stat().st_size // 1000} KB. Simplify the paths.")
    return errors, list(dict.fromkeys(warnings)), (w, h)


def contact_sheet(files: dict, size, out: Path):
    ratio = size[1] / size[0]
    row = int(DESKTOP * ratio) + 60
    total = DESKTOP + PHONE + 90
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {total} {row * 3}" width="{total}" height="{row * 3}">']
    for i, (mode, bg) in enumerate(PAGES):
        uri = "data:image/svg+xml;base64," + base64.b64encode(files[mode].read_bytes()).decode()
        parts.append(f'<rect y="{i * row}" width="{total}" height="{row}" fill="{bg}"/>')
        for x, width in ((30, DESKTOP), (DESKTOP + 60, PHONE)):
            parts.append(f'<image x="{x}" y="{i * row + 30}" width="{width}" height="{width * ratio:.1f}" href="{uri}"/>')
    out.write_text("\n".join(parts) + "\n</svg>\n", encoding="utf-8")
    if shutil.which("rsvg-convert"):
        png = out.with_suffix(".png")
        subprocess.run(["rsvg-convert", str(out), "-o", str(png)], check=True)
        return png
    return out


def main() -> int:
    ap = argparse.ArgumentParser(description="Check a light/dark hero SVG pair.")
    ap.add_argument("light", type=Path)
    ap.add_argument("dark", type=Path)
    ap.add_argument("--sheet", type=Path, help="Write a contact sheet SVG here")
    args = ap.parse_args()

    failed, sizes = False, []
    for path in (args.light, args.dark):
        errors, warnings, size = check(path)
        sizes.append(size)
        failed |= bool(errors)
        print(f"[{'FAIL' if errors else 'WARN' if warnings else 'PASS'}] {path}")
        for e in errors:
            print(f"  ERROR: {e}")
        for w in warnings:
            print(f"  WARN:  {w}")
    if None in sizes:
        return 1
    if args.light.read_bytes() == args.dark.read_bytes():
        print("  WARN:  Light and dark are identical. Check the colors read on both.")
    if sizes[0] != sizes[1]:
        failed = True
        print("  ERROR: Light and dark have different viewBox sizes.")
    if args.sheet:
        print(f"Look at: {contact_sheet({'light': args.light, 'dark': args.dark}, sizes[0], args.sheet)}")
    return int(failed)


if __name__ == "__main__":
    raise SystemExit(main())
