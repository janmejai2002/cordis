# Cordis Website — 2026 Redesign Plan (Synthesis of the 4-Expert Swarm)

> Sources (all in `web/`, all evidence-cited against this repo):
> `REDESIGN_AUDIT.md` (principal designer) · `NARRATIVE_AND_COPY_REWRITE.md` (B2B narrative)
> · `INTERACTION_SPEC.md` (explainability/UX) · `3D_EXPERIENCE_SPEC.md` (WebGL + Blender TD).
>
> This document is the single decision record. Where the four experts disagreed, the resolution is
> stated as **DECISION**.

---

## 0. The one-line thesis

**Stop selling a brochure; let people operate the machine.**

The site becomes one continuous, scroll-driven **Six-Gate Optical Bench** — a Blender-authored
3D chamber where an amber PR beam travels a physical rail through Gate 0 → 1 → Coverage Probe →
2 → 3A → 3B, and a "counterfeit" patch **shatters into visible surviving mutants** that you can
click, read, and fix with one suggested test. Copy shrinks to the pain, the proof stays real,
and every number on screen traces to this repository.

Three words that govern every decision from here: **spatial, honest, operable.**

---

## 1. What the swarm agreed is broken (evidence)

| # | Finding | Evidence |
|---|---|---|
| 1 | **Credibility contradiction**: `#pricing` sells a "Team · Hosted GitHub App" at **$24/active committer/mo**, while `#scope` labels "Hosted GitHub App" **Roadmap**. | `index.html` L1221–1239 vs L1170–1174 |
| 2 | **Proof is buried and mislabelled**: `372 tests` sits visually next to `anthropic #2053`; the 5/5-vs-1/5 benchmark — the strongest asset — is far below the fold. | L324–341, L520 |
| 3 | **Scroll fatigue**: 15 sections, 53 card containers, 28 buttons, ~**20,860 px** tall (≈30 viewports). | audit §5 |
| 4 | **Template craft**: no self-hosted webfont (raw `system-ui`), decorative `--violet`, blurred ambient orbs, 4.38 MB of PNGs (two mislabelled `1440×960` vs rendered `1200×800`). | styles L46, `index.html` L621/L796, `render_3d_assets.py` |
| 5 | **The 3D is fake**: flat PNG + hardcoded canvas coordinates (`P_IN…P_OUT`), HUD pills are `pointer-events:none` and vanish <600px, gate count (4) drifts from engine reality (6 stages). | `app.js` `initHero3DStage`, styles L835/L2910 |
| 6 | **Perf/a11y debt**: unconditional `requestAnimationFrame`, two `scroll` listeners reading layout every frame, `--rose` 4.28:1 on `--bg-overlay`, `outline:none` on inputs, 9.9px labels. | `app.js` L1404/L1458/L1810, styles L2247 |

---

## 2. Information architecture — 15 sections → 6

**DECISION:** cut. One interactive demo above the fold-plus-one; everything else earns its scroll.

| New | Section | Job | Absorbs |
|---|---|---|---|
| 1 | `#hero` | Pain in ≤12 words + one command + the live 3D bench | `#top`, hero, proof strip |
| 2 | `#proof` | Watch CI pass, watch Cordis block, then fix it | `#simulator` + `#evidence` |
| 3 | `#architecture` | The bench, exploded: what each gate actually does | `#pipeline` + `#security` + `#scope` (collapsed) |
| 4 | `#compare` | Why deterministic beats probabilistic — plus the skeptical FAQ | `#compare` + `#faq` |
| 5 | `#deploy` | One workbench → `cordis.toml` + Action YAML + `cordis init` | `#integrate` + `#config-builder` |
| 6 | `#pilot` | Honest tracks: MIT self-host ($0) vs 14-day shadow pilot | `#pricing` + `#pilot-funnel` + final CTA |

**Dies:** `#personas` (role switcher = persona drift), `#roi` (illustrative model, not proof),
`.objection-grid` (duplicates FAQ), 4 of 5 repeated YAML snippets.

**Hero copy (swarm consensus, candidate A):**
> **H1** — Stop merging AI pull requests that pass CI by faking tests.
> **Deck** — When Claude Code, Cursor, or Codex weaken assertions, mock targets, or hardcode one
> input, `pytest` still exits `0`. Cordis catches them deterministically inside your own CI runner.
> **CTAs** — `Inspect Live Catch` (primary, scrolls to proof) · `uvx cordis-verify demo` (copy pill).
> **Proof strip** — `5/5 vs 1/5` catch rate · `0` tokens · `0` deps · `372` repo tests.

---

## 3. Design system v2

- **Type**: self-hosted WOFF2 in `web/assets/fonts/` (subset, latin, `font-display: swap`,
  preload the display weight only). **DECISION:** *Inter Tight* (or *Geist Sans*) for display +
  UI, *JetBrains Mono* subset for hashes/telemetry/verdicts. Max 2 files, ≤ 90 KB total. No CDN.
- **Scale**: display `clamp(2.6rem, 5.2vw, 4.4rem)` / `-0.035em`; body 17–18px, measure 62ch;
  no text below 12px; micro-labels ≥ 12px and always `--text-secondary` or brighter.
- **Color**: keep the four semantic accents; **delete `--violet`**; no accent may appear without
  meaning (cyan = executing, emerald = verified, rose = blocked, amber = warning). Fix `--rose`
  to `#fb7185` (≥4.5:1 on overlay) and document every ratio in `DESIGN_NOTES.md`.
- **Surface**: one canvas, three elevations, 1px hairlines, zero blurred orbs, zero glass cards.
  Depth comes from the 3D scene, not from CSS shadows.
- **Density law**: max 3 cards in a row at ≥1280px; every section ≤ 1 headline + ≤ 3 blocks;
  no section may exceed 1.5 viewports on desktop.

---

## 4. The 3D experience — DECISION: Blender GLB + vendored three.js

**Concept — "The Six-Gate Optical Bench & Quarantine Trap".** A machined titanium rail in an
obsidian room. A PR enters as an amber beam carrying AST function packets.

| Node | Geometry | Real semantics |
|---|---|---|
| `Emitter_GitDiff` | collimator nozzle + diff ring | `git_diff.py` hunks |
| `Gate_0_Forge` | octagonal dual-shutter iris | actor/custody + policy |
| `Gate_1_AST` | split prism + BLAKE2b reticle + MAR balance beam | `ast_gate.py`, MAR ≤ 0.25 |
| `Probe_Coverage` | collimator sieve | pre-mutation coverage probe |
| `Gate_2_Mutation` | icosahedral AST crystal in a 3-axis gimbal | `mutator.py` mutants |
| `Gate_3A_Fuzz` | 200-port diffuser ring | 200 adversarial inputs |
| `Gate_3B_Stat` | inertial stabiliser + trace plot | Mann-Whitney U |
| `Quarantine_Trap` | containment vessel | surviving mutants |
| `Receipt_Seal` | BLAKE2b seal disc | `OutboxMergeReceipt` |

**"Counterfeit" = shatter.** In tampered mode the beam's crystal fractures at the failing gate and
rose wireframe shards fall into the trap — each shard is a click target that opens the exact mutant
(`>=` → `>`, `assert x is not None`, `mock.patch(target)`). In verified mode the crystal passes all
seven stations and the receipt seal stamps emerald.

**Rejected:** baked image sequence (10.8 MB for two states, non-interactive) · hand-rolled WebGL2
(weeks of shader/picker risk) · CSS/canvas hybrid (the status quo, 4.5/10 ceiling).

**Assets** (all under `web/assets/`, so `pages.yml` needs zero changes):
```
assets/3d/hero-vault.webp        ≤110 KB   LCP poster + no-WebGL fallback
assets/3d/cordis-bench-lod0.glb  ≤160 KB   ≤14k tris
assets/3d/cordis-bench-lod1.glb  ≤65 KB    ≤5.5k tris (mobile)
assets/js/stage3d.js            ≤18 KB     runtime: camera rig, raycaster, state binding
assets/js/stage3d-rig.js        ≤6 KB      pure math helpers (unit-tested by node --test)
assets/vendor/three/…           three.core + GLTFLoader + RoomEnvironment + LICENSE (MIT)
assets/fonts/…                  ≤90 KB     2 subset WOFF2
```
Total deferred 3D cost target **≤ 200 KB gzipped**; first paint stays a single WebP poster.

**Runtime rules**
- Init only after `LCP` + `requestIdleCallback`, never blocking first paint.
- One rAF loop, paused by `IntersectionObserver` when offscreen and by `visibilitychange`.
- DPR clamp ≤ 1.75; auto-downgrade to LOD1 < 900px or if EMA frame time > 22 ms.
- Cinematic camera: damped `lerp(0.08)` toward scroll-mapped keyframes, `easeInOutCubic` for
  click fly-to (700 ms), click target = invisible hit proxies ≥ 1.5× visual size.
- **No scroll-jacking.** Scroll only sets a normalized progress value.
- **Single source of truth**: the DOM state machine (`CordisDemoFSM`) owns state; 3D subscribes to
  `cordis:state` events. Raycast clicks dispatch the same events DOM buttons do.
- **Fallback ladder**: reduced-motion / no-WebGL / <768px → poster + DOM gate buttons (identical
  information, zero loss).

---

## 5. The teaching layer (why this makes the product "intuitive to fix")

The canonical loop, reused in both the 2D proof section and the 3D bench:

**Hypothesis → Counterfeit PR → CI illusion (green) → Prosecution evidence (gate fails, mutant named)
→ Fix (one suggested invariant test) → Proof (same PR now passes, receipt sealed).**

Explainability kit every gate must expose at three depths:
1. **Pill** — `Gate 2 · FAIL` (glanceable, semantic color).
2. **Tooltip** — one sentence: *"Two mutants survived: `>` not flipped to `>=` at boundary 18."*
3. **Drawer** — mutant ledger row → failing input → `--suggest-test` output → patched assertion.

The **fix-it moment** is the page's climax: surviving mutant → generated strong invariant test →
inline diff that flips FAIL to PASS. If `--suggest-test` cannot synthesise one, say so plainly
(*"no safe suggestion — here is the exact surviving mutant, write the assertion yourself"*).

---

## 6. Honesty fixes — P0, do before any 3D work

1. Remove the **$24/mo Hosted App** checkout + its JSON-LD offer; relabel as *Design-Partner Early
   Access* with no price (`index.html` L1221–1239, L60).
2. Disclose upstream PR status with links; never present an unmerged PR as shipped proof (L532–600).
3. Replace `mailto:janmejai2002@gmail.com` in the enterprise funnel with a domain address / GitHub
   handoff (L1416, L1537).
4. Fix `mutation-prism`/`security-enclave` `width`/`height` to the real 1200×800 (L621, L796).
5. Keep `372 tests` visibly separate from the two upstream catches.

---

## 7. Execution waves (3harness)

| Wave | Work | Accounts | Verify |
|---|---|---|---|
| **P0** | Honesty fixes + WebP posters + font subset + token cleanup | agy-b / agy-c | `node --test web/app.test.js` |
| **P1** | Blender: `scene_builders.py`, `--format glb`, LOD0/LOD1 export, WebP posters | agy-c | `blender -b -P web/scripts/render_3d_assets.py -- --format all` + file-size asserts |
| **P2** | `stage3d.js` runtime + `stage3d-rig.js` math + `cordis:state` bus | agy-b | `node --test web/app.test.js web/stage3d.test.js` |
| **P3** | IA cut to 6 sections + hero/proof/architecture/deploy/pilot rebuild | agy-b + agy-c (split by section, no shared lines) | `node --test` + visual check |
| **P4** | Explainability kit (chip/ledger/counterexample/MAR/receipt) + fix-it flow | agy-d | `node --test` |
| **P5** | Cross-account `pool_review`, Playwright-free visual QA in-browser, Lighthouse, merge | agy-a/other | manual + `pool_diff` |

**Global acceptance:** zero external CDN · `node --test web/*.test.js` green · LCP ≤ 2.2 s mobile ·
INP ≤ 200 ms · 3D deferred ≤ 200 KB gz · full keyboard parity · reduced-motion parity ·
no number on the page that cannot be reproduced from this repo.

---

## 8. What we will NOT do

- No scroll-jacking, no auto-orbiting camera, no cursor-chasing parallax.
- No fabricated logos, testimonials, "trusted by", or invented percentages.
- No dark-pattern email gate on technical guidance.
- No 3D that a keyboard user cannot read; the 3D is an accelerator, never the only source.
