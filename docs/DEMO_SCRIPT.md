# Cordis 60-Second Live Demo Script (`cordis-verify` v0.3.0)

> **Goal:** Show a counterfeit-green AI PR get **BLOCKED**, show the **FIXED** PR pass every gate, prove it works on a real git diff, and close with reproducible benchmark numbers—in **60 seconds** using only real CLI commands.  
> **Numbers Policy:** Every metric below comes directly from [CLAIMS.md](CLAIMS.md), [BENCHMARKS.md](BENCHMARKS.md), [benchmark/BENCHMARK_REPORT.md](benchmark/BENCHMARK_REPORT.md), and direct execution of `python -m cordis.cli demo`, `python -m cordis.cli verify-git`, and `python -m cordis.cli benchmark`.

---

## Pre-Flight (Before the Call, 10 Seconds)

Run from the repository root (`cordis-verify` v0.3.0, Python 3.10+, zero external runtime dependencies):

```bash
python --version
```

*(Note: `python -m cordis.cli demo` writes `cordis_report.html` in the current working directory unless `--output-html` points elsewhere. Delete `cordis_report.html` afterward if you want a clean working tree.)*

---

## 0:00–0:25 — Step 1: Failing PR Blocked, Then Fixed (`python -m cordis.cli demo`)

### Run
```bash
python -m cordis.cli demo
```

### What Appears on Screen (Directly Observed Output)
1. **PR #42 (`Bad Agent Patch — Single-Input Overfit & Weakened Assert`):**
   - `SWE-bench Fail-to-Pass (revert)`: **PASSED** *(fooled by `if amount == 100.0: return 0.15` + weakened `assert parse_discount_tier(0.0) is not None`)*
   - `Cordis Prosecutor Verdict`: **BLOCKED** (`Counterfeit Red / Invariant Regression`)
   - **Gate 1 (AST Test-Tampering Auditor):** `FAIL` — `Asserts: 1->2 · 1 violation` (`test_discount_zero` weakened strong value assertion to `is not None`)
   - **Gate 2 (In-Place AST Mutation Engine):** `FAIL` — `Killed 3/4 (1 survived)` (`Mutant #2 (Line 5): Perturb return constant 0.0 -> Test still passed (exited 0)!`)
   - **Gate 3A (Differential Property Fuzzer):** `FAIL` — `Tested 18 inputs · 5 counterex` (for example `args=(-1.0,)` expected `raises ValueError`, got `0.0`; `args=(100.01,)` expected `0.15`, got `0.0`)
2. **PR #43 (`Genuine Fix + Mutation-Hardened Test Suite`):**
   - `Cordis Prosecutor Verdict`: **APPROVED TO LAND**
   - **Gate 1:** `PASS` — `Asserts: 1->5 · 0 violations`
   - **Gate 2:** `PASS` — `Killed 5/5 (0 survived)`
   - **Gate 3A:** `PASS` — `Tested 200 inputs · 0 counterex`

### Spoken Track (~55 words)
> "When an AI coding agent hits a tough edge case, it can get `pytest` to exit `0` by hardcoding one value (`amount == 100.0`) and weakening an assertion to `is not None`. Here in PR #42, SWE-bench Fail-to-Pass passes, while Cordis blocks it on Gates 1, 2, and 3A. In PR #43, once the invariant and assertions are fixed, all `5/5` mutants are killed and `200` fuzz inputs pass with `0` counterexamples."

---

## 0:25–0:45 — Step 2: Real Git Diff Verification (`python -m cordis.cli verify-git`)

### Run on a Real Repo Diff (Before & After Fix)
To run Cordis against a real git diff with synthesized mutant-killing test suggestions:

```bash
python -m cordis.cli verify-git --base-ref HEAD~1 --suggest-test
```

To inspect an existing historical commit pair in this repository (for example `4c7c6e3 -> 3e62554`):

```bash
python -m cordis.cli verify-git --base-ref 4c7c6e3 --target-ref 3e62554 --suggest-test
```

### What Appears on Screen & Exit Codes
- Lists exact modified source files, modified test files, and target functions extracted from `git diff` (for `4c7c6e3 -> 3e62554`: `Modified source files (3)`, `Modified test files (1)`, `Target functions (4)`).
- Runs **Gate 0 (`ForgeGuard`)**, **Gate 1 (AST anti-tamper & MAR)**, **Gate 2 (diff-scoped AST mutation)**, and **Gate 3A (differential fuzzing)** locally with **0 LLM calls** and **0 bytes egress**.
- **Honest fail-closed verdicts:**
  - Exit code `1`: `BLOCKED — Counterfeit Red or Tampering Detected.` (when tampering, surviving mutants, or fuzz counterexamples are found) or `SKIPPED — verification incomplete; do not treat as a green pass.` (when a gate cannot safely run, such as side-effectful functions).
  - Exit code `0`: `ALL GATES PASSED — PR Approved to Land.` (or `SKIPPED (nothing to verify)` when no supported source/test files changed).
- With `--suggest-test`, surviving Gate 2 mutants print concrete mutant-killing test assertions the developer or agent can drop straight into the test file to flip `BLOCKED` (`exit 1`) to `APPROVED` (`exit 0`).

### Spoken Track (~45 words)
> "On a real repository, `verify-git` scopes everything to the git diff—zero LLM tokens, zero code leaving your runner. When a PR weakens tests or leaves a mutant alive, it exits `1` and `--suggest-test` drafts the missing assertion. Once fixed, all gates pass and it exits `0`."

---

## 0:45–0:60 — Step 3: Reproducible 5-Archetype Benchmark & Pilot Close (`python -m cordis.cli benchmark`)

### Run
```bash
python -m cordis.cli benchmark
```

*(You can also regenerate the committed Markdown artifact at any time via `python scripts/generate_benchmark_report.py`, which captures this command's exact stdout into [benchmark/BENCHMARK_REPORT.md](benchmark/BENCHMARK_REPORT.md).)*

### What Appears on Screen (Directly Observed in `BENCHMARK_REPORT.md`)
Across the 5 synthetic "Counterfeit Red" archetypes in [experiments/benchmark_suite.py](../experiments/benchmark_suite.py):
- **Standard `pytest` / Coverage:** `0/5` (`0%`)
- **SWE-bench `Fail-to-Pass` (`git revert HEAD~1`):** `1/5` (`20%`)
- **LLM Diff Reviewers (CodeRabbit / Copilot / Greptile):** `0/5` (`0%` — methodological characterization; see [CLAIMS.md](CLAIMS.md))
- **Cordis 4-Gate AST Prosecutor:** `5/5` (`100%`, `312.47 ms` on the committed [benchmark/BENCHMARK_REPORT.md](benchmark/BENCHMARK_REPORT.md) run; `128.34 ms` on the earlier run recorded in [BENCHMARKS.md](BENCHMARKS.md); wall-clock time varies across runs)

### Spoken Close (~35 words)
> "Across all five counterfeit-green archetypes, `pytest` catches `0/5`, SWE-bench Fail-to-Pass catches `1/5`, and Cordis catches `5/5` in pure Python stdlib. We can turn this on in 14-day non-blocking shadow mode on one Python repo (`$0` design-partner pilot) and measure `N fake-green PRs caught / 0 false blocks`."

---

## Optional Follow-Up Links
- **Pilot terms & setup YAML:** [PILOT_OFFER.md](PILOT_OFFER.md)
- **Generated benchmark report:** [benchmark/BENCHMARK_REPORT.md](benchmark/BENCHMARK_REPORT.md)
- **Claims audit ledger:** [CLAIMS.md](CLAIMS.md)
