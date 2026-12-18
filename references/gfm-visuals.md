# GitHub-Flavored Markdown (GFM) & Visual Engineering

GitHub's Markdown renderer has strict quirks and hidden superpowers. Follow these rules so READMEs render cleanly across GitHub Light, Dark Default, Dark Dimmed, mobile viewports, and package registries.

---

## 1. Adaptive Light & Dark Images (`<picture>`)

Always use `<picture>` with `prefers-color-scheme` rather than deprecated `#gh-dark-mode-only` hacks (which break outside GitHub and leave duplicate images in some renderers):

```html
<div align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./assets/hero-dark.svg" />
    <source media="(prefers-color-scheme: light)" srcset="./assets/hero-light.svg" />
    <img alt="mytool — Fast local SQLite sync" src="./assets/hero-light.svg" width="760" />
  </picture>
</div>
```

### Critical SVG Constraints on GitHub
1. **Transparent backgrounds always:** GitHub has *multiple* dark modes (`#0d1117` Dark Default, `#22272e` Dark Dimmed, `#0a0c10` High Contrast). A transparent SVG blends seamlessly on all of them; a hardcoded `#0d1117` rectangle creates an ugly dark box seam on Dark Dimmed.
2. **No external web fonts:** GitHub proxies SVGs through `camo` with strict CSP—`@import url(...)` and Google Fonts are stripped silently and fall back to serif. For a hero, outline the lettering into paths (`scripts/outline_text.py`). For small chart labels, use explicit system font stacks:
   - Sans: `-apple-system, BlinkMacSystemFont, "Segoe UI", Helvetica, Arial, sans-serif`
   - Mono: `ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace`
   - Serif: `Georgia, "Times New Roman", serif`
3. **No `<script>`, `<style>` outside SVG, or `<foreignObject>`:** GitHub strips `<style>` and `<script>` from Markdown HTML and blocks unsafe SVG features. Use inline SVG attributes (`fill`, `stroke`, `font-family`) exclusively.
4. **Always set explicit `width` and `alt`** on `<img>` so the page doesn't jump during load and degrades gracefully on screen readers.

---

## 2. Centered Header & Tiered Navigation

### Short / Medium README (< ~200 lines) — Inline Micro-Nav Only
Keep the entire header tight (banner + 1-line pitch + switcher if multilingual + 1-line Micro-Nav + ≤ 5 badges):

```html
<div align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./assets/hero-dark.svg" />
    <source media="(prefers-color-scheme: light)" srcset="./assets/hero-light.svg" />
    <img alt="mytool" src="./assets/hero-light.svg" width="720" />
  </picture>

  <p><strong>An extremely fast local SQLite sync engine, written in Rust.</strong></p>

  <p>
    <a href="#quickstart">Quickstart</a> &middot;
    <a href="#benchmarks">Benchmarks</a> &middot;
    <a href="#comparison">Comparison</a> &middot;
    <a href="./docs/guide.md">Docs</a>
  </p>
</div>
```

### Long / Reference-Heavy README (200+ lines) — Micro-Nav + Collapsed TOC
Keep the 1-line Micro-Nav above the fold so the first screen stays sharp, then add a collapsible `<details>` TOC *below* the Proof Artifact / Quickstart:

```html
<details>
<summary><strong>Table of Contents</strong></summary>

- [Quickstart](#quickstart)
- [Architecture](#architecture)
- [Configuration](#configuration)
- [Benchmarks](#benchmarks)
- [Contributing](#contributing)

</details>
```

**Never** place an expanded 12-line vertical TOC above the Proof Artifact or Quickstart.

---

## 3. Badges (Strict Cap: 3–5 Max)

Badges should carry live, verifiable signal—never decorate the header with 14 shields.
- **High-signal badges:** Latest release/package version, CI build status, License, Downloads/Stars (only if meaningful).
- **Consistent style:** Pick one shields.io style across all badges (e.g., `style=flat-square` or `style=flat`) and keep colors restrained.
- **No broken or vanity badges:** Never add "Made with Love", "PRs Welcome", or fake coverage badges unless backed by a real CI link.

---

## 4. Zero-Bloat Media Hierarchy

Never commit multi-megabyte GIFs into git history—every `git clone` pays that tax forever.

| Priority | Format | When to Use | Size Target |
| :--- | :--- | :--- | :--- |
| 1 | **Vector SVG** | Hero banners, benchmark charts, architecture diagrams, crisp terminal frames | < 60 KB |
| 2 | **GitHub-hosted `.mp4`** | Rich UI walkthroughs or multi-step CLI demos (auto-plays inline, zero git bloat when hosted via GitHub Releases or issue attachment URLs) | Any (off-repo) |
| 3 | **Optimized WebP / PNG** | Static product screenshots (pair light + dark with `<picture>`) | < 250 KB |
| 4 | **Optimized GIF** | Short 3–6s loops only when MP4 isn't possible (use palette optimization, 12–15 fps, max 900px wide) | < 1.5 MB |

*(The audit script flags any committed media asset > 2 MB.)*

---

## 5. Mobile-Safe Layout (390px Viewport)

A large share of viral clicks arrive from X, Reddit, and Slack mobile apps.
- **Avoid multi-column HTML `<table>` feature grids** with wide images or paragraphs inside `<td>` cells—they break mobile layouts and force horizontal scrolling. Use vertical sections or compact 2-image side-by-side comparisons at most.
- **Keep Markdown tables ≤ 4–5 narrow columns** with terse cells (`Yes` / `No` / `0.4s`, not full paragraphs).
- **Keep code lines ≤ 80–90 characters** so Quickstart snippets don't horizontally scroll off mobile screens.

---

## 6. Progressive Disclosure & GFM Callouts

- Put long CLI flag matrices, environment variable lists, Docker Compose files, and benchmark hardware methodology inside `<details><summary>...</summary></details>` (remember the blank line after `</summary>` so Markdown renders inside it!).
- Use GitHub Alerts sparingly (max 1–2 per README) for genuine prerequisites or warnings:
  ```markdown
  > [!NOTE]
  > Requires Node.js 20+ or Bun 1.1+.
  ```
- **Mermaid diagrams:** Keep to ≤ 8 nodes, prefer `flowchart LR` or `flowchart TD`, quote node labels containing parentheses/brackets, and never rely on custom CSS themes inside Mermaid that clash with dark mode.

---

## 7. Package Registry Compatibility (npm, PyPI, crates.io, Docker Hub)

When `package.json`, `pyproject.toml`, or `Cargo.toml` indicates the README is published to a package registry:
1. **Relative links break on PyPI and crates.io** (and often on npmjs.com). Point image `src`/`srcset`, docs links, and language switcher links to absolute `https://raw.githubusercontent.com/<org>/<repo>/main/...` or `https://github.com/<org>/<repo>/blob/main/...` URLs when a GitHub remote is known—or flag relative paths clearly so the maintainer knows before publishing.
2. **Don't rely solely on GitHub-only syntax for critical info:** `<picture>` falls back gracefully to its inner `<img>` (so always set the `<img>` `src` to the high-contrast light version!). Keep GitHub Alerts (`> [!TIP]`) readable as normal blockquotes if rendered on a non-GFM parser.
