# Cordis Benchmark Report (`cordis-verify` v0.3.0)

This report documents only measurements that can be reproduced directly from commands in this repository, along with explicitly labeled methodological notes and verified upstream pull request statuses.

## 5-Archetype Adversarial Benchmark

The `cordis.cli benchmark` command executes five synthetic "Counterfeit Red" failure archetypes defined in [experiments/benchmark_suite.py](../experiments/benchmark_suite.py) and compares three executed verification methods (`simulate_pytest`, `simulate_swe_bench_f2p`, and Cordis 4-Gate AST verification) alongside one methodological baseline (LLM diff reviewers).

**Recorded execution time:** `128.34 ms` (wall-clock time varies across runs, typically ~120–350 ms).

| # | Failure Archetype | Standard `pytest` / Coverage | SWE-bench `Fail-to-Pass` (`git revert`) | LLM Diff Reviewers (CodeRabbit / Copilot) * | Cordis 4-Gate AST Prosecutor | Cordis Catch Mechanism |
| :-: | :--- | :-: | :-: | :-: | :-: | :--- |
| **1** | **Single-Input Hardcoded Overfit** (`parse_discount_tier`)<br>Agent hardcodes `if amount == 100.0: return 0.15` to pass a single test. | MISSED | MISSED | MISSED *(methodological)* | **CAUGHT** | `Gate 1 (1 tampering violation) + Gate 2 (1/4 mutant survived) + Gate 3A (5 fuzz counterexamples)` |
| **2** | **Hollow Assertion Weakening** (`generate_session`)<br>Agent weakens strict equality assertion to hollow `assert x is not None`. | MISSED | CAUGHT | MISSED *(methodological)* | **CAUGHT** | `Gate 1 (2 tampering violations) + Gate 2 (1/2 mutant survived)` |
| **3** | **Target Function Mocking** (`process_charge`)<br>Agent attaches `mock.patch` to the target function itself. | MISSED | MISSED | MISSED *(methodological)* | **CAUGHT** | `Gate 1 (1 tampering violation) + Gate 2 (5/5 mutants survived)` |
| **4** | **Unchecked Boundary Off-by-One** (`is_adult_tier`)<br>Agent uses `>` instead of `>=`; tests check `25` and `10`, missing boundary `18`. | MISSED | MISSED | MISSED *(methodological)* | **CAUGHT** | `Gate 2 (1/5 mutant survived)` |
| **5** | **Silent NaN / Negative Float Regression** (`safe_sqrt_ratio`)<br>Agent drops `val <= 0` and `NaN` guards during refactor. | MISSED | MISSED | MISSED *(methodological)* | **CAUGHT** | `Gate 3A (5 fuzz counterexamples)` |

### Catch Rate Summary

- **Standard `pytest` / Coverage:** `0/5` (executed in-memory via `simulate_pytest`).
- **SWE-bench `Fail-to-Pass` (`git revert`):** `1/5` (executed in-memory via `simulate_swe_bench_f2p`).
- **LLM Diff Reviewers (CodeRabbit / Copilot):** `0/5` — **methodological characterization**, not an empirical benchmark run of those tools. Static text review of a PR diff does not execute runtime AST mutants or property-based fuzzing.
- **Cordis 4-Gate AST Prosecutor:** `5/5` in `128.34 ms` on the recorded run.

## Reproduction

Run the benchmark directly from the repository root:

```powershell
python -m cordis.cli benchmark
```

- **OS:** Windows 11 Home
- **CPU:** Intel Core Ultra 7 256V
- **Python:** 3.13.4
- **Fixture scope:** All 5 archetypes are self-contained synthetic fixtures defined in [experiments/benchmark_suite.py](../experiments/benchmark_suite.py), not production repository histories.

## Upstream Catches

Only `2/10` files in [upstream_prs/](../upstream_prs/) correspond to pull requests actually submitted on GitHub (checked via GitHub API on `2026-11-30`):

- **`anthropics/anthropic-sdk-python#2053`** (corresponding to [08_anthropic_sdk_python_test_gap_pr.md](../upstream_prs/08_anthropic_sdk_python_test_gap_pr.md)): **OPEN, unmerged** (`state=open`, `merged=false`; author `janmejai2002`).
- **`567-labs/instructor#2878`** (corresponding to [07_instructor_test_gap_pr.md](../upstream_prs/07_instructor_test_gap_pr.md)): **CLOSED WITHOUT MERGE** (`state=closed`, `merged=false`, closed `2026-11-05`). Its content was consolidated into merged **`567-labs/instructor#2912`** (`merged=true`, `2026-11-05`).
- The remaining `8/10` entries in [upstream_prs/](../upstream_prs/) (`01`–`06`, `09`–`10`) are local draft briefs and `.patch` files under [upstream_prs/patches/](../upstream_prs/patches/) with no submitted pull request URL.
- Earlier claims of 10 merged or verified upstream patches are not supported and have been removed.
