<div align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./assets/hero-dark.svg" />
    <source media="(prefers-color-scheme: light)" srcset="./assets/hero-light.svg" />
    <img alt="handcraft-readme: READMEs built from what the repo actually contains" src="./assets/hero-light.svg" width="740" />
  </picture>

  <p><strong>An agent skill that writes GitHub READMEs from repo evidence, then audits them.</strong></p>

  <p>
    <a href="#install">Install</a> &middot;
    <a href="#what-the-audit-catches">What the audit catches</a> &middot;
    <a href="#how-it-works">How it works</a> &middot;
    <a href="#scripts">Scripts</a>
  </p>
</div>

Ask an agent for a README and you usually get the same page: a rocket emoji on every
heading, six badges, the same five adjectives, and an install command for a flag that
doesn't exist.
This skill makes the agent read the manifests, entrypoints, and tests first, write only
commands it can point to in the code, and run an audit before handing anything back.

## What the audit catches

[`examples/generated-README.md`](examples/generated-README.md) is the kind of page agents
write by default. It opens like this:

```markdown
# 🚀 FastSync

A next-gen, blazingly fast sync engine that will supercharge your workflow
and seamlessly connect your data.

## 📚 Table of Contents
- [Features](#features)
```

Run the audit on it:

```bash
python3 scripts/audit_readme.py examples/generated-README.md
```

```text
[FAIL] examples/generated-README.md
  ERROR: Line 8: Broken same-file anchor '#features'.
  ERROR: Line 9: Broken same-file anchor '#installation'.
  ERROR: Line 10: Broken same-file anchor '#usage'.
  ERROR: Line 11: Broken same-file anchor '#contributing'.
  ERROR: Line 17: Broken relative link path 'docs/install.md'.
  ERROR: Line 20: Broken relative img path 'assets/demo.gif'.
  WARN:  Line 20: <img> tag is missing non-empty alt text.
  WARN:  Found 6 badges (recommended max: 5). Trim vanity badges.
  WARN:  Anti-slop cliché detected: 'blazingly fast'.
  WARN:  Anti-slop cliché detected: 'supercharge'.
  WARN:  Anti-slop cliché detected: 'seamless'.
  WARN:  Anti-slop cliché detected: 'seamlessly'.
  WARN:  Anti-slop cliché detected: 'next-gen'.
  WARN:  Anti-slop cliché detected: 'unlock the power of'.
  WARN:  5 headings start with emojis; replace emoji-heading spam with crisp typography.

Summary: 6 error(s), 9 warning(s) across 1 file(s).
```

The first four errors are the easy ones to miss. GitHub drops the emoji from a heading's
anchor but keeps the space after it, so `## ✨ Features` lives at `#-features`, and every link
in that table of contents goes nowhere.

## Install

```bash
# Claude Code
/plugin install handcraft-readme --marketplace adityaarakeri/Astack

# Codex, Cursor, OpenCode, Copilot
npx skills add adityaarakeri/handcraft-readme
```

Then ask your agent to write, rewrite, or translate a README. The audit also runs on its
own, on any README, with nothing to install but Python 3.9+:

```bash
python3 scripts/audit_readme.py README.md
```

## How it works

1. **Forensics.** Finds the shortest real install-and-run path, any measured proof, and
   existing brand colors. On an existing README, it lists what must survive first: sponsors,
   citations, translations, live badges.
2. **Archetype.** Picks one of five: CLI, library, self-hosted app, AI/agent, or a plain
   systems page with no banner.
3. **Above the fold.** Hero, a positioning line under 15 words, a one-line nav, at most five
   badges, one piece of proof, a quickstart that works verbatim.
4. **Assets.** Light and dark SVG pairs with transparent backgrounds, so they sit right on
   every GitHub theme.
5. **Copy.** Cuts filler and keeps tables narrow enough for a phone. Translations keep code
   blocks byte-identical and handle CJK and right-to-left text.
6. **Audit.** Runs the checker, fixes every error, and renders any generated SVG to look for
   clipped text.

It will not invent a benchmark. With no measured numbers, it leaves a labeled placeholder and
tells you what to measure.

## Scripts

Standard library only, except `outline_text.py`. The chart and placeholder
generators print a `<picture>` block ready to paste.

| Script | Output |
|---|---|
| `ascii_hero.py` | Deterministic ASCII canvas & hybrid vector SVG compiler (blocks, Braille, box-drawing, font rasterizer) |
| `outline_text.py` | Text in any font file as an SVG path (`uv run` fetches `uharfbuzz`) |
| `check_hero_svg.py` | Flags template tells in a banner, renders it on three GitHub themes at two widths |
| `gen_hero_svg.py` | Plain placeholder banner from four fixed templates |
| `gen_chart_svg.py` | Horizontal bar chart from numbers you measured |
| `gen_social_card.py` | 1280×640 social preview, plus a PNG if `rsvg-convert` or `magick` exists |
| `audit_readme.py` | Links, anchors, badges, filler phrases, media size, registry URLs, locale parity |

Banners are drawn per repo, not picked from a template. The agent drafts repo-specific options—custom vector SVG, ASCII hero SVG ([`references/ascii-hero.md`](references/ascii-hero.md)), or a plain heading—drops any that would still work with another project's name on it, and lets you choose based on your understanding of the repo. The one above is a hyped headline after an editor got to it ("stet" means "let it stand"), drawn by [`assets/build_hero.py`](assets/build_hero.py). The method is in [`references/hero-art-direction.md`](references/hero-art-direction.md).

<details>
<summary><strong>Benchmark chart example</strong></summary>

```bash
python3 scripts/gen_chart_svg.py \
  --title "Cold install time (seconds, lower is better)" \
  --unit s --direction lower --out-dir assets \
  --data '[{"label":"mytool","value":0.42,"highlight":true},
           {"label":"other","value":4.8}]'
```

</details>

## When to use something else

- Docs that outgrow one page (API references, runbooks): use
  [`handcraft-html`](https://github.com/adityaarakeri/handcraft-html).
- Prose that still reads as generated after the structure is right: run
  [`humanize-content`](https://github.com/adityaarakeri/humanize-content) over it.
- A README needed in under a minute: this skill reads the repo first, so it is slower than
  asking for a template.

## Layout

```text
SKILL.md        the six-step workflow the agent follows
references/     archetypes, banner art direction, GitHub rendering rules, copy rules, i18n
scripts/        generators and the audit
examples/       the generated README audited above
assets/         this README's banner, its source, and social preview
```

Part of [Astack](https://github.com/adityaarakeri/Astack). [MIT](LICENSE) licensed.
