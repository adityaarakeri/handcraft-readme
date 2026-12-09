# Copywriting, Viral Framing & Anti-Slop Playbook

Visual polish gets a stranger to pause for 2 seconds. Concrete, opinionated, human writing gets them to star, install, and share.

---

## 1. The Positioning Formula (First Sentence)

Your one-line pitch must fit in **≤ 15 words** and pair **what it is** with **the concrete mechanism or wedge**.

- **Weak (AI brochure):** *"A next-generation, AI-powered toolkit designed to seamlessly supercharge modern developer workflows."*
- **Strong (concrete wedge):** *"An extremely fast Python package and project manager, written in Rust."*
- **Strong (concrete outcome):** *"Turn any OpenAPI spec into a typed, zero-dependency TypeScript client in one command."*
- **Strong (sharp contrast):** *"Self-hosted cron monitoring in a single 12 MB binary—no Redis, no Postgres required."*

---

## 2. Thesis Over Feature Laundry Lists

Most READMEs drown readers in 15 generic bullet points ("Fast", "Easy to use", "Cross-platform", "Extensible"). Replace filler bullets with:
1. **A 2–3 sentence thesis** naming the concrete pain or tradeoff: *"Existing X tools boot a 400 MB runtime and take 6 seconds per run. `<name>` compiles the hot path to native code and runs in 40 ms."*
2. **3–5 concrete capabilities**, each immediately proven with a 3–8 line code snippet, real output, or visual.
3. **Honest tradeoffs:** In any comparison table or "When not to use this" note, explicitly name 1–2 cases where another tool wins. Engineers immediately trust a maintainer who tells the truth about limitations.

---

## 3. Stage-Appropriate Trust Signals

Match social proof to the repo's real maturity:
- **Brand-new / early repo:** Let code clarity, benchmarks, live demo, and clean design carry 100% of the trust. **Skip** Star History charts, empty "Sponsors" blocks, "Trusted by" walls, and bloated "Enterprise" sections.
- **Growing / established repo:** Keep existing sponsors, contributor grids, star history, or adopter logos from the Preserve Inventory, neatly placed near the bottom.

---

## 4. Hard Ban List (Anti-AI-Slop)

Run an explicit pass to hunt and eliminate these across every word of the README:

### Banned English Clichés
- `blazingly fast` / `blazing fast` / `lightning fast` (show the millisecond number instead!)
- `supercharge` / `turbocharge` / `skyrocket`
- `seamless` / `seamlessly` / `effortless` / `effortlessly`
- `next-generation` / `next-gen` / `cutting-edge` / `state-of-the-art` (unless backed by cited SOTA evals)
- `revolutionize` / `game-changer` / `paradigm shift`
- `empower` / `elevate` / `unlock the power of` / `unleash`
- `all-in-one solution` / `comprehensive suite` / `robust and scalable`
- `in today's fast-paced world` / `built with ❤️` (unless the user explicitly wants it)

### Banned Structural AI Tells
- **Emoji-bullet soup:** Starting every heading or list item with `🚀 ✨ 🔥 💡 ⚡ 🎯 🛠️ 📦`. Use clean typography, bold lead-ins, tables, and whitespace instead. (Sparse functional glyphs like `✓` / `✗` inside comparison tables are fine.)
- **Overuse of em-dashes** in every second sentence. Vary punctuation with periods, colons, and parentheses.
- **Fake Roadmaps:** Never invent unchecked `[ ] Future v2.0` checklists unless grounded in real repo issues/docs.
- **Copy-paste boilerplate sections:** Don't add a 15-line "How to Fork and Open a PR" tutorial that every GitHub user already knows. Link `CONTRIBUTING.md` or write 2 concise lines.

### Per-Language AI Slop to Ban (When Localizing)
- **Simplified Chinese (`zh-CN`):** `赋能`, `一站式`, `全方位`, `颠覆性`, `革命性`, `极致体验`, `丝滑`, `助力开发者`
- **Japanese (`ja`):** Repetitive `〜することができます` / `〜を実現します` on every bullet; overly stiff corporate keigo instead of crisp technical Japanese (`〜に対応`, `〜を実行`).
- **Korean (`ko`):** `혁신적인`, `차세대`, `완벽한 솔루션`, stiff translationese (`~하는 것을 가능하게 합니다`).
- **Spanish (`es`):** `potencia tu flujo de trabajo`, `de última generación`, `solución todo en uno`, `sin esfuerzo`.
- **French (`fr`):** `révolutionnez`, `propulsez`, `solution tout-en-un`, `de nouvelle génération`.
- **German (`de`):** `revolutionieren`, `nahtlos`, `All-in-One-Lösung`, `auf das nächste Level heben`.

---

## 5. Dual-Audience Check (Humans + Coding Agents)

Half of modern repo visitors are developers handing the URL to a coding agent. Ensure:
- Every install command and Quickstart snippet is inside a properly language-tagged fenced block (`bash`, `python`, `ts`, `json`, etc.).
- Prerequisites (runtime versions, OS support, required env vars) are explicit and scannable near the top.
- Real file paths, CLI flags, and import names match the codebase 100%—zero placeholder hallucinations.

---

## 6. Final Pre-Ship Self-Check

Before delivering, confirm all 8:
1. Can a stranger understand what this does and *why it matters* in 5 seconds without scrolling?
2. Is there a concrete Proof Artifact (real code, output, screenshot/video, or measured chart) in the first 1.5 screens?
3. Are all commands, flags, imports, and version requirements verified directly against the repo?
4. Zero banned clichés, zero emoji-heading spam, zero hallucinated links or benchmarks?
5. Do all images/SVGs render cleanly in both GitHub Light and Dark (and Dark Dimmed) with zero clipped text?
6. Does every table and code block survive a 390px mobile screen without ugly breaks?
7. If an existing README existed, was everything in the Preserve Inventory kept intact?
8. Did `scripts/audit_readme.py` pass with zero errors?
