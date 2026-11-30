# Cordis 14-Day Design-Partner Shadow Pilot (`cordis-verify` v0.3.0)

> **Offer Summary:** A **$0 Design-Partner Pilot** running `cordis-verify` in **14-day non-blocking shadow mode** on **one Python repository** inside your existing CI runner.  
> **Primary Success Metric:** **`N fake-green PRs caught / 0 false blocks`** (where `N` is measured directly on your repository's pull requests over the 14-day window, and `0 false blocks` means zero merge disruption in shadow mode and zero unreviewed false-positive `BLOCKED` verdicts on clean PRs at Day-14 audit).

---

## 1. Offer Terms & Commercial Framing

Consistent with Cordis's Open Source Core and guided pilot track:

| Term | Design-Partner Pilot Specification |
| :--- | :--- |
| **Price** | **$0 Design-Partner Pilot** (MIT-licensed Open Source Core; `$0` per PR, `$0` LLM API spend, `$0` seat fee) |
| **Duration** | **14 calendar days** (with Day-7 calibration check and Day-14 audit readout) |
| **Scope** | **1 Python repository** (Python `3.10`–`3.13`, full production support across Gates 0, 1, 2, and 3A) |
| **Enforcement Mode** | **Non-blocking Shadow Mode** (`fail-on-blocked: "false"` in `action.yml`, or non-failing exit wrapper in self-hosted CI) |
| **Runtime & Privacy** | Runs **100% inside your own CI runner**; **0 external runtime dependencies** (`dependencies = []` in `pyproject.toml`, with optional `tomli` backport only for Python 3.10), **0 LLM calls**, **0 bytes code egress** |
| **Hosted Option** | Hosted GitHub App is explicitly **Roadmap (not yet generally available)**; all pilot runs execute inside your own runner |

---

## 2. Success Metric: `N fake-green PRs caught / 0 false blocks`

At the end of the 14-day shadow window, the pilot is evaluated against one explicit, auditable scorecard:

1. **`N fake-green PRs caught` (measured on your PRs, never pre-estimated):**
   Every PR where `pytest` / existing CI exited `0` (green) while Cordis flagged `verdict=BLOCKED` due to one or more verified findings:
   - **Gate 1 (AST Test-Tampering & Anti-Mock Audit):** Deleted or weakened assertions (e.g., `assert x is not None`, `assert True`), newly added skips (`@pytest.mark.skip`), or high Mock-to-Assertion Ratio (`mar_threshold = 0.25` default in `cordis.toml`).
   - **Gate 2 (Diff-Scoped AST Mutation):** Surviving AST mutants in modified Python functions that existing tests failed to kill (`--suggest-test` outputs concrete mutant-killing test suggestions).
   - **Gate 3A (200-Input Differential Property Fuzzing):** Behavioral disagreements (`f_base(x) != f_pr(x)`) on boundary/edge inputs (`0`, `-1`, `NaN`, empty collections) against `base_ref`.
   - **Gate 0 (`ForgeGuard`):** Bot self-approval or hook-bypass signals (`GITHUB_ACTOR` vs `GITHUB_TRIGGERING_ACTOR`, `--no-verify` or hook tampering).

2. **`0 false blocks` (zero merge disruption + precision check):**
   - **During the 14-day window:** Shadow mode sets `fail-on-blocked: "false"` (exit code `0`), so **zero** PRs are blocked from merging regardless of verdict.
   - **At Day-7 & Day-14 audit:** Every `BLOCKED` shadow verdict is reviewed side-by-side with your engineering lead against the PR diff, `cordis_report.html`, `cordis_report.md`, and `cordis.sarif`. Any noisy rule or excluded directory (e.g., `migrations/`, `generated/`) is tuned in `cordis.toml` before any team chooses to turn on blocking mode (`fail-on-blocked: "true"`).

---

## 3. Honest Scope: What Shadow Mode Does and Does Not Do

We state exact technical truth about `cordis-verify` v0.3.0 in shadow mode (cross-referenced with [CLAIMS.md](CLAIMS.md) and [BENCHMARKS.md](BENCHMARKS.md)):

### What Shadow Mode **DOES**
- **Runs deterministically on every PR diff without blocking merges:** `action.yml` evaluates `cordis verify-git`, sets `outputs.verdict` to `APPROVED` or `BLOCKED`, emits PR Markdown comments, HTML scorecards (`cordis_report.html`), inline workflow annotations, and optional **SARIF 2.1.0** (`cordis.sarif`), and exits `0` when `fail-on-blocked: "false"`.
- **Scopes mutation and fuzzing strictly to changed Python functions:** Only functions touched in `git diff` against `base-ref` are mutated and fuzzed, using `pytest` execution with fail-fast and full-suite fallback (`full_suite_verify=True`) or in-memory fallback.
- **Reports unexecuted checks honestly as `SKIPPED`:** Functions requiring live databases or network I/O in Gate 3A, non-Python diffs in Gate 2, and Gate 3B (Mann-Whitney U latency, intentionally disabled in `verify-git` CI runs to prevent shared-runner noise) are explicitly marked `SKIPPED`—never faked as `PASS`.
- **Keeps 100% of source code inside your environment:** Zero LLM inference calls, zero API tokens, zero SaaS telemetry, and zero third-party data retention.
- **Supports optional local pre-commit/agent guards:** Teams can optionally run `cordis init` to install idempotent `pre-commit` and Claude Code `PreToolUse` / `Stop` hooks without overwriting existing hooks.

### What Shadow Mode **DOES NOT** Do
- **Does NOT block merges or fail CI checks:** While `fail-on-blocked: "false"` is set, a `BLOCKED` finding is advisory only; developers can still merge unless your branch protection requires enforcement later.
- **Does NOT cover TypeScript, Go, or Rust with full AST mutation yet:** In v0.3.0, Python (`3.10`–`3.13`) has full Gate 0–3A coverage; TypeScript, Go, and Rust ship only as experimental lexical/regex Gate 1 scanners (`cordis/ts_gate.py`, `cordis/polyglot_gate.py`). Tree-sitter AST packs are on the roadmap.
- **Does NOT audit code untouched by the PR diff:** Diff-scoping keeps PR runtime bounded, which means pre-existing untested modules outside the PR diff are not audited unless tested separately with `cordis probe`.
- **Does NOT replace human architecture, product, or security review:** Cordis proves whether tests catch regressions and tampering in changed code; it does not judge API ergonomics, unstated business specs, or third-party CVE risk.
- **Does NOT run on a Cordis-hosted SaaS runner:** Hosted GitHub App sandboxes are on the roadmap (not yet GA). Shadow mode runs inside your existing GitHub Actions or self-hosted CI runners.
- **Does NOT promise a pre-set catch percentage on your repo:** Published repository figures are scoped transparently in [CLAIMS.md](CLAIMS.md) (`5/5` vs `pytest` `0/5` and SWE-bench Fail-to-Pass `1/5` on synthetic fixtures in `experiments/benchmark_suite.py`; `Ran 432 tests ... OK` on the core engine suite; upstream test-gap PRs `anthropics/anthropic-sdk-python#2053` open/unmerged and `567-labs/instructor#2878` closed & consolidated into merged `#2912`). Your real catch count `N` comes only from running the 14-day pilot on your repo.

---

## 4. Drop-In Shadow Mode Setup (Under 5 Minutes)

### Step 1: Add Non-Blocking GitHub Actions Workflow
Create `.github/workflows/cordis-shadow.yml` in the pilot Python repository (uses the repository's composite action [`action.yml`](../action.yml)):

```yaml
name: Cordis Shadow Pilot

on:
  pull_request:
    types: [opened, synchronize, reopened, ready_for_review]

permissions:
  contents: read
  pull-requests: write
  security-events: write

jobs:
  cordis-shadow:
    name: Cordis 4-Gate Shadow Audit
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
        with:
          fetch-depth: 2

      - uses: actions/setup-python@v5
        with:
          python-version: "3.12"

      - name: Run Cordis in Non-Blocking Shadow Mode
        uses: janmejai2002/cordis@v0.3.0
        with:
          base-ref: "origin/${{ github.base_ref }}"
          github-comment: "true"
          suggest-test: "true"
          fail-on-blocked: "false"
          output-html: "cordis_report.html"
          output-md: "cordis_report.md"
          sarif-output: "cordis.sarif"

      - name: Upload SARIF 2.1.0 to GitHub Code Scanning
        if: always()
        uses: github/codeql-action/upload-sarif@v3
        with:
          sarif_file: cordis.sarif

      - name: Upload Forensic HTML Scorecard
        if: always()
        uses: actions/upload-artifact@v4
        with:
          name: cordis-shadow-scorecard
          path: cordis_report.html
```

### Step 2: Optional `cordis.toml` Policy Starter
Place `cordis.toml` at the repository root to exclude generated directories or customize `mar_threshold`:

```toml
exclude_paths = ["migrations/", "generated/", "docs/"]
mar_threshold = 0.25
enabled_gates = ["gate0", "gate1", "gate2", "gate3a"]
# test_command = ["pytest", "-q"]
```

*(For non-GitHub CI runners such as GitLab CI, Buildkite, or air-gapped runners, run `python -m cordis.cli verify-git --base-ref origin/main --output-md cordis_report.md --output-html cordis_report.html --suggest-test || true` so CI remains strictly non-blocking during the 14-day window.)*

---

## 5. 14-Day Pilot Cadence & Day-14 Exit Decision

| Milestone | Activity | Output / Artifact |
| :--- | :--- | :--- |
| **Day 0 (Setup)** | Enable shadow workflow on 1 active Python repo (`fail-on-blocked: "false"`). Optionally run `cordis init` on developer machines. | First PR verdict comment + SARIF upload |
| **Day 7 (Calibration)** | Review shadow `BLOCKED` and `SKIPPED` verdicts from Week 1; tune `exclude_paths` or `test_command` in `cordis.toml` if needed. | Calibrated `cordis.toml` with zero noisy paths |
| **Day 14 (Readout)** | Tally **`N fake-green PRs caught / 0 false blocks`** across all PRs in the 14-day window using PR scorecards and SARIF logs. | Day-14 Audit Summary + go/no-go decision on `fail-on-blocked: "true"` |

After Day 14, there is zero lock-in: keep the MIT-licensed workflow in shadow mode, switch `fail-on-blocked: "true"` on critical branches, or remove the single workflow file.
