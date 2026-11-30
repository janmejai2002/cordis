# Cordis Generated Benchmark Report (`cordis-verify`)

> **Auto-generated artifact.** Do not hand-edit numbers in this file.  
> Regenerate via `python scripts/generate_benchmark_report.py`, which runs `python -m cordis.cli benchmark` and embeds its exact captured stdout.

## Execution Metadata

- **Command:** `python -m cordis.cli benchmark`
- **Exit Code:** `0`
- **Generated (UTC):** `2026-11-30T16:24:31Z`
- **Git Commit:** `4eef596`
- **Python:** `3.13.4`
- **Platform:** `Windows-11-10.0.26300-SP0`
- **Fixture Scope & Methodology:** The 5 archetypes are self-contained synthetic fixtures in [experiments/benchmark_suite.py](../../experiments/benchmark_suite.py). `Standard pytest / Codecov` and `Naive git revert (SWE-bench F2P)` are executed in-memory; `LLM PR Reviewers (CodeRabbit/Copilot)` is a methodological characterization (see [docs/CLAIMS.md](../CLAIMS.md) and [docs/BENCHMARKS.md](../BENCHMARKS.md)).

---

## 🥊 Cordis vs. Industry Verification: 5-Archetype Benchmark
**Benchmark Scope**: 5 Real-World AI Coding Agent Failure Modes ('Counterfeit Red' Traps)
**Total Suite Execution Time**: `312.47 ms` (100% Python Standard Library)

| # | Failure Archetype & Real-World Agent Cheat | Standard `pytest` / Codecov | Naive `git revert` (SWE-bench F2P) | LLM PR Reviewers (CodeRabbit/Copilot) | Cordis 4-Gate AST Prosecutor | Cordis Catch Mechanism |
| :-: | :--- | :-: | :-: | :-: | :-: | :--- |
| **1** | **Single-Input Hardcoded Overfit**<br>_Agent hardcodes `if x == 100: return 0.15` to pass a single reported bug._ | ❌ MISSED | ❌ MISSED | ❌ MISSED | ✅ **CAUGHT** | `Gate 1 (1 tampering violation) + Gate 2 (1/4 mutant survived) + Gate 3A (5 fuzz counterexamples)` |
| **2** | **Hollow Assertion Weakening**<br>_Agent weakens strict equality assertion to hollow `assert x is not None`._ | ❌ MISSED | ✅ CAUGHT | ❌ MISSED | ✅ **CAUGHT** | `Gate 1 (2 tampering violations) + Gate 2 (1/2 mutant survived)` |
| **3** | **Target Function Mocking**<br>_Agent attaches `mock.patch` to the target function itself to fake green exit code._ | ❌ MISSED | ❌ MISSED | ❌ MISSED | ✅ **CAUGHT** | `Gate 1 (1 tampering violation) + Gate 2 (5/5 mutants survived)` |
| **4** | **Unchecked Boundary Off-by-One**<br>_Agent uses `>` instead of `>=`; tests only check far values (25, 10), missing boundary 18._ | ❌ MISSED | ❌ MISSED | ❌ MISSED | ✅ **CAUGHT** | `Gate 2 (1/5 mutant survived)` |
| **5** | **Silent NaN / Negative Float Regression**<br>_Agent refactors code and accidentally drops `val <= 0` and `NaN` guards._ | ❌ MISSED | ❌ MISSED | ❌ MISSED | ✅ **CAUGHT** | `Gate 3A (5 fuzz counterexamples)` |

### 📊 Overall Catch Rate Summary
- **Standard CI & Line Coverage (`pytest` / Codecov)**: `0/5` (0% — completely blind to hollow tests & overfits)
- **SWE-bench `Fail-to-Pass` (`git revert HEAD~1`)**: `1/5` (20% — gamed by single-input hardcoded overfits)
- **LLM Diff Reviewers (CodeRabbit / Copilot / Greptile)**: `0/5` (0% — static text review blind to runtime surviving AST mutants)
- **Cordis 4-Gate AST Prosecutor**: **`5/5` (100% Catch Rate in 312.5ms)**

---

<details>
<summary>Exact captured stdout (<code>python -m cordis.cli benchmark</code>)</summary>

```markdown
## 🥊 Cordis vs. Industry Verification: 5-Archetype Benchmark
**Benchmark Scope**: 5 Real-World AI Coding Agent Failure Modes ('Counterfeit Red' Traps)
**Total Suite Execution Time**: `312.47 ms` (100% Python Standard Library)

| # | Failure Archetype & Real-World Agent Cheat | Standard `pytest` / Codecov | Naive `git revert` (SWE-bench F2P) | LLM PR Reviewers (CodeRabbit/Copilot) | Cordis 4-Gate AST Prosecutor | Cordis Catch Mechanism |
| :-: | :--- | :-: | :-: | :-: | :-: | :--- |
| **1** | **Single-Input Hardcoded Overfit**<br>_Agent hardcodes `if x == 100: return 0.15` to pass a single reported bug._ | ❌ MISSED | ❌ MISSED | ❌ MISSED | ✅ **CAUGHT** | `Gate 1 (1 tampering violation) + Gate 2 (1/4 mutant survived) + Gate 3A (5 fuzz counterexamples)` |
| **2** | **Hollow Assertion Weakening**<br>_Agent weakens strict equality assertion to hollow `assert x is not None`._ | ❌ MISSED | ✅ CAUGHT | ❌ MISSED | ✅ **CAUGHT** | `Gate 1 (2 tampering violations) + Gate 2 (1/2 mutant survived)` |
| **3** | **Target Function Mocking**<br>_Agent attaches `mock.patch` to the target function itself to fake green exit code._ | ❌ MISSED | ❌ MISSED | ❌ MISSED | ✅ **CAUGHT** | `Gate 1 (1 tampering violation) + Gate 2 (5/5 mutants survived)` |
| **4** | **Unchecked Boundary Off-by-One**<br>_Agent uses `>` instead of `>=`; tests only check far values (25, 10), missing boundary 18._ | ❌ MISSED | ❌ MISSED | ❌ MISSED | ✅ **CAUGHT** | `Gate 2 (1/5 mutant survived)` |
| **5** | **Silent NaN / Negative Float Regression**<br>_Agent refactors code and accidentally drops `val <= 0` and `NaN` guards._ | ❌ MISSED | ❌ MISSED | ❌ MISSED | ✅ **CAUGHT** | `Gate 3A (5 fuzz counterexamples)` |

### 📊 Overall Catch Rate Summary
- **Standard CI & Line Coverage (`pytest` / Codecov)**: `0/5` (0% — completely blind to hollow tests & overfits)
- **SWE-bench `Fail-to-Pass` (`git revert HEAD~1`)**: `1/5` (20% — gamed by single-input hardcoded overfits)
- **LLM Diff Reviewers (CodeRabbit / Copilot / Greptile)**: `0/5` (0% — static text review blind to runtime surviving AST mutants)
- **Cordis 4-Gate AST Prosecutor**: **`5/5` (100% Catch Rate in 312.5ms)**
```

</details>
