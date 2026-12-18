---
name: handcraft-readme
description: >
  Create viral-grade, high-signal GitHub README pages (and multi-language README suites) that look
  and read like top open-source launches instead of AI boilerplate. Handles repo forensics,
  archetype selection, above-the-fold proof design, adaptive light/dark SVG hero banners and
  benchmark charts, tiered navigation, package-registry safety (npm/PyPI/crates.io), multi-language
  transcreation (including CJK and RTL), and automated README auditing. Use whenever the user asks
  to write, rewrite, polish, localize, or upgrade a README, launch page, or GitHub repo front page.
---

# Handcraft README

Build GitHub READMEs that earn stars in the first 10 seconds and get screenshotted on X, Hacker News, and Reddit. Three rules govern every page: **show proof before hype**, **match the repo's real audience and identity**, and **never hallucinate a single command, flag, link, or benchmark**.

Work through the six steps in order. Never skip Step 1 (Repo Forensics) or Step 6 (Audit & Visual QA).

**Paths:** every `scripts/...` and `references/...` path below is relative to this skill's own folder (the one containing this `SKILL.md`), not the repo you are writing a README for. Read references from there, and run scripts by their full path from the target repo's root so `--out-dir assets` lands in that repo. The scripts need only Python 3.9+ and the standard library, except `outline_text.py`, which `uv run` gives its one dependency.

---

## Step 1: Repo Forensics & Mode Detection

Inspect the repository before writing a single word. Read manifest files (`package.json`, `pyproject.toml`, `Cargo.toml`, `go.mod`, `Makefile`, `Dockerfile`), entrypoints/CLI parsers, examples, tests, benchmarks, existing assets/logos, and any existing `README*.md`.

Extract and write down (briefly, in your working notes):
1. **Mode:**
   - **Greenfield:** No README or stub only.
   - **Surgical Glow-Up:** Existing README has real content. Build a **Preserve Inventory** of sponsors, BibTeX citations, translations, contributor sections, badges with live URLs, legal notices, and external doc links so nothing important gets accidentally deleted.
2. **The Sharp Wedge:** What existing tool/pain does this replace, simplify, or 10x? What is the concrete 1-sentence thesis?
3. **The 30-Second Aha Moment:** The shortest real, copy-pasteable install + run command (or 5–10 line code block) verified directly from the codebase.
4. **Hard Proof Available:** Real benchmarks, binary/bundle size, dependency count, LOC, real CLI output, or existing screenshots/recordings. Never invent numbers or features—if strong proof is missing, either run a local example from the repo or leave a crisp labeled placeholder slot and tell the user.
5. **Existing Brand Identity:** Check for existing logos, favicons, docs CSS/Tailwind config, or accent hex colors. **Inherit the repo's real brand before inventing a new visual style.**
6. **Distribution & Maturity Context:**
   - Does it publish to **npm, PyPI, crates.io, or Docker Hub**? (Triggers registry-safe link rules in `references/gfm-visuals.md`.)
   - Repo stage: brand-new launch vs. established project. (Never slap Star History charts or "Enterprise Sponsors" onto a brand-new repo.)

---

## Step 2: Lock Archetype, Hero Concept & Languages

Settle three decisions. If the user already specified them, don't re-ask. If the repo makes the best defaults obvious and the user wants you to just build it, state your chosen defaults in one line and proceed; if ambiguous, ask once concisely.

### A. Archetype (read `references/archetypes.md`)
Pick **one**—never mash templates together:
1. **CLI / DevTool** (`uv`, `ripgrep`, `fzf`) — 1-line install, terminal proof, benchmark bar chart, tight subcommand table.
2. **Library / SDK** (`hono`, `pydantic`, `zod`) — Hero drawn for this repo, 8-line "hello wow" code snippet, honest comparison matrix.
3. **UI / Self-Hosted App** (`excalidraw`, `n8n`, `zed`) — Full-width screenshot/video above the fold, 1-command local/Docker launch, compact feature visuals.
4. **AI / Agent / Model** (`ollama`, `vllm`, `browser-use`) — Real output GIF/MP4, clean Mermaid/SVG architecture, provider/model matrix, evals, citation.
5. **HN Purist / Systems** (`sqlite`, `htmx`, `ghostty`) — **No banner, zero hype.** Immediate code/usage, tight engineering prose, maximum signal-to-noise.

### B. Hero Medium & Concept (skip for HN Purist)
**Read `references/hero-art-direction.md` (and `references/ascii-hero.md` when ASCII fits) before proposing or drawing anything.** Every hero is built from something only this repo has and must pass the swap test (drop any concept that would still work with a competitor's name in it).

Unless the user already specified a hero medium/concept or asked you to choose without asking, **present 2–3 distinct, repo-specific hero options** so the user can choose based on their understanding of the repo:
- **Option 1 — Custom Vector SVG:** 1-sentence repo-specific visual concept (`references/hero-art-direction.md`).
- **Option 2 — ASCII Hero SVG:** 1-sentence repo-specific ASCII concept (`references/ascii-hero.md`, compiled with `scripts/ascii_hero.py`).
- **Option 3 — Plain `# name` heading:** minimalist, zero banner.

Give a brief 1-line recommendation grounded in Step 1 forensics and wait for the user's pick (or proceed directly if the user already locked a direction).

### C. Language Plan (read `references/i18n.md` whenever non-English or multilingual is requested)
- **Single native language:** Write primary `README.md` directly in that language with native developer idioms.
- **Multilingual suite:** Primary `README.md` + linked localized files (`README.<locale>.md` in root for 1–3 translations; `docs/i18n/README.<locale>.md` for 4+ translations).

---

## Step 3: Engineer the Above-the-Fold "Star Zone" (First 1.5 Screens)

Read `references/gfm-visuals.md`. Every non-purist README follows this tight vertical rhythm above the fold:

1. **Hero (optional for HN Purist):** Centered `<picture>` serving adaptive light + dark transparent-background SVGs (so GitHub Light, Dark Default, and Dark Dimmed all look seamless). Keep SVG visuals language-agnostic (wordmark + mark, no translated essays inside SVGs).
2. **One-Sentence Positioning (≤ 15 words):** Concrete mechanism + outcome. Put localized taglines in native Markdown directly below the hero.
3. **Language Switcher (if multilingual):** Single compact line using autonyms (`**English** · [简体中文](...) · [日本語](...)`), no country flags. Use absolute GitHub URLs if publishing to npm/PyPI/crates.io.
4. **Tiered Navigation + Badge Cap:**
   - **Short/Medium README (< ~200 lines):** 1-line inline Micro-Nav (`Quickstart · Benchmarks · Comparison · Docs`) + **at most 3–5 high-signal badges** (version, CI, license, downloads). Never put a vertical bulleted TOC above the fold.
   - **Long README (200+ lines):** Keep the 1-line Micro-Nav above the fold and place a collapsed `<details><summary>Table of Contents</summary>` below the Proof Artifact / Quickstart.
5. **The Proof Artifact (Above the fold!):** One screenshot-worthy centerpiece:
   - Real demo `.mp4` / optimized `.gif` (see zero-bloat media rules in `references/gfm-visuals.md`)
   - Real terminal capture SVG
   - `uv`/`ruff`-style horizontal benchmark chart SVG (generated with `scripts/gen_chart_svg.py`)
   - Compact side-by-side Before/After code diff
6. **The 30-Second Quickstart:** Copy-pasteable install + first-run command that works verbatim (`uvx`, `npx`, `brew`, `cargo`, `docker run`, etc.).

---

## Step 4: Generate Visual Assets (When Helpful)

Heroes are drawn per repo. Charts come from a script. Both ship as transparent light/dark SVG pairs inside `<picture>`:

- **Hero Banner (Light + Dark SVGs):**
  - **Custom Vector Hero:** Draw the Step 2 concept yourself, following `references/hero-art-direction.md`. Outline the lettering from a typeface chosen for the concept, then check the pair and open the contact sheet it renders:
    ```bash
    uv run scripts/outline_text.py --font Face.ttf --text "mytool" --size 90 --x 20 --y 110
    python3 scripts/check_hero_svg.py assets/hero-light.svg assets/hero-dark.svg --sheet /tmp/hero-sheet.svg
    ```
  - **ASCII Hero SVG:** Following `references/ascii-hero.md`, compose the Step 2 ASCII concept in a committed `assets/build_hero.py` using `AsciiCanvas` from `scripts/ascii_hero.py` (or compile raw ASCII + color maps via its CLI), emit `assets/hero-light.svg` + `assets/hero-dark.svg` (and `assets/social-preview.svg`), then verify with `check_hero_svg.py`.
  Do not use `scripts/gen_hero_svg.py` for a finished README. Its four fixed templates look the same on every repo. It is only for a throwaway placeholder the user asked for.
- **Benchmark Bar Chart (Light + Dark SVGs):**
  ```bash
  python3 scripts/gen_chart_svg.py \
    --title "Cold install time (seconds, lower is better)" \
    --unit "s" \
    --direction lower \
    --data '[{"label":"mytool","value":0.42,"highlight":true},{"label":"tool-b","value":4.8},{"label":"tool-c","value":11.2}]' \
    --out-dir assets
  ```
- **GitHub Social Preview (`og:image`, 1280×640):** Reuse the hero drawing, scaled up on a solid background. Only when the README has no hero, use the text card:
  ```bash
  python3 scripts/gen_social_card.py \
    --name "mytool" \
    --tagline "Fast local SQLite sync in one static binary" \
    --accent "#e11d48" \
    --out assets/social-preview.svg
  ```
  *(If `rsvg-convert` or `magick` is installed, also emit `assets/social-preview.png` for direct upload to GitHub Settings → Social Preview.)*

Never generate fake benchmarks. Only run `gen_chart_svg.py` on real measured numbers from the repo or user.

---

## Step 5: Write Scannable, Human Copy (and Transcreate Locales)

Read `references/copywriting-anti-slop.md` (and `references/i18n.md` if multilingual).

- **Lead with a sharp 2-sentence thesis** when useful ("Why this exists" — the concrete tradeoff or failure mode you're fixing).
- **Show, don't bullet-list:** Replace 15 emoji bullets with 3–5 code-backed or visual capabilities.
- **Honest comparison table:** Compare against 2–3 real alternatives and admit where alternatives win. Keep tables compact (≤ 4–5 columns) so they survive 390px mobile viewports.
- **Progressive disclosure:** Move long CLI flag tables, env var references, Docker Compose files, and benchmark methodology into `<details><summary>` blocks.
- **Human + Coding-Agent readable:** Clean heading hierarchy, exact copyable fenced commands with language tags, unambiguous prerequisites.
- **Anti-slop pass:** Strip banned buzzwords (*blazingly fast, supercharge, seamless, next-gen, revolutionize, empower, elevate, unlock*), remove emoji-bullet spam in headings/lists, and trim generic filler (fake roadmaps, empty acknowledgements).
- **Transcreation (if multilingual):** Re-craft headlines and prose idiomatically per language while keeping all code blocks, CLI flags, API identifiers, and numbers byte-for-byte identical across locales. Handle RTL (`dir="rtl"` prose + `dir="ltr"` code blocks) for Arabic/Hebrew/Persian/Urdu.

---

## Step 6: Audit, Visual QA & Launch Polish

1. **Run the automated audit script** on every generated/updated README:
   ```bash
   python3 scripts/audit_readme.py README.md
   ```
   For multilingual suites, pass all locale files together so it verifies reciprocal switchers, localized `#anchor` targets, relative asset paths, and cross-locale code-block parity:
   ```bash
   python3 scripts/audit_readme.py README.md README.zh-CN.md README.ja.md
   ```
   Fix every reported error before shipping.
2. **Visual QA on generated SVGs:** If you generated any SVG banner or chart, render it to PNG (e.g., via `rsvg-convert`, `qlmanage -t`, or headless browser if available) or inspect SVG coordinates/text lengths to confirm zero text clipping, overlap, or contrast defects in both light and dark modes. For the hero, this means looking at the `check_hero_svg.py` contact sheet image, not just a passing check.
3. **Deliver with a compact "Repo Launch Polish" snippet** (3–5 lines in your final message, outside the README):
   - Suggested GitHub **About** one-liner (≤ 120 chars)
   - Suggested 5–8 **GitHub Topics**
   - Path to the Social Preview asset (if generated) and any placeholder slots that still need a real recording/screenshot from the user.

---

## Reference Files & Scripts

- `references/archetypes.md` — Detailed blueprints for all 5 README archetypes. Read in Step 2.
- `references/gfm-visuals.md` — GitHub Markdown rendering constraints, dark/light `<picture>`, tiered navigation, mobile tables, zero-bloat media, and npm/PyPI/crates.io rules. Read in Step 3.
- `references/copywriting-anti-slop.md` — Hook patterns, per-language banned cliché lists, and final QA checklist. Read in Step 5.
- `references/i18n.md` — Multilingual architecture, autonym switchers, transcreation rules, CJK/RTL formatting, and cross-locale parity. Read whenever writing non-English or multilingual READMEs.
- `references/hero-art-direction.md` — How to find, draw, and judge a hero that belongs to one repo. Read in Step 2, before any hero work.
- `references/ascii-hero.md` — Craft rules, grid/phone budgets, and palette ramps for ASCII Hero SVGs. Read in Step 2 when proposing or building an ASCII hero.
- `scripts/ascii_hero.py` — Deterministic `AsciiCanvas` composer and hybrid vector SVG compiler (blocks, Braille, box-drawing, font rasterizer, and raw `.txt` compiler).
- `scripts/outline_text.py` — Any font file to SVG paths, with kerning. Run with `uv run`.
- `scripts/check_hero_svg.py` — Flags GitHub-breaking SVG and template tells, and renders a contact sheet on three GitHub themes at two widths.
- `scripts/gen_hero_svg.py` — Four fixed templates. Placeholder use only.
- `scripts/gen_chart_svg.py` — Light + dark horizontal benchmark bar-chart SVG generator.
- `scripts/gen_social_card.py` — 1280×640 GitHub Social Preview (`og:image`) generator.
- `scripts/audit_readme.py` — Link, anchor, badge, anti-slop, media-bloat, registry, and i18n parity auditor.
