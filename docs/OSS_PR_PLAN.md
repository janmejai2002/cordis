# Cordis Upstream OSS PR Execution Plan

> **Purpose:** Actionable, high-acceptance-rate execution plan for discovering and contributing surgical, verified test-gap PRs to open-source Python repositories using Cordis.  
> **Mandatory Policy Gate:** Every step in this plan obeys [SAFE_OSS_PR_PROTOCOL.md](SAFE_OSS_PR_PROTOCOL.md) strictly. **Zero unsolicited PRs on issue-gated/anti-AI repos, zero unverified survivor claims, zero tool-marketing spam, and a mandatory human review gate before pushing or opening any external PR.**

---

## 1. Ground Rules (Derived from Past Upstream Lessons)

Before touching any target repository, keep the four rules learned from Cordis's prior upstream campaign (`PROGRESS.md` & `docs/SAFE_OSS_PR_PROTOCOL.md`):

1. **Governance first (`cordis check-policy` + manual read):**
   - Never open a cold PR on a repo with an anti-AI ban (`BLOCKED_POLICY`, e.g., Pallets policy) or a strict issue/assignment gate (`ISSUE_REQUIRED`, e.g., `fastapi/sqlmodel#2126` ban warning, `jlowin/fastmcp#6227` auto-closing unassigned external PRs).
2. **Full-suite verification only (`full_suite_verify=True` + full upstream `pytest`):**
   - Never claim a surviving mutant from a single-file or `-k`-filtered pytest run (`litellm#49796` false-positive lesson). Every candidate survivor must survive both Cordis's `full_suite_verify=True` fallback and the target repo's **entire** `pytest` suite (all directories, wrapper tests, and integration suites) with the mutant applied.
3. **Deduplicate before writing code:**
   - Check open/closed issues, PRs, Discussions, and recent `git log` for tracking/consolidation PRs (e.g., `567-labs/instructor#2912`).
4. **Surgical test-only diffs + zero marketing spam:**
   - Touch only the minimal test file(s) needed. Never include promotional Cordis banners, badges, or "Discovered by X" footers in PR titles, descriptions, or code comments.

---

## 2. Exclusion / Caution List (Do Not Cold-PR)

Based on Cordis audit telemetry and documented repository policies, exclude these repositories from cold test-PR outreach:

| Repository | Reason for Exclusion / Caution |
| :--- | :--- |
| `pallets/click` | Explicit Pallets LLM/AI contribution ban (`palletsprojects.com/contributing/llm-ai` → `BLOCKED_POLICY`). |
| `fastapi/sqlmodel` | Strict issue/PR gating; prior campaign received a ban warning on `#2126`. |
| `jlowin/fastmcp` | Closes external PRs unless the author is assigned (`#6227`); high mock density in test files. |
| `huggingface/smolagents` | `CONTRIBUTING.md` expects issues to be validated and assigned before opening a PR (`ISSUE_REQUIRED`). |
| `openai/openai-python` | Direct PRs generally restricted to collaborators; non-collaborators are directed to file an issue with a minimal reproduction first, and tests require `./scripts/bootstrap` + local mock server. |
| `Textualize/rich` | Explicit `AI_POLICY.md` requiring maintainer (`@willmcgugan`) approval on an issue *before* opening a PR plus mandatory AI-tool disclosure. |
| `567-labs/instructor` | Maintainers consolidated small test/hardening PRs into tracking PR `#2912`; check open tracking PRs and ask before opening standalone test PRs. |
| `BerriAI/litellm` | Massive test surface (5,452 test files), high mock density (32.5%), slow full-suite verification, and indirect-wrapper false-positive risk (`#49796`). |

---

## 3. Vetted Candidate OSS Python Repositories (7 Targets)

All seven candidates below are active, high-signal Python repositories with `pytest` suites, pure-Python modules well-suited to AST mutation, and no blanket anti-AI ban known at planning time. **You must still run `cordis check-policy` and read `CONTRIBUTING.md` live on `HEAD` in Step 2 before proceeding.**

| # | Repository | Domain | Why It Fits Cordis | Target Modules to Scan | Expected Full-Suite Speed | Maintainer Acceptance Risk |
| :-: | :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | **[theskumar/python-dotenv](https://github.com/theskumar/python-dotenv)** | Dev / Config / CLI | Small, pure-Python parser/loader (~20 `.py` files); `CONTRIBUTING.md` welcomes issues and PRs directly with `uv` + `ruff` + `pytest`. Pure string/stream parsing has crisp boundary invariants. | `src/dotenv/parser.py`<br>`src/dotenv/variables.py`<br>`src/dotenv/main.py`<br>`src/dotenv/cli.py` | **Very Fast** (~1–3s) | **Low** — tiny diffs are trivial for maintainers to review; ensure optional CLI tests behave cleanly with and without `click`. |
| 2 | **[simonw/sqlite-utils](https://github.com/simonw/sqlite-utils)** | Data / CLI | Pure-Python SQLite library and Click CLI using `uv run pytest` / `just test`. Heavy on schema transformations, type coercion, SQL quoting, and CSV/JSON ingestion edge cases. | `sqlite_utils/db.py`<br>`sqlite_utils/utils.py`<br>`sqlite_utils/cli.py` | **Fast** (~5–15s) | **Low** — active maintainer ships focused incremental fixes; pass `black`, `flake8`, and `mypy sqlite_utils` before review. |
| 3 | **[simonw/llm](https://github.com/simonw/llm)** | AI / CLI | Pure-Python LLM CLI and plugin framework with offline `pytest` unit suites for templates, serialization, schemas, and plugin loading. | `llm/templates.py`<br>`llm/serialization.py`<br>`llm/models.py`<br>`llm/cli.py` | **Fast** (~5–15s) | **Low–Medium** — target deterministic pure-Python helpers; avoid modifying `pytest-httpx`, VCR recordings, or `syrupy` snapshots unless truly required. |
| 4 | **[pydantic/pydantic-settings](https://github.com/pydantic/pydantic-settings)** | AI / Dev / Config | Pure-Python config precedence, env-var parsing, nested secrets, and CLI/TOML/dotenv source providers (`uv run pytest` / `make test`). Boundary and precedence mutants are high-value. | `pydantic_settings/sources/base.py`<br>`pydantic_settings/sources/types.py`<br>`pydantic_settings/sources/providers/` | **Fast** (~5–15s) | **Low–Medium** — Pydantic allows responsible contributor-owned AI-assisted PRs; check if an issue is preferred for edge cases affecting public behavior, and run `make lint` (`ruff` + `mypy`). |
| 5 | **[pydantic/pydantic-ai](https://github.com/pydantic/pydantic-ai)** | AI Agents | High-signal AI framework using `uv` + `pytest` where Cordis previously uncovered real boundary gaps (`_uuid.uuid7`). Pure-Python utility modules run fast offline without live API keys. | `pydantic_ai_slim/pydantic_ai/_utils.py`<br>`pydantic_ai_slim/pydantic_ai/_uuid.py`<br>`pydantic_ai_slim/pydantic_ai/format_prompt.py` | **Medium** (~20–60s offline unit suite) | **Medium** — strict CI (`ruff`, `pyright`, `mypy`) and automated PR review workflows; open an issue first if unsure, and keep PRs strictly scoped to one pure-Python unit test gap. |
| 6 | **[pypa/packaging](https://github.com/pypa/packaging)** | Core Python Dev Infra | Pure-Python PEP implementation (`src/packaging/`) dense with comparison operators (`<`, `<=`, `>`, `>=`, `==`, `!=`) and boundary rules; uses `pytest` and `tests/property/` (Hypothesis). | `src/packaging/version.py`<br>`src/packaging/specifiers.py`<br>`src/packaging/markers.py`<br>`src/packaging/requirements.py`<br>`src/packaging/tags.py`<br>`src/packaging/utils.py` | **Very Fast** (<5s default `pytest`; slower with `-m property`) | **Low–Medium** — high PEP-spec precision required; verify any uncovered branch against the relevant PEP and `tests/property/` so you do not test undefined behavior. |
| 7 | **[tox-dev/platformdirs](https://github.com/tox-dev/platformdirs)** | Dev / OS Utilities | Compact pure-Python package (`src/platformdirs/`) resolving OS/XDG directory paths and env fallbacks across platforms with a fast `pytest` suite. | `src/platformdirs/api.py`<br>`src/platformdirs/unix.py`<br>`src/platformdirs/windows.py`<br>`src/platformdirs/macos.py`<br>`src/platformdirs/__init__.py` | **Very Fast** (<3s) | **Low–Medium** — CI runs across Linux, macOS, and Windows; use `monkeypatch` / platform-safe fixtures so new tests pass on all OS matrix runners. |

> **Note on suite timings:** Expected test-suite speeds above are pre-execution estimates based on repository layout and test-runner tooling; measure and record the actual baseline `pytest` wall-clock time in Step 4 of the runbook before doing any mutation analysis.

---

## 4. Step-by-Step Execution Runbook

Execute these steps **in strict order** inside an isolated scratch directory outside the Cordis repo. Never skip a gate.

### Step 1: Clone Target Repository into a Scratch Workspace
Clone only from the upstream repository (or your fork when preparing a reviewed branch) into a separate directory outside `cordis/`:

```powershell
# Example using a scratch folder outside the Cordis repo
mkdir C:\oss-audit-sandbox -Force
cd C:\oss-audit-sandbox
git clone https://github.com/<owner>/<repo>.git
cd <repo>
git checkout -b test-gap/<short-module-topic>
```

### Step 2: Governance & Policy Audit (`CONTRIBUTING.md` + `cordis check-policy`)
1. Read `CONTRIBUTING.md`, `.github/PULL_REQUEST_TEMPLATE.md` (if present), `AI_POLICY.md` / `POLICY.md`, `GOVERNANCE.md`, and `README.md` in full.
2. Run Cordis's policy guard and save the JSON audit outside the repo (or delete it before committing):

```powershell
cordis check-policy . --json ..\policy_audit_<repo>.json
```

3. Enforce the verdict strictly:
   - **`BLOCKED_POLICY` (`ai_banned == True`)**: **STOP IMMEDIATELY.** Delete the scratch clone and move to the next candidate.
   - **`ISSUE_REQUIRED` (`issue_required == True`)**: **STOP before writing a PR.** Wait for human approval to file an issue first and only submit code after maintainer confirmation.
   - **`PERMITTED`**: Check recent merged PRs (`git log -n 20 --oneline`) for unwritten style/changelog conventions, then proceed to Step 3.

### Step 3: Duplicate & Prior-Art Search
Before running probes or editing tests:
1. Search GitHub **open and closed issues** for the candidate module/function name.
2. Search GitHub **open and closed PRs** (including consolidation/tracking PRs) and **Discussions**.
3. Inspect recent git history on the target module:

```powershell
git log -n 30 --oneline -- <target_source_file> <target_test_file>
```

If an active PR or issue already covers the branch/boundary, stop or coordinate on that existing thread instead of opening a competing PR.

### Step 4: Set Up Isolated Environment & Run Baseline Full `pytest` Suite
1. Create a fresh virtual environment matching the repository's `CONTRIBUTING.md` (`uv`, `venv`, `nox`, etc.) and install dev/test dependencies.
2. Run the **full** repository test suite (matching `.github/workflows/` CI commands) and record exact pass/skip/deselect counts and duration:

```powershell
# Example with uv (adjust to match the repo's CONTRIBUTING.md / CI workflow)
uv venv
uv pip install -e ".[dev]"   # or repo-specific extras / `uv sync --all-groups`
uv run pytest -q
```

If the baseline full suite does not pass cleanly on your machine (e.g., requires external services or fails on Windows), **stop**—do not build a PR on a broken baseline.

### Step 5: Run Targeted `cordis probe` on Pure-Python Modules
Pick small, pure-Python functions with boundary checks, error guards, or parser/serialization branches. Run `cordis probe` from the target repo root, writing JSON telemetry outside the repo (`..\probe_<func>.json`) so the git working tree stays spotless:

```powershell
cordis probe `
  --repo . `
  --target <relative/path/to/module.py> `
  --test <relative/path/to/test_module.py> `
  --func <target_function_name> `
  --max-mutants 10 `
  --timeout 15 `
  --json ..\probe_<func>.json `
  --suggest-test
```

Verify in the output / JSON report:
- `target_executed` is `True` (never trust a survivor where the function never ran).
- Inspect `survived_mutants` and inspect each mutant manually in source code to filter out **equivalent mutants** (mutations that cannot change observable semantics, e.g., unreachable dead checks or equivalent boundary conditions).

### Step 6: Full-Suite Verify Each Candidate Surviving Mutant
**Mandatory anti-false-positive gate (`litellm#49796` guard):** `cordis probe` runs the target `--test` file (`run_repo_mutation_gate`), and `run_in_memory_mutation_gate(..., full_suite_verify=True)` checks all `TestCase`s in the in-memory test module. Before declaring any upstream test gap real:

1. Temporarily apply **one** candidate AST mutant directly to `<target_source_file>` (using a clean patch or single-line edit).
2. Run the target repository's **entire** test suite (`uv run pytest -q` across the whole repo—no `-k` filter, no single-file shortcut).
3. Record the result:
   - **If ANY test anywhere in the repo fails:** the mutant is **KILLED** by integration/wrapper coverage elsewhere. Discard it and restore the source file (`git checkout -- <target_source_file>`).
   - **If the ENTIRE upstream test suite exits `0`:** the mutant is a **confirmed full-suite survivor**. Restore the source file immediately (`git checkout -- <target_source_file>`) and verify `git diff` on source files is empty.

### Step 7: Draft Minimal Test-Only Fix & Verify 100% Kill Rate + CI Hygiene
1. Add the smallest possible, idiomatic `pytest` test(s) (matching the target file's style, fixtures, parametrization, and naming) to `<target_test_file>`—**zero edits to production source files**.
2. Confirm every new assertion checks concrete behavior/return values/exceptions (no `assert x is not None`, no `assert x == x`, no mocking the target function).
3. Re-apply each previously surviving mutant one at a time and confirm your new test **fails** on every killable mutant (**100% kill rate** on non-equivalent mutants), then restore the source file (`git checkout -- <target_source_file>`).
4. Run the repository's **full** test suite and **all** configured linters/formatters/type-checkers from CI (e.g., `ruff check`, `ruff format --check`, `mypy`, `pyright`, `black --check`, `flake8`).
5. Inspect `git status` and `git diff` line by line:
   - Only the intended test file(s) are modified.
   - Zero leftover `.cordis.bak`, `policy_audit_*.json`, `probe_*.json`, or scratch files.
   - Commit locally on your branch with a clear conventional message (e.g., `test(parser): cover empty-key edge case in parse_key`).

### Step 8: Draft PR Text & HARD STOP for Human Approval
1. Fill out the PR template in Section 5 using only real, observed command outputs from Step 7 (exact test command, exact pass/skip count).
2. Complete the **Go / No-Go Sign-Off** table below:

| Gate | Requirement | Pass? |
| :--- | :--- | :---: |
| **Policy** | `cordis check-policy` is `PERMITTED` + `CONTRIBUTING.md` / `AI_POLICY.md` manually verified | [ ] |
| **Deduplication** | No duplicate open/closed issue, PR, or consolidation PR exists | [ ] |
| **Full Suite Survivor** | Mutant survived the repo's **entire** upstream `pytest` suite (`full_suite_verify=True` + full `pytest`) | [ ] |
| **100% Kill Rate** | New test fails on each killable mutant and passes on unmodified `HEAD` | [ ] |
| **Diff & Lint Hygiene** | Test-only surgical `git diff`, zero unrelated edits, all CI linters/type-checks pass | [ ] |
| **PR Copy** | Plain engineering explanation, zero marketing spam, only observed outputs | [ ] |

3. **STOP HERE FOR HUMAN APPROVAL.** Do **not** push branches, create forks, or open any external PR until a human reviewer inspects the `git diff`, the PR title/body, and the exact test output and explicitly approves submission.

---

## 5. Non-Spammy Upstream PR Template

Use the template below as-is (adapting only to match fields required by the target repo's `.github/PULL_REQUEST_TEMPLATE.md`). Keep the tone concise, factual, and strictly engineering-focused—**never mention Cordis unless the repository explicitly asks for tooling disclosure.**

```markdown
## Summary

Add unit test coverage in `<path/to/test_file.py>` for `<function_or_method_name>` in `<path/to/module.py>`, specifically covering `<concrete edge case / boundary condition / error guard>`.

## What Was Uncovered

While `<path/to/module.py>:<function_or_method_name>` was executed by existing tests, the following boundary/branch behavior had no direct assertion:

- **Condition / Branch:** `<e.g., input length == MAX_LIMIT (off-by-one boundary) / non-dict JSON payload / empty delimiter>` (`<path/to/module.py>#L<line>`)
- **Gap:** `<Plain description of what incorrect behavior or regression could slip through undetected — e.g., changing `<` to `<=` or returning `None` still left the existing suite green.>`

## Changes

- `<path/to/test_file.py>`: Added `<test_function_name>` asserting `<expected return value / raised exception / state invariant>` for `<specific inputs>`.
- No production code was modified.

## Verification

Ran the full test suite and checks locally after the final edit:

- `<exact test command, e.g. uv run pytest -q>`: `<exact observed output, e.g. 148 passed in 3.42s>`
- `<exact linter/typecheck command, e.g. uv run ruff check .>`: `<exact observed output>`
- Verified manually that the new test fails when `<boundary/guard>` is broken and passes on `HEAD`.
```

### Template Rules (Non-Negotiable)
- **If the repo requires AI/tooling disclosure** (via `PULL_REQUEST_TEMPLATE.md` or `AI_POLICY.md`), add one neutral, factual line at the bottom (for example: `Disclosure: Boundary gap identified using local static/mutation analysis; every test case and assertion was authored/verified and full-suite tested manually.`). Otherwise, **omit tool mentions entirely**.
- **Never** include shields, promotional links, "Powered by / Discovered by Cordis" footers, or inflated percentages.
- **Never** paste unverified, filtered, or extrapolated test counts.
