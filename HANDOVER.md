# Cordis Handover & Deployment Guide (`v0.3.0`)

> **Project:** [Cordis (`cordis-verify`)](https://github.com/janmejai2002/cordis)  
> **Version:** `0.3.0` (`pyproject.toml` & `cordis/__init__.py`)  
> **Ground Truth Files:** Read [AGENTS.md](AGENTS.md), [PLAN.md](PLAN.md), and [PROGRESS.md](PROGRESS.md) first in every session.

---

## 1. Architecture Overview (`v0.3.0`)

Cordis is an offline, zero-runtime-dependency (`Python >=3.10` stdlib) adversarial verification engine and local agent hook firewall.

### Core Runtime Modules (`cordis/`)
| Module | Role |
| :--- | :--- |
| `cordis/config.py` | Loads optional `cordis.toml` (`exclude_paths`, `mar_threshold`, `test_command`, `enabled_gates`) via stdlib `tomllib` (Python 3.11+ with 3.10 fallback). |
| `cordis/init_cmd.py` | Implements `cordis init` (`--repo-dir`, `--dry-run`, `--force`, `--no-hooks`): generates `cordis.toml` and idempotently installs git `pre-commit` + `.claude/settings.json` hooks without clobbering existing user hooks. |
| `cordis/forge_guard.py` | **Gate 0**: CI actor / bot self-approval guard. |
| `cordis/hooks.py` | **Gate 0 Local Firewall**: `PreToolUse` command guard (blocks `--no-verify`, hook tampering, output suppression) and `Stop` hook diff prosecutor. |
| `cordis/ast_gate.py` | **Gate 1 (Python)**: Full Python `ast` anti-tamper & Mock-to-Assertion Ratio (MAR) auditor with Python 3.10–3.13 stable 64-bit BLAKE2b anchors (`ast.unparse`). |
| `cordis/mutator.py` | **Gate 2 (Python)**: Diff-scoped AST mutator supporting repo-scoped `pytest` execution (`run_repo_mutation_gate`) and in-memory fallback (`run_in_memory_mutation_gate`). |
| `cordis/repair.py` | Counterexample-guided test repair skeleton synthesizer (`--suggest-test`). |
| `cordis/fuzzer.py` | **Gate 3A/3B (Python)**: 200-input differential property fuzzer (`verify-git`) and Mann-Whitney U benchmark gate (used in `demo`/library; marked `SKIPPED` in `verify-git`). |
| `cordis/git_diff.py` | Zero-dependency git diff & modified-function extractor. |
| `cordis/html_report.py` | Dark-mode HTML and Markdown scorecard generator (aggregates all modified files; never fabricates skipped gates). |
| `cordis/hashline_guard.py` | Collateral AST integrity guard (`verify-patch`, `verify-outbox`). |
| `cordis/policy_guard.py` | Repository governance & AI-contribution policy checker (`check-policy`). |
| `cordis/memory.py` | Local SQLite FTS5 episodic memory ledger (`memory-inject`). |
| `cordis/skill_compiler.py` | Cross-harness agent manifest sync & security audit (`init-skill`). |
| `cordis/stream_gate.py` | `StreamLifecycleSpy` & `EphemeralSQLiteSandbox` utilities. |
| `cordis/cli.py` | Unified CLI entrypoint (`cordis` / `cordis-verify`). |

### Experimental / Non-Core Modules
- **Experimental lexical scanners (not full AST parsers):** `cordis/ts_gate.py` (TypeScript/JS) and `cordis/polyglot_gate.py` (Go/Rust). Gate 2 mutation in `verify-git` is Python-only.
- **Research/audit scripts (scheduled to be separated from core runtime per `PLAN.md`):** `polyglot_study.py`, `wild_audit.py`, `ai_repo_audit.py`, `real_repo_benchmark.py`, `model_eval.py`.

---

## 2. Local Setup & Verification Commands

### Environment Setup (Windows PowerShell / macOS / Linux)
```powershell
git clone https://github.com/janmejai2002/cordis.git
cd cordis

# Create virtual environment and install editable with dev tools (pytest, hypothesis)
uv venv
uv pip install -e ".[dev]"
```

### Mandatory Verification Matrix
Every change must pass on **both** Python 3.12 (`uv`) and system Python 3.13 before committing or tagging:

```powershell
# 1. Full pytest suite (Python 3.12 via uv)
uv run pytest -q

# 2. Stdlib unittest cross-check (system Python 3.13 on PATH)
python -m unittest discover -s tests -q

# 3. Live CLI smoke checks
uv run python -m cordis.cli demo
uv run python -m cordis.cli init --dry-run
uv run python -m cordis.cli check-policy .
uv run python -m cordis.cli verify-git --base-ref HEAD~1
```

CI runs `.github/workflows/cordis.yml` across a Python `3.11`, `3.12`, and `3.13` test matrix on `push` to `main` and on pull requests.

---

## 3. Collaborator Access & Deployment Permissions

### Step 3.1: GitHub Repository Access
1. Open `https://github.com/janmejai2002/cordis/settings/access`.
2. Click **Add people**, enter the collaborator's GitHub username or email, and assign **Admin** (full settings/secrets) or **Maintain/Write** (branches, PRs, Actions).

### Step 3.2: PyPI Deployment (`cordis-verify`)
- **Direct collaborator:** `https://pypi.org/manage/project/cordis-verify/collaboration/` → Invite as `Maintainer` or `Owner`.
- **Automated tag publishing (`.github/workflows/publish-pypi.yml`):**
  1. Generate a project-scoped PyPI API token for `cordis-verify` at `https://pypi.org/manage/account/`.
  2. Add it as repository secret `PYPI_API_TOKEN` at `https://github.com/janmejai2002/cordis/settings/secrets/actions` (or configure PyPI Trusted Publishing / OIDC).
  3. Pushing a tag matching `v*` builds the wheel/sdist via `uv build`, creates a GitHub Release, and publishes to PyPI.

### Step 3.3: GitHub Actions PR Comment Permissions
1. Open `https://github.com/janmejai2002/cordis/settings/actions`.
2. Under **Workflow permissions**, enable **Read and write permissions** so `cordis.yml` can post PR verdict comments and job summaries.

---

## 4. Working with AI Agents in This Repository

- **`AGENTS.md`**: Canonical ground truth (goal, non-goals, stack, verification commands, Definition of Done). Read first in every session.
- **`PLAN.md`**: Ordered roadmap and active phase checklist. Update as milestones land.
- **`PROGRESS.md`**: Append-only session log with real, verified command outputs and open risks.
- **`CLAUDE.md`**: Agent-specific rules and local developer commands for Claude Code.
- **Local guard activation:** Run `cordis init` to generate `cordis.toml` and install git `pre-commit` + `.claude/settings.json` hooks idempotently.

Key truthfulness rules enforced across all agents:
1. Never fabricate or hardcode gate verdicts (e.g., Gate 3B is reported as `SKIPPED` when not run; `fixproof_revert_passed` is `None` when revert is not run).
2. Never claim unverified vanity metrics or fake test counts.
3. Never commit secrets or tokens.

---

## 5. Release Checklist (`v0.3.0`)

Before tagging and publishing `v0.3.0`:

```powershell
# 1. Confirm clean working tree (no stray untracked/uncommitted artifacts)
git status

# 2. Verify full test suite on Python 3.12 and Python 3.13
uv run pytest -q
python -m unittest discover -s tests -q

# 3. Verify package build locally
uv build

# 4. Tag and push to trigger .github/workflows/publish-pypi.yml
git tag -a v0.3.0 -m "Cordis v0.3.0: truthful multi-file verification, cordis.toml, and cordis init"
git push origin main --tags
```
