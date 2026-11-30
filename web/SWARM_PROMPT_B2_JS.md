# PHASE 3 — B2: `web/app.js` behaviour for the 6-section page (builds on B1's markup)

You own **only** `web/app.js`, `web/assets/js/prosecutor.js` (new, optional module) and the **test
extensions** in `web/app.test.js`. Do not touch `index.html`, `styles.css`, or assets.

Read: `docs/DESIGN_BRIEF.md` §5.2 (interaction contract) + §5.3 (test extensions), the final
`web/index.html` from B1, `docs/audits/INTERACTION_SPEC`-equivalent `web/INTERACTION_SPEC.md` §4-§6,
and the current `web/app.js`.

## Behaviour to implement
1. **Single state machine** (`CordisDemoFSM`): states `idle → running(gate) → verdict(blocked|approved)
   → fixing → fixed`. One source of truth; a `view()` renderer updates any DOM node that exists.
   Emit DOM events `cordis:state`, `cordis:gate-focus`, `cordis:mode-change` so the baked stage
   overlay and the proof section never disagree.
2. **Scenario trace** (`#proof`): 4 scenarios (`counterfeit-red`, `boundary-mutant`, `mock-abuse`,
   `clean-pr`) — real data from the existing `SCENARIOS` shape. On select/Replay: reset gates to
   `queued`, walk Gate 0 → 3A with honest timings (~120 ms per step, no fake "67 ms" precision unless
   the repo measures it), mark PASS/FAIL/SKIPPED, then render the verdict line with exit code.
3. **Gate pins** (`#hero`): click/Enter toggles `aria-pressed`, opens `#gate-detail` with
   (a) one-sentence job, (b) the cheat it catches, (c) a jump link to the matching proof row.
4. **Mode toggle**: `[data-hero-mode]` sets `data-mode` on the stage, announces via `aria-live`.
5. **Fix-it flow** (`#fix-panel`): from the failing mutant render mutant → the suggested invariant
   test → a diff that flips FAIL to PASS. Honesty caveat state when no suggestion exists.
6. **Workbench** (`#deploy`): inputs → `#toml-out` + `#yaml-out` (real TOML/YAML from the existing
   generators), live update on `input`, copy buttons via `data-copy-target`, `aria-live="polite"`.
7. **Pilot qualifier** (`#pilot`): selects → client-side `#pilot-brief`. **Never transmit anything**:
   no `mailto:`, no `fetch`, no posting an email to a GitHub issue. Provide a copy button and a
   GitHub-issues link the user chooses to click themselves.
8. **Progressive enhancement**: every handler must no-op safely if its element is absent (JS-off
   markup must remain correct after hydration). Boot only once; guard against double-binding.

## Constraints
- `web/app.js` ≤ 120 KB uncompressed; if `hero-scrub.js` exists, load it via a `<script>` tag B1 added,
  or call `window.CordisHeroScrub && init…` — never reimplement it.
- No external requests, no analytics, no `eval`, no `innerHTML` with untrusted input (keep `escapeHtml`).
- Keep the exported helpers the tests import (`escapeHtml`, `renderDiffHtml`, `SCENARIOS`,
  `generateCordisToml`, `generateGithubWorkflowYaml`, `getPricingDisplay`, waitlist helpers).
- Respect `prefers-reduced-motion`: skip the step animation, jump straight to final states.

## Tests you must add to `web/app.test.js` (never weaken existing assertions)
1. **DOM reference integrity**: every `getElementById("x")` literal in app.js exists as `id="x"` in
   index.html (fail loudly with the missing ids).
2. **JS-off defaults**: `#simulator-diff`, `#toml-out`, `#yaml-out`, `#pilot-brief` are non-empty in
   the HTML source; FAQ `<details>` bodies are not `hidden`.
3. **No dead interaction CSS**: `.gate-pin` is not matched by `pointer-events: none` and is not
   `display: none` in any media query.
4. **Honesty guards**: index.html contains no `$24` hosted price and no `mailto:janmejai2002@gmail.com`.
5. **Budget guards**: `app.js` ≤ 120 KB; no `<img>` referenced above the fold > 200 KB.
6. **Baked-3D contract**: the stage declares `data-frames="48"` and a frame path template; the poster
   `<picture>` exists with AVIF + WebP sources.
Update the test-count assertion to the suite's real count once known (keep it a single constant).

## Verify
`node --test web/app.test.js` green, and report the byte size of app.js in your summary.
