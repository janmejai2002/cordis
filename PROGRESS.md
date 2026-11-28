# Cordis — Progress Log (`PROGRESS.md`)

## 2026-11-26 Session 1 (Critical Audit & Phase 1+2 Foundation Reset)
- **Audit findings (verified):**
  - GitHub `janmejai2002/cordis`: 0 stars, 0 forks, 0 releases, last pushed 2026-11-07; 7 unique views / 6 clones in last 14 days.
  - PyPI `cordis-verify`: stuck on `0.2.2`, 7 downloads in last week, 0 yesterday.
  - Upstream PR campaign: 0 directly merged (1 consolidated into `567-labs/instructor#2912`), multiple bot auto-closures for missing issue links, and a ban warning on `fastapi/sqlmodel#2126`.
  - Baseline tests (`uv run pytest -q` on Python 3.12.12): **344 passed, 1 failed** (`tests/test_stress_challenger.py:1700` — `index_ast_anchors` hash mismatch caused by `ast.dump()` changing between Python 3.12 and 3.13).
- **Done (verified):**
  - Fixed Python 3.10–3.13 AST anchor determinism in `cordis/ast_gate.py` (`ast.unparse`).
  - Removed fake hardcoded Gate 3B (`0.05us` / `PASS`) and hardcoded `fixproof_revert_passed=True` in `cordis/cli.py` and `cordis/html_report.py`; aggregated multi-file Gate 1/2/3A reports; added `_is_fuzz_unsafe_function` to prevent recursive self-fuzzing.
  - Added `cordis/config.py` (`cordis.toml` loader with stdlib `tomllib` + Python 3.10 fallback) and bounded repo-scoped Gate 2 (`-x` fail-fast, stem-matched tests, 20s budget).
  - Built idempotent `cordis init` (`cordis/init_cmd.py` + `cordis/hooks.py`) supporting `--dry-run`, `--force`, `--no-hooks` while preserving existing git and `.claude/settings.json` hooks.
  - Eliminated `eval "$CMD"` shell injection in `action.yml` and added Python 3.11/3.12/3.13 push/PR CI matrix in `.github/workflows/cordis.yml`.
  - Rewrote `README.md` and `HANDOVER.md` with honest scope, real commands, and zero vanity claims.
  - **Verification outputs:**
    - `uv run pytest -q` (Python 3.12.12): `369 passed, 1 warning, 134 subtests passed in 71.98s`
    - `python -m unittest discover -s tests -q` (Python 3.13): `Ran 369 tests in 106.180s — OK`
    - `uv run python -m cordis.cli demo`: exit 0
    - `uv run python -m cordis.cli init --dry-run`: exit 0
    - `uv run python -m cordis.cli check-policy .`: exit 0 (`STATUS: PERMITTED`)
    - `uv run python -m cordis.cli verify-git --base-ref HEAD~1`: completed in `38.60s`, 0 `.cordis.bak` leftovers
- **Not done / waiting on user:**
  - User's updated product/strategy document and NotebookLM research notes.
  - Decision on pre-existing uncommitted study/PR-blueprint files (left untouched/unstaged on disk).
  - Pushing to GitHub / tagging `v0.3.0` to PyPI (awaiting user go-ahead).
- **Decisions:**
  - Committed only the verified engine, config, init, CI, test, and truthful docs changes; kept pre-existing uncommitted study/blueprint files unstaged so nothing is lost or accidentally published.

## 2026-11-28 — Phase 1A via 3harness (3 Parallel Workers: `agy-b`, `agy-d`, `agy-a`)
- Triaged dirty working tree, archived unverified study artifacts (`archive/research-2026-11/`), and bootstrapped `.3harness.json` + `.3harness/playbook.md`.
- Dispatched 3 parallel `3harness` builder jobs with disjoint file claims:
  - `agy-b`: Moved 7 research/unwired scripts into `experiments/`, slimmed `cordis/cli.py`, kept `pyproject.toml` core-only, and fixed `TestCaseResult` pytest warning (`__test__ = False`).
  - `agy-d`: Relabeled `cordis/ts_gate.py` & `cordis/polyglot_gate.py` honestly as lexical/regex experimental scanners and added `full_suite_verify=True` fallback in `cordis/mutator.py` (fixing the `litellm#49796` narrow-test false-positive survivor bug) + `tests/test_polyglot_honesty.py`.
  - `agy-a`: Built zero-dep `cordis/annotations.py` (GitHub Actions annotations + SARIF 2.1.0), `tests/test_annotations.py`, and safe `sarif-output` wiring in `action.yml`. Cross-account reviewed by `agy-b` (`verdict: APPROVE`, 0 findings).
- Merged all 3 branches with zero conflicts; verified `uv run pytest -q` (exit 0) and `C:\Python313\python.exe -m unittest discover -s tests -q` (372 tests OK).

## 2026-11-28 — Phase 1B via 3harness (B2B SaaS Website & GTM Playbooks)
- `agy-a` (`--role builder`, `--tier premium`): Built zero-dependency B2B SaaS website in `web/` (`web/index.html`, `web/styles.css`, `web/app.js`, `web/app.test.js` — 3,802 lines) with interactive 4-scenario AI test-tampering simulator, honest verified proof (`anthropic-sdk-python#2053`, `instructor#2878`), B2B pricing tiers, security/zero-data-retention section, and demo/waitlist CTA. Verified HTTP 200 on all assets + `node --check web/app.js` + `node --test web/app.test.js`.
- `agy-b` (`--role builder`, `--tier standard`): Created `docs/B2B_OUTREACH_KIT.md` (3 honest ICP cold-email sequences, LinkedIn DMs, 60s YC demo script) and `docs/SAFE_OSS_PR_PROTOCOL.md` (strict pre-submission checklist).
- Merged both branches with zero conflicts (`cd87873`, `f029188`), recorded private learning in `~/3harness-learnings/private/`, and pruned completed clones. Total Phase 1 tokens offloaded from `main`: **816,045** across `agy-a`/`agy-b`/`agy-d` (`verify_rate: 1.0`).
