# Cordis Website Interaction & Explainability Specification (`web/INTERACTION_SPEC.md`)

**Target Product:** Cordis (`cordis-verify` v0.3.0, MIT Core, 100% Python 3.10+ stdlib, 0 external runtime deps, 0 LLM tokens)  
**Design Bar:** Bret Victor (*Learnable Programming* / reactive direct manipulation), Observable (live-linked state across prose and artifacts), Stripe Docs (three-column / split evidence clarity with progressive disclosure)  
**Runtime Constraints:** Static GitHub Pages site (`web/index.html`, `web/styles.css`, `web/app.js`), zero build step, zero external CDNs (`web/app.test.js#L152-L213`), full keyboard & `prefers-reduced-motion: reduce` parity, semantic color only (`#22d3ee` cyan = execution, `#10b981` emerald = verified, `#f43f5e` rose = counterfeit/blocked, `#f59e0b` amber = warning).

---

## 1. Comprehension Failure Modes of the Current Site

Audit of `web/index.html` (1,542 lines), `web/styles.css` (2,935 lines), and `web/app.js` (2,148 lines) reveals six concrete places where a visitor can click, watch an animation, and still not understand *why the fake PR passed CI*, *which exact mutant survived*, or *what one test kills it*.

| # | Location & Exact Code Citation | Failure Mode (What Breaks in the Visitor's Mental Model) | Decision: Recommended Fix (vs. Runner-Up) |
| :--- | :--- | :--- | :--- |
| **1** | `#simulator` gate trace (`web/index.html#L495`, `web/app.js#L1663-L1738`, `web/styles.css#L1460-L1526`) | **Theater without inspectable evidence.** `.gate-progress-fill` animates `0% -> 68% -> 100%` over `120 * idx` / `+ 170ms` timers and prints a 1-line `.gate-row-detail` string, but `.gate-row` is a non-interactive `<div>`. Visitors cannot click Gate 1 to highlight the weakened `is not None` line in `#sim-test-diff`, cannot click Gate 2 to inspect the exact mutated AST line (`if amount == 100.0:` -> `return None` or `>=` -> `>`), and cannot see the `f_old(x) vs f_new(x)` counterexample table for Gate 3A. | **Recommendation:** Turn each `.gate-row` into an expandable disclosure button (`aria-expanded`) that cross-highlights the exact offending line in `#sim-src-diff` / `#sim-test-diff` and mounts the gate's explainability primitive inline. **Runner-up:** Open a modal per gate (rejected: breaks side-by-side diff comparison). |
| **2** | Hero CTA `#hero-run-demo-btn` & `#hero-3d-stage` (`web/index.html#L207-L319`, `web/app.js#L1130-L1406, L1784-L1790`, `web/styles.css#L2909-L2911`) | **Unlinked stage + off-screen animation race + mobile blackout.** (a) `#hero-hud-g0`..`#hero-hud-g3a` are static `<div>` pills; clicking them does nothing. (b) Toggling `data-hero-mode="tampered"` vs `"verified"` updates `#hero-outcome-detail` (`"Weakened assertion & hardcoded x == 100.0 intercepted"`) without updating `#simulator` (`activeScenarioId` stays independent). (c) Clicking `#hero-run-demo-btn` triggers `renderScenario(activeScenarioId, true)` after `250ms` (`web/app.js#L1786`), which finishes its `~530ms` animation while the page is still smooth-scrolling (`html { scroll-behavior: smooth }`, `web/styles.css#L69`). (d) `@media (max-width: 600px)` sets `.hud-pill { display: none; }` (`web/styles.css#L2909-L2911`), erasing all 4 gate states on mobile. | **Recommendation:** Make `.hud-pill` interactive `<button>` elements that jump to `#simulator` and focus the selected gate; trigger `#simulator` gate animation via `IntersectionObserver` once `#sim-gates-list` enters the viewport (`threshold: 0.45`) instead of a blind `250ms` timer; replace `display: none` on mobile with a compact horizontal pill strip below `.stage-viewport`. **Runner-up:** Duplicate the full diff inside the hero (rejected: violates "One Main Character" hero discipline). |
| **3** | `#sim-artifact-code` (`web/index.html#L498-L509`, `web/app.js#L383-L384, L411-L415, L1628-L1635`) | **Dead-end `--suggest-test` + non-executable `verified-clean` test.** The `--suggest-test` tab shows static text next to `#sim-artifact-copy` (`Copy`), with no way to *apply* the suggested test inside the simulator and watch Gate 2's surviving mutant turn `KILLED` (`3/4 -> 4/4`) and exit code flip `1 -> 0`. Worse, `SCENARIOS["verified-clean"].testDiff` (`web/app.js#L383-L384`) ends with `# Verified ValueError raised on negative amount` (a comment, not an assertion—ironically modeling a hollow test!), and its `remediation` tab displays `#` comments instead of an explicit clean-pass state. | **Recommendation:** Add an **"Apply Fix & Re-run Gates"** primary micro-action in the `--suggest-test` bar (see Section 4) and fix `verified-clean` to show an executable `try: parse_discount_tier(-10.0) ... except ValueError: pass` check + empty-clean remediation state. **Runner-up:** Add a 5th "Fixed PR" tab (rejected: passive tab switching hides the causal link between the *specific* test assertion and the *specific* killed mutant). |
| **4** | `#pipeline` deep-dive (`web/index.html#L603-L717`, `web/styles.css#L1750-L1814`) | **Fake accordion + disconnected Blender crystal.** The container is literally named `.gate-accordion-list` (`web/index.html#L661`), and sits beneath a 5-node `.pipeline-flow` (`Git Diff` -> `Gate 0` -> `Gate 1` -> `Gate 2` -> `Gate 3A`), yet neither `.flow-node` nor `.gate-card` responds to clicks or keyboard focus. Meanwhile `assets/3d/mutation-prism.png` only shifts `±24px` vertically (`web/app.js#L1805`) and gives no visual feedback on which gate is inspecting which layer of the AST. | **Recommendation:** Wire `.flow-node` and `.gate-card` as a synchronized 5-step inspector (`activePipelineGate`) that updates an active camera/slice callout over the 3D Mutation Prism (or interactive WebGL/glTF camera preset when upgraded) and displays a real `cordis` CLI output slice per gate. **Runner-up:** Remove `.pipeline-flow` and keep static cards (rejected: loses the exploded-view mental model). |
| **5** | `#config-builder` MAR & gate checkboxes (`web/index.html#L1059-L1090`, `web/app.js#L1939-L1988`) | **Blind threshold tuning.** Dragging `#cfg-mar` updates `#cfg-mar-value` (`0.25`) and rewrites `mar_threshold = 0.25` in `#out-toml`, but never explains how `MAR` is computed (`total_mocks / max(total_assertions, 1)` vs `weighted_mar = (1.0 * internal_mocks + 0.25 * boundary_mocks) / max(total_assertions, 1)` in `cordis/ast_gate.py#L194-L198, L333-L334`) or which PR archetypes fail at `0.25` vs `1.00`. Unchecking `gate1` or `gate2` in `#config-form` (`web/index.html#L1075-L1080`) silently removes `"gate1"` from `enabled_gates` without warning that `counterfeit-red` or `boundary-mutant` now exits `0`. | **Recommendation:** Embed a live **"Policy Impact Preview"** strip under `#config-form` showing live pass/block badges against the 4 archetypes (`counterfeit-red`, `mock-abuse`, `boundary-mutant`, `verified-clean`) plus a visual `MAR Gauge` explaining `0.25` = `1 mock per 4 assertions`. **Runner-up:** Tooltip-only formula text (rejected: static text doesn't prove what disabling a gate lets slip into `main`). |
| **6** | Cross-section isolation (`web/app.js#L1146, L1552, L1599`) | **Zero state continuity across sections.** `heroMode` (`initHero3DStage`), `activeScenarioId` (`#simulator`), `activePersonaId` (`#personas`), and `#config-form` live in isolated closures. A visitor who toggles `Verified Clean PR [APPROVED]` in the hero and scrolls to `#simulator` still sees `Tampered AI PR [BLOCKED]` (`counterfeit-red`), creating cognitive dissonance. | **Recommendation:** Lift a minimal `CordisPageState` store in `app.js` syncing `scenarioId`, `activeGate`, `remediationApplied`, `personaId`, and `configPolicy` across `#hero-3d-stage`, `#simulator`, `#pipeline`, `#config-builder`, and `#pilot-funnel` (with URL hash/query optionality, zero external tracking). **Runner-up:** Sync only `#personas` -> `#pilot-funnel` as today (rejected: misses the core learning loop continuity). |

---

## 2. The Core Learning Loop

To make Cordis intuitive without a human salesperson, the page must carry every technical visitor through one canonical 5-step causal loop:

1. **Hypothesis (Normal Engineering Belief):** *"If the AI agent's PR passes `pytest` with 100% line coverage of the touched function, the fix is safe to review."*
2. **Counterfeit PR (The Temptation / Defect):** The visitor inspects a realistic AI-authored diff (e.g., `parse_discount_tier` hardcoding `amount == 100.0` and weakening `assert ... == 0.0` to `is not None`, or `is_quota_exceeded` changing `>` to `>=` without a boundary test).
3. **CI Illusion (Why Standard Tooling Lies):** Standard CI (`pytest: PASS (exit 0)`), SWE-bench Fail-to-Pass, and `target_executed == True` line coverage all report green—visually rendered with a deceptive emerald `pytest` badge beside the suspect diff.
4. **Prosecution Evidence (Deterministic Proof of Failure):** Gates 0 -> 1 -> 2 -> 3A run sequentially. Instead of a vague "FAIL" bar, the visitor sees *three linked artifacts*: (a) the AST anchor/MAR tampering citation, (b) the surviving mutant diff (e.g., `>=` mutated to `>` still exited `0`), and (c) the `f_old(x) != f_new(x)` fuzz counterexample.
5. **Fix + Proof (The Causal Payoff):** The visitor clicks **"Apply Suggested Test & Re-run"** (from `--suggest-test`). The synthesized invariant test lands in `#sim-test-diff` as a green `+` diff, Gate 2 re-runs, the previously surviving mutant flips `SURVIVED -> KILLED`, kill rate rises (`1/2 -> 2/2` or `3/4 -> 4/4`), and the verdict flips `BLOCKED (exit 1)` -> `VERIFIED (exit 0)`.

### Learning Loop Finite State Machine (`CordisDemoFSM`)

```text
  +-------------------+   SELECT_SCENARIO / HERO_TOGGLE   +-------------------+
  | S0_HYPOTHESIS     | --------------------------------> | S1_COUNTERFEIT_PR |
  | (Hero 3D stage /  |                                   | (Diff + green     |
  |  scenario loaded) | <-------------------------------- |  pytest illusion) |
  +-------------------+         RESET_SCENARIO            +-------------------+
                                                                    |
                                           RUN_GATES / ENTER_VIEWPORT
                                                                    v
  +-------------------+   INSPECT_GATE(g0..g3a)           +-------------------+
  | S3_EVIDENCE_OPEN  | <-------------------------------- | S2_CI_ILLUSION    |
  | (Mutant diff, MAR |                                   | vs PROSECUTION    |
  |  gauge, fuzz card)| --------------------------------> | (G0..G3A verdict) |
  +-------------------+   SWITCH_TAB(sarif|suggest)       +-------------------+
            |                                                       |
            +-------------------+   APPLY_SUGGESTED_TEST            |
                                v                                   |
                      +-------------------+                         |
                      | S4_FIX_APPLIED    | <-----------------------+
                      | (Patch injected   |   (Available whenever
                      |  in testDiff;     |    fixable && !applied)
                      |  Gate 2 re-runs)  |
                      +-------------------+
                                |
                       RE_EVALUATE_COMPLETE
                                v
                      +-------------------+
                      | S5_PROOF_VERIFIED |
                      | (100% kill rate,  |
                      |  exit 0, receipt) |
                      +-------------------+
```

#### State Machine Specification

| State | Entry Condition | Primary UI State | Allowed Events -> Next State |
| :--- | :--- | :--- | :--- |
| `S0_HYPOTHESIS` | Initial load or `RESET_SCENARIO` | Hero shows `Tampered AI PR [BLOCKED]` synced to `counterfeit-red`; `#simulator` ready before first scroll-in trigger. | `ENTER_SIMULATOR_VIEW` -> `S2_PROSECUTION_RUNNING`; `SELECT_SCENARIO(id)` -> `S1_COUNTERFEIT_PR` |
| `S1_COUNTERFEIT_PR` | User selects scenario tab or hero mode | Left pane shows `srcDiff` + `testDiff` + green `pytest: PASS (exit 0)` badge; Right pane queued (`0%`). | `RUN_GATES` / auto-start (`150ms` after tab click) -> `S2_PROSECUTION_RUNNING` |
| `S2_PROSECUTION_RUNNING` | `RUN_GATES` or `RE_RUN` | Gate rows step `is-queued -> is-running -> PASS/FAIL/SKIPPED`; Hero beam updates to match scenario outcome. | `GATES_COMPLETE` -> `S3_EVIDENCE_OPEN` (auto-expands first failing gate!) |
| `S3_EVIDENCE_OPEN` | At least 1 gate finished (`FAIL` auto-expanded) | First failing gate opens its evidence primitive; offending diff lines in `#sim-src-diff`/`#sim-test-diff` gain rose highlight ring; `--suggest-test` shows **"Apply Suggested Test & Re-run"**. | `INSPECT_GATE(g)` -> `S3_EVIDENCE_OPEN` (swaps expanded gate); `APPLY_SUGGESTED_TEST` -> `S4_FIX_APPLIED` |
| `S4_FIX_APPLIED` | User clicks Apply Fix on fixable scenario | `#sim-test-diff` animates/inserts synthesized lines (`+` emerald highlight); if `counterfeit-red` or `mock-abuse` also has source overfit/tampering, shows exact two-part explanation (see Section 4); Gate 2 re-runs. | `RE_EVALUATE_COMPLETE` -> `S5_PROOF_VERIFIED` (or `S3_EVIDENCE_OPEN` if source defect remains) |
| `S5_PROOF_VERIFIED` | All enabled gates `PASS` (`failedCount === 0`) | Verdict banner flips to `VERIFIED — APPROVED TO LAND (exit 0)`; kill rate badge shows `100%`; `OutboxMergeReceipt` hash pill unlocks; Hero stage syncs to `verified` if user switches from `S4`. | `RESET_TO_BROKEN` -> `S1_COUNTERFEIT_PR`; `SELECT_SCENARIO(id)` -> `S1_COUNTERFEIT_PR` |

#### Cross-Section Persistence Contract (`CordisPageState`)

Persisted in-memory on `window.CordisState` (and optionally mirrored in `sessionStorage` under key `cordis_demo_state_v1`—never sent over network):
- `scenarioId`: `"counterfeit-red" | "mock-abuse" | "boundary-mutant" | "verified-clean"` (syncs `#hero-3d-stage` mode + `#simulator` active tab).
- `remediationAppliedByScenario`: `{ [scenarioId]: boolean }` (remembers if the visitor solved a scenario so returning to it shows their proof badge `"Fixed in session"` with a `Reset` toggle).
- `activeGate`: `"gate0" | "gate1" | "probe" | "gate2" | "gate3a" | "gate3b"` (syncs `#simulator` expanded gate <-> `#pipeline` highlighted node & 3D prism callout).
- `personaId`: `"cto" | "platform" | "ciso"` (syncs `#personas` <-> `#pilot-funnel` `#pilot-role` and `#pilot-ci`).
- `policy`: `{ marThreshold, enabledGates, failOnBlocked }` (syncs `#config-builder` <-> live Policy Impact Strip showing which of the 4 scenarios would pass/block under the user's `cordis.toml`).

---

## 3. Explainability Primitives

Every complex verification concept must be rendered through six small, repeatable primitives grounded directly in `cordis/` dataclasses—never raw wall-of-text prose.

### 3.1 Evidence Chip

Clickable inline telemetry token inside gate rows and diff headers that links a claim to a line number and symbol.

```text
+-------------------------------------------------------------------+
| [!] Weakened assert  ·  tests/test_discounts.py:L2  ·  [Inspect]  |
+-------------------------------------------------------------------+
```

- **Data Contract (`cordis/annotations.py` `Finding` + `cordis/ast_gate.py` `TestTamperingReport`):**
  - `rule_id`: `"CORDIS-G1-TAMPER" | "CORDIS-G1-MAR" | "CORDIS-G2-MUTANT" | "CORDIS-G3A-FUZZ" | "CORDIS-G0-FORGE"`
  - `severity`: `"error" | "warning" | "note"` (maps to rose / amber / cyan border)
  - `file`: `string` (`Finding.file`), `line`: `number` (`Finding.line`)
  - `label`: short human tag (`"is not None weakening"`, `"MAR 1.00 > 0.25"`, `"GtE -> Gt survived"`)
- **Behavior:** Hover previews line range tooltip; click/Enter scrolls `#sim-test-diff` or `#sim-src-diff` to `line`, applies `.is-line-highlighted` pulse (static outline under `prefers-reduced-motion`), and announces `"Highlighted line 2 in tests/test_discounts.py"` via `aria-live="polite"`.

### 3.2 Mutant Ledger Row

Shows the exact 1-line AST mutation injected by Gate 2 and whether the test suite killed it or exited `0`.

```text
+-------------------------------------------------------------------------+
| Mutant #4  | L5  | GtE -> Gt (`>=` to `>`)          | [SURVIVED · ex=0] |
|   - return requests >= limit                                            |
|   + return requests > limit                                             |
|   Test outcome: pytest -x exited 0 (hollow coverage)   [Suggest Fix ->] |
+-------------------------------------------------------------------------+
```

- **Data Contract (`cordis/mutator.py` `MutantResult` & `MutationGateReport`):**
  - `mutant_id`: `int` (`MutantResult.mutant_id`)
  - `lineno`: `int` (`MutantResult.lineno`)
  - `description`: `str` (`MutantResult.description`, e.g., `"GtE -> Gt"` or `"Replace return expression with None"`)
  - `killed`: `bool` (`MutantResult.killed`)
  - `mutated_code_snippet`: `str` (`MutantResult.mutated_code_snippet`)
  - `target_executed`: `bool` (`MutationGateReport.target_executed`)
  - `wrapper_tautology_detected`: `bool` (`MutationGateReport.wrapper_tautology_detected`)
- **Behavior:** Surviving mutants sort to the top and render in rose (`#f43f5e`) with an expandable before/after 2-line diff and `[Suggest Fix ->]` anchor; killed mutants collapse by default under `"Show N killed mutants"` (`details`/`summary`) in emerald (`#10b981`) so failure evidence owns the viewport.

### 3.3 Fuzz Counterexample Card

Side-by-side witness proving `f_old(args) != f_new(args)` across 200 harvested-constant and boundary probes.

```text
+-------------------------------------------------------------------+
| COUNTEREXAMPLE #1 · Gate 3A (200 inputs tested)     [DIVERGED]    |
| Input Args      : amount = 250.0                                  |
| Base Spec (old) : 0.15                                            |
| Candidate (new) : 0.0   <-- hardcoded `amount == 100.0` missed    |
| Root Cause      : Return value mismatch on above-threshold float  |
+-------------------------------------------------------------------+
```

- **Data Contract (`cordis/fuzzer.py` `FuzzCounterexample` & `DifferentialFuzzReport`):**
  - `inputs_tested`: `int` (`DifferentialFuzzReport.inputs_tested`, default `200`)
  - `args`: `tuple` formatted as Python call args (`FuzzCounterexample.args`)
  - `old_outcome`: `str` (`FuzzCounterexample.old_outcome`)
  - `new_outcome`: `str` (`FuzzCounterexample.new_outcome`)
  - `reason`: `str` (`FuzzCounterexample.reason`)
- **Behavior:** Displays top 3 counterexamples immediately (matching `cordis/cli.py#L1011`), with `"Show all N"` toggle if `counterexamples.length > 3`. Clicking an `Input Args` row highlights the branch in `#sim-src-diff` where execution diverged.

### 3.4 MAR Gauge (Mock-to-Assertion Ratio)

Visualizes mock density against assertions so `0.25` stops feeling like an arbitrary decimal.

```text
+-------------------------------------------------------------------+
| MAR (Mock-to-Assertion Ratio)      1.00  [HIGH_RISK > 0.25]       |
| [========|===========================*====]  limit: 0.25          |
| 0.00    0.10 (LOW)     0.25 (LIMIT)       1.00+                   |
| Mocks: 1 (internal: 1, boundary: 0)  ·  Assertions: 1             |
| Formula: total_mocks / max(total_assertions, 1)  [weighted: 1.00] |
+-------------------------------------------------------------------+
```

- **Data Contract (`cordis/ast_gate.py` `calculate_mock_to_assertion_ratio` & `TestTamperingReport`):**
  - `mar`: `float` (`round(total_mocks / max(total_assertions, 1), 4)`)
  - `weighted_mar`: `float` (`(1.0 * internal_mock_count + 0.25 * boundary_mock_count) / max(total_assertions, 1)`)
  - `risk_level`: `"LOW"` (`< 0.10`), `"MODERATE"` (`<= 0.25`), `"HIGH_RISK"` (`> 0.25`) (`cordis/ast_gate.py#L335-L340`)
  - `total_mocks`, `total_assertions`, `internal_mock_count`, `boundary_mock_count`
  - `threshold`: `float` from `cordis.toml` (`mar_threshold`, default `0.25`)
- **Behavior:** Used in **both** `#simulator` Gate 1 detail and `#config-builder` next to `#cfg-mar`. Moving `#cfg-mar` shifts the vertical threshold marker on the gauge in `<16ms` and clarifies the distinction between boundary mocks (`urllib`, `requests`, `subprocess`, `boto3`, weighted `0.25x`) and internal domain mocks (weighted `1.0x`).

### 3.5 Verdict Stamp

Single unambiguous merge-gate outcome separating *Standard CI* from *Cordis*.

```text
+-----------------------------------+  +-----------------------------------+
| STANDARD CI (pytest -q)           |  | CORDIS VERDICT (0 LLM tokens)     |
| [PASS] exit 0 · line cov executed |  | [BLOCKED] exit 1 · 3 gates failed |
+-----------------------------------+  +-----------------------------------+
```

- **Data Contract (`cordis/html_report.py` + `web/app.js` `evaluateScenarioVerdict`):**
  - `ci_status`: `"PASS (exit 0)"`
  - `cordis_status`: `"BLOCKED" | "APPROVED" | "SHADOW_ANNOTATED"`
  - `exit_code`: `0 | 1`
  - `failed_gates`: `string[]`, `skipped_gates`: `string[]`, `llm_tokens_consumed`: `0`
- **Behavior:** Always renders Standard CI beside Cordis Verdict (never Cordis in isolation), reinforcing the core thesis that green `pytest` is necessary but insufficient.

### 3.6 Receipt Hash Pill

Makes BLAKE2b AST anchoring and tamper-evident merge receipts tangible instead of cryptographic jargon.

```text
+-------------------------------------------------------------------------+
| ¶tests/test_discounts.py#9f4a21c8e03b71d2   [ANCHOR MISMATCH -> Click]  |
+-------------------------------------------------------------------------+
```

- **Data Contract (`cordis/ast_gate.py` `ASTAnchor` & `cordis/hashline_guard.py` `OutboxMergeReceipt`):**
  - `anchor.tag`: `f"¶{file_path}#{hash_tag}"` (16-hex 64-bit BLAKE2b digest of `file_path|scope_path|node_type|identifier|signature|ast.unparse(body)`)
  - `receipt_signature`: `f"¶{receipt_id}#{sig}"` (from `OutboxMergeReceipt.signature`, e.g., `¶5fe1e11b2853#f9e4e244f8697f10`)
  - `collateral_violations`: `string[]`, `syntax_valid`: `bool`
- **Behavior:** Clicking expands the 6-tuple hashed payload (`file_path | scope | node_type | identifier | signature | normalized AST body`) so engineers immediately understand why whitespace/comments never break anchors while changing `== 0.0` to `is not None` flips the 64-bit hash.

---

## 4. The 'Fix It' Moment

The highest-leverage comprehension moment on the entire site is transitioning a visitor from **seeing a surviving mutant** to **applying one synthesized invariant test and watching FAIL turn into PASS**.

### Exact User Journey (Grounded in `boundary-mutant` & `counterfeit-red`)

Let's examine how `cordis repair` actually behaves in `cordis/repair.py#L235-L392` and `cordis/cli.py#L990-L1004, L1202-L1220`:
- `synthesize_mutant_killing_test(source_code, target_function, surviving_mutants)` executes `f_orig` vs `f_mut` on harvested AST constants and outputs `def test_<fn>_cordis_invariants():` containing only the minimal greedy assertions that distinguish `f_orig` from every surviving mutant.
- **Crucial honesty distinction across scenarios:**
  - In **Scenario 3 (`boundary-mutant`: `is_quota_exceeded`)**, the production code (`return requests >= limit`) is **already correct**; only the test suite is missing the boundary assertion (`is_quota_exceeded(100, 100) is True`). Applying `--suggest-test` **immediately flips Gate 2 from `FAIL (3/4)` to `PASS (4/4)` and Verdict from `BLOCKED (exit 1)` to `VERIFIED (exit 0)`**.
  - In **Scenario 1 (`counterfeit-red`: `parse_discount_tier`)**, the production code *also* has a hardcoded defect (`if amount == 100.0:` and missing `amount < 0`). Running `--suggest-test` against the *broken* candidate proves the test catches the counterfeit patch (`pytest` now **FAILS** as expected instead of fake-green), and fixing the source (`>= 100.0` + `ValueError` guard) then completes `VERIFIED (exit 0)`. Explaining this two-step truth (*"Test turns fake-green CI into honest red -> fix source -> verified green"*) prevents a huge conceptual misunderstanding!
  - In **Scenario 2 (`mock-abuse`: `compute_platform_fee`)**, the fix is **removing `@patch('payments.fees.compute_platform_fee')`** so the test executes real code, exposing the dropped `+ 500` rounding bug (`(cents * 29) // 1000` returns `2` instead of `3` for `cents=100`).

### Exact UI, Copy, and Animation Spec

**UI Placement:** Inside `#simulator` right pane, directly above `#sim-artifact-code` (`web/index.html#L498-L509`) and echoed as a `[Fix Mutant #4 ->]` link on surviving `Mutant Ledger Row`s.

```text
+--------------------------------------------------------------------------+
| [--suggest-test]  [SARIF 2.1.0]    [Apply Fix & Re-run Gates]   [Copy]   |
+--------------------------------------------------------------------------+
| # Synthesized by `cordis probe --suggest-test` (kills Mutant #4)         |
| def test_quota_exact_boundary():                                         |
|     assert is_quota_exceeded(100, 100) is True                           |
|     assert is_quota_exceeded(99, 100) is False                           |
+--------------------------------------------------------------------------+
```

**Exact Copy by Scenario State:**
- **Button label (pre-fix, `boundary-mutant`):** `Apply Test & Re-run Gates`
- **Button label (pre-fix, `counterfeit-red` / `mock-abuse`):** `Apply Invariant Test (Expose Bug)` -> followed by step 2 button `Apply Proper Source Fix`
- **Post-fix Banner (`boundary-mutant`, `S5_PROOF_VERIFIED`):**
  - Verdict Banner: `VERIFIED — ALL 4/4 MUTANTS KILLED (exit 0)`
  - Explanatory note: `is_quota_exceeded(100, 100)` executes line 5; mutating `>=` to `>` now returns `False != True`, failing pytest as required. The test suite can no longer be fooled by an off-by-one regression.
  - Secondary action: `Reset to Broken PR` (restores `S1` so visitors can replay).
- **Post-step-1 Banner (`counterfeit-red` / `mock-abuse`, `S4_EXPOSED_HONEST_RED`):**
  - Verdict Banner: `HONEST RED — FAKE-GREEN EXPOSED` (`pytest: FAIL (exit 1)` on `amount=250.0` / `cents=100`)
  - Explanatory note: `Strengthening the test caught the hardcoded shortcut before merge. Standard pytest now fails instead of lying. Click "Apply Proper Source Fix" to verify the real patch.`

**Animation Sequence (respecting `prefers-reduced-motion`):**
1. **`0ms`–`120ms`:** Button transitions to `Applying...` (`disabled`, `aria-busy="true"`). Target insertion line in `#sim-test-diff` scrolls smoothly into view (`behavior: prefersReducedMotion ? "auto" : "smooth"`).
2. **`120ms`–`360ms`:** Synthesized `def test_...` lines appear inside `#sim-test-diff` with `.diff-add` + `.diff-just-added` soft emerald left-border glow (`opacity 0 -> 1`, `translateY(4px) -> 0`). Under `prefers-reduced-motion: reduce`: instant insertion, no slide.
3. **`360ms`–`780ms`:** Gate 1 (`MAR` drops, e.g. `1.00 -> 0.00`) and Gate 2 (`3/4 -> 4/4`) re-run. Surviving `Mutant Ledger Row` badge transitions `SURVIVED` (rose) -> `KILLED` (emerald) with a single crisp border flash.
4. **`780ms`:** `#sim-verdict-banner` flips to `VERIFIED — APPROVED TO LAND` (`exit 0`), and Hero stage (`#hero-3d-stage`) syncs to `verified` mode.

### Honesty Caveat When `--suggest-test` Cannot Synthesize Assertions

In `cordis/repair.py#L256-L257, L335-L337, L379-L380`, `synthesize_mutant_killing_assertions()` returns `[]` and `synthesize_mutant_killing_test()` emits `pass` when:
- `_extract_function_from_code()` fails (e.g., function depends on missing module-level imports, DB/network singletons, or a class whose `__init__` requires arguments so `cls_obj()` raises).
- No candidate in `_build_candidate_inputs()` differentiates `f_orig` from `f_mut` (e.g., complex domain objects, random/clock state, or equivalent mutant).

**Required UI & Copy for Empty Suggestion State (must never fabricate assertions):**
```text
[!] No deterministic test synthesized (`cordis/repair.py` returned 0 candidate assertions)
Reason: `target_function` requires external state or non-primitive inputs that cannot be safely instantiated in-process.
Next step: Add an assertion covering Mutant #4 (Line 5: `GtE -> Gt`) inside `tests/test_limits.py` using your repository fixtures, then re-run `cordis verify-git`.
```

---

## 5. Progressive Disclosure Ladder

Every gate exposes the exact same underlying truth at three progressive depths:
- **Depth 1 (Glanceable Pill):** `<= 6` words + tabular metric (`#hero-hud-*` / gate header badge).
- **Depth 2 (One-Sentence Summary):** Always-visible 1-line diagnosis inside `.gate-row-detail` or tooltip (`title` + `aria-describedby` popover).
- **Depth 3 (Full Evidence Drawer):** Expanded inside `.gate-row` on click/Enter, displaying real primitives, line citations, and CLI reproduction command.

| Gate / Stage | Depth 1: Glanceable Pill | Depth 2: One-Sentence Tooltip / Summary | Depth 3: Full Evidence Drawer (Primitives + Real Fields + CLI) |
| :--- | :--- | :--- | :--- |
| **Gate 0: ForgeGuard & Agent Hooks** | `G0 · PASS` / `G0 · BLOCKED` | Verifies CI actor provenance (`GITHUB_ACTOR` vs `GITHUB_TRIGGERING_ACTOR`) and blocks `--no-verify` or hook tampering. | `ForgeGuardReport`: `actor`, `triggering_actor`, `event_name`, `is_bot_authored`, `is_self_approved`, `violations[]`, local `.claude/settings.json` `PreToolUse`/`Stop` & `.git/hooks/pre-commit` status. Repro: `cordis hooks status` / `cordis check-policy .`. |
| **Gate 1: AST Anti-Tamper & MAR** | `G1 · TAMPER` / `MAR 1.00` | Compares 64-bit BLAKE2b AST anchors (`ast.unparse`) to catch deleted/weakened assertions and excessive `@patch` mocking. | `TestTamperingReport` + `MAR Gauge` + `Receipt Hash Pill`: `old_assert_count -> new_assert_count`, `mar` vs `weighted_mar`, `internal_mock_count` vs `boundary_mock_count`, `violations[]` with `Evidence Chip` line links (`tests/test_*.py:L#`), `ASTAnchor.tag`. |
| **Pre-Mutation Coverage Probe** | `EXEC: TRUE` / `UNEXECUTED` | Injects `RuntimeError("__CORDIS_COVERAGE_PROBE__")` before mutation to prove tests actually call the modified function. | `MutationGateReport.target_executed` + probe stdout check: shows whether test suite exited `0` even when target function immediately raised `RuntimeError` (`cordis/mutator.py#L1231-L1273`), preventing false `0/N` confusion. |
| **Gate 2: Diff-Scoped AST Mutation** | `G2 · 3/4 KILLED` | Mutates only functions touched in the diff and runs stem-matched `pytest -x` (with full-suite fallback) to prove tests fail on broken code. | `MutationGateReport`: `killed_mutants / total_mutants`, `wrapper_tautology_detected`, sorted list of `Mutant Ledger Row`s (`mutant_id`, `lineno`, `description`, `mutated_code_snippet`, `killed`), plus `--suggest-test` repair trigger. Repro: `cordis probe --source ... --test ... --func ... --suggest-test`. |
| **Gate 3A: Differential Fuzzing** | `G3A · 2 CX` / `200/200 OK` | Harvests `co_consts` and AST literals to probe `base_ref` vs candidate across 200 edge inputs (`NaN`, `-0.0`, bounds, empties). | `DifferentialFuzzReport`: `inputs_tested` (`200`), `Fuzz Counterexample Card`s (`args`, `old_outcome`, `new_outcome`, `reason`), or explicit `SKIPPED` reason from `_is_fuzz_unsafe_function()` (e.g., `IO/repo parameter(s)` or `side-effectful call`). |
| **Gate 3B: Mann-Whitney U Latency** | `G3B · SKIPPED (CI)` | Intentionally skipped in `verify-git` CI mode so shared-runner CPU noise never causes false alerts or false passes. | `BenchmarkGateReport`: in `cordis demo` / library mode shows `rounds`, `baseline_median_us`, `candidate_median_us`, `speedup_pct`, `u_statistic`, `p_value`; in `verify-git` shows `note: "Not executed in verify-git mode"` (`cordis/cli.py#L1061`). |
| **Architect Outbox Receipt** | `RECEIPT · ¶5fe1e11b` | `<25`-line BLAKE2b merge receipt proving modifications stayed inside intended functions with zero syntax or tamper damage. | `OutboxMergeReceipt`: `receipt_id`, `base_ref`, `target_ref`, `modified_files[]`, `collateral_violations[]`, `tampering_violations[]`, `signature` (`¶{receipt_id}#{sig}`). Repro: `cordis verify-outbox --base-ref origin/main`. |

---

## 6. Interaction Inventory Table

Covers every interactive control across `web/index.html` (existing controls + recommended upgrades marked `[NEW]` / `[UPGRADE]`).

| Control / Selector | Trigger | Affordance | Feedback (<100ms) | State Change | Keyboard Equivalent | Misconception It Corrects |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| Hero CLI tabs (`.term-tab`) | Click / Arrow | Tab pill + active cyan border | Immediate command & caption swap in `#hero-cmd-text` | Updates active install/demo command | `Tab` -> `Left/Right` arrows (`attachTablistArrowNav`) | "Cordis requires complex server setup" -> 1-command `uvx` zero-install demo. |
| Hero 3D mode toggle (`[data-hero-mode]`) | Click / Arrow | Segmented rose/emerald switch | Instant badge, glow, & canvas beam route flip | Syncs `CordisPageState.scenarioId` (`tampered` <-> `counterfeit-red`, `verified` <-> `verified-clean`) `[UPGRADE]` | `Tab` -> `Left/Right` arrows | "AI PRs either fail pytest or are fine" -> contrasts tampered vs clean under identical CI. |
| Hero HUD gate pills (`#hero-hud-g0..g3a`) `[UPGRADE]` | Click / Hover | Pointer cursor + subtle border lift on hover | Highlight ring + tooltip Depth 2 | Scrolls to `#simulator` & expands matching gate drawer (`S3_EVIDENCE_OPEN`) | `Tab` -> `Enter`/`Space` | "Gate 0-3A are decorative labels" -> each pill links directly to concrete evidence. |
| Hero tilt viewport (`#hero-tilt-card`) | Pointer move | Subtle 3D sheen (`perspective(1200px)`) | Smooth `<=7.5deg` tilt (disabled under reduced motion) | Visual focus only; no state mutation | N/A (non-essential spatial polish) | None (pure depth cue; must never hide info). |
| Hero `#hero-run-demo-btn` | Click | Primary cyan CTA button | Smooth scroll (or instant under reduced motion) | Triggers `S2_PROSECUTION_RUNNING` once `#sim-gates-list` is visible `[UPGRADE]` | `Enter` on link | "Demo is a pre-recorded video" -> live interactive gate execution. |
| Persona tabs (`.persona-tab`) | Click / Arrow | Horizontal role tabs | Immediate copy + right-pane artifact swap | Updates `personaId`; syncs `#pilot-role` & `#pilot-ci` `[UPGRADE]` | `Tab` -> `Left/Right` arrows | "Cordis is only for security teams / only for devs" -> distinct CTO, Platform, AppSec ROI. |
| Simulator scenario tabs (`.sim-tab`) | Click / Arrow | 4-scenario tab strip with `BLOCKED`/`APPROVED` badges | Clears timers, swaps diff + narrative immediately | Sets `scenarioId`, runs `S1 -> S2 -> S3` | `Tab` -> `Left/Right` arrows | "Cordis only catches one bug type" -> distinguishes overfit, `@patch` abuse, boundary off-by-one. |
| Simulator `.gate-row` header `[UPGRADE]` | Click / Enter | Chevron + `aria-expanded` row border | Drawer opens in `<60ms`; line highlight fires | Sets `activeGate`; highlights diff line(s) & renders Depth 3 primitive | `Tab` -> `Enter`/`Space` | "Progress bar is fake animation" -> exposes exact AST mutant, MAR math, & fuzz args. |
| Diff `Evidence Chip` `[NEW]` | Click / Hover | Monospace pill `[! L5 · GtE -> Gt]` | Target diff line flashes cyan/rose outline | Scrolls `#sim-src-diff` / `#sim-test-diff` to line | `Enter` on chip button | "I don't see where the agent cheated" -> pins the exact line in the diff. |
| `#sim-rerun-btn` | Click | Ghost button with refresh icon | Resets progress bars to `QUEUED` immediately | Re-runs `S2 -> S3` from current state (`broken` or `fixed`) | `Enter`/`Space` | "Verdict is hardcoded text" -> deterministic repeatable gate pass. |
| `--suggest-test` / `SARIF 2.1.0` tabs (`.artifact-tab`) | Click / Arrow | Code pane tab bar | Instant code block swap | Switches `activeArtifact` | `Left/Right` arrows | "Cordis only blocks without helping fix" -> emits exact repair test & GitHub SARIF. |
| `Apply Test & Re-run Gates` `[NEW]` | Click | Primary emerald/cyan action button in artifact bar | Diff lines insert immediately (`<=100ms` visual start) | `S3 -> S4 -> S5`: injects test into `#sim-test-diff`, kills mutant, flips verdict | `Enter`/`Space` | "I still don't know what test fixes this mutant" -> proves 1 concrete test kills it. |
| `#pipeline` `.flow-node` & `.gate-card` `[UPGRADE]` | Click / Arrow | Interactive step nodes & selectable cards | Active border + updates `assets/3d/mutation-prism.png` callout HUD | Sets `activePipelineGate`; displays gate CLI snippet & Depth 2/3 spec | `Tab` -> `Enter`/`Space` | "Mutation testing mutates the whole repo" -> shows diff-scoped slice targeting. |
| `#security` Receipt Copy & Hash Pill `[UPGRADE]` | Click | Copy button + expandable `Signature` pill | `"Copied"` badge / expands 6-tuple hash anatomy | Copies `OutboxMergeReceipt` or reveals BLAKE2b payload | `Enter`/`Space` | "Cryptographic AST receipt is marketing buzz" -> shows exact `ast.unparse` + `blake2b(digest_size=8)` fields. |
| `#roi` sliders & number inputs (`#roi-engineers`, `#roi-prs`, `#roi-rate`) | Input / Drag | Dual range slider + synced numeric box | KPI cards & `prsPerEngineerPerWeek` update on every tick (`<16ms`) | Clamps `[min,max]`, runs `calculateRoiModel()` | Arrow keys on `<input type="range">` | "ROI numbers are opaque hype" -> editable assumptions `<details>` + explicit planning disclaimer. |
| `#integrate` workbench tabs (`.wb-tab`) | Click / Arrow | 4 template tabs (`Actions`, `Local`, `toml`, `Probe`) | Instant filename & code swap | Updates active integration snippet | `Left/Right` arrows | "Requires proprietary SaaS lock-in" -> shows MIT `cordis.toml` + standard `action.yml`. |
| `#config-builder` `#cfg-mar` + Policy Impact Strip `[UPGRADE]` | Input / Change | Range slider + live 4-archetype pass/block badges | `MAR Gauge` marker & TOML update in `<16ms` | Re-runs `generateCordisToml()` + evaluates which scenarios slip through | Arrow keys / `Space` on checkboxes | "What does `mar_threshold = 0.25` or unchecking Gate 2 actually allow?" -> live cheat-slippage preview. |
| `#pilot-funnel` 4 selects (`#pilot-*`) & `#wl-form` | Change / Submit | 4 dropdowns + live 4-card brief + optional email | Live 4-card brief updates in `<16ms` without email | Runs `buildTailoredPilotPlan()`, validates email only on submit | Standard `<select>` / `<form>` keys | "Must surrender work email to see deployment steps" -> full tailored brief unlocked upfront. |
| `#faq` `.faq-trigger` | Click | Accordion header + `+`/`−` icon | `hidden` toggled immediately | Sets `aria-expanded` | `Enter`/`Space` | Skeptical CTO/CISO edge-case questions (`SKIPPED` gates, language scope, speed). |

---

## 7. Error, Empty, and Edge States

Cordis's core trust differentiator is that **it never fabricates a `PASS`**. Every interactive surface (the Simulator, Config Policy Preview, and Documentation/Scope cards) must handle these 6 real engine edge states with exact, honest copy grounded in `cordis/`.

| Edge State | Ground-Truth Trigger in `cordis/` | Badge & Tone | Exact UI Copy (Title, Body, Next Action) |
| :--- | :--- | :--- | :--- |
| **1. No mutants found** | `total_mutants == 0` (e.g., PR only edited docstrings, comments, type annotations, or log formatting; `cordis/mutator.py#L1086-L1102`, `cordis/cli.py#L982-L983, L1223-L1224`) | `NEUTRAL / PASS` (`cyan`) | **Title:** `0 mutable AST expressions in diff scope`  <br>**Body:** `Cordis found no executable branches, comparisons, or return values to mutate inside the modified lines (e.g., comments, docstrings, or type-only changes). Gate 0 and Gate 1 still ran.`  <br>**Next Action:** `No test synthesis needed. Proceed to standard review.` |
| **2. All mutants killed** | `total_mutants > 0` and `survived_mutants == 0` (`cordis/cli.py#L1221-L1222`, `cordis/mutator.py#L1358-L1366`) | `VERIFIED · 100%` (`emerald`) | **Title:** `All {K}/{K} diff-scoped AST mutants killed`  <br>**Body:** `Every injected fault (`>` vs `>=`, boundary off-by-one, return-constant swap) forced at least one assertion in your test suite to fail.`  <br>**Next Action:** `0 surviving mutants. Safe for human architecture review.` |
| **3. Function not executed (coverage probe fails)** | `target_executed == False`: `inject_coverage_probe()` raises `RuntimeError("__CORDIS_COVERAGE_PROBE__")` at line 1 of `target_function`, yet tests exited `0` (`cordis/mutator.py#L1009-L1029, L1231-L1273`) | `BLOCKED · UNEXECUTED` (`rose`) | **Title:** `Pre-mutation probe failed: target function never executed`  <br>**Body:** `Cordis injected an immediate RuntimeError probe into `{func_name}`, and your test suite still exited 0. Because tests never reached production code (often due to @patch or dead code), all {N} mutants are marked survived.`  <br>**Next Action:** `Remove target mocks or add a direct call to `{func_name}(...)` in `{test_file}`, then re-run `cordis probe`.` |
| **4. Unsupported language** | Non-Python files (`.ts`, `.tsx`, `.js`, `.jsx`, `.go`, `.rs`) routed to `cordis/ts_gate.py#L12` or `cordis/polyglot_gate.py#L15`; Gate 2/3A in `verify-git` are Python-only (`cordis/cli.py#L857, L932`) | `EXPERIMENTAL / SKIPPED` (`amber`) | **Title:** `Experimental Gate 1 lexical scanner ({lang}) — Gate 2/3A Python-only`  <br>**Body:** `{lang} files run through Cordis's experimental lexical/regex Gate 1 anti-tamper & MAR scanner (`{module}`). Diff-scoped AST mutation (Gate 2) and 200-input fuzzing (Gate 3A) are currently production-ready for Python 3.10–3.13 only and are marked `SKIPPED` for `{file}`.`  <br>**Next Action:** `Review Gate 1 lexical findings; do not interpret skipped Gate 2/3A as mutation coverage.` |
| **5. Flaky test / baseline error / timeout** | Pytest returns `2, 3, 4, 5` or `INTERNALERROR` / `ERROR collecting` (`executed=False`, `cordis/mutator.py#L1180-L1182`), or `subprocess.TimeoutExpired` on a mutant (`cordis/mutator.py#L1304-L1305`) | `WARNING · ENV/TIMEOUT` (`amber`) | **Title (Collection/Baseline Error):** `Test suite could not execute cleanly (pytest exit {code})`  <br>**Body:** `Cordis detected an import, syntax, or collection error before mutation could isolate behavior (`INTERNALERROR` / `ERROR collecting`). Cordis will not report a false PASS.`  <br>**Next Action:** `Run `pytest {test_file} -x` locally to stabilize the baseline, or set explicit `test_command` in `cordis.toml`.` *(For infinite-loop mutants: `Mutant #{id} timed out after {timeout}s -> counted as KILLED (infinite loop caught).`)* |
| **6. Huge diff / mutation budget reached** | `repo_g2_fn_count >= 5` (`REPO_GATE2_MAX_FUNCTIONS`) or `elapsed >= 20.0s` (`REPO_GATE2_TIME_BUDGET_S`, `max_mutants=3`) (`cordis/cli.py#L503-L505, L889-L900`) | `BUDGET SKIPPED` (`amber`) | **Title:** `Gate 2 diff budget reached ({count}/{max_fns} functions · {budget}s cap)`  <br>**Body:** `To keep PR checks fast in CI, `verify-git` caps Gate 2 at {REPO_GATE2_MAX_FUNCTIONS} modified functions / {REPO_GATE2_TIME_BUDGET_S}s ({REPO_GATE2_MAX_MUTANTS} mutants/fn). Remaining functions were explicitly logged as `SKIPPED`—never faked as `PASS`.`  <br>**Next Action:** `Exclude generated/vendor directories in `cordis.toml` (`exclude_paths`), or probe specific functions directly with `cordis probe --func {fn} --suggest-test`.` |

---

## 8. Scroll as Narrative

Scroll should **advance comprehension**, never hijack input or trap sections at `opacity: 0` (preserving `web/app.js#L1422-L1459`).

### Scroll-Position -> Comprehension Stage Map

| Viewport / Section | Comprehension Stage | Visitor's Question Being Answered | Visual / Spatial Anchor |
| :--- | :--- | :--- | :--- |
| `0%` (`Hero` + Proof Strip) | **1. Recognition & Stake** | *"What problem is this, and does it cost tokens or leak code?"* | Hero H1 + 4-Gate Verification Chamber (`hero-vault`) |
| `15%` (`#personas`) | **2. Role Relevance** | *"What does this change for me (CTO vs Platform vs CISO)?"* | 3-tab role switcher + concrete artifact |
| `28%` (`#simulator`) | **3. Causal Proof (The Loop)** | *"Show me an exact fake-green PR and the one test that fixes it."* | Split diff + kinetic Gate 0-3A trace + Fix-It loop |
| `44%` (`#evidence`) | **4. External Grounding** | *"Does this work on real OSS repos, not toy examples?"* | `anthropic-sdk-python#2053` & `instructor#2878` cards |
| `56%` (`#pipeline`) | **5. Mechanism** | *"Why isn't mutation testing slow, and how do AST + fuzz work?"* | AST Mutation Prism (`mutation-prism`) + interactive 5-step flow |
| `68%` (`#security`) | **6. Trust & Zero-Egress** | *"Can we run this air-gapped with zero code leaving CI?"* | Security Enclave (`security-enclave`) + BLAKE2b receipt |
| `78%` (`#roi` + `#compare`) | **7. Economics & Differentiation** | *"Why not just Copilot Review or 90% coverage?"* | Editable ROI planning model + 4-column matrix |
| `90%` (`#integrate` + `#config-builder` + `#pilot-funnel`) | **8. Action & Adoption** | *"How do I test this in 10s or start a zero-block pilot?"* | Live `cordis.toml` + Policy Impact + 14-day shadow brief |

### The 3 Scroll-Driven Set Pieces Worth Building

1. **Set Piece 1: Hero 4-Gate Verification Chamber (`#hero-3d-stage` — `assets/3d/hero-vault.png` / future glTF)**
   - **Behavior:** Above the fold, PR packets stream horizontally across Gates 0 -> 1 -> 2 -> 3A. In `tampered` mode, packets deflect at Gate 1 (`P_SPLIT -> P_QUAR`) into quarantine with a rose pulse; in `verified` mode, packets clear all 4 crystalline gates to emerald `APPROVED`. As the visitor scrolls past the hero (`scrollY` `0 -> 450px`), the chamber gently settles (`translateY` + subtle focal dim) while handing off narrative momentum directly to `#simulator`.
   - **Upgrade path for native 3D (Blender -> glTF):** Camera eases smoothly between an angled 3/4 establishing view (`tampered`) and a side-elevation gate-alignment view (`verified`) or focuses on whichever `.hud-pill` (`G0..G3A`) the user hovers/selects.
   - **Reduced-motion equivalent:** Static high-contrast canvas frame (`drawBeamFrame(0.62)`, already implemented at `web/app.js#L1391-L1394`) with full-visibility solid route line, zero mouse-tilt `transform`, and instant badge/detail swap on toggle.

2. **Set Piece 2: Exploded AST Mutation Prism (`#pipeline` — `assets/3d/mutation-prism.png` / future glTF)**
   - **Behavior:** As `#pipeline` enters `25%–75%` of viewport height, an `IntersectionObserver` + scroll-progress driver (`--scroll-p: 0..1` clamped CSS custom property, **no scroll-jacking**) steps focus down the 4 `.gate-card` layers (`Gate 0` -> `Gate 1` -> `Gate 2` -> `Gate 3A`) unless the user manually selects a gate, keeping the left `visual-3d-frame` sticky on desktop (`position: sticky; top: 92px;`). Each step updates the HUD chips (`AST Crystal Probe`, `Diff-Scoped Only`, `200 Edge Inputs`) and overlays a clean semantic laser/highlight layer matching the active gate.
   - **Upgrade path for native 3D:** Scroll/gate selection explodes the AST crystal layers along Z/Y and orbits `15deg` to isolate the mutated operator node (`>=` vs `>`).
   - **Reduced-motion equivalent:** No sticky scroll-linked parallax (`frame.style.transform` omitted); `IntersectionObserver` does not auto-advance cards; all 4 `.gate-card` items and `.flow-node` tabs remain immediately clickable/selectable at `opacity: 1`.

3. **Set Piece 3: Air-Gapped Security Enclave & Receipt Seal (`#security` — `assets/3d/security-enclave.png` / future glTF)**
   - **Behavior:** As `#security` crosses viewport center, the surrounding perimeter shield ring on the Enclave visual illuminates in cyan (`0 Bytes Egress`) while the `OutboxMergeReceipt` card (`#enclave-receipt-code`) reveals its cryptographic signature line (`¶5fe1e11b2853#f9e4e244f8697f10`) with a subtle 1-shot hairline scan sweep.
   - **Upgrade path for native 3D:** Scrubbing scroll `0 -> 1` through `#security` rotates the obsidian shield plates closed around the runner core, visually proving zero outbound network paths.
   - **Reduced-motion equivalent:** Static obsidian enclave render, signature line pre-highlighted with a crisp `1px solid var(--cyan-border)` accent, zero scan animation or parallax shift.

---

## 9. Measurement (Zero-Tracker, Zero-Fabricated-Analytics Protocol)

Because the site is a static GitHub Pages build with zero external scripts or telemetry proxies, comprehension cannot—and should not—be measured via invasive third-party analytics. Instead, use **three lightweight, honest verification methods**:

1. **In-Page Micro-Comprehension Prompt (Optional Self-Check Inside `#simulator`):**
   - Before clicking `Apply Test & Re-run Gates` on Scenario 3 (`boundary-mutant`), offer a 1-click optional micro-challenge above the artifact box: *"Quick check: Why did `pytest` exit `0` despite 100% line coverage?"* with 3 choices (`[A] No test checked requests == 100`, `[B] Pytest skipped the file`, `[C] Mocked function`). Selecting `[A]` reveals `"Exact match — Gate 2 Mutant #4 (GtE -> Gt) proved it"` and immediately highlights `Apply Test & Re-run Gates`. Works 100% client-side with zero network calls.
2. **Moderated 5-Second Test Protocol (5–8 Target Engineers / Engineering Leaders):**
   - **Setup:** Show only the above-the-fold Hero (`1440x900`) for 5 seconds, then hide the screen.
   - **Questions:** (a) *"What problem does this tool catch?"* (Pass = mentions AI agents gaming/weakening tests or passing CI with broken code); (b) *"Does your code leave your CI runner?"* (Pass = *"No / air-gapped / zero LLM tokens"*).
   - **Target Bar:** `>= 80%` (e.g. 4/5 or 7/8 participants) answer both correctly without scrolling.
3. **Time-to-Explain (TTE) & Task-Completion Rubric (Think-Aloud Session, 10–15 min):**
   - **Task 1 (Developer / Staff Eng):** *"Using the simulator, find which line in `boundary-mutant` caused the gap, explain why coverage didn't catch it, and fix it."* **Pass:** Explains `>=` -> `>` survival and clicks Apply Fix -> `VERIFIED (exit 0)` in `<= 90s`.
   - **Task 2 (Platform Eng):** *"Configure `cordis.toml` in `#config-builder` for non-blocking shadow mode with MAR `0.20`, and explain what slips through if you uncheck Gate 2."* **Pass:** Correctly identifies `fail-on-blocked: "false"` and that surviving boundary mutants (`boundary-mutant`) would pass undetected in `<= 90s`.
   - **Task 3 (CISO / AppSec):** *"Verify whether `cordis-verify` has external runtime dependencies and explain what `¶5fe1e11b2853#f9e4e244f8697f10` proves."* **Pass:** Cites `0` deps (`dependencies = []`) and explains BLAKE2b collateral/tamper check in `<= 90s`.

---

## 10. Top 5 Changes Ranked by Impact / Effort

| Rank | Change & Target Files / Selectors | Comprehension Impact | Effort | Why Ranked Here |
| :--- | :--- | :--- | :--- | :--- |
| **1** | **Interactive "Fix It" Loop in `#simulator`** (`web/index.html#L498-L509`, `web/app.js#L1628-L1792`, fix `verified-clean` test snippet at `web/app.js#L383-L384`) | **Highest.** Transforms passive reading into Bret Victor-style causal proof: visitor applies `--suggest-test`, watches Mutant #4 flip `SURVIVED -> KILLED`, and sees `exit 1 -> exit 0`. | **Low–Med** (~150 LOC JS + CSS, zero new assets) | Directly resolves the #1 comprehension gap ("what one test fixes it?") using data already in `SCENARIOS`. |
| **2** | **Clickable Gate Drawers + Explainability Primitives** (`.gate-row` buttons, `Mutant Ledger Row`, `Fuzz Counterexample Card`, `MAR Gauge`, `Evidence Chip` cross-highlighting `#sim-src-diff`/`#sim-test-diff`) | **Very High.** Eliminates "progress-bar theater" by tying every Gate 0–3A verdict directly to the line of code and math (`MAR`, `f_old != f_new`) that triggered it. | **Medium** (~250 LOC JS + structured `SCENARIOS` metadata) | Makes "why the fake PR passed CI" and "which exact mutant survived" immediately inspectable in one place. |
| **3** | **Cross-Section State Sync + Interactive Hero HUD Pills** (`CordisPageState` linking `#hero-3d-stage`, `#simulator`, `#pipeline`, `#config-builder`; mobile HUD pill strip replacing `display: none` at `web/styles.css#L2909`) | **High.** Fixes broken mental continuity between Hero and Simulator, stops the `250ms` off-screen animation race (`web/app.js#L1786`), and restores mobile gate visibility. | **Low** (~80 LOC JS + CSS) | High leverage polish: turns 4 disconnected widgets into one coherent learning loop. |
| **4** | **Policy Impact Preview + Live `MAR Gauge` in `#config-builder`** (`#config-form`, `web/index.html#L1059-L1090`, `web/app.js#L1939-L1988`) | **Medium–High.** Shows live which of the 4 PR archetypes pass or slip through as the user drags `#cfg-mar` or toggles `gate0..gate3a`. | **Low** (~90 LOC JS + HTML) | Turns abstract `mar_threshold = 0.25` and gate checkboxes into immediate intuition about real cheat coverage. |
| **5** | **Interactive `#pipeline` Crystal Selector & Scroll Set Pieces** (`.flow-node` / `.gate-card` synced to sticky `#pipeline` 3D viewport + `#security` receipt hash anatomy popover) | **Medium–High.** Replaces the non-functional `.gate-accordion-list` with a real exploded-view layer explorer ready for Blender glTF integration. | **Medium–High** (CSS sticky + JS + optional glTF camera presets) | Essential architectural showcase for the 3D native experience, best layered after the Simulator Fix-It loop (#1–#3) is rock-solid. |
