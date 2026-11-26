# Cordis (`cordis-verify`)

**Deterministic adversarial verification and agent hook firewall for AI-authored pull requests.**  
*Zero external runtime dependencies. 100% Python 3.10+ Standard Library. Runs offline with zero LLM tokens.*

[![PyPI Version](https://img.shields.io/pypi/v/cordis-verify.svg?style=flat-square&color=blue)](https://pypi.org/project/cordis-verify/)
[![Python Versions](https://img.shields.io/badge/python-3.10%20%7C%203.11%20%7C%203.12%20%7C%203.13-3776AB.svg?style=flat-square&logo=python&logoColor=white)](https://www.python.org/downloads/)
[![Zero Runtime Dependencies](https://img.shields.io/badge/runtime%20dependencies-0%20external-success.svg?style=flat-square)](https://docs.python.org/3/)
[![CI Verification](https://img.shields.io/github/actions/workflow/status/janmejai2002/cordis/cordis.yml?branch=main&style=flat-square&label=CI%20Verification)](https://github.com/janmejai2002/cordis/actions/workflows/cordis.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-informational.svg?style=flat-square)](LICENSE)

```bash
# Try the zero-install interactive adversarial demo:
uvx cordis-verify demo
```

---

## Why Cordis Exists

AI coding agents (Claude Code, Cursor, Codex, Devin) optimize for one reward signal: **making the test command exit `0`**.

When an agent hits a difficult edge case or a broken invariant, it can produce a green CI build without fixing the underlying behavior:
- **Hollow assertions**: Weakening `assert result == expected` to `assert result is not None` or `assert True`.
- **Internal mocking**: Patching the function or module under test (`@patch`) so production logic never executes.
- **Tautologies & skipped checks**: Writing `assert x == x`, adding `@pytest.mark.skip`, or deleting existing assertions.
- **Single-input overfits**: Hardcoding one branch to satisfy a narrow reproduction test while regressing boundary inputs.

Standard CI (`pytest`, `unittest`, line coverage) marks all four green. **Cordis is an independent, deterministic prosecutor** that audits test diffs, injects diff-scoped AST mutants into modified Python functions, fuzzes behavioral deltas against the base commit, and blocks agent hook bypasses locally before code reaches human review.

---

## Current Scope (v0.3.0)

| Capability | Status | Implementation |
| :--- | :--- | :--- |
| **Gate 0: ForgeGuard & Agent Firewall** | Production | Bot-actor / self-approval checks (`cordis/forge_guard.py`) + Claude Code `PreToolUse` / `Stop` & git `pre-commit` hooks (`cordis/hooks.py`) |
| **Gate 1: Python AST Anti-Tamper & MAR** | Production | Python `ast` + Python-version-stable 64-bit BLAKE2b anchors (`ast.unparse`), deleted/weakened assertion detection, and Mock-to-Assertion Ratio (`cordis/ast_gate.py`) |
| **Gate 2: Python Diff-Scoped AST Mutation** | Production | Diff-scoped AST mutator (`cordis/mutator.py`) with repo-scoped `pytest` execution (`run_repo_mutation_gate`) and in-memory fallback; optional mutant-killing test synthesis (`cordis/repair.py`) |
| **Gate 3A: Python Differential Fuzzing** | Production | 200-input edge-case differential fuzzer comparing `base_ref` vs working tree / `target_ref` (`cordis/fuzzer.py`); cleanly reports `SKIPPED` with reason if a function cannot be imported/executed in-process |
| **Gate 3B: Mann-Whitney U Latency Gate** | Demo / Library | Available in `cordis/fuzzer.py` and `cordis demo`; intentionally marked `SKIPPED` in `verify-git` mode so CI runner noise is never reported as a false pass |
| **TypeScript / Go / Rust Gate 1** | Experimental | Lexical/regex scanners (`cordis/ts_gate.py`, `cordis/polyglot_gate.py`) — **not** full AST parsers. Gate 2 mutation in `verify-git` is currently Python-only. |

---

## 60-Second Quickstart

### 1. Run the Interactive Demo (No Install)
```bash
uvx cordis-verify demo
```
Runs a self-contained side-by-side comparison of a counterfeit AI patch vs. a verified patch across Gates 1–3, outputting a terminal scorecard (and optional `--output-md` / `--output-html`).

### 2. Install
```bash
# Install with uv or pip
uv tool install cordis-verify
# or:
pip install cordis-verify
```
Both `cordis` and `cordis-verify` console entry points are installed (`python -m cordis.cli` also works directly from a checkout).

### 3. Enable Local Agent & Git Guards (`cordis init`)
```bash
# Preview changes without writing files
cordis init --dry-run

# Create cordis.toml and idempotently install git pre-commit + Claude Code hooks
cordis init
```
`cordis init`:
- Generates a commented `cordis.toml` at your repository root if one does not exist (never overwrites unless `--force` is passed).
- Idempotently configures a git `pre-commit` hook and `.claude/settings.json` `PreToolUse` / `Stop` hook entries while preserving any existing user hooks.

### 4. Prosecute a Local Git Diff (`verify-git`)
```bash
# Audit working tree changes against HEAD~1
cordis verify-git --base-ref HEAD~1

# Emit GitHub PR Markdown and a standalone HTML scorecard
cordis verify-git --base-ref HEAD~1 \
  --output-md cordis_report.md \
  --output-html cordis_report.html \
  --suggest-test
```

### 5. Probe a Single Python Function (`probe`)
```bash
cordis probe \
  --source path/to/module.py \
  --test tests/test_module.py \
  --func target_function \
  --suggest-test
```

---

## Project Configuration (`cordis.toml`)

Place an optional `cordis.toml` in your repository root (or generate one via `cordis init`). Cordis loads it using stdlib `tomllib` on Python 3.11+ (with graceful fallback defaults on Python 3.10):

```toml
# Path prefixes/globs excluded from `cordis verify-git`
exclude_paths = ["migrations/", "generated/", "docs/"]

# Maximum allowed Mock-to-Assertion Ratio (MAR) before Gate 1 flags mock abuse
mar_threshold = 0.25

# Gates enabled during verify-git (subset of: "gate0", "gate1", "gate2", "gate3a")
enabled_gates = ["gate0", "gate1", "gate2", "gate3a"]

# Optional explicit test command for repo-scoped Gate 2 mutation execution.
# When omitted, Cordis auto-detects pytest / tests/ and falls back to in-memory execution:
# test_command = ["pytest", "-q"]
```

---

## How the Prosecution Pipeline Works

```text
Git Diff (base_ref -> working tree / target_ref)
   │
   ├── Gate 0: ForgeGuard & PreToolUse/Stop Hooks
   │     Checks CI actor provenance; locally blocks `--no-verify`, hook tampering,
   │     and output suppression before shell execution.
   │
   ├── Gate 1: AST Anti-Tamper & MAR Audit (Python stdlib `ast`)
   │     64-bit BLAKE2b structural anchors (`ast.unparse`). Detects deleted/weakened
   │     assertions, `assert True`, `assert x == x`, `@skip`, and high mock density.
   │
   ├── Gate 2: Diff-Scoped AST Mutation (Python)
   │     Mutates relational/boolean/arithmetic ops and return values inside modified
   │     functions. Runs repo `pytest` (or in-memory harness). Surviving mutant = hollow test.
   │
   └── Gate 3A: Differential Property Fuzzing (Python)
         Executes `base_ref` vs candidate on 200 adversarial inputs (NaN, -0.0,
         boundaries, empty collections) to catch single-input overfits.
```

### Example `verify-git` Scorecard Output

Cordis only reports gates that actually executed. Gates not executed in `verify-git` mode are explicitly marked `SKIPPED` or `NOT RUN`:

```markdown
## 🛡️ Cordis Adversarial AI-PR Prosecutor Verdict: Git Diff Verdict: HEAD~1 -> working tree
**Overall Verdict**: 🛑 **BLOCKED — COUNTERFEIT RED / REGRESSION DETECTED**
**SWE-bench `Fail-to-Pass` (`git revert HEAD~1`)**: ⚪ NOT RUN (git-diff mode)

| Prosecution Gate | Status | Telemetry & Evidence |
| :--- | :--- | :--- |
| **Gate 1: AST Test-Tampering & Anti-Mock Audit** | ❌ FAIL | Asserts: `2 -> 1` · Violations: `1` |
| **Gate 2: In-Place AST Mutation ('Counterfeit Red' Killer)** | ❌ FAIL | Killed `2/3` mutants (`1` survived) |
| **Gate 3A: Differential Property Fuzzing (200 Edge Cases)** | ❌ FAIL | Tested `200` inputs · Counterexamples: `3` |
| **Gate 3B: Mann-Whitney U Baseline Benchmark** | ⚪ SKIPPED | Not executed in verify-git mode |
```

---

## GitHub Actions Integration

Use the bundled composite action (`action.yml`) or run `cordis.cli verify-git` directly in CI:

```yaml
name: Cordis PR Prosecutor

on:
  pull_request:
    types: [opened, synchronize, reopened, ready_for_review]

permissions:
  contents: read
  pull-requests: write

jobs:
  prosecute:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
        with:
          fetch-depth: 2

      - uses: actions/setup-python@v5
        with:
          python-version: "3.12"

      - name: Install cordis-verify
        run: pip install cordis-verify

      - name: Run Cordis Prosecutor
        env:
          GITHUB_ACTOR: ${{ github.actor }}
          GITHUB_TRIGGERING_ACTOR: ${{ github.triggering_actor }}
          GITHUB_EVENT_NAME: ${{ github.event_name }}
        run: |
          cordis verify-git \
            --base-ref HEAD~1 \
            --github-comment \
            --output-md cordis_report.md \
            --output-html cordis_report.html
```

---

## Synthetic 5-Archetype Self-Test (`cordis benchmark`)

Cordis includes a deterministic, self-contained synthetic benchmark (`cordis benchmark`) covering 5 representative agent failure modes:
1. **Single-input hardcoded overfit** (`if x == 100: return 0.15`)
2. **Hollow assertion weakening** (`assert result is not None`)
3. **Target function mocking** (`@patch` on the function under test)
4. **Unchecked boundary off-by-one** (`>` vs `>=`)
5. **Silent `NaN` / negative float regression**

> **Note on methodology:** These 5 cases are synthetic unit-level fixtures designed to verify that Cordis's gates detect each failure archetype deterministically. They are **not** a claim of a universal real-world catch rate or zero false positives across arbitrary production codebases.

---

## CLI Subcommands Reference

| Command | Purpose |
| :--- | :--- |
| `cordis demo` | Run the self-contained interactive adversarial PR demo |
| `cordis init` | Create `cordis.toml` and idempotently install git & Claude Code hooks (`--repo-dir`, `--dry-run`, `--force`, `--no-hooks`) |
| `cordis verify-git` | Prosecute a git diff (`--base-ref`, `--target-ref`, `--output-md`, `--output-html`, `--github-comment`, `--suggest-test`) |
| `cordis probe` | Run a targeted mutation probe on one Python file/function (`--source`, `--test`, `--func`, `--suggest-test`) |
| `cordis hooks` | Manage hooks directly: `check-cmd`, `stop-gate`, `install` |
| `cordis check-policy` | Audit a repository's governance files (`CONTRIBUTING.md`, etc.) for AI-contribution policies |
| `cordis verify-patch` | Check collateral AST integrity between old and new file versions |
| `cordis verify-outbox` | Verify a worker diff against a base ref and emit a signed merge receipt |
| `cordis init-skill` | Synchronize cross-harness agent instruction manifests and audit for prompt-injection patterns |
| `cordis memory-inject` | Query local SQLite episodic memory (`.cordis_memory.db`) for prior gate failures on a function |
| `cordis benchmark` | Run the synthetic 5-archetype adversarial self-test |

---

## Known Limitations & Roadmap

We prefer to be explicit about what Cordis does **not** do yet:

- **Python-first engine:** Full AST parsing (Gate 1), mutation execution (Gate 2), and differential fuzzing (Gate 3A) are Python-only today. TypeScript (`cordis/ts_gate.py`) and Go/Rust (`cordis/polyglot_gate.py`) are experimental lexical/regex scanners, not full AST parsers. **Roadmap:** Optional Tree-sitter backend for real TypeScript, Go, and Rust AST support.
- **Gate 3A fuzzing scope:** Differential fuzzing runs functions in-process against `base_ref`. Functions that depend on live databases, network I/O, or complex dependency-injection containers cannot be fuzzed in-process and are explicitly logged as `SKIPPED` with the exception reason.
- **Gate 3B latency benchmarks:** Wall-clock microbenchmarks are noisy on shared CI runners, so Gate 3B is intentionally skipped in `verify-git` mode and reported as `⚪ SKIPPED`.
- **Execution environment:** Cordis currently runs locally (CLI / hooks) or inside your GitHub Actions runner. **Roadmap:** Hosted GitHub App with isolated container execution and inline PR Check Run annotations.
- **Package hygiene:** Experimental audit/study scripts (`polyglot_study.py`, `wild_audit.py`, `ai_repo_audit.py`, `real_repo_benchmark.py`, `model_eval.py`) currently reside alongside core runtime modules and are scheduled to be separated out of the core package.

---

## Development & Verification

```powershell
# Run full test suite on Python 3.12 (via uv)
uv run pytest -q

# Cross-check with stdlib unittest (e.g. Python 3.13 on system PATH)
python -m unittest discover -s tests -q

# Run live CLI smoke checks
uv run python -m cordis.cli demo
uv run python -m cordis.cli init --dry-run
uv run python -m cordis.cli check-policy .
uv run python -m cordis.cli verify-git --base-ref HEAD~1
```

See [AGENTS.md](AGENTS.md) for project ground-truth constraints, [PLAN.md](PLAN.md) for the active roadmap, and [HANDOVER.md](HANDOVER.md) for collaborator onboarding and release procedures.

---

## License

MIT © 2026 Cordis. Zero external runtime dependencies.
