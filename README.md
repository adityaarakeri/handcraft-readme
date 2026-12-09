# handcraft-readme

An agent skill that writes GitHub READMEs from what is actually in the repo. It reads the
manifests, entrypoints, and tests first, picks one of five page archetypes, puts real proof
above the fold, and refuses to invent a command, flag, link, or benchmark number.

Part of [Astack](https://github.com/adityaarakeri/Astack). Pairs with `humanize-content` for
the prose and `handcraft-html` when the docs outgrow a README.

## Install

```bash
# Claude Code
/plugin install handcraft-readme --marketplace adityaarakeri/Astack

# Codex, Cursor, OpenCode, Copilot
npx skills add adityaarakeri/handcraft-readme
```

Then ask your agent to write, rewrite, or localize a README.

## What it does

1. **Repo forensics.** Finds the shortest real install-and-run command, any measured proof,
   and the existing brand colors. On an existing README it inventories what must survive
   (sponsors, citations, translations, live badges) before touching anything.
2. **One archetype.** CLI, library, self-hosted app, AI/agent, or no-banner systems page.
   Never a mix.
3. **Above the fold.** Hero, one-line positioning, a short nav, at most five badges, one
   proof artifact, a quickstart that works verbatim.
4. **Assets.** Generates light and dark SVG pairs so the page looks right in every GitHub
   theme.
5. **Copy.** Strips launch-page filler and keeps comparison tables narrow enough for phones.
   Translations keep code blocks identical across locales and handle CJK and RTL.
6. **Audit.** Runs the bundled checker and fixes what it reports.

## Scripts

Python 3.9+, standard library only. Each generator prints a ready-to-paste `<picture>` block.

| Script | Output |
|---|---|
| `scripts/gen_hero_svg.py` | Hero banner, four styles: `swiss`, `terminal`, `blueprint`, `editorial` |
| `scripts/gen_chart_svg.py` | Horizontal benchmark bar chart from numbers you measured |
| `scripts/gen_social_card.py` | 1280×640 social preview (PNG too, if `rsvg-convert` or `magick` is installed) |
| `scripts/audit_readme.py` | Links, anchors, badge count, filler words, media size, registry-safe URLs, locale parity |

The audit works on its own, on any README:

```bash
python3 scripts/audit_readme.py README.md README.zh-CN.md
```

## Layout

```text
SKILL.md        the six-step workflow the agent follows
references/     archetypes, GitHub rendering rules, copy rules, i18n
scripts/        generators and the audit
```

## License

[MIT](LICENSE)
