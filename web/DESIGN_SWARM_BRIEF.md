# CORDIS WEBSITE — SWARM BRIEF (shared context, read fully)

## What Cordis is
Cordis (pip package `cordis-verify`, v0.3.0) is an independent, zero-token, adversarial verification
engine for AI-authored pull requests. 100% Python stdlib, zero runtime deps, sub-15ms. It detects
"Counterfeit Red" cheats that pass normal CI:

1. single-input hardcoded overfits (`if amount == 100.0: return 0.15`)
2. hollowed assertions (`assert token is not None`)
3. mocking the function under test
4. boundary off-by-one (`>` vs `>=`) surviving tests
5. silent invariant loss (`val <= 0`, NaN guards dropped)

Pipeline: Gate 0 (policy + forge dual-custody) -> Gate 1 (BLAKE2b AST anchoring, tamper audit,
Mock-to-Assertion Ratio MAR) -> pre-mutation coverage probe -> Gate 2 (diff-scoped in-place AST
mutation, static boundary pruning) -> Gate 3A (200-input differential fuzz, counterexamples) ->
Gate 3B (Mann-Whitney U perf gate) -> SQLite FTS5 RRF memory -> verdict (terminal / HTML scorecard /
SARIF / GitHub comment).

Headline benchmark: pytest 0/5, SWE-bench Fail-to-Pass 1/5, LLM reviewers 0/5, Cordis 5/5.

## Files you must read before writing (evidence discipline)
- `web/index.html` (~1540 lines) — all sections, IDs, copy, JSON-LD
- `web/styles.css` (~55KB) — design tokens, layout, motion
- `web/app.js` (~79KB, UMD, helpers tested by `web/app.test.js` via `node --test`)
- `web/DESIGN_NOTES.md` — existing design rationale (7 reference videos)
- `web/GTM_COPY_AND_FUNNEL_SPEC.md` — existing GTM/copy spec
- `web/assets/3d/*.png` — three Blender 5.2 renders used as flat parallax images
- `web/scripts/render_3d_assets.py` — headless Blender pipeline (EEVEE, PNG only, NO glTF export)
- `cordis/` — the engine, if you need to verify a claim the site makes

## Hard constraints (non-negotiable)
- HONESTY: no invented metrics, logos, testimonials, or citations. Every number must trace to the repo
  or be labelled "illustrative planning model".
- STATIC site on GitHub Pages: no server, no deploy-time build step. A test asserts zero external CDN
  dependencies — anything vendored must live inside `web/`.
- Must keep working with `prefers-reduced-motion: reduce`, keyboard-only, and slow mobile devices.
- No "AI slop" aesthetic: no generic 3-column feature grid, no neon-purple gradient soup, no floating
  glass cards everywhere, no stock 3D blob.
- Must be defensible as 2026-grade: restrained editorial typography, one focal character, progressive
  disclosure, real product truth made touchable, semantic color only (cyan=execution, emerald=verified,
  rose=counterfeit/blocked, amber=warning).

## Strategic intent from the founder (verbatim)
"Improve the website with depth on every part. Research swarm creates high-value ideas and design
prototype implementations and choices, taking inspiration from 2026 quality modern design and
experience. Then work with Blender to integrate a 3D native experience into the website with scroll,
interactions and clicks, so the product clearly appears explainable and intuitive to fix and
understand. The current website needs to be critiqued by agents that are experts in their own fields."

## Output rules
- Write ONLY your assigned file. Do not modify index.html, styles.css, app.js or anything else.
- Be concrete: cite section IDs, selectors, line numbers, and exact strings you are critiquing.
- Prefer decisions over menus: state a recommendation, the runner-up, and why.
- Markdown, tight, skimmable, no filler. End with a "Top 5 changes ranked by impact/effort" table.
