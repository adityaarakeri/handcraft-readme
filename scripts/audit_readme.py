#!/usr/bin/env python3
"""Audit one or more GitHub README files for broken links, Unicode anchor slugs,
GFM safety, dark/light coverage, badge caps, media bloat, anti-slop clichés,
package-registry safety, and multi-locale parity.

Zero external dependencies (Python 3 stdlib only).
"""

from __future__ import annotations

import argparse
import re
import sys
import unicodedata
from dataclasses import dataclass, field
from pathlib import Path
from urllib.parse import unquote

BANNED_PHRASES = [
    # English AI clichés
    "blazingly fast",
    "blazing fast",
    "lightning fast",
    "supercharge",
    "turbocharge",
    "skyrocket",
    "seamless",
    "seamlessly",
    "effortlessly",
    "next-generation",
    "next-gen",
    "cutting-edge",
    "revolutionize",
    "game-changer",
    "paradigm shift",
    "unlock the power of",
    "unleash the power",
    "all-in-one solution",
    "in today's fast-paced world",
    # Non-English AI clichés
    "赋能",
    "一站式",
    "颠覆性",
    "革命性",
    "potencia tu flujo de trabajo",
    "solución todo en uno",
    "révolutionnez",
    "solution tout-en-un",
    "all-in-one-lösung",
]

REGISTRY_MANIFESTS = ("package.json", "pyproject.toml", "Cargo.toml")
MEDIA_EXTS = {".gif", ".png", ".jpg", ".jpeg", ".webp", ".mp4", ".mov", ".svg"}
MAX_MEDIA_BYTES = 2 * 1024 * 1024  # 2 MB
MAX_BADGES = 5


@dataclass
class FileAudit:
    path: Path
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
    anchors: set[str] = field(default_factory=set)
    local_links: set[Path] = field(default_factory=set)
    code_blocks: list[tuple[str, str]] = field(default_factory=list)


def github_slug(heading: str) -> str:
    """Approximate GitHub's Unicode heading slug algorithm."""
    # Strip inline HTML tags and markdown link wrappers [text](url) -> text
    text = re.sub(r"<[^>]+>", "", heading)
    text = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", text)
    text = text.replace("`", "").strip().lower()
    out = []
    for ch in text:
        if ch in (" ", "-"):
            out.append("-")
            continue
        if ch in ("︎", "️"):
            # Emoji variation selectors are marks, but GitHub drops them
            # along with the emoji they follow.
            continue
        cat = unicodedata.category(ch)
        # Keep Unicode letters (L*), marks (M*), digits (N*), underscore
        if cat[0] in ("L", "M", "N") or ch == "_":
            out.append(ch)
    # Like GitHub, keep every hyphen: "A & B" -> "a--b", "✨ Features" -> "-features".
    return "".join(out)


def strip_fenced_blocks(text: str) -> tuple[str, list[tuple[str, str]]]:
    """Return text with fenced code blocks blanked (preserving line numbers) and extracted blocks."""
    lines = text.splitlines()
    out_lines: list[str] = []
    blocks: list[tuple[str, str]] = []
    in_fence = False
    fence_char = ""
    fence_len = 0
    fence_lang = ""
    buf: list[str] = []

    for line in lines:
        m = re.match(r"^\s*(`{3,}|~{3,})\s*([^\s`~]*)", line)
        if not in_fence and m:
            in_fence = True
            fence_char = m.group(1)[0]
            fence_len = len(m.group(1))
            fence_lang = m.group(2).lower()
            buf = []
            out_lines.append("")
            continue
        if in_fence:
            close = re.match(rf"^\s*{re.escape(fence_char)}{{{fence_len},}}\s*$", line)
            if close:
                in_fence = False
                blocks.append((fence_lang, "\n".join(buf).strip()))
                out_lines.append("")
            else:
                buf.append(line)
                out_lines.append("")
            continue
        out_lines.append(line)

    return "\n".join(out_lines), blocks


def extract_anchors(prose: str) -> set[str]:
    anchors: set[str] = set()
    counts: dict[str, int] = {}

    for line in prose.splitlines():
        m = re.match(r"^\s*#{1,6}\s+(.+?)\s*#*\s*$", line)
        if m:
            base = github_slug(m.group(1))
            if not base:
                continue
            if base in counts:
                counts[base] += 1
                anchors.add(f"{base}-{counts[base]}")
            else:
                counts[base] = 0
                anchors.add(base)

    # Also collect explicit HTML id="..." or name="..." anchors
    for m in re.finditer(r'\b(?:id|name)=["\']([^"\']+)["\']', prose):
        anchors.add(m.group(1))
    return anchors


def extract_references(prose: str) -> list[tuple[int, str, str]]:
    """Return list of (line_no, kind, target) for links/images outside code blocks."""
    refs: list[tuple[int, str, str]] = []
    lines = prose.splitlines()
    for idx, line in enumerate(lines, start=1):
        # Markdown links & images
        for m in re.finditer(r"(!?)\[[^\]]*\]\(\s*([^)\s]+)(?:\s+[\"'][^\"']*[\"'])?\s*\)", line):
            kind = "img" if m.group(1) == "!" else "link"
            refs.append((idx, kind, m.group(2).strip("<>")))
        # HTML href, src, srcset
        for m in re.finditer(r'\b(href|src|srcset)=["\']([^"\']+)["\']', line, flags=re.IGNORECASE):
            attr = m.group(1).lower()
            raw = m.group(2).strip()
            if attr == "srcset":
                for part in raw.split(","):
                    url = part.strip().split()[0]
                    if url:
                        refs.append((idx, "img", url))
            else:
                kind = "img" if attr == "src" else "link"
                refs.append((idx, kind, raw))
    return refs


def starts_with_emoji(text: str) -> bool:
    stripped = text.strip()
    if not stripped:
        return False
    ch = stripped[0]
    cat = unicodedata.category(ch)
    return cat == "So" or ord(ch) > 0x1F000


def detect_registry_manifests(repo_root: Path) -> list[str]:
    return [name for name in REGISTRY_MANIFESTS if (repo_root / name).exists()]


def audit_single(path: Path, repo_root: Path, all_anchors: dict[Path, set[str]], has_registry: list[str]) -> FileAudit:
    res = FileAudit(path=path)
    raw = path.read_text(encoding="utf-8")
    prose, blocks = strip_fenced_blocks(raw)
    res.code_blocks = blocks
    res.anchors = extract_anchors(prose)
    all_anchors[path.resolve()] = res.anchors

    lines = prose.splitlines()

    # 1. Forbidden GFM tags
    if re.search(r"<(style|script)\b", prose, flags=re.IGNORECASE):
        res.errors.append("Contains <style> or <script> tag (GitHub strips these).")

    # 2. Deprecated dark/light hash hacks
    if "#gh-dark-mode-only" in prose or "#gh-light-mode-only" in prose:
        res.warnings.append("Uses deprecated #gh-dark-mode-only/#gh-light-mode-only; prefer <picture> with prefers-color-scheme.")

    # 3. <picture> dark/light pairing check
    for m in re.finditer(r"<picture\b[^>]*>(.*?)</picture>", prose, flags=re.IGNORECASE | re.DOTALL):
        inner = m.group(1)
        has_dark = "prefers-color-scheme: dark" in inner
        has_light = "prefers-color-scheme: light" in inner
        has_img = bool(re.search(r"<img\b", inner, flags=re.IGNORECASE))
        if not (has_dark and has_light and has_img):
            res.warnings.append("<picture> block should declare both dark and light prefers-color-scheme <source> tags plus a fallback <img>.")

    # 4. Missing alt text on <img>
    for idx, line in enumerate(lines, start=1):
        for m in re.finditer(r"<img\b([^>]*)>", line, flags=re.IGNORECASE):
            attrs = m.group(1)
            alt_m = re.search(r'\balt=["\']([^"\']*)["\']', attrs, flags=re.IGNORECASE)
            if not alt_m or not alt_m.group(1).strip():
                res.warnings.append(f"Line {idx}: <img> tag is missing non-empty alt text.")

    # 5. Badge count check
    badge_hits = re.findall(r"(?:img\.shields\.io|badgen\.net|badge\.fury\.io|codecov\.io/.*/badge|github\.com/.*/actions/workflows/.*badge\.svg)", prose, flags=re.IGNORECASE)
    if len(badge_hits) > MAX_BADGES:
        res.warnings.append(f"Found {len(badge_hits)} badges (recommended max: {MAX_BADGES}). Trim vanity badges.")

    # 6. Anti-slop banned clichés
    lower_prose = prose.lower()
    for phrase in BANNED_PHRASES:
        if phrase in lower_prose:
            res.warnings.append(f"Anti-slop cliché detected: {phrase!r}.")

    # 7. Emoji heading spam
    emoji_headings = 0
    for line in lines:
        m = re.match(r"^\s*#{1,6}\s+(.+)$", line)
        if m and starts_with_emoji(m.group(1)):
            emoji_headings += 1
    if emoji_headings >= 3:
        res.warnings.append(f"{emoji_headings} headings start with emojis; replace emoji-heading spam with crisp typography.")

    # 8. Above-the-fold expanded vertical TOC check (first 40 lines)
    top_slice = "\n".join(lines[:40])
    toc_bullets = re.findall(r"^\s*[-*]\s+\[[^\]]+\]\(#[^)]+\)", top_slice, flags=re.MULTILINE)
    if len(toc_bullets) >= 5 and "<details" not in top_slice.lower():
        res.warnings.append("Expanded vertical TOC in top 40 lines pushes the hook off-screen; use a 1-line Micro-Nav or collapsed <details> TOC.")

    # 9. Registry safety on primary README.md
    is_primary = path.name.lower() == "readme.md" and path.parent.resolve() == repo_root.resolve()
    rel_img_registry_warned = False

    # 10. Verify links, media sizes, and anchors
    refs = extract_references(prose)
    for line_no, kind, target in refs:
        if not target or target.startswith(("http://", "https://", "mailto:", "tel:", "data:")):
            continue

        if target.startswith("#"):
            slug = unquote(target[1:])
            if slug not in res.anchors:
                res.errors.append(f"Line {line_no}: Broken same-file anchor '#{slug}'.")
            continue

        file_part, _, frag = target.partition("#")
        file_part = unquote(file_part)
        if not file_part:
            continue
        resolved = (path.parent / file_part).resolve()

        if not resolved.exists():
            res.errors.append(f"Line {line_no}: Broken relative {kind} path '{target}'.")
            continue

        res.local_links.add(resolved)

        if is_primary and has_registry and kind == "img" and not rel_img_registry_warned:
            res.warnings.append(
                f"Repo has {', '.join(has_registry)}: relative image '{target}' in root README.md may break on npm/PyPI/crates.io (consider raw.githubusercontent.com URLs when publishing)."
            )
            rel_img_registry_warned = True

        # Check media bloat
        if resolved.is_file() and resolved.suffix.lower() in MEDIA_EXTS:
            size = resolved.stat().st_size
            if size > MAX_MEDIA_BYTES:
                mb = size / (1024 * 1024)
                res.warnings.append(f"Line {line_no}: Committed media '{target}' is {mb:.1f} MB (>2 MB bloats git clone; compress or host MP4 off-repo).")

        # Cross-file anchor check for markdown files
        if frag and resolved.is_file() and resolved.suffix.lower() == ".md":
            target_anchors = all_anchors.get(resolved)
            if target_anchors is None:
                t_prose, _ = strip_fenced_blocks(resolved.read_text(encoding="utf-8"))
                target_anchors = extract_anchors(t_prose)
                all_anchors[resolved] = target_anchors
            slug = unquote(frag)
            if slug not in target_anchors:
                res.errors.append(f"Line {line_no}: Broken cross-file anchor '{target}' (missing '#{slug}' in {resolved.name}).")

    return res


def normalize_code(lang: str, body: str) -> str:
    """Strip single-line comment variations so translated comments inside code blocks don't trigger false alarms."""
    cleaned = []
    for line in body.splitlines():
        s = line.strip()
        if not s:
            continue
        if lang in ("bash", "sh", "zsh", "shell", "python", "py", "yaml", "yml", "toml") and s.startswith("#"):
            continue
        if lang in ("js", "ts", "javascript", "typescript", "rust", "rs", "go", "c", "cpp", "java") and s.startswith("//"):
            continue
        cleaned.append(s)
    return "\n".join(cleaned)


def audit_multilocale(audits: list[FileAudit]) -> list[str]:
    issues: list[str] = []
    if len(audits) < 2:
        return issues

    paths = [a.path.resolve() for a in audits]
    # 1. Reciprocal switcher link check (accepts relative link OR absolute GitHub URL ending in filename)
    for a in audits:
        raw = a.path.read_text(encoding="utf-8")
        for other in paths:
            if other == a.path.resolve():
                continue
            if other not in a.local_links and other.name not in raw:
                issues.append(f"{a.path.as_posix()}: Missing language switcher link to {other.name}.")

    # 2. Code block parity vs primary (first file)
    base = audits[0]
    base_blocks = [normalize_code(lang, b) for lang, b in base.code_blocks if normalize_code(lang, b)]
    for other in audits[1:]:
        other_blocks = [normalize_code(lang, b) for lang, b in other.code_blocks if normalize_code(lang, b)]
        if len(other_blocks) != len(base_blocks):
            issues.append(
                f"{other.path.as_posix()}: Code block count ({len(other_blocks)}) differs from {base.path.name} ({len(base_blocks)}); check command/snippet parity."
            )
        else:
            for idx, (b1, b2) in enumerate(zip(base_blocks, other_blocks), start=1):
                if b1 != b2:
                    issues.append(
                        f"{other.path.as_posix()}: Code block #{idx} differs from {base.path.name}; verify CLI commands/flags did not drift."
                    )
    return issues


def main() -> int:
    parser = argparse.ArgumentParser(description="Audit GitHub README(s) for links, anchors, GFM safety, anti-slop, and i18n parity.")
    parser.add_argument("files", nargs="+", help="One or more README markdown files (pass primary first for i18n parity)")
    parser.add_argument("--repo-root", default=".", help="Repository root for manifest detection")
    parser.add_argument("--strict", action="store_true", help="Exit non-zero on warnings as well as errors")
    args = parser.parse_args()

    repo_root = Path(args.repo_root).resolve()
    has_registry = detect_registry_manifests(repo_root)
    all_anchors: dict[Path, set[str]] = {}
    audits: list[FileAudit] = []

    for f in args.files:
        p = Path(f)
        if not p.exists():
            print(f"ERROR: File not found: {f}", file=sys.stderr)
            return 1
        audits.append(audit_single(p, repo_root, all_anchors, has_registry))

    parity_warnings = audit_multilocale(audits)

    total_errors = 0
    total_warnings = len(parity_warnings)

    for a in audits:
        total_errors += len(a.errors)
        total_warnings += len(a.warnings)
        status = "PASS" if not a.errors and not a.warnings else ("FAIL" if a.errors else "WARN")
        print(f"\n[{status}] {a.path.as_posix()}")
        for e in a.errors:
            print(f"  ERROR: {e}")
        for w in a.warnings:
            print(f"  WARN:  {w}")

    if parity_warnings:
        print("\n[WARN] Multi-locale parity")
        for w in parity_warnings:
            print(f"  WARN:  {w}")

    print(f"\nSummary: {total_errors} error(s), {total_warnings} warning(s) across {len(audits)} file(s).")
    if total_errors > 0 or (args.strict and total_warnings > 0):
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
