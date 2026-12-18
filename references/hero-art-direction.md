# Hero Art Direction

A banner looks generated when it would still work with another repo's name in it. System font,
rounded frame, accent bar, tagline: nothing there came from the project. Draw each hero from
scratch, from something only this repo has.

No idea worth drawing? Ship a plain `# name` heading. That beats a generic banner.

---

## 1. Collect raw material

From the Step 1 forensics, write down 5+ specific things you could **see**:
- What goes in and what comes out (a file format, a log line, a wire frame, a query plan)
- The shape of the core algorithm or data structure as the code implements it
- Notation, marks, or instruments used by people in this field
- What the name literally means, or what its letters could do
- Real output, real numbers, real defaults from the repo

"Fast", "simple", "AI", and "developer" are not things you can see. Skip them. Also skip the
symbols everyone uses for them: lightning bolts, rockets, brains, sparkles, node networks,
glowing orbs, circuit traces, hexagons.

If the repo has a logo or brand, start there and keep its colors and typeface.

## 2. Draft distinct options, pass the swap test, let the user pick

Write 2–3 one-sentence options: *"The banner shows ___, because this repo ___."* Make them different in
kind, not layouts of one idea—and include an **ASCII Hero SVG** option (`references/ascii-hero.md`)
alongside **Custom Vector SVG** and **Plain `# name` heading** when ASCII fits the project:
- the name **undergoes** what the tool does (vector or domain-glyph ASCII)
- the tool's **real output or signal** is the picture, and the name sits inside it
- one **object or notation** from the field, drawn large

Filter every option with the **swap test**: put a competitor's name in it. If it still makes sense, drop it.
If none survives, use a plain `# name` heading.

Present the surviving options to the user with a brief 1-line recommendation so they can choose based
on their understanding of the repo (unless the user already picked a hero style/medium or asked you to decide).

Three examples, to show how specific to be. **Do not reuse them:**
- A deduplicating backup tool: the name set with its repeated letters drawn once, and thin
  leaders running to every place they recur.
- A rate limiter: a row of ticks for incoming requests, with the gaps where it refused some
  spelling out the name.
- This skill: a hyped headline crossed out in red pencil, only the name marked "stet".

## 3. Choose type on purpose

Outline the lettering, since GitHub will not load web fonts and `<text>` falls back to the
reader's system font:

```bash
uv run scripts/outline_text.py --font Face.ttf --text mytool --size 90 --x 20 --y 110
```

- Pick a face for a reason that comes from the concept. If the reason is "clean and modern",
  keep looking. Avoid Inter, Geist, Space Grotesk, and Poppins unless they are the brand.
- `github.com/google/fonts` has OFL faces as raw files (`ofl/<family>/`). Download to a temp
  folder. Do not commit the font, and do not outline one whose license forbids it.
- `--split` gives one path per letter, so you can cut, shift, or recolor them.
- Offline, or no font you may use? Draw the letters yourself as paths, or use a plain heading.
- No `uv`? Use `pip install uharfbuzz` in a virtualenv and run it with `python3`.

## 4. Draw it

Write the SVG by hand, or write a short script when the drawing has repetition, data, or
irregular marks. Commit that script beside the SVG so the banner can be changed later.

- **Canvas:** `viewBox` 840 wide, 160 to 280 tall, transparent background.
- **One idea, one focal point.** The name is readable first and fills most of the width, or
  shares it with the drawing. Delete anything you cannot explain from the concept.
- **Color:** ink plus one or two colors that the subject gives you. Retune each for dark mode,
  since a color that works on white is usually too dark on `#0d1117`.
- **No tagline inside the SVG.** It goes in Markdown below, where it can be read, searched,
  and translated.
- **Nothing under 22px in the 840 viewBox.** It shrinks to about 9px on a phone.

**Template tells to leave out:** a frame or card around everything, accent bars, short
underlines below the name, pill tags, fake window chrome, decorative grids, corner ticks,
gradients, glows, and small spaced-out capitals.

## 5. Look at it

```bash
python3 scripts/check_hero_svg.py assets/hero-light.svg assets/hero-dark.svg --sheet /tmp/hero-sheet.svg
```

Fix the errors. Fix each warning, or have a reason from the concept. Passing only means
nothing obvious is wrong (it cannot see a frame drawn as a `<path>`, or poor contrast), so **open the contact sheet image** and ask:
1. Is the name readable in one second at phone width?
2. Does anything collide, clip, or sit slightly off?
3. Does it pass the swap test now that it is drawn?
4. What is the weakest element? Remove or redraw it, then render again.

If you cannot view images, say so, give the user the sheet path, and ask them to check these four
points. Do not claim you looked.

Expect at least two rounds. Reuse the finished drawing for the 1280×640 social preview, on a
solid background.
