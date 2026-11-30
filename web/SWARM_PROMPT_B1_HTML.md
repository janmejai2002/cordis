# PHASE 3 — B1: rebuild `web/index.html` for the 6-section narrative (baked-3D ready)

You own **only** `web/index.html`. Do not touch `app.js`, `styles.css`, `app.test.js`, scripts, or assets.

Read first: `docs/DESIGN_BRIEF.md` (all of it — §1 story, §2 decisions, §5 contracts) and
`docs/audits/MESSAGE_AUDIT.md` §6 (the approved copy) + §7 (honesty findings), and the current
`web/index.html` (6 sections already, unstyled, partially JS-dependent).

## Goal
A single, semantic, **JS-off-complete** document that tells the story in six beats and is ready for the
baked 3D stage and the CSS rewrite. Copy comes from MESSAGE_AUDIT §6 verbatim unless it contradicts the
repo; when in doubt, verify against `docs/BENCHMARKS.md`, `pyproject.toml`, and `experiments/`.

## Non-negotiable markup contract
1. Exactly these six `<section>` elements, in this order, with these ids:
   `hero` → `proof` → `architecture` → `compare` → `deploy` → `pilot`.
   Keep `<header>` and `<footer>` outside.
2. These ids MUST exist (tests + deep links): `simulator`, `security`, `pricing`, `waitlist`,
   `waitlist-form`, `faq`, plus `hero-stage`, `hero-poster`, `gate-detail`, `simulator-diff`,
   `gate-trace`, `simulator-verdict`, `fix-panel`, `compare-table`, `builder`, `toml-out`, `yaml-out`,
   `pilot-brief`, `replay-demo`.
3. Literal strings that must remain: `anthropic-sdk-python#2053`, `instructor#2878`.
4. **One primary CTA above the fold.** `Start 14-Day Shadow Pilot` is the only cyan primary; the header
   repeats that same verb. `Inspect Live Diff Catch` is a secondary button. The command pill is an
   inline action, not a third button.
5. **JS-off completeness**: `#simulator-diff` contains the full default counterfeit diff as static
   markup; `#gate-trace` shows the default gate states; `#toml-out` / `#yaml-out` / `#pilot-brief`
   contain real default text; FAQ uses `<details>`/`<summary>` with bodies **not** hidden; the pilot
   form's submit is `<noscript>`-safe (it degrades to a plain GitHub issues link, never posts an email).
6. **Baked stage block** inside `#hero`:
   as `figure#hero-stage` (aspect-ratio 16/10, `data-frames="48"`, `data-frame-ext="webp"`,
   `data-frame-path="assets/3d/bench/frame-{i}.webp"`), containing
   - `<picture id="hero-poster">` with AVIF + WebP `<source>` and a `jpg` `<img>` fallback
     (`assets/3d/bench/poster.*`), `width="1440" height="960"`, `fetchpriority="high"`;
   - a `<canvas id="hero-scrub" aria-hidden="true"></canvas>`;
   - four `<button class="gate-pin" data-gate="g0|g1|g2|g3a" aria-pressed="false"
     aria-controls="gate-detail">` with visible labels (`Gate 0 · ForgeGuard`, `Gate 1 · AST Integrity`,
     `Gate 2 · Diff Mutation`, `Gate 3A · Edge Fuzz`) — never hidden on mobile;
   - `<div id="gate-detail">` pre-populated with Gate 1's explanation (so it reads with JS off);
   - the tampered/verified toggle as `[data-hero-mode]` buttons.
   If `assets/3d/bench/*` does not exist yet in your clone, still write the markup exactly as above —
   the asset job lands in parallel.
7. **Honesty**: no `$24`, no `mailto:janmejai2002@gmail.com`, Hosted App card labelled
   `Roadmap · Not yet generally available` with no price, upstream PR status stated as
   `Unmerged` / `Consolidated → #2912`, and the test-count line must read `373 tests`
   (measured: `Ran 373 tests ... OK`). The existing assertion `assert.match(INDEX_HTML, /372 tests/)`
   is updated to 373 by B2 — do not edit the test yourself.
8. Keep `<head>` intact: canonical, alternate hreflang, OG/Twitter tags (og:image stays
   `https://cordis.janmejai.in/assets/3d/hero-vault.png`), and JSON-LD. In JSON-LD keep
   `offers[0].price === 0` and **delete** the `$24` second offer. Keep FAQPage questions in sync with
   the visible FAQ (same count, same questions).
9. No `<script src="http…">`, no external `<link href>` except the canonical/alternate ones.
10. Keep all `data-copy-target="<id>"` pairs valid (≥ 5, each target id exists).

## Structure per section (write the copy, don't summarise the plan)
- `#hero`: eyebrow · H1 (11 words from the audit) · deck · primary + secondary CTA · command pill ·
  proof strip (4 items) · the baked stage.
- `#proof`: H2 + lead · scenario tabs (4: counterfeit-red, boundary-mutant, mock-abuse, clean-pr) ·
  split diff/trace/verdict · the fix-it panel · replay.
- `#architecture`: four gate cards (name, status pill, one-paragraph mechanism, the exact cheat it
  catches) · `#security` block (zero egress, no LLM in the path, BLAKE2b receipt) · collapsed
  `#scope-details` honest-scope table.
- `#compare`: 4-row comparison table (Cordis / LLM reviewers / coverage tools / raw CI) + 5 FAQs.
- `#deploy`: one workbench (fail-mode select, language select, base-ref input) → `#toml-out`,
  `#yaml-out`, copy buttons, `cordis init` line.
- `#pilot`: `#pricing` with three honest tracks (MIT $0 · 14-day shadow pilot $0 · Hosted App Roadmap),
  the qualifier form (`#waitlist-form`), and `#pilot-brief` output.

## Deliverable
`web/index.html` only (~600-750 lines). Keep the existing indentation style (2 spaces), one semantic
heading per section, `<h2>` for section titles, `<h3>` for cards, no skipped levels.
