# Handover — Cordis Next Phase (paste this into a fresh chat)

> Generated 2026-11-30 at the end of the website rebuild session. For engine/architecture context also
> read `CORDIS_MASTER_DOSSIER.md` (note: its version line says v0.2.2 and predates the web rebuild —
> trust this file for anything web/repo-state, and verify version claims against `cordis/__init__.py`).

---

## 1. Where the repo is right now

| Area | State |
|---|---|
| Engine | `cordis/` unchanged this session. Suite: **`Ran 373 tests ... OK`** (`python -m unittest discover -s tests -q`, 193 s). |
| Website | Rebuilt twice in one session: 15 sections → 6, then a full art-direction change ("The Case File"). 23 `node --test` tests green. |
| Design system | Paper (`#f4f1ea`), ink (`#14120f`), one red (`#b4231f`), Newsreader + IBM Plex Sans/Mono, ≤2px radii, no cyan, no glow. Documented in `docs/ART_DIRECTION.md`. |
| 3D | Blender-authored, **baked**: 48-frame scroll-scrubbed sequence on a paper sweep + poster AVIF/WebP/JPG. No runtime WebGL. |
| Deploy | **Not pushed.** `main` is local-only ahead of `origin`. Pages workflow unchanged (`web/` → `site/` allowlist). |
| Known gaps | Desktop scroll-scrub never visually verified (>900 px only; the test browser is 751 px). No Lighthouse/axe run. No adversarial review pass. `og:image` still points at the retired neon render. |

### Key files
```
web/index.html           6 sections: #hero #proof #architecture #compare #deploy #pilot
web/app.js               CordisDemoFSM, scroll→station focus, canvas punch-in, agent brief, copy
web/app.test.js          23 contract tests (DOM refs, budgets, honesty, banned jargon)
web/styles.css           Case File system (~2k lines, tokens at :root)
web/assets/3d/bench/     frame-000..047.webp, poster.{avif,webp,jpg}, gates.json
web/assets/js/hero-scrub.js   scroll scrub controller (poster-only < 900px, reduced-motion safe)
web/assets/fonts/        newsreader / plex-sans / plex-mono (OFL, latin subsets)
web/scripts/             build_bench_glb.py, render_bench_sequence.py, verify_frames.py, verify_glb.py
docs/ART_DIRECTION.md    the design decision record
docs/DESIGN_BRIEF.md     narrative, IA, contracts (pre-art-direction; §1-§5 still valid)
docs/audits/             MESSAGE_AUDIT.md, EXPERIENCE_AUDIT.md, VISUAL_DIRECTION_RESEARCH.md, 3D_ART_DIRECTION.md
web/REBUILD_NOTES.md     id/class contract from the 6-section restructure
```

### Commands
```bash
python -m unittest discover -s tests -q      # engine (373)
node --test web/app.test.js                  # site (23)
python web/scripts/verify_frames.py           # baked 3D artefacts
python -m http.server 8899 --directory web    # local preview
```

---

## 2. What "done" means for the website (finish before selling)

Ordered, each with an acceptance check:

1. **Finish the render pass in flight** — 1280×800 frames at f/8, engraved station numerals, replace
   `mutation-prism.png` / `security-enclave.png` with `architecture.*` / `security.*` in the same
   language. Accept: `verify_frames.py` exit 0, no PNG > 120 KB referenced by the page.
2. **Marker alignment** — pins must use the exported `gates.json` bounding boxes so leader lines land
   on the right station. Accept: at 1280 and 1920, each leader terminates inside its station's box.
3. **Render matrix QA** — 360/768/1280/1920/2560/3840, keyboard-only, reduced-motion, JS-off,
   slow-network. Accept: no overflow, no clipped labels, all four gate pins ≥ 44 px and visible.
4. **Lighthouse + axe** — a11y ≥ 95, no contrast failures, LCP ≤ 2.5 s mobile. Accept: report committed.
5. **Adversarial review** — a reviewer agent argues as skeptical CTO / CISO / designer; fix P0/P1 only.
6. **Honesty sweep** — every number on the page must be reproducible by one command; `373 tests`,
   `5/5 vs 1/5`, `#2053`, `#2878`, `$0`, `0 deps`. Accept: a claim ledger in `docs/CLAIMS.md`.
7. **Deploy** — push, Pages run green, verify live canonical/robots/sitemap/404s, update `og:image` to
   the new poster (and the test that pins it).
8. **Agent handoff live test** — paste the copied brief into a real agent on a real repo; confirm it
   returns `adopt | trial-in-shadow-mode | skip` and does not hallucinate.

**Definition of shipped:** 1–8 green, `PROGRESS.md` updated with measured numbers, no invented claims.

---

## 3. The road to *completion* (after the site ships)

### Phase A — Truth audit of the engine (highest value, do first)
The product's entire pitch is "we verify; everyone else trusts green". That claim has to survive an
audit of our own repo.
- Reproduce `5/5 vs 0/5 vs 1/5` from `experiments/benchmark_suite.py` on a clean machine; publish the
  raw output in `docs/BENCHMARKS.md` with hardware, Python version, and command.
- Re-verify the two upstream catches (`anthropics/anthropic-sdk-python#2053`,
  `567-labs/instructor#2878`): state PR status honestly, keep the mutant-kill deltas reproducible.
- Audit every gate for fail-open paths (what happens on timeout, missing tests, unparsable AST,
  non-Python files). Anything that can silently pass must print `SKIPPED` loudly.
- Fuzz Cordis with its own tool (`cordis verify-git` on itself) — the dogfood run is also marketing
  material.

### Phase B — Repo and release finalisation
- README rewrite around the 20-second promise (problem → proof → command), badge-free unless real.
- `docs/INDEX.md` (referenced by tooling but missing), a docs pass so every command in the README runs.
- Version bump + changelog; PyPI release; verify `uvx cordis-verify` from a clean machine.
- GitHub: description, topics, social preview, issue templates, `good first issue` seeds,
  branch protection, `SECURITY.md`, and a real `CONTRIBUTING.md` with the Cordis self-check.
- CI matrix: Python 3.10–3.13 × {ubuntu, windows, macos} — the Windows path is currently only proven
  locally.

### Phase C — Product completeness (what a buyer actually touches)
- First-run experience: `cordis init` output, error messages, and `--suggest-test` quality.
- Config ergonomics: `cordis.toml` schema validation with actionable errors.
- The one gap that decides enterprise deals: **the hosted GitHub App does not exist**. Either build a
  minimal Check-Run service or keep it explicitly "design partner / roadmap" and sell the MIT core +
  shadow-mode pilot. Do not price vapourware (already fixed on the site).
- Language story: keep Python as "production", TS/Go/Rust as "experimental lexical" until real AST
  support exists.

### Phase D — Sales and marketing enablement (only after A–C)
- One benchmark PDF generated from code output (never hand-written numbers).
- A 60-second demo recording that shows a failing PR blocked and fixed.
- The pilot offer: 14-day shadow mode, one repo, non-blocking, with a defined success metric
  ("N fake-green PRs caught / 0 false blocks").
- Reuse `docs/B2B_OUTREACH_KIT.md`; the site now has the agent-handoff brief, which is the strongest
  top-of-funnel asset — track how many buyers paste it into their agent.

---

## 4. How to run the next session (DeepSeek V4 Pro)

1. Open with: *"Read `HANDOVER_NEXT_PHASE.md`, then `docs/ART_DIRECTION.md`, `web/REBUILD_NOTES.md`,
   and `CORDIS_MASTER_DOSSIER.md`. Do not re-explore the repo."*
2. Use the 3harness pool for everything mechanical: `agy-a` is on a quota cooldown until ~Dec 3, so
   route to `agy-b/c/d`, omit `include_dirty` (it caused turn-0 runner deaths), and commit before
   dispatching.
3. One job = one claim (`files:`), always with a `verify_cmd`. Research and review roles for audits.
4. Peak pricing windows to avoid: 06:30–09:30 and 11:30–15:30 IST.

---

## 5. Decisions the founder still owns
1. **Hosted app:** build the Check-Run service, or stay MIT-core + pilot-only for the first 10 customers?
2. **Deploy timing:** push the new site now (it is a large visual change) or after the QA matrix?
3. **Pilot pricing:** $0 design-partner pilots vs a paid 14-day pilot — affects the `#pilot` copy.
4. **Language roadmap:** fund real TS/Go AST support, or keep the honest "experimental" label through
   the first sales cycle?

---

## 6. Cold-start prompt (copy-paste)

```
I am continuing Cordis (adversarial AI-PR verification engine + cordis.janmejai.in).
Read HANDOVER_NEXT_PHASE.md first, then docs/ART_DIRECTION.md, web/REBUILD_NOTES.md and
CORDIS_MASTER_DOSSIER.md. Do not re-index the repo.

State: engine suite 373 tests OK; website rebuilt to the "Case File" direction with a baked
Blender bench (48 frames, poster AVIF/WebP/JPG), 23 node tests green; nothing pushed yet.

Task: execute Phase A (truth audit) of HANDOVER_NEXT_PHASE.md, then Phase B (repo/release).
Use the 3harness pool (agy-b/c/d; agy-a is quota-cooled) with one claim per job and a verify_cmd.
Every number we publish must come from a command we can re-run.
```
