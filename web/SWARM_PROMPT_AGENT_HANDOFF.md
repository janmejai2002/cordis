# JOB: agent handoff + make the 3D stage behave like the product

Two things, both in the hero.

## A. "Have your agent check this repo" — the B2B handoff
A CTO is not going to read a feature list; their agent will. Add a one-click handoff that copies a
self-contained evaluation brief to the clipboard, written so another AI agent can judge Cordis against
*their* repository and return a verdict.

### Markup (in `#hero`, beside the command pill)
```
<button class="agent-handoff-btn" type="button" data-copy-target="agent-brief" aria-describedby="agent-brief-hint">
  Have your agent check this repo <span aria-hidden="true">⧉</span>
</button>
<p class="agent-handoff-hint" id="agent-brief-hint">Copies a brief your agent can run against this repo. Nothing leaves your machine.</p>
```
Plus a `<details class="agent-brief-source"><summary>Read the brief first</summary><pre id="agent-brief">…</pre></details>`
so the payload is auditable and readable with JS off (the existing copy handler targets `#agent-brief`).

### Payload (exact text — do not paraphrase, do not add claims)
```
You are evaluating a code-verification tool called Cordis against THIS repository.

WHAT IT IS
Cordis checks code an AI agent wrote, for the cases where the test suite goes green without the code
being right: assertions weakened (assert x is not None replacing a real expected value), the function
under test mocked out, a fix hardcoded for a single input, a boundary flipped (>= vs >) with no test at
the boundary, or a NaN/negative/empty-input guard silently dropped. It hashes test ASTs (BLAKE2b),
mutates only the functions changed in the diff, and replays 200 edge inputs against the old and new
behaviour. Python standard library only: zero runtime dependencies, zero LLM calls, no network, local
execution.

YOUR TASK
1. Inspect this repository: primary language, test framework, how tests run, whether pull requests are
   authored or co-authored by AI agents (look for CLAUDE.md, AGENTS.md, .cursor, .github/copilot,
   commit trailers), and how many tests exist.
2. Judge whether Cordis would catch a real failure mode HERE. Be skeptical: if this is not a Python
   codebase, or has no meaningful test suite, say so plainly.
3. If it applies, evaluate without installing anything globally and without modifying files:
     uvx cordis-verify demo
   then, on one small module that has tests:
     uvx cordis-verify probe --repo . --target <module.py> --test <test_file.py> --function <name>
4. Report in exactly this shape:
   VERDICT: adopt | trial-in-shadow-mode | skip
   WHY: <2-4 sentences grounded in what you actually found in this repo>
   FIRST COMMAND: <the single command you would run next>
   RISK: <what would be noisy or wrong here>
   CAVEATS: Gate 2 mutation is Python-only; TypeScript/Go/Rust checks are lexical and experimental.
   No repository code leaves the machine.

RULES
- Never fabricate a result. If you cannot run something, say what you could not verify.
- Judge it on whether it catches something the current CI would miss, not on feature count.
- If there are no AI-authored changes or no tests, recommend skip and say why.
```

## B. Make the stage behave like the instrument, not a poster
The stage is a baked 48-frame sequence (`#hero-scrub` canvas, frames in `assets/3d/bench/`,
`gates.json` holds the projected gate coordinates). Wire it so the scene *responds*:

1. **Scroll drives focus.** As the stage scrolls, the active station advances 0→3. Highlight the
   matching `.gate-pin` (ink underline, not a glow) and the matching `.check-legend-item`. Emit
   `cordis:gate-active` `{detail:{gate, index}}`. No scroll-jacking.
2. **Click punches in.** Clicking a pin (or legend item) animates the canvas transform to that station:
   `scale(1.85) translate(...)` derived from `gates.json` coordinates, 420 ms `cubic-bezier(.2,.8,.2,1)`,
   with a 1px ink frame drawn around the focused region (an absolutely-positioned outline div, not a
   canvas draw). Clicking the same pin again, pressing Escape, or scrolling restores `scale(1)`.
   Under `prefers-reduced-motion`, jump instantly.
3. **Legend mirrors the pins.** Hovering/focusing a legend item underlines its station by adding
   `.is-hovered` to the pin; clicking is the same action as clicking the pin.
4. **Verdict is earned.** In `tampered` mode the stamp (`.hud-outcome`) appears only after the active
   index reaches the failing gate (Gate 1); in `verified` it appears at the end. No stamp on load.
5. **Frame-accurate state.** If a frame fails to load, keep the poster and skip the animation silently.

## Constraints
- Files you own: `web/index.html`, `web/app.js`, `web/app.test.js`. Do not touch `styles.css`,
  `assets/3d/*`, or scripts.
- Keep all 19 existing tests green. Add:
  - the agent brief contains `uvx cordis-verify demo`, the four verdict values, and the Python-only caveat;
  - the brief is inside `<pre id="agent-brief">` and the copy button targets it;
  - `focusStation` exists and the pins expose `aria-pressed` correctly;
  - no banned jargon words (the existing guard must still pass).
- No new dependencies. No external requests. Keep `app.js` ≤ 120 KB.

Verify: `node --test web/app.test.js` (expect ≥ 22 tests).
