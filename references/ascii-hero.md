# ASCII Hero Art Direction

An ASCII hero works when the grid itself belongs to the project. Dumping the repo name into `figlet` inside a 3-dot terminal box fails the swap test just like any other template.

Use `scripts/ascii_hero.py` so the ASCII grid compiles into crisp, transparent light/dark vector SVGs—zero `<text>` elements, zero OS monospace drift, zero subpixel block seams, and under 60 KB.

---

## 1. When ASCII fits (and when it doesn't)

Strong fit for CLIs, TUIs, compilers, parsers, protocols, databases, audio/DSP/networking tools, AI/agent runtimes, and retro or creative-coding repos—or whenever the user selects the ASCII option in Step 2.

Skip ASCII when the repo's brand already has a vector logotype, or when the archetype is **HN Purist / Systems** (which ships a plain `# name` heading with no banner).

---

## 2. Pass the swap test in ASCII

Do not just render the name in block letters and stop. Pair the wordmark with something only this repo has:
- **Domain glyphs:** build or texture the lettering out of characters from the project's input/output (`{}[]()` for a parser, `├─│╰` for a tree tool, `0x` hex bytes for a debugger).
- **Procedural ASCII scene:** use `canvas.fill_field(...)` with a density ramp (` .:-=+*#%@`) to draw the algorithm or signal (waves, interference, topography, packets, spectrum bars), then carve a clean breathing zone around the wordmark with `clear_halo=True`.
- **Real structure + wordmark:** a compact box-drawing query plan, pipeline, or state transition feeding directly into the name.

Three examples of the right specificity. **Do not reuse them:**
1. A parser/AST tool: the name rasterized from a display font using `{}[]()` glyphs (`mode="ramp"`, `ramp=" (){}[]"`).
2. A signal/DSP tool: a damped wave interference field in ` .:-=+*#%@` (`dim`/`muted`), with a two-tone `ansi_shadow` wordmark carved cleanly through the center via `clear_halo=True`.
3. A query planner: a 4-node box-drawing execution tree on the left whose output row flows into a `halfblock` wordmark on the right.

Leave out fake macOS window chrome (three dots), full outer card borders, taglines inside the SVG, and tiny `< 3`-row ASCII text.

---

## 3. Grid budget & phone readability

The hero sits inside `viewBox="0 0 840 H"` and shrinks to `358px` wide on phones:
- **Wordmark-forward heroes:** aim for **42–68 columns** (`10–18` rows). Keep `ansi_shadow` / `block` letters at least `5–6` rows tall (`scale_y=1` or `2` for very short names) and `halfblock` / `braille` font rasterizations at `target_rows=6..9`.
- **Scene + wordmark heroes:** keep the scene crisp at `56–76` columns (`12–18` rows) and use `clear_halo=True` (`pad_x=2, pad_y=1`) so the wordmark reads in under one second at phone width.
- **No tagline inside the ASCII SVG.** Put the positioning line in Markdown directly below `<picture>` so it can be read, searched, and translated.

---

## 4. Light & dark palettes and density ramps

`AsciiCanvas` stores `(char, role)` pairs (`ink`, `muted`, `dim`, `accent`, `accent2`) and compiles one drawing into both `hero-light.svg` and `hero-dark.svg`:
- **Light (`#ffffff`):** `ink` (`#18181b`) and `accent` carry the wordmark and focal edges; `muted` (`#52525b`) and `dim` (`#a1a1aa`) hold background fields and box-drawing scaffolding.
- **Dark (`#0d1117` and `#22272e`):** `ink` (`#f4f4f5`) pops cleanly, while `auto_dark_accent()` lifts dark brand accents so `ansi_shadow` drop shadows and highlights never sink into `#0d1117`.
- **Ramp contrast rule:** map high-density foreground characters (`#%@`) to `ink`/`accent` and sparse background characters (` .:-=+*`) to `dim`/`muted` so neither light nor dark mode washes out.

---

## 5. Authoring & QA workflow

1. Write a short, committed `assets/build_hero.py` in the target repo that imports `AsciiCanvas` and `make_palettes` from `scripts/ascii_hero.py` (or invokes `ascii_hero.py` CLI for pure text/color-map art).
2. Emit `assets/hero-light.svg`, `assets/hero-dark.svg`, and (when the repo has no social preview yet) `assets/social-preview.svg` via `canvas.write_pair(..., social_out="assets/social-preview.svg")`.
3. Check the pair and inspect the rendered contact sheet PNG across all 3 GitHub themes and both desktop/phone widths:

```bash
python3 scripts/check_hero_svg.py assets/hero-light.svg assets/hero-dark.svg --sheet /tmp/hero-sheet.svg
```

Open the generated sheet image and check:
- Can you read the repo name in 1 second at 358px phone width?
- Are `█` blocks and `╔ ═ ║ ╚ ╝` shadow joins completely seamless with zero hairlines?
- Do both light (`#ffffff`) and dark (`#0d1117` / `#22272e`) panels have balanced contrast?
