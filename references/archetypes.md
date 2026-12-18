# README Archetypes

Pick **one** archetype during Step 2 based on what the repository actually is and who installs it. Never bolt every section onto every repo.

---

## 1. CLI / DevTool
**Reference feel:** `uv`, `ripgrep`, `fzf`, `bat`, `gh`, `eza`  
**Audience:** Impatient engineers who judge a CLI by install friction, speed, and output clarity.

### Above the Fold
1. Compact hero drawn for this repo (`hero-art-direction.md`), or just the H1.
2. One-sentence positioning naming the mechanism (`written in Rust`, `single static binary`, `zero dependencies`).
3. 1-line Micro-Nav (`Install · Usage · Benchmarks · Configuration`) + max 3–4 badges (release, CI, license, downloads).
4. **Proof Artifact:** A crisp 5–8s terminal recording (GIF/MP4 or clean terminal SVG) OR a benchmark bar chart comparing against the incumbent tool.
5. **1-Line Install** (fastest path first: `brew`, `curl | sh`, `uvx`, `cargo binstall`, `npx`, with alternatives in `<details>`).

### Body Skeleton
- **Quickstart:** 2–3 real commands showing actual terminal output.
- **Benchmarks** (if speed is the wedge): Chart + `<details>` methodology (hardware, command, versions, date).
- **Key Commands / Flags:** Compact 2- or 3-column table for the top 6–8 commands; full reference inside `<details>` or linked docs.
- **Comparison** (optional): Concise table vs. 2 incumbents.
- **License / Contributing:** 3 lines max.

### Traps to Avoid
- Listing 40 install methods before showing what the tool outputs.
- Fake terminal screenshots with made-up flags.

---

## 2. Library / SDK
**Reference feel:** `hono`, `pydantic`, `zod`, `tanStack`, `httpx`  
**Audience:** Developers scanning for API ergonomics, type safety, bundle/runtime overhead, and lock-in risk.

### Above the Fold
1. Hero drawn for this repo (`hero-art-direction.md`), or just the H1.
2. One-sentence positioning stating exact runtime/language and wedge.
3. 1-line Micro-Nav (`Quickstart · Examples · Why X? · API`) + max 4 badges (npm/PyPI/crates version, bundle size/downloads, CI, license).
4. **Proof Artifact:** A 6–12 line **"Hello Wow"** code snippet that demonstrates the sharpest ergonomic win immediately (no boilerplate imports or 40-line setup).
5. **Install:** Single package-manager command (`npm i`, `uv add`, `cargo add`).

### Body Skeleton
- **Why `<name>`?** 2–3 sentence thesis + honest comparison table vs. 2–3 peer libraries (explicitly include 1 column/row where an alternative is a better fit).
- **Core Capabilities:** 3–4 mini sections, each pairing **1 sentence + 5–10 lines of real code**.
- **Runtime / Compatibility Matrix:** Compact table (Node/Deno/Bun/Workers, Python versions, OS).
- **Documentation & API:** Link to docs + `<details>` for advanced config/migration.

### Traps to Avoid
- Explaining abstract architecture before showing a single line of importable code.
- Relative links that break when rendered on npmjs.com, PyPI, or crates.io.

---

## 3. UI / Self-Hosted App
**Reference feel:** `excalidraw`, `n8n`, `open-webui`, `zed`, `plausible`  
**Audience:** Builders and power users who want to *see* the interface first and spin it up locally in under 60 seconds.

### Above the Fold
1. Centered wordmark/logo + tagline + 1-line Micro-Nav (`Live Demo · Self-Host · Features · Stack`).
2. **Proof Artifact (Mandatory):** Full-width, cleanly framed product screenshot (light/dark adaptive via `<picture>`) or auto-playing `.mp4` walkthrough. If none exists in the repo yet, leave an explicit framed placeholder note telling the user what to capture.
3. **Try It / Run Locally:** Live demo link (if real) + 1-command startup (`docker run ...` or `pnpm dev`).

### Body Skeleton
- **What It Does:** 3–5 concrete user workflows (each backed by a short visual or concrete detail, never a 15-bullet marketing list).
- **Self-Hosting / Deployment:** Primary 1-command Docker/Compose path; move full `.env` tables and reverse-proxy configs into `<details>`.
- **Architecture / Tech Stack:** Short, factual stack summary + optional Mermaid diagram.
- **Development Setup:** Exact commands to run locally and run tests.

### Traps to Avoid
- Multi-column HTML `<table>` image galleries that break horizontally on 390px mobile screens.
- Uncompressed 15MB GIFs committed straight to `main`.

---

## 4. AI / Agent / Model / Research
**Reference feel:** `ollama`, `vllm`, `llama.cpp`, `dspy`, `browser-use`  
**Audience:** ML engineers, AI app builders, and researchers looking for reproducibility, supported models/providers, evals, and hardware requirements.

### Above the Fold
1. Hero drawn for this repo (`hero-art-direction.md`) + crisp positioning sentence.
2. 1-line Micro-Nav (`Quickstart · Architecture · Benchmarks · Models · Citation`) + badges (paper/arXiv, Hugging Face, release, license).
3. **Proof Artifact:** Real agent execution recording / before-after output sample OR real evaluation bar chart/table.
4. **30-Second Quickstart:** Exact install + working minimal run command (explicitly noting API keys or GPU/RAM requirements).

### Body Skeleton
- **How It Works:** Clean Mermaid flowchart/sequence diagram (keep ≤ 8 nodes so it stays readable on mobile).
- **Supported Models / Providers / Hardware:** Compact scannable matrix.
- **Evaluations / Benchmarks:** Exact metrics table + `<details>` reproduction command and dataset versions.
- **Citation (BibTeX):** Inside a fenced `bibtex` block if research-oriented.

### Traps to Avoid
- Claiming "state-of-the-art" or "outperforms GPT/Claude" without reproducible eval numbers in the repo.
- Hiding API key, Python version, or VRAM prerequisites until after the quickstart fails.

---

## 5. HN Purist / Systems / Minimalist
**Reference feel:** `sqlite`, `htmx`, `ghostty`, `tigerbeetle`, `jq`, `zig`  
**Audience:** Systems engineers, Hacker News readers, and maintainers who actively distrust marketing polish and reward density + honesty.

### Above the Fold
- **No generated banner. No emoji. Zero hype.**
- Plain `# project-name` H1, followed by 1–2 razor-sharp technical sentences explaining what it is, how it works, and its exact constraints.
- Optional 2–3 muted text/flat badges max (CI, license, release) — or none.
- Immediate real code example, usage snippet, or architectural summary right in the first screen.

### Body Skeleton
- **Design Goals & Non-Goals:** Explicitly stating what the project *refuses* to do builds enormous credibility.
- **Build & Run:** Exact compiler/toolchain prerequisites and build/test commands.
- **Performance / Guarantees:** Hard numbers, memory bounds, or invariants—no adjectives.
- **Directory Layout / Internals:** Short map of the codebase for contributors.

### Traps to Avoid
- Injecting badges, hero SVGs, "Why you'll love it", or exclamation marks. Let engineering rigor do the selling.
