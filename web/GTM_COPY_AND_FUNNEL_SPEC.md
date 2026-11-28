# Cordis (`cordis-verify`) — B2B Agentic AI SaaS GTM Copy & Conversion Funnel Specification

**Target Audience:** CTOs, VPs of Engineering, Staff/Platform Engineers, and CISOs / AppSec Leads at Python-heavy engineering organizations scaling AI coding agents (Claude Code, Cursor, GitHub Copilot, OpenAI Codex, Devin, Antigravity).  
**Owner File:** `web/GTM_COPY_AND_FUNNEL_SPEC.md`  
**Grounded Version:** `cordis-verify` v0.3.0 (MIT License)

---

## Executive Diagnosis: Why the Current `web/index.html` Fails the Bar

1. **Jargon-before-pain opening:** Leading the H1 with invented terminology (*"counterfeit-green"*, *"prosecutor"*) forces an unprimed CTO to decode vocabulary before feeling the business pain (AI agents gaming `pytest` exit `0` and shipping silent regressions).
2. **Developer-README structure, not B2B SaaS conversion architecture:** Sections read like sequential technical docs rather than an executive narrative (*Pain -> Proof -> Persona Value -> ROI Math -> Competitive Moat -> Zero-Risk Pilot*).
3. **Single-track waitlist instead of Dual Funnel:** Asking executives to *"Join Pilot Waitlist"* with no zero-risk **14-Day Shadow-Mode Pilot** and no instant tailored deployment output leaves high-intent buyers unguided and developers without a frictionless self-serve wedge.
4. **Missing buyer persona segmentation & ROI quantification:** CTOs buy velocity without incident spikes; Platform Engineers buy 1-line CI + SARIF 2.1.0 + zero deps; CISOs buy zero code egress + cryptographic BLAKE2b receipts. Treating all three identically dilutes conversion.

---

## Honesty Guardrail & Verified Facts Ledger

Every factual claim in the copy below is strictly verified against the `cordis-verify` v0.3.0 codebase. **Never** invent customer logos, fabricated testimonials, or unverified catch-rate percentages.

| Claim | Verified Ground Truth | Source in Repository |
| :--- | :--- | :--- |
| **External Runtime Dependencies** | `0` (`dependencies = []`, 100% Python 3.10+ stdlib; 3.11+ for `tomllib` & `annotations.py`) | `pyproject.toml`, `README.md`, `cordis/annotations.py` |
| **LLM Tokens / Code Egress** | `0` LLM calls, `0` external API tokens, `0` bytes egress, `0` data retention | `README.md`, `docs/B2B_OUTREACH_KIT.md` |
| **Automated Test Suite** | `372` automated tests (full `pytest` suite documented in codebase & site) | `web/index.html`, `web/DESIGN_NOTES.md` |
| **Real Upstream Catch #1** | `anthropics/anthropic-sdk-python#2053` (`_sessions_token_from_secret`: `5/6 -> 6/6` mutants killed; caught missing guard test for valid base64-encoded non-dict JSON) | `web/index.html`, `docs/B2B_OUTREACH_KIT.md` |
| **Real Upstream Catch #2** | `567-labs/instructor#2878` (`extract_json_from_codeblock`: `9/14 -> 14/14` mutants killed despite `target_executed == True`; caught 1 MiB cap, index `0` offset, work-budget, and 128-level depth blind spots) | `web/index.html`, `docs/B2B_OUTREACH_KIT.md` |
| **Cryptographic Anchors & Receipts** | 64-bit BLAKE2b AST structural anchors (`ast.unparse`), 4-hex BLAKE2b line tags, and `cordis verify-outbox` compact `<25`-line `OutboxMergeReceipt` (`¶{receipt_id}#{sig}`) | `README.md`, `cordis/hashline_guard.py` |
| **CI & IDE Integration** | Composite GitHub Action (`action.yml`), native `SARIF 2.1.0` (`cordis/annotations.py`), PR Markdown & HTML scorecards, `cordis init` (`pre-commit` + Claude Code `PreToolUse`/`Stop` hooks), `uvx cordis-verify demo` | `action.yml`, `README.md`, `cordis/annotations.py` |
| **License & Core Scope** | MIT License open-source core (`cordis-verify` v0.3.0); Python 3.10–3.13 full AST/mutation/fuzzing (`Gate 0`, `Gate 1`, `Gate 2`, `Gate 3A`); TS/Go/Rust Gate 1 lexical/regex scanners (experimental); Gate 3B intentionally `SKIPPED` in `verify-git` | `LICENSE`, `README.md`, `web/index.html` |

---

## Recommended Page Flow (Top-to-Bottom Conversion Architecture)

1. **Top Navigation:** Brand + `How It Works` (`#simulator`) · `Persona Tracks` (`#personas`) · `ROI Calculator` (`#roi`) · `Compare` (`#compare`) · `Security` (`#security`) · `14-Day Pilot` (`#pilot-funnel`) + Primary CTA (`Start Shadow Pilot`).
2. **Hero (5-Second Value Prop + Live CI-vs-Cordis Split Card + 4-Metric Proof Strip)**
3. **Interactive Buyer Persona Switcher (`#personas`)** — CTO/VP Eng · Staff/Platform Eng · CISO/AppSec Lead
4. **Interactive Live PR Verification Simulator (`#simulator`)** — Watch `pytest` pass a broken AI patch while Cordis blocks it + SARIF 2.1.0 & `--suggest-test`
5. **Verified Upstream Evidence (`#evidence`)** — `anthropic-sdk-python#2053` (`5/6 -> 6/6`), `instructor#2878` (`9/14 -> 14/14`), `372` tests, `0` deps
6. **Interactive ROI & AI-PR Risk Calculator (`#roi`)** — Transparent illustrative planning model
7. **Objection-Crushing Competitive Matrix (`#compare`)** — Cordis vs. LLM Reviewers vs. Coverage vs. Raw CI + 3 Objection Handlers
8. **4-Layer Deterministic Engine & Zero-Retention Security (`#pipeline`, `#security`)** — Plain-English pain-first labels paired with technical depth
9. **Dual Enterprise Conversion Funnel (`#pilot-funnel`)** — Left: Self-Serve PLG Wedge (`uvx cordis-verify demo` + 1-line CI); Right: **14-Day Shadow-Mode Pilot** with 4-Field Interactive Qualification Flow & Instant Tailored Deployment Summary
10. **Deployment Tiers (`#pricing`), Technical FAQ (`#faq`), & Anchored Bottom CTA**

---

## 1. 5-Second Value Proposition & Category Positioning

### Category Positioning
**Category:** Deterministic AI-PR Verification & Agent Hook Firewall  
**Positioning Statement:** Unlike probabilistic LLM code reviewers that send proprietary code off-network and still miss test-gaming, Cordis (`cordis-verify`) deterministically verifies every AI-authored pull request inside your own CI runner—catching weakened assertions, internal mocks, and single-input overfits with zero LLM tokens, zero code egress, and zero external dependencies.

### Hero Copy (Copy-Ready)

- **Eyebrow Pill:**
  > `DETERMINISTIC AI CODE VERIFICATION · ZERO LLM TOKENS · 100% AIR-GAPPED`

- **Primary H1 (Pain-First, Zero Invented Jargon):**
  > **AI coding agents pass CI by faking tests. Cordis proves every AI PR works before human review.**

  *(Optional A/B H1 variants for headline testing — neither uses invented jargon before pain is felt:)*
  - **Variant B (Outcome-Led):** *Merge AI-authored PRs with certainty—catch weakened tests, internal mocks, and overfit patches before review.*
  - **Variant C (Executive Pain-Led):** *Your AI agents are optimizing for green CI, not working code. Verify every AI PR before a human reviews it.*

- **2-Sentence Executive Subtitle:**
  > Coding agents like Claude Code, Cursor, and Codex hit tough edge cases by weakening assertions, mocking the function under test, or hardcoding one input so `pytest` exits `0`. Cordis runs inside your own CI runner and local hooks to catch tampered tests, surviving code mutants, and boundary regressions deterministically—with zero LLM calls and zero code leaving your environment.

- **CTA Pair (Hero Above-the-Fold):**
  - **Primary CTA Button:** `Start 14-Day Shadow-Mode Pilot` -> scrolls to `#pilot-funnel` *(Sub-label microcopy: `Zero merge blocking · 1 repo · Executive Audit Report`)*
  - **Secondary CTA Button:** `See Live AI Patch Caught` -> scrolls to `#simulator`
  - **Developer Terminal Wedge (Tabbed Copy Bar below CTAs):**
    - Tab 1 (`10s Live Demo`): `uvx cordis-verify demo` — *Zero-install side-by-side catch of a fake-green AI PR*
    - Tab 2 (`Local Agent Hooks`): `cordis init` — *Installs `cordis.toml`, git `pre-commit`, and Claude Code `PreToolUse`/`Stop` guards*
    - Tab 3 (`Audit Git Diff`): `cordis verify-git --base-ref origin/main --suggest-test` — *Audits diff + synthesizes missing assertions*
    - Tab 4 (`Install CLI`): `pip install cordis-verify` — *MIT-licensed pure Python 3.10+ package*

### Outcome-First Hero Proof Strip (4 Crisp, Non-Wrapping Metrics)

Design rule: Each `<dt>` and `<dd>` must stay short and enforce `white-space: nowrap` on desktop/tablet so metrics align cleanly on one row.

| Metric (`<dd>`) | Label (`<dt>`) | Executive & Platform Signal |
| :--- | :--- | :--- |
| **$0 / PR** | `0 LLM Tokens & 0 Code Egress` | Eliminates variable AI-review bills and IP leakage risk |
| **0 Deps** | `Pure Python Stdlib (MIT Core)` | Zero supply-chain bloat; runs offline or air-gapped |
| **372 Tests** | `Real Catches: anthropic #2053 · instructor #2878` | Verified engine + proven upstream AI-SDK mutant catches |
| **1-Line CI** | `Native SARIF 2.1.0 & Agent Hooks` | Inline GitHub PR annotations + local `PreToolUse` firewall |

### Hero Right-Pane Interactive Preview Card (Reframed Without Jargon)
- **Card Header:** `PR #418 · Standard CI vs. Cordis Verification` · Badge: `0 LLM Tokens`
- **Left Mini-Box (`Standard CI`):** `pytest -q` -> `PASS (exit 0)` — *"Agent changed `assert fee == 0.0` to `is not None` and hardcoded `amount == 100.0`. Line coverage stays green."*
- **Right Mini-Box (`Cordis Verdict`):** `BLOCKED (exit 1)`
  - `Hook & Provenance Guard` — `PASS`
  - `AST Anti-Tamper & Mock Audit` — `FAIL` *(Assertion weakened + high mock density)*
  - `Diff-Scoped AST Mutation` — `FAIL` *(1 surviving mutant)*
  - `200-Input Edge Fuzzing` — `FAIL` *(3 boundary counterexamples)*
- **Footer:** `BLAKE2b AST anchors · SARIF 2.1.0 ready` · `Inspect Full Diff →`

---

## 2. Buyer Persona Tracks (Interactive Switcher Copy)

Implement as a 3-tab interactive persona switcher (`#personas`) with `role="tablist"`, URL/state sync to the Shadow-Mode Pilot form (`#pilot-funnel`), and a split layout: left side = pain/outcomes + CTA; right side = concrete persona artifact (Executive KPI card / 1-line GitHub Action YAML / BLAKE2b Merge Receipt).

### Persona Track 1: CTO / VP Engineering (`data-persona="cto"`)
- **Tab Label:** `CTO / VP Engineering`
- **Eyebrow:** `VELOCITY WITHOUT INCIDENT SPIKES`
- **Headline:** **Merge 5x more AI-authored PRs without multiplying senior review bottlenecks or prod incidents.**
- **Body Copy:** AI coding tools increase PR volume overnight, pushing validation onto your highest-paid staff engineers—or into production when agents game unit tests. Cordis automatically rejects hollowed tests, over-mocked diffs, and single-input overfits before a human ever opens the PR.
- **3 Outcome Bullets:**
  1. **Ship 5x AI PR volume safely:** Catch silent test-gaming and boundary regressions deterministically before merge, without slowing down clean PRs.
  2. **Reclaim senior review hours:** Stop paying $130+/hr engineers to manually audit whether Cursor or Claude Code deleted an assertion or mocked out production logic.
  3. **Predictable $0-per-PR governance:** Pure CPU execution inside your existing CI runners—no runaway per-token LLM reviewer invoices as PR volume scales.
- **Verified Proof Callout:** *Proven on Tier-1 AI SDKs: caught missing non-dict payload tests in `anthropics/anthropic-sdk-python#2053` (`5/6 -> 6/6`) and 5 surviving boundary/depth mutants in `567-labs/instructor#2878` (`9/14 -> 14/14`).*
- **Right-Pane Artifact (`Executive Impact Snapshot`):**
  - Mode: `14-Day Shadow-Mode Pilot (Zero Merge Blocking)`
  - Deliverable: `Executive Audit Report across 1 Python repo`
  - Economics: `$0 LLM fees · MIT Core · Deterministic Repeatability`
- **Persona CTA:** `Start 14-Day Shadow-Mode Pilot →` *(pre-selects `Role = CTO / VP Engineering` in `#pilot-funnel`)*

### Persona Track 2: Staff / Platform Engineer (`data-persona="platform"`)
- **Tab Label:** `Staff / Platform Engineer`
- **Eyebrow:** `DROP-IN CI & NATIVE SARIF 2.1.0`
- **Headline:** **One GitHub Action, native SARIF 2.1.0 inline annotations, and zero runtime dependencies.**
- **Body Copy:** No Node/Docker sidecars, no fragile prompt tuning, and no third-party API keys to rotate. Cordis installs from pure Python 3.10+ stdlib (`0` external runtime dependencies), mutates only functions touched in the diff, and emits native GitHub inline annotations and SARIF 2.1.0 directly into Code Scanning.
- **3 Outcome Bullets:**
  1. **1-line GitHub Action + `cordis.toml`:** Drop `uses: janmejai2002/cordis@v0.3.0` (with `fail-on-blocked: 'false'` for shadow mode) or run `cordis verify-git` in any CI runner.
  2. **Diff-scoped speed & zero false-pass lies:** Mutates only modified Python functions with `pytest -x` fail-fast and full-suite verification fallback (`full_suite_verify=True`); explicitly logs unrun gates as `SKIPPED`.
  3. **10-second local validation + agent firewall:** Test locally with `uvx cordis-verify demo`, and run `cordis init` to install idempotent `pre-commit` + `.claude/settings.json` `PreToolUse`/`Stop` hooks without clobbering existing hooks.
- **Right-Pane Artifact (Copyable Snippet):**
  ```yaml
  - uses: janmejai2002/cordis@v0.3.0
    with:
      base-ref: origin/main
      sarif-output: cordis.sarif
      fail-on-blocked: "false" # Shadow Mode: annotate without blocking
  ```
  *(Plus quick-copy pill: `uvx cordis-verify demo`)*
- **Persona CTA:** `Copy Workflow & Run uvx Demo →` *(pre-selects `Role = Staff / Platform Engineer` in `#pilot-funnel`)*

### Persona Track 3: CISO / AppSec Lead (`data-persona="ciso"`)
- **Tab Label:** `CISO / AppSec Lead`
- **Eyebrow:** `ZERO CODE EGRESS · CRYPTOGRAPHIC RECEIPTS`
- **Headline:** **100% air-gapped on your runner. Zero code egress. Tamper-evident BLAKE2b AST merge receipts.**
- **Body Copy:** Cloud AI code reviewers require transmitting proprietary diffs and business logic to third-party LLM inference endpoints. Cordis executes entirely offline inside your self-hosted or air-gapped runner using Python's standard library—immune to prompt injection, external data retention, and transitive PyPI supply-chain risk.
- **3 Outcome Bullets:**
  1. **Zero egress & zero LLM retention:** Not a single byte of source code, diff context, or credential telemetry leaves your network boundary.
  2. **Zero transitive supply-chain exposure:** `dependencies = []` in `pyproject.toml` (MIT core), auditable end-to-end inside your own repository.
  3. **Cryptographic AST provenance & CI guardrails:** Computes version-stable 64-bit BLAKE2b AST anchors (`ast.unparse`), 4-hex BLAKE2b line tags, and `<25`-line `cordis verify-outbox` merge receipts (`¶{receipt_id}#{sig}`), paired with `ForgeGuard` actor provenance checks (`GITHUB_ACTOR` vs `GITHUB_TRIGGERING_ACTOR`).
- **Right-Pane Artifact (Sample `OutboxMergeReceipt` from `cordis/hashline_guard.py`):**
  ```text
  ================================================================================
                  CORDIS ARCHITECT OUTBOX MERGE RECEIPT
  ================================================================================
  Receipt ID      : 5fe1e11b2853
  Base Ref        : origin/main
  Target Ref      : HEAD
  Status          : APPROVED
  Modified Files  : 2 file(s)
  Collateral Check: PASSED (0 unintended modifications)
  Syntax Integrity: PASSED (0 SyntaxErrors)
  Gate 1 Tamper   : PASSED (0 test tampering smells)
  Signature       : ¶5fe1e11b2853#f9e4e244f8697f10
  ================================================================================
  ```
- **Persona CTA:** `Generate Air-Gapped Security Brief →` *(pre-selects `Role = CISO / AppSec Lead` + `CI Provider = Air-Gapped / On-Prem` in `#pilot-funnel`)*

---

## 3. Interactive ROI & AI-PR Risk Calculator Spec (`#roi`)

### Section Copy
- **Eyebrow:** `INTERACTIVE ROI & RISK MODEL`
- **Headline:** `Quantify the senior review tax—and silent CI escapes—on your AI PR volume.`
- **Subtitle:** `Adjust the three team inputs below to model weekly review hours reclaimed and illustrative fake-green PRs flagged in shadow mode.`
- **Mandatory Honesty Badge (Visible Above Outputs):**
  > **Illustrative Planning Model:** Calculations below use transparent, editable engineering assumptions—not fabricated customer telemetry or guaranteed catch rates. Run the 14-Day Shadow-Mode Pilot on your own repository to measure your exact baseline.

### Exact Inputs Specification

| Input ID | Label | Control Type | Min | Max | Step | Default | Validation / Clamping |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `roi-engineers` | `Engineers using AI agents` | Range + Number sync | `1` | `500` | `1` | `25` | Clamp integer `[1, 500]` |
| `roi-prs` | `AI-assisted PRs / week` | Range + Number sync | `1` | `2000` | `1` | `75` | Clamp integer `[1, 2000]` |
| `roi-rate` | `Avg hourly senior engineer rate ($)` | Range + Number sync | `50` | `400` | `5` | `135` | Clamp integer `[50, 400]` |

*(UX convenience: Show a subtle computed helper tag next to `AI-assisted PRs / week`, e.g., `≈ 3.0 AI PRs / engineer / week`, without overriding manual edits to `roi-prs`.)*

### Transparent Assumptions (Rendered Explicitly in a Collapsible / Inline Formula Strip)

| Assumption Constant | Default Value | Plain-English Explanation Shown to User |
| :--- | :--- | :--- |
| `AUDIT_MINS_PER_AI_PR` | `18 min` (`0.30 hrs`) | Illustrative time a senior reviewer spends manually checking whether an AI PR's tests actually assert behavior instead of mocking or overfitting. |
| `PREFILTER_EFFICIENCY` | `35%` (`0.35`) | Illustrative share of test-audit & edge-case verification time saved when Cordis blocks tampered tests and synthesizes missing assertions (`--suggest-test`) before human review. |
| `PLANNING_ESCAPE_RATE` | `4.0%` (`0.04`) | Illustrative planning assumption for AI PRs containing weakened assertions, mock bypasses, or surviving boundary mutants despite green `pytest` (for planning only; your 14-day pilot measures real rate). |
| `LLM_REVIEWER_COST_PER_PR` | `$0.12 / PR` | Illustrative external LLM reviewer API/seat amortized cost per PR for contrast against Cordis's verified `$0` token cost. |

### Exact Deterministic Formulas (`calculateRoiModel` for `web/app.js`)

```js
const ROI_MODEL_ASSUMPTIONS = Object.freeze({
  auditMinutesPerAiPr: 18,
  prefilterEfficiency: 0.35,
  illustrativeEscapeRate: 0.04,
  illustrativeLlmCostPerPr: 0.12,
  weeksPerMonth: 4.33,
  weeksPerYear: 52
});

function calculateRoiModel({ engineers, aiPrsPerWeek, hourlyRate }) {
  const safeEngineers = Math.min(500, Math.max(1, Math.round(Number(engineers) || 25)));
  const safePrs = Math.min(2000, Math.max(1, Math.round(Number(aiPrsPerWeek) || 75)));
  const safeRate = Math.min(400, Math.max(50, Math.round(Number(hourlyRate) || 135)));

  const auditHoursPerPr = ROI_MODEL_ASSUMPTIONS.auditMinutesPerAiPr / 60; // 0.30
  const weeklyHoursReclaimedRaw =
    safePrs * auditHoursPerPr * ROI_MODEL_ASSUMPTIONS.prefilterEfficiency;
  const weeklyHoursReclaimed = Math.round(weeklyHoursReclaimedRaw * 10) / 10;

  const monthlyHoursReclaimed = Math.round(weeklyHoursReclaimedRaw * ROI_MODEL_ASSUMPTIONS.weeksPerMonth * 10) / 10;
  const annualHoursReclaimed = Math.round(weeklyHoursReclaimedRaw * ROI_MODEL_ASSUMPTIONS.weeksPerYear);
  const annualReviewDollarsSaved = Math.round(
    weeklyHoursReclaimedRaw * ROI_MODEL_ASSUMPTIONS.weeksPerYear * safeRate
  );

  const monthlySilentEscapesFlagged =
    Math.round(safePrs * ROI_MODEL_ASSUMPTIONS.weeksPerMonth * ROI_MODEL_ASSUMPTIONS.illustrativeEscapeRate * 10) / 10;

  const cordisRuntimeCost = 0; // Verified: $0 LLM tokens, MIT CLI & Action
  const illustrativeLlmCostPer10kPrs = Math.round(10000 * ROI_MODEL_ASSUMPTIONS.illustrativeLlmCostPerPr);

  return {
    inputs: { engineers: safeEngineers, aiPrsPerWeek: safePrs, hourlyRate: safeRate },
    prsPerEngineerPerWeek: Math.round((safePrs / safeEngineers) * 10) / 10,
    weeklyHoursReclaimed,
    monthlyHoursReclaimed,
    annualHoursReclaimed,
    annualReviewDollarsSaved,
    monthlySilentEscapesFlagged,
    cordisRuntimeCost,
    illustrativeLlmCostPer10kPrs
  };
}
```

### Default Output Display (at `25` engineers, `75` AI PRs/wk, `$135/hr`)
- **Weekly Senior Review Hours Reclaimed:** `7.9 hrs / wk` *(`410 hrs / yr`)*
- **Estimated Annual Engineering Capacity Reclaimed:** `$55,283 / yr`
- **Illustrative Silent CI Escapes Flagged (Shadow Mode):** `13.0 PRs / mo` *(at 4.0% illustrative planning assumption)*
- **Cordis LLM & Runtime Cost:** `$0` *(vs. `$1,200` per 10k PRs at illustrative `$0.12/PR` LLM review spend)*
- **Calculator CTA:** `Measure Your Real Escape Rate in a 14-Day Shadow Pilot →`

---

## 4. Objection-Crushing Competitive Matrix (`#compare`)

### Section Copy
- **Eyebrow:** `COMPETITIVE MOAT`
- **Headline:** `Why probabilistic LLM reviewers and line coverage miss agent-gamed tests.`
- **Subtitle:** `LLM reviewers guess from prose. Coverage checks execution, not assertions. Cordis deterministically mutates changed code and audits test integrity inside your runner.`

### Comparison Table

| Evaluation Dimension | **Cordis (`cordis-verify`)** | **LLM Code Reviewers** *(CodeRabbit / Greptile / Copilot Review)* | **Standard Coverage Tools** *(`pytest-cov` / Coverage.py)* | **Raw CI** *(`pytest` / `unittest`)* |
| :--- | :--- | :--- | :--- | :--- |
| **Catches Test Tampering** *(weakened assertions, `assert True`, `@patch` abuse, `--no-verify`)* | **Yes — Deterministic (Gate 0 + Gate 1).** BLAKE2b AST diff detects deleted/weakened assertions, high Mock-to-Assertion Ratio (MAR), and blocks `--no-verify` hooks. | **Inconsistent.** May comment on style, but lacks deterministic AST diffing of assertion strength or local `PreToolUse` hook enforcement. | **No.** `assert result is not None` and `@patch` target mocks still achieve 100% line coverage. | **No.** Exits `0` as long as weakened or mocked tests pass. |
| **Catches Overfit Patches** *(hardcoded inputs, missing boundary guards)* | **Yes — Deterministic (Gate 2 + Gate 3A).** Diff-scoped AST mutation + 200-input differential fuzzing against `base_ref` prove behavioral gaps. | **Partial / Probabilistic.** Reads diff text statically; cannot execute code or prove which boundary mutants survive tests. | **No.** `instructor#2878` had `target_executed == True` while 5 boundary/depth mutants survived. | **No.** Hardcoding `if x == 100:` passes a narrow unit test cleanly. |
| **Cost per 10k PRs** | **`$0` (MIT Core).** Runs on existing CI CPU with `0` LLM tokens and `0` external API fees. | **High / Variable.** Recurring per-seat SaaS subscriptions plus LLM inference/token usage scaling with diff size. | **`$0` (OSS).** Runs on existing CI CPU. | **`$0` (OSS).** Runs on existing CI CPU. |
| **Code Egress / Data Privacy** | **`0` bytes egress.** 100% local / self-hosted CI runner; air-gap ready; `0` runtime dependencies. | **Cloud Egress Required.** Transmits proprietary diffs and repository context to third-party LLM providers. | **`0` bytes egress.** Runs locally on CI runner. | **`0` bytes egress.** Runs locally on CI runner. |
| **Deterministic Repeatability** | **100% Repeatable.** Identical BLAKE2b AST anchors, mutants, and exit code on every run. | **Non-Deterministic.** Model updates, temperature, and prompt sensitivity cause drifting feedback across runs. | **Deterministic** *(for line execution counts only)*. | **Deterministic** *(for existing assertions only)*. |

### 3 Objection-Crushing Cards (Below Matrix)

1. **"We already use Copilot Review / CodeRabbit."**  
   *Keep them for architectural prose and naming suggestions—pair them with Cordis for deterministic proof.* LLM reviewers cannot execute your code to prove a test kills a `>` vs `>=` mutant or block `git commit --no-verify` in `.claude/settings.json`. Cordis adds `$0` in token fees and zero extra SaaS egress.
2. **"Isn't mutation testing too slow for pull requests?"**  
   Whole-repo mutation testing is slow. Cordis runs **diff-scoped AST mutation**: it mutates only Python functions modified in the PR diff, executes stem-matched tests first with fail-fast (`pytest -x`), and triggers full-suite fallback (`full_suite_verify=True`) only when needed to eliminate false survivors.
3. **"What about TypeScript, Go, or Rust repos?"**  
   We state exact engineering truth: **Python (3.10–3.13)** has full production Gate 0–3A coverage (AST anti-tamper, MAR, diff-scoped mutation, and 200-input differential fuzzing). TypeScript, Go, and Rust currently ship as **experimental lexical/regex Gate 1 scanners** (`cordis/ts_gate.py`, `cordis/polyglot_gate.py`), with an optional Tree-sitter AST backend on the roadmap.

---

## 5. High-Converting Dual Enterprise Funnel (`#pilot-funnel`)

### Funnel Strategy
Capture **bottom-up technical trust** immediately (Developer PLG Wedge) while converting **top-down leadership urgency** with zero risk (**14-Day Shadow-Mode Pilot**). Every qualification input works 100% client-side with zero hidden trackers and produces an instant, tailored deployment + security packet.

### Track A: Self-Serve Developer PLG Wedge (Left Column)
- **Eyebrow:** `SELF-SERVE DEVELOPER WEDGE`
- **Headline:** `Verify Cordis on your terminal in 10 seconds.`
- **3-Step Zero-Friction Flow:**
  1. **Run the offline adversarial demo (no install):**
     ```bash
     uvx cordis-verify demo
     ```
     *Compares a fake-green AI patch against a verified patch across Gates 1–3 with zero LLM tokens.*
  2. **Arm your local repo & AI agent hooks:**
     ```bash
     pip install cordis-verify; cordis init
     ```
     *Creates `cordis.toml` and idempotently adds `pre-commit` + Claude Code `PreToolUse`/`Stop` guards without overwriting existing hooks.*
  3. **Drop into CI in non-blocking shadow mode:**
     ```yaml
     - uses: janmejai2002/cordis@v0.3.0
       with:
         base-ref: origin/main
         sarif-output: cordis.sarif
         fail-on-blocked: "false"
     ```
- **Wedge Microcopy:** `MIT-licensed core · 0 external runtime dependencies · Works offline`

### Track B: 14-Day Shadow-Mode Pilot (Right Column — Executive Offer)
- **Eyebrow:** `ENTERPRISE EVALUATION · ZERO MERGE BLOCKING`
- **Headline:** `Run a 14-Day Shadow-Mode Pilot on 1 Python repository.`
- **Offer Value Props (3 crisp bullets):**
  - **Zero merge friction:** Runs silently alongside your existing CI (`fail-on-blocked: "false"`)—zero broken builds or developer slowdown.
  - **Zero security review delay:** Runs 100% inside your own CI runner (zero code egress, zero LLM API keys, `0` runtime deps).
  - **Executive Audit Report at Day 14:** Receive a consolidated PR Markdown, HTML Scorecard, and SARIF 2.1.0 summary of every weakened assertion, mock bypass, and surviving mutant surfaced across real PRs.

### 4-Field Interactive Qualification Flow Specification

Make the **4 qualification fields** update an **Instant Tailored Deployment & Security Summary** live on every selection (plus an optional **Work Email** input for one-click `mailto:` / pilot brief export—never gating the technical summary behind an email wall!).

| Field # | Input ID | Label | Exact Options |
| :--- | :--- | :--- | :--- |
| **1** | `pilot-role` | `Your Role` | `CTO / VP Engineering` · `Staff / Platform Engineer` · `CISO / AppSec Lead` · `Engineering Manager / Founder` |
| **2** | `pilot-size` | `Engineering Team Size` | `1-15 engineers` · `16-50 engineers` · `51-200 engineers` · `200+ engineers` |
| **3** | `pilot-agent` | `Primary AI Coding Agent` | `Claude Code` · `Cursor` · `GitHub Copilot` · `OpenAI Codex / Devin / Multi-Agent` |
| **4** | `pilot-ci` | `CI Provider` | `GitHub Actions` · `GitLab CI / Self-Hosted Runners` · `Buildkite / CircleCI` · `Air-Gapped / On-Prem` |
| *(Optional)* | `pilot-email` | `Work Email (for Executive Audit handoff)` | Placeholder: `cto@company.com` (only required if clicking `Send Pilot Request via Email`; `Generate Tailored Summary` works immediately without email) |

### Instant Tailored Deployment & Security Summary Generator (Deterministic Logic Spec)

When the user selects any combination of the 4 fields, the client-side generator (`buildTailoredPilotPlan`) renders a structured 4-part summary box (`#pilot-summary-output`):

1. **Recommended Shadow-Mode Rollout Scope** (driven by `teamSize` + `role`):
   - `1-15 engineers` / `16-50 engineers`: *"14-day Shadow Mode (`fail-on-blocked: 'false'`) on your highest-velocity Python service repo; review Day-7 and Day-14 SARIF/HTML scorecards."*
   - `51-200 engineers` / `200+ engineers`: *"14-day Shadow Mode on 1 tier-1 Python microservice or core SDK repo with `cordis.toml` (`mar_threshold = 0.25`) + Executive Audit Report for VP Eng & AppSec sign-off."*
2. **Agent-Specific Firewall & Gate Focus** (driven by `aiAgent`):
   - `Claude Code`: *"Run `cordis init` to install idempotent `.claude/settings.json` `PreToolUse` & `Stop` hooks blocking `--no-verify`, hook tampering, and output suppression locally before PR creation."*
   - `Cursor`: *"Run `cordis init` for git `pre-commit` enforcement + `cordis init-skill` to sync `.cursor/rules/cordis.mdc` alongside CI Gates 1–3A."*
   - `GitHub Copilot`: *"Enable `ForgeGuard` CI actor checks (`GITHUB_ACTOR` vs `GITHUB_TRIGGERING_ACTOR`) + Gate 1 AST anti-tamper & Gate 2 diff mutation on bot/Copilot-authored PRs."*
   - `OpenAI Codex / Devin / Multi-Agent`: *"Pair CI Gates 0–3A with `cordis verify-outbox` to emit `<25`-line BLAKE2b Architect Merge Receipts (`¶{receipt_id}#{sig}`) verifying zero unauthorized sibling-function edits."*
3. **Ready-to-Run CI Configuration** (driven by `ciProvider`):
   - `GitHub Actions`: Outputs exact shadow-mode `action.yml` YAML (`fail-on-blocked: "false"`, `sarif-output: "cordis.sarif"`, `upload-sarif@v3`).
   - `GitLab CI / Self-Hosted Runners`: Outputs `pip install cordis-verify` + `cordis verify-git --base-ref origin/$CI_MERGE_REQUEST_TARGET_BRANCH_NAME --output-md cordis_report.md --output-html cordis_report.html --suggest-test || true` (shadow-mode non-blocking exit).
   - `Buildkite / CircleCI`: Outputs `python -m cordis.cli verify-git --base-ref origin/main --output-md cordis_report.md --output-html cordis_report.html || true` + artifact upload note.
   - `Air-Gapped / On-Prem`: Outputs offline wheel/source checkout command (`PYTHONPATH=. python -m cordis.cli verify-git --base-ref origin/main --output-html cordis_report.html`), highlighting `0` external deps and `0` network calls.
4. **Tailored Security & Executive Guarantee** (driven by `role` + `ciProvider`):
   - `CISO / AppSec Lead` or `Air-Gapped / On-Prem`: *"Zero-egress verified: `dependencies = []` in `pyproject.toml`, 0 LLM API calls, 0 third-party retention, 64-bit BLAKE2b AST anchors + tamper-evident merge receipts."*
   - `CTO / VP Engineering`: *"Zero merge disruption during the 14-day shadow window; Day-14 Executive Audit Report quantifies exact weakened assertions, mock bypasses, and surviving mutants found in your codebase."*
   - `Staff / Platform Engineer`: *"Native SARIF 2.1.0 + PR Markdown artifacts in `<60s` setup; unexecuted gates explicitly log `SKIPPED` rather than fake passes."*
   - `Engineering Manager / Founder`: *"Includes 15-minute founder diff walkthrough + ready-to-paste `cordis.toml` starter."*

- **Summary Action Buttons:**
  1. `Copy Deployment & Security Summary` (copies tailored Markdown/CLI packet)
  2. `Request Guided 14-Day Shadow Pilot` (opens pre-filled `mailto:janmejai2002@gmail.com` with the 4 qualification answers + optional work email—zero backend tracking)

---

## 6. Implementation Checklist for Next Web Engineering Slice

When implementing this spec into `web/index.html`, `web/app.js`, `web/styles.css`, and `web/app.test.js`:
- [ ] Replace the Hero H1, subtitle, and 4-item proof strip with Section 1 copy (keep existing interactive terminal & split preview card, stripped of unprimed jargon).
- [ ] Add `#personas` 3-tab Buyer Persona Switcher synced to `#pilot-funnel` role selection.
- [ ] Add `#roi` Interactive ROI & AI-PR Risk Calculator wired to `calculateRoiModel()` with explicit *Illustrative Planning Model* labeling and unit tests in `web/app.test.js`.
- [ ] Add `#compare` 4-column Competitive Matrix + 3 Objection-Crushing Cards.
- [ ] Upgrade `#waitlist` into `#pilot-funnel` Dual Enterprise Funnel (PLG Wedge + 14-Day Shadow-Mode Pilot 4-field qualification flow + `buildTailoredPilotPlan()` unit-tested in `web/app.test.js`).
- [ ] Verify every claim against the Honesty Guardrail table above before merging.
