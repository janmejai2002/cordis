# Cordis Website — Design Brief (Phase 1 synthesis)

Synthesis of `docs/audits/MESSAGE_AUDIT.md` and `docs/audits/EXPERIENCE_AUDIT.md`, constrained by the
founder's brief. This is the only document Phase 2+ may treat as truth. If a builder wants to deviate,
it must say why in its own job notes.

> **Founder note (binding):** the phase prompt was AI-drafted; the *original* ideation was the founder's:
> a 3D native experience driven by scroll, interaction and clicks, that makes the product explainable
> and intuitive to fix. The budgets below are **guards against bloat, not handcuffs**. Prefer the
> creative option when it measurably improves comprehension and stays honest about bytes. Deviating
> upward is allowed within ~15% with a measured justification in the PR; deviating for framework
> weight is not.

---

## 1. The story the site tells (one narrative, six beats)

A CTO has 20 seconds. They must leave able to say three things: **what breaks**, **proof it works**,
**what to type**.

> **Spine:** Cordis catches AI pull requests that fake green tests — deterministically, with zero LLM
> calls, inside your own runner.

| Beat | Section | The one job | What the visitor now believes |
|---|---|---|---|
| 1 | `#hero` | Name the failure in 11 words, show the machine, give one command | "Agents fake green. There is a tool that catches it." |
| 2 | `#proof` | Watch `pytest` pass a broken patch, then watch Cordis name the exact mutant and the one test that kills it | "I saw it catch a real one." |
| 3 | `#architecture` | Four gates, scoped to the diff, plus zero-egress proof | "I understand the mechanism and it will not leak code." |
| 4 | `#compare` | Honest scope: what it replaces, what it complements, what it cannot do yet | "They are not overselling." |
| 5 | `#deploy` | One workbench → real `cordis.toml` + Action YAML, shadow mode default | "I can try this in 60 seconds." |
| 6 | `#pilot` | MIT $0 forever, 14-day shadow pilot, hosted app explicitly Roadmap | "I know exactly what it costs and what is not ready." |

**The 20-second test is the acceptance test for the whole page:** problem named (hero), proof seen
(hero proof strip + a visible "watching it catch" affordance), next action singular (one primary CTA).

---

## 2. Decisions (and the trade-offs rejected)

| # | Decision | Rejected alternative | Why |
|---|---|---|---|
| D1 | **One primary CTA**, verb discipline: `Start 14-Day Shadow Pilot` (primary), `Inspect Live Diff Catch` (secondary), `Copy uvx Demo` (inline action). Header uses the same primary verb as the hero. | Three equal-weight buttons with three verbs (today) | The 20-second test fails on "next action" when verbs compete. |
| D2 | **Six sections**, no more. `#personas`, the ROI calculator, and the objection grid are deleted (already done in the merge). | Keeping a role switcher | Persona tabs are a design smell: they let the writer avoid choosing one reader. |
| D3 | **3D is baked and scroll-scrubbed, not WebGL.** Blender renders a **48-frame sequence at 880×550 WebP q80** (~20–26 KB/frame, ~1.0–1.2 MB total) of the Six-Gate Optical Bench camera path, scrubbed by scroll on a canvas; poster is a single WebP (~95 KB) with an AVIF twin. | (a) runtime three.js (violates 120 KB JS + "baked"), (b) 60 fps video loop (not scroll-linked; seek jank on Safari), (c) static posters only (loses the founder's scroll requirement) | Frames are the only baked technique that binds to scroll with no seek jank and no JS framework. Above-fold stays ~150 KB because frames load **after** LCP, progressively. |
| D4 | **Mobile (≤ 900 px) gets the poster + DOM gate buttons**, not the frame sequence. | Serving 48 frames to phones | 1.2 MB of frames on a 4G phone is a product own-goal; the comprehension path is preserved via the proof section. |
| D5 | **Gate clicks are DOM buttons pinned over the baked stage** (authored gate positions exported from Blender as normalized JSON), not raycasting. | WebGL raycasting | Zero JS 3D, perfect keyboard parity, and `aria-pressed` state for free. |
| D6 | **Self-hosted fonts** (Inter Tight + JetBrains Mono subset WOFF2, already in `web/assets/fonts/`, 76 KB, OFL). "No external fonts" = no third-party request; these are same-origin files. | `system-ui` (current) | The audit's P1 craft finding: raw Segoe UI is the loudest "AI template" tell. |
| D7 | **Test count is 373** — measured `Ran 373 tests ... OK` on `python -m unittest discover -s tests -q` (Python 3.13, 193 s). Page copy must say `373 tests`; the old "372" was stale. | "372 tests" hardcoded | The message audit flagged the drift; the suite is the only source of truth. |
| D8 | **JS-off must be complete.** Default diff, default YAML/TOML, default brief, and open FAQ bodies ship in the HTML; JS only enhances. | Today's blank panels with `hidden` | 30% of the page is currently unreadable with JS off. |

> **Superseded number (2026-11-30, v0.4.0):** the D7 decision recorded `373 tests` for the v0.3.0 era. The current suite reports `Ran 432 tests ... OK`; the live claim is tracked in [CLAIMS.md](CLAIMS.md). This line is kept as history, not as current copy.

---

## 3. Reference bars (what to borrow, never the assets)

| Reference | Borrow exactly this |
|---|---|
| **Linear** | Quiet chrome, hairline borders, density without noise, keyboard-first affordances |
| **Vercel / Geist** | Mono labels for data (`5/5`, `0 deps`, exit codes), restraint, product-led dark surfaces |
| **Raycast** | Command-palette interaction grammar; glass used once, not everywhere |
| **Resend** | Code-as-hero: the command is the picture |
| **Stripe docs** | Progressive disclosure: pill → one sentence → full evidence drawer |
| **Cursor / Devin** | Show the trace, never claim autonomy |
| **Spline / Framer** | Scroll-linked 3D scenes *within* a weight budget |
| **Lusion / Active Theory** | Interaction craft, budgeted and interruptible |
| **shadcn/ui** | Component conventions an agent can reproduce consistently |

**Anti-patterns (auto-reject in review):** competing heroes · gradient blobs · emoji-as-icons ·
decorative accent colour · autoplaying 3D that hides the value prop · three CTAs with different verbs ·
uniform card grids · `transition: all` · glow shadows as depth.

---

## 4. Backlog (from both audits, deduped and re-ranked)

### P0 — must land in this rebuild
1. **Payload**: retire the 4.38 MB PNG set; ship `<picture>` AVIF+WebP posters with
   `fetchpriority="high"` on the hero and `loading="lazy"` elsewhere; keep `hero-vault.png` on disk
   only for `og:image`/`twitter:image`. Above-fold ≤ 600 KB.
2. **CSS rewrite**: `styles.css` still styles the deleted 15-section DOM. 20+ live classes have no
   rules and ~89 dead classes remain. Rewrite to the 6-section markup; delete the dead.
3. **Gate interaction**: `.hud-pill` had `pointer-events: none` and vanished at ≤600px. Gates become
   real focusable buttons with a visible focused state, a one-line summary, and a jump to the matching
   evidence in `#proof`. Never hidden on mobile.
4. **JS-off completeness**: real default content in HTML for the diff pane, workbench outputs, pilot
   brief, and FAQ bodies.
5. **Honesty**: no price for the unbuilt Hosted App; upstream PR status stated plainly; no public
   GitHub issue as a form sink (the current pilot form posts the user's email to a public issue);
   test count must match the suite.
6. **3D budget**: baked assets only, aspect-ratio boxes reserved, zero CLS, reduced-motion and no-JS
   fall back to the poster.

### P1 — lands in the same wave if the builder has budget
7. Focus visibility everywhere (`:focus-visible` 2 px cyan, 2 px offset); `--rose` → `#fb7185` for
   AA on elevated surfaces; no text < 12 px.
8. Mobile: proof-strip labels wrap (no ellipsis), outcome badge docks below the stage, mode toggle
   stacks, comparison table gets a scroll container + hint.
9. Craft: remove `--violet`, glow dots, hover-lift on static cards, `will-change` with no motion,
   `transition: all`; pricing flattens to 2 honest tracks + Roadmap card.
10. A11y semantics: tablists get `role="tabpanel"` + `aria-controls` + Home/End; tier titles become
    `<h3>`; headings stay in order.

### P2 — note, do not block
11. Motion inventory cleanup; resize redraw under reduced motion; per-property transitions.
12. Tiny content polish inside the FAQ and the evidence cards.

---

## 5. Contracts (Phase 3 builders code to these; a test enforces them)

### 5.1 Section + id contract
```
<section id="hero">        #hero-stage, #hero-poster, #hero-scrub, #gate-detail
<section id="proof">       #simulator, #simulator-diff, #gate-trace, #simulator-verdict, #fix-panel
<section id="architecture">#security, #gate-list, #scope-details
<section id="compare">     #faq, #compare-table
<section id="deploy">      #builder, #toml-out, #yaml-out
<section id="pilot">       #pricing, #waitlist, #waitlist-form, #pilot-brief
```
All ids the old test asserts (`simulator`, `security`, `pricing`, `waitlist`, `waitlist-form`, `faq`)
must survive. Keep `anthropic-sdk-python#2053`, `instructor#2878`, and the measured test count as
literal strings.

### 5.2 Interaction contract
- Gate pins: `<button class="gate-pin" data-gate="g0|g1|g2|g3a" aria-pressed="false" aria-controls="gate-detail">`.
  Clicking emits `cordis:gate-focus` with `{detail:{gate}}`, sets `aria-pressed`, and opens
  `#gate-detail` with: what the gate checks (1 sentence), the failing example (code), and a link to
  the matching proof row.
- Mode: `[data-hero-mode="tampered|verified"]` emits `cordis:mode-change`.
- Scenario tabs: `[data-scenario]` inside `#proof`; exactly one active; keyboard arrow + Home/End.
- Replay: `#replay-demo` re-runs the trace from step 0 with the same timings.
- Fix-it: `#fix-panel` renders mutant → suggested test → FAIL→PASS diff; when no suggestion exists it
  says so in plain words (honesty caveat).
- Copy: every `data-copy-target="<id>"` must point to an existing element id (test-enforced).

### 5.3 Test extensions (append to `web/app.test.js`, never weaken it)
1. **DOM-reference integrity**: every `getElementById("x")` literal in `app.js` resolves to an id in
   `index.html`.
2. **No dead interaction CSS**: `.gate-pin` must not inherit `pointer-events: none`; gates must not be
   `display:none` at any breakpoint.
3. **JS-off defaults**: `#simulator-diff`, `#toml-out`, `#yaml-out`, `#pilot-brief` contain non-empty
   text in the HTML source; `<details>` FAQ bodies are not `hidden`.
4. **Budget guards**: no `<img>` over 200 KB referenced from the hero; total referenced page weight
   (html+css+js+hero poster) ≤ 600 KB; `app.js` ≤ 120 KB.
5. **Baked-3D contract**: the stage element declares `data-frames` and `data-frame-ext`, the frame
   path template resolves to existing files, and a poster `<img>`/`<picture>` exists.
6. **Honesty**: page contains no `$24`, no `mailto:janmejai2002@gmail.com`, and the test-count literal
   equals the count reported by the suite (keep this as a documented constant updated in one place).

---

## 6. Phase map and merge order

| Phase | Owner | Files | Gate |
|---|---|---|---|
| 2 | builder (Blender) | `web/scripts/*`, `web/assets/3d/*` | `python web/scripts/verify_frames.py` (frame count, byte budget, poster exists) |
| 3-B1 | builder | `web/index.html` | `node --test web/app.test.js` |
| 3-B2 | builder | `web/app.js`, `web/assets/js/*` | `node --test web/app.test.js` |
| 3-B3 | builder | `web/styles.css` | `node --test web/app.test.js` |
| 4 | qa | report only | render matrix + a11y + budgets |
| 5 | reviewer (different account) | report only | APPROVE / REQUEST_CHANGES |
| 6 | main | merge B1 → B2 → B3, tests green after each | live URL re-verify |

**Definition of done:** all P0 + P1 landed · every budget measured and reported · `node --test` green ·
`prefers-reduced-motion`, JS-off, and keyboard paths verified by hand · no invented numbers ·
PROGRESS.md updated with measured payload and timings.

---

## 7. Creative bets (where we go past the literal spec)

These are the ideas that make the page feel authored rather than generated. Each is budgeted.

1. **Proof in the first three seconds.** The poster is not frame 0 — it is **frame 24**, the moment the
   beam hits the failing gate. Overlaid on it: a live-looking verdict stamp (`BLOCKED · exit 1`) and one
   rose shard labelled with the real cheat (`assert token is not None`). A CTO sees a *catch*, not a
   hero image, before scrolling at all. Cost: 0 extra bytes.
2. **Gate pins that punch in.** Clicking a station doesn't animate — it cross-fades the canvas to one of
   **four zoomed stills** (one per gate, ~60 KB each, lazy, desktop only) with the evidence drawer
   sliding over it. `prefers-reduced-motion` gets the still with no fade. Cost: ~240 KB, deferred.
3. **Two endings, one sequence.** Frames 0–31 are mode-neutral. The last **9 frames** exist twice:
   `verified` (beam passes, seal stamps emerald) and `tampered` (crystal shatters into the trap). Only
   the tail is doubled. Cost: +~250 KB, desktop only, lazy.
4. **The fix-it panel types itself.** 3 KB of vanilla JS renders the surviving mutant, then the
   generated invariant test, then the FAIL→PASS diff at reading speed, with a `Skip` control. No
   library, no fake precision in the copy.
5. **The seal is copyable.** The BLAKE2b receipt pill is a real `<button>` that copies the hash, and on
   first view the hairline scan sweeps once (600 ms, then never again). Proof you can take with you.
6. **Mono as the product's voice.** Every number, exit code, gate and hash is set in JetBrains Mono at
   a consistent size; prose stays in Inter Tight. The page should read as *instrument*, not *brochure*.

**Explicit non-bets:** no cursor-following 3D, no auto-rotating camera, no particle fields, no
scroll-hijacked sections, no second interactive demo competing with `#proof`, no video with sound.

