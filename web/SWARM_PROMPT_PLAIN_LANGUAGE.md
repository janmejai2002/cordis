# JOB: kill the jargon, make the gate experience explain itself

The founder's verdict on the live page: *"Optical Verification Bench · PR #418 — all such AI-slop words
should not be there. The gate interface should intuitively clear it out so anyone who works with AI
agents understands this is useful for them too, whatever they are building."*

You own `web/index.html`, `web/app.js`, `web/styles.css`. Make **targeted edits**, not rewrites.
Keep `node --test web/app.test.js` green (18 tests). Do not touch assets, scripts, or docs.

## 1. Banned words (delete on sight)
`Optical`, `Bench`, `Chamber`, `ForgeGuard`, `AST Integrity`, `Diff Mutation`, `Edge Fuzz`,
`Tampered AI PR`, `Verified Clean PR`, `quarantine`, `provenance`, `deterministic prison`,
`counterfeit red`, `harness`, and any `Gate N · <codename>` label. Gate **numbers** stay (Gate 0/1/2/3A)
because they map to the CLI output — but a number must never appear without a plain-language name.

## 2. Replace codenames with the question each check answers
This is the whole job: a person who has never used Cordis should read four phrases and know exactly
what is being checked.

| id | Old label | New label (exact) | What the drawer says (exact intent) |
|---|---|---|---|
| g0 | Gate 0 · ForgeGuard | **Did the agent skip your hooks?** | Checks the commit/CI actor and whether pre-commit or Claude Code hooks were bypassed (`--no-verify`, tampered hook files). |
| g1 | Gate 1 · AST Integrity | **Were the tests weakened or mocked?** | Compares the tests before and after the change: deleted assertions, `assert x is not None` instead of a real value, and mocks of the function under test. |
| g2 | Gate 2 · Diff Mutation | **Does the fix work for more than one input?** | Rewrites the changed function in small ways (`==`→`!=`, `>`→`>=`). If the tests still pass, the change was never really tested. |
| g3a | Gate 3A · Edge Fuzz | **What happens at the edges?** | Replays the old and new function over 200 edge inputs (0, -1, NaN, empty list, boundaries) and reports the first input where they disagree. |

## 3. Hero stage, reframed (exact copy)
- **Stage title:** `Why this pull request is blocked` — and a small neutral chip `example PR` (not `PR #418`).
- **One-line reason under the title:** `The agent changed the test so it passes, instead of fixing the bug.`
- **Toggle:** `Blocked example` / `Clean example` (replace "Tampered AI PR [BLOCKED]" / "Verified Clean PR [APPROVED]"). Keep `data-hero-mode` and `role="tab"` semantics.
- **Verdict strip:** `Blocked · exit 1` + `Fails "Were the tests weakened or mocked?" — assert token is not None replaced a real expected value.`
- **Footer links:** `See the full diff →` (to `#proof`), `Try it on your repo →` (to `#deploy`).

## 4. Make the four checks readable without clicking
Under the baked stage add a plain-language legend row (`<ol class="check-legend">`), always visible, that
mirrors the four markers:

```
1  Hooks bypassed?        no   ✓
2  Tests weakened?        yes  ✗
3  One input only?        yes  ✗
4  Edge values?           fails at 100.01  ✗
```
Each item is a link/button that focuses the matching marker (same event as the pin). This is the
"explain it to a colleague" layer: it must make sense with no hover, no tooltip, and with JS off
(static PASS/FAIL text in the HTML).

## 5. Marker design (pins)
- Marker = number + short state (`✓` / `✗`), max ~150 px wide, no codename.
- Add a **1px leader line** from each marker to its station on the image using a CSS pseudo-element
  rotated toward the rail (approximate is fine; the markers sit at 16%/58% alternating rows).
- `aria-label` must be the full question plus the state, e.g.
  `"Were the tests weakened or mocked? Result: failed"`.
- Keyboard: focus ring visible; `aria-pressed` unchanged.

## 6. Audience clause (one sentence, honest)
Add exactly one line under the hero deck:
`Written for anyone shipping code an AI agent touched: Python today, with TypeScript, Go and Rust checks labelled experimental.`
Do not claim polyglot parity — Gate 2 mutation is Python-only today.

## 7. Everywhere else on the page
- `#proof` heading/copy: same de-jargoning. `Watch pytest exit 0 on a broken AI patch—and Cordis block it.` becomes `A failing test suite that still goes green` or similar plain phrasing; scenario cards become `What the agent did` (e.g. `Hardcoded one value`, `Weakened the assertion`, `Mocked the function`, `Actually fixed it`).
- `#architecture` gate cards use the same four questions as headings, with the CLI gate id as a quiet mono suffix `gate 1`.
- `#pilot` / `#deploy`: no changes beyond what de-jargoning requires.

## Constraints
- No new dependencies, no external requests, no `http` URLs in CSS.
- Keep every id the tests require (`simulator`, `security`, `pricing`, `waitlist`, `waitlist-form`, `faq`,
  `hero-stage`, `hero-poster`, `hero-scrub`, `gate-detail`, and the `data-gate` values).
- Keep the `373 tests`, `anthropic-sdk-python#2053`, `instructor#2878` literals.
- Add one test: no banned word may appear in `index.html` (case-insensitive, word-boundary, excluding
  `docs/` links). This is the anti-slop regression guard.

## Verify
`node --test web/app.test.js` green (19 tests expected), and report the byte delta for each file.
