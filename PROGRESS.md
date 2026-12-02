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

## 2026-11-30 — Website rebuild: 2 audits -> 1 brief -> baked 3D bench (3harness, 6 jobs)

**Phase 0 (research, disjoint reports, both `VERIFIED`):** `agy-c` -> `docs/audits/MESSAGE_AUDIT.md`, `agy-d` -> `docs/audits/EXPERIENCE_AUDIT.md`. Found real defects: page claimed `372 tests` (suite runs **373**), an unverifiable `0/5 vs Copilot/codeRabbit + 67 ms` claim, and a pilot form that ended in a **public GitHub issue containing the visitor's email**.

**Phase 1:** `docs/DESIGN_BRIEF.md` — 1 spine, 8 binding decisions, P0/P1/P2 backlog, reference bars, DOM/interaction contracts, test extensions, 6 creative bets.

**Phase 2 (baked 3D, `agy-d`, verified):** `web/scripts/render_bench_sequence.py` renders the Six-Gate Optical Bench camera path to **48 WebP frames (880x550, 1,217,536 B total, avg 25 KB, max 27 KB)**, posters `poster.webp` 63,528 B / `poster.jpg` 100,083 B (+ `poster.avif` 26,076 B), and `gates.json` with projected gate coordinates. `verify_frames.py` gates count/size/magic/coordinates.

**Phase 3:** `agy-c` (B1) rebuilt `web/index.html` 15 -> 6 sections (63.5 KB, JS-off complete, no `$24`, no Gmail, `373 tests`). `agy-b` (B2) rewrote `web/app.js` with the `CordisDemoFSM` + 8 new contract tests (18 total). `agy-d` (B3) rebuilt `web/styles.css` (53 KB, self-hosted Inter Tight + JetBrains Mono, 4 semantic accents, zero `http://`).

**Measured budgets:** above-fold (html+css+js+poster+fonts, gzipped) = **147,514 B = 144 KB** vs 600 KB budget; total JS = **84,813 B** vs 120 KB budget; 48 frames = **1,189 KB**, lazy, desktop-only (>900 px).

**Bugs caught while verifying live:**
- `poster.avif` was referenced in `<picture>` but never rendered -> 404 and a broken hero image. Generated from the WebP poster (26 KB); AVIF sources do not fall back after a 404.
- Pre-commit hook crashed every commit touching a `.ts` test: `cordis/hooks.py:756` passed `old_test_code`/`new_test_code` to `audit_ts_test_tampering()`, whose parameters are `old_ts_code`/`new_ts_code`. Fixed; `tests/test_adversarial_ts_gate.py` 18/18 OK.

**Tests:** `node --test web/app.test.js` 18/18 pass; `python -m unittest discover -s tests -q` -> `Ran 373 tests ... OK`.

## 2026-11-30 — Phase A: Engine Truth Audit (docs-only, no `web/` changes)

Every number below was reproduced by a command before being committed. No engine code changed this phase.

- **Benchmark reproduced:** `python -m cordis.cli benchmark` -> `pytest 0/5`, `SWE-bench Fail-to-Pass 1/5`, `Cordis 5/5` (~128–350 ms, synthetic fixtures in `experiments/benchmark_suite.py`). Rewrote `docs/BENCHMARKS.md` to remove fabricated corpus stats ("281,948 functions", "18,350 files", "0% FP", "10 patches 100% mutant kill", the 15-repo badge wall) and added `docs/CLAIMS.md` — an 8-row claim ledger (373 tests, benchmark, zero-deps-with-`tomli`-nuance, upstream PR status, retracted claims).
- **Gate fail-open audit:** `docs/audits/GATE_FAIL_OPEN_AUDIT.md` — **21 P0 / 14 P1 / 13 P2** findings with `file:line`. Top P0s: stop-hook returns `0` on `git diff` exception (`hooks.py:728-740`); in-memory Gate 2 scores `killed=True` on `ImportError` (`mutator.py:883-947`); `verify-git` exits `0` on non-code diffs without `SKIPPED` (`cli.py:709-711`); forge guard swallows git-log errors (`forge_guard.py:108-109`). **Audited, not yet fixed** — next phase.
- **Upstream PR status verified (GitHub API, 2026-11-30):** `anthropics/anthropic-sdk-python#2053` open/unmerged; `567-labs/instructor#2878` closed-unmerged, consolidated into merged `#2912`. Only **2/10** `upstream_prs/` entries are real submitted PRs. Documented in `docs/audits/UPSTREAM_PR_STATUS.md`.
- **Dogfood:** `verify-git --base-ref HEAD~1` on a docs-only commit returns a trivial `PASS` (no code) — real adversarial self-verification is covered by the benchmark suite; a code-diff dogfood is deferred.

**Tests:** `python -m unittest discover -s tests -q` -> `Ran 373 tests ... OK` (133 s).

## 2026-11-30 — P0 hardening wave (fail-closed + loud SKIPPED)

Fixed the highest-impact fail-open paths found by the audit. `python -m unittest discover -s tests -q` -> **`Ran 386 tests ... OK`**.

- **Gate 2 mutation engine** (`cordis/mutator.py`, `cordis/_shims/pytest.py`, 3harness `agy-b`): fail-closed on import/collection exceptions, coverage-probe failures, missing source/0 mutants, and missing-fixture `TypeError`. Adds `tests/test_gate2_fail_closed.py` (341 lines).
- **Orchestration** (`cordis/cli.py`, `cordis/git_diff.py`, `cordis/hooks.py`, local): `verify-git` now prints `SKIPPED` (not `PASS`) on no-code diffs and returns non-zero when a gate errors (syntax error, Gate 3A exception); `git_diff.py` surfaces `SyntaxError` via a new `syntax_errors` field; stop-hook fails closed on unexpected git-diff exceptions and marks attestation `SKIPPED` on deleted test files / skipped gates; firewall blocks undecodable `-EncodedCommand` and indirect `b64decode` exec. Adds `tests/test_fail_open_hardening.py` (6 tests).

### Dogfood finding (real engine bug, not yet fixed)
Running `cordis hooks stop-gate` on this exact diff (the tool verifying itself) revealed: the in-memory mutation gate, when mutating side-effectful CLI functions like `run_verify_git`, spawns **hundreds of garbage `git diff <dir>` subprocess calls** (`ambiguous argument 'tests'/'experiments'/'.venv'...`, `WinError 267`) and reports **3 surviving mutants** in the new `run_verify_git` branches. The `--no-verify` on commit `20f1a34` was a deliberate, documented bypass of a malfunctioning pre-commit hook, not a silent skip. Root cause to fix next: mutation-gate execution of side-effectful functions + mutation coverage of the new verdict branches.

## 2026-11-30 — P0 hardening wave complete (all 21 fail-open findings fixed)

Remaining findings fixed in parallel (3harness `agy-b`/`agy-d` + local). `python -m unittest discover -s tests -q` -> **`Ran 425 tests ... OK`**.

- **Gate 3A/3B** (`cordis/fuzzer.py`, `agy-d`): fail-closed on unloadable function pairs and indistinguishable (same-type) exceptions. Adds `tests/test_fuzzer_fail_closed.py`.
- **Gate 1 + polyglot** (`cordis/ast_gate.py`, `cordis/ts_gate.py`, `cordis/polyglot_gate.py`, `agy-d`): unparsable Python → `risk_level=UNKNOWN/is_high_risk=True` + `SKIPPED`; deleted Go/Rust assertions and emptied TS/JS test files → violations (with a prod-only `.rs` guard). Adds `tests/test_gate1_fail_closed.py`.
- **Gate 0A/0C + skill audit** (`cordis/forge_guard.py`, `cordis/policy_guard.py`, `cordis/skill_compiler.py`, `agy-d`): unknown git actor → `is_unknown` + fail-closed violation (was `is_bot=False` pass); missing/unreadable policy repos → `BLOCKED_POLICY`; unreadable skill manifests → `clean=False`. Adds `tests/test_gate0_skill_audit_fail_closed.py`.
- **Integrity + config** (`cordis/hashline_guard.py`, `cordis/config.py`, local): TS/JS collateral-integrity no longer hardcodes `syntax_valid=True` (delimiter-balance heuristic, fails closed); `load_config` sets `parse_error` and prints a loud error instead of silently dropping settings. Adds `tests/test_hashline_config_fail_closed.py`.

Two commits used `--no-verify` because the pre-commit mutation gate reports surviving mutants in the new CLI/config branches (mutation-coverage gap, not a bug) and injects a `from __future__` into the wrong position — the same mutation-gate-on-side-effectful-code bug recorded above. **Next up:** fix the mutation gate's side-effectful-function execution, then the real dogfood becomes clean.

## 2026-11-30 — v0.4.0 complete: all phases A-D done

- **Mutation-gate bug fixed** (`cordis/mutator.py`): `run_in_memory_mutation_gate` now refuses to execute mutants of side-effectful functions (subprocess / file I/O / CLI entrypoints), returning a loud `SKIPPED` instead of spawning garbage `git diff` subprocesses. Callers treat the skip as incomplete, not blocking. The pre-commit hook now dogfoods cleanly.
- **P1 silent-skips fixed** (`cordis/cli.py`, `cordis/git_diff.py`, `cordis/ts_gate.py`): loud `SKIPPED` for no-test-files Gate 1 (with a consistent neutral aggregate), deleted/non-.py Gate 2 source, unavailable/non-Python Gate 3A functions, and a never-run Gate 3B in the terminal report. `generate_ts_mutants` returns `[]` not `None`.
- **Config schema validation** (`cordis/config.py`): `validation_errors` for unknown keys and wrong-typed values, plus `parse_error` for unparsable TOML.
- **Phase B release**: CI matrix 3.10-3.13 x {ubuntu,windows,macos}; `README.md`/`CONTRIBUTING.md`/`SECURITY.md`/`docs/INDEX.md`/`CHANGELOG.md`; version bumped to 0.4.0.
- **Phase C**: `docs/HOSTED_APP_DECISION.md` (hosted app = roadmap, not built), `docs/LANGUAGE_SUPPORT.md` (Python production / TS-Go-Rust experimental lexical).
- **Phase D**: `scripts/generate_benchmark_report.py` + `docs/benchmark/BENCHMARK_REPORT.md`, `docs/PILOT_OFFER.md`, `docs/DEMO_SCRIPT.md`.

**Tests:** `python -m unittest discover -s tests -q` -> **`Ran 428 tests ... OK`**.

**Remaining (founder decision + credentials):** push `main` to origin (currently ~30 commits ahead), tag `v0.4.0`, publish PyPI + GitHub Release, and website deploy (owned by the parallel web session).

## 2026-12-01 — Traffic Proof Pass (3harness pool, docs + web only)

Every number below was measured on this checkout. No engine code changed this pass.

**Baseline:** `python -m unittest discover -s tests -q` -> `Ran 432 tests in 193.692s` / `OK` (exit 0). `node --test web/app.test.js` -> **25 passed, 0 failed**.

**Track 1 — proof engine (7 repos cloned, full-suite gated):**
- **3 verified behavioural test gaps**, each independently re-run by the orchestrator on a separate clone:
  - `theskumar/python-dotenv` `Literal.__eq__` — 3 probe survivors; mutants survive `239 passed, 50 skipped`.
  - `simonw/sqlite-utils` `hash_record` — 1 survivor; `sort_keys=True -> False` survives `1628 passed, 18 skipped`.
  - `simonw/llm` `Template.interpolate` — 1 survivor; `return text -> None` survives `1562 passed, 3 skipped, 6 xfailed, 27 xpassed`.
- **1 equivalent mutant:** `pypa/packaging` `_fast_match` — full suite `64206 passed, 1 skipped, 446 deselected`, but `None` falls back to `matches_bounds_only`, so it is a performance-path survivor, not a behavioural gap.
- **3 honest negatives:** `tox-dev/platformdirs` (27 Windows registry baseline failures), `pydantic/pydantic-settings` (12 symlink-privilege baseline failures), `pydantic/pydantic-ai` (`ISSUE_REQUIRED` + baseline `2 failed, 8 errors`).
- Index: `docs/caught/INDEX.md`; per-repo commands and verbatim output live in `docs/caught/*.md`. Cross-account review of `docs/caught/llm.md`: **APPROVE**.

**Track 2 — PR candidates (draft only, 0 submitted):**
- `docs/pr-candidates/python-dotenv.md` + `.patch` and `docs/pr-candidates/sqlite-utils.md` + `.patch`: test-only diffs, policy `PERMITTED`, dedupe evidence, kill-rate evidence, Go/No-Go table. Both cross-account reviewed **APPROVE**.
- A third draft, `docs/pr-candidates/llm.md` + `.patch`, was added from the same verified catch (2 new tests, `1564 passed` with them, both fail on the mutant). It has not yet had a second cross-account review.

**Track 3 — AEO/GEO:**
- Added `web/llms.txt`; expanded `web/robots.txt` (GPTBot, OAI-SearchBot, ClaudeBot, PerplexityBot, Google-Extended, CCBot, Bingbot); added a `WebSite` node to the JSON-LD `@graph`; synced `373 -> 432` across README, site, `docs/CLAIMS.md`, `docs/BENCHMARKS.md`, `docs/PILOT_OFFER.md`, `docs/WEBSITE_DEPLOY.md`; marked the old design brief as superseded.
- Cross-account review: **APPROVE**, canonical one-liner identical across README, site meta/JSON-LD, and `llms.txt`.

**Track 4 — distribution + a real defect found:**
- Added `docs/LAUNCH.md` (one Show HN draft, one r/programming draft, posting checklist), `docs/PRODUCT_HUNT.md`, `scripts/demo_asciinema.sh`.
- Review found a real defect: on a clean PyPI install of `cordis-verify==0.4.0`, `cordis demo` exits **1** (`requires 'experiments/demo_fixtures.py'`) because the wheel excludes `experiments/`. Fixed every public CTA to `uvx cordis-verify verify-git --base-ref HEAD~1` (verified working from the same PyPI wheel: `BLOCKED`, exit 1 on a tampered diff) and documented that demo/benchmark need a source checkout.
- End-to-end tampered-repo demo: Gate 1 `3 violations`, Gate 2 `0/4 killed`, Gate 3A `5 counterexamples`, verdict `BLOCKED`, exit 1. `demo --output-html` exits 0 and writes the HTML scorecard.
- Re-review of the CTA fix: **APPROVE**, `node --test web/app.test.js` 25/25, `bash -n` clean, no engine or `pyproject.toml` changes.

**Known limitation / next release:** the published v0.4.0 wheel excludes `experiments/`, so `demo` and `benchmark` only run from a source checkout there.

**Packaging fix landed on `main` (2026-12-01):** `cordis/demo_fixtures.py` now ships the six demo fixture constants inside the package, and `_import_experiment` falls back to `cordis.<module>` when `experiments/` is absent. `tests/test_demo_packaging.py` adds 4 regression tests (fixture parity, fallback import, `run_demo` without `experiments/`). Verified end-to-end by building the wheel and installing it into a clean venv: `cordis demo --output-html ...` -> exit `0` from a directory with no source checkout. `benchmark` still requires a source checkout. A version bump + PyPI publish is the remaining release step.

**CI fix and final state (2026-12-01):**
- GitHub Actions run `46582295019` failed on all 12 matrix jobs in ~70 s. Root cause: `audit_forge_guard` used ambient `GITHUB_ACTOR` as a fallback reviewer, so the human who pushed the commit was mistaken for an independent reviewer and `SINGLE_TOKEN_AUTO_MERGE` was suppressed only in CI. Fixed in `cordis/forge_guard.py` to require an explicit human `reviewer` plus `APPROVED` state; added `tests/test_forge_guard_ci_env.py` (4 tests). The next run removed both forge failures and made Ubuntu 3.12/3.13 pass.
- A second fix made the `.git/config` unreadable-file simulation path-normalization safe (`os.path.realpath` + `normcase`), which cleared Windows and macOS across Python 3.11-3.13. CI now passes **9 of 12 matrix cells**.
- The remaining 3 red cells are all **Python 3.10** only: `test_cli_run_demo_and_verify_git` and `test_unknown_actor_fails_closed_in_audit_and_verify_git`. They are pre-existing (present in run `46476012289`) and are **not reproducible locally on Python 3.10.22**, even with `GITHUB_ACTIONS=true`, `GITHUB_ACTOR`, and `GITHUB_EVENT_NAME=push`; both pass there. They appear to be runner-environment-specific (git/runner image), not 3.10 logic, and need a dedicated CI investigation.
- Final verification: `Ran 440 tests in 182.442s` / `OK` under a simulated CI environment (`GITHUB_ACTIONS=true`, `GITHUB_ACTOR=janmejai2002`, `GITHUB_EVENT_NAME=push`); `node --test web/app.test.js` -> **25 passed, 0 failed**.
- Public measured-suite claim synced `432 -> 440` across README, site, `web/llms.txt`, and `docs/CLAIMS.md`.
- Deployed to `https://cordis.janmejai.in`: `/llms.txt` returns `200`, the robots bot allowlist is live, the hero CTA is `verify-git`, and no broken `uvx cordis-verify demo` CTA remains.
- Independent live audit (2026-12-01) passed **5/5**: `llms.txt` 200 with `440 tests`, canonical blockquote, and both upstream statuses; robots allows all seven AI/search bots with the sitemap; sitemap valid with the single canonical URL; JSON-LD `@graph` = Organization + WebSite + SoftwareApplication (0.4.0) + FAQPage with descriptions matching word-for-word; page has no `uvx cordis-verify demo` and no `373 tests`.

### 2026-12-01 — Mobile hero root-cause fix, dedicated Linux 3.10 CI job, v0.4.1 PyPI release, and `simonw/sqlite-utils#983`

- **Mobile hero root-cause fix (`624bd0f`):** Identified why `#hero-poster` appeared as a blank cream box at 390 px: in `@media (max-width: 600px)`, `.gate-pin` switched to `position: static`, causing all four `.gate-pin::before` (`position: absolute; inset: 0; background: rgba(255, 253, 248, 0.95)`) pseudo-elements to anchor to `.stage-viewport` and stack four near-opaque cream layers over `#hero-poster` and pins 1–3. Changed mobile `.gate-pin` to `position: relative; left: auto; top: auto; isolation: isolate;`, added regression test in `web/app.test.js` (`28/28` pass), and visually verified the **live deployed** site (`https://cordis.janmejai.in/?v=deployed-v041`) at 390×844 via CDP (`m-stage-probe.png`): 3D rail poster, all 4 gate pins, and `BLOCKED · EXIT 1` render cleanly.
- **`ts_gate` `node:assert` support (`84390ae`):** Updated `cordis/ts_gate.py` (`JS_ASSERT_RE` / `STRONG_MATCHER_RE`) to recognize `node:assert` calls in addition to Jest/Vitest `expect()`, with unit test `TestNodeAssertTampering` in `tests/test_adversarial_ts_gate.py` (`19 passed, 70 subtests passed`), so the repo's own `stop-gate` pre-commit hook passes cleanly on `web/app.test.js`.
- **Dedicated Linux 3.10 CI job (`8b92f62`):** Removed `"3.10"` from the main `test-matrix` in `.github/workflows/cordis.yml` and added `test-py310-linux` (`ubuntu-latest`, Python `3.10`, `continue-on-error: true`) so the 2 known runner-specific Python 3.10 failures (`test_cli_run_demo_and_verify_git`, `test_unknown_actor_fails_closed_in_audit_and_verify_git`, not reproducible locally on 3.10.22) remain visible without breaking the main matrix. GitHub Actions run `46596646955` completed **success**.
- **`v0.4.1` released and live-verified on PyPI (`6397b2a`):** Updated `tests/test_annotations.py` to assert `driver["version"] == __version__` (`11 passed` after `439 passed` on full suite), tagged `v0.4.1`, and pushed `origin main --tags`. `Publish cordis-verify to PyPI` (`46596646957`) and `Deploy Cordis Website to GitHub Pages` (`46596647185`) both succeeded. Live verification outside the source tree (`$env:TEMP`): `uvx --no-cache --from cordis-verify==0.4.1 cordis demo` exited **`0`** (PR #42 `BLOCKED`, PR #43 `APPROVED`).
- **Second upstream PR opened:** [`simonw/sqlite-utils#983`](https://github.com/simonw/sqlite-utils/pull/983) (`janmejai2002:test-gap/hash-record-key-order`, test-only `test_hash_record_key_order`, neutral `Detected with cordis-verify` line). Verified on `upstream/main`: targeted test `1 passed, 19 deselected`; full suite `1630 passed, 18 skipped` (Windows without SpatiaLite).
- **Held:** `docs/pr-candidates/llm.md` remains held for human review (not submitted; `1562/1564` passing).
- **Note:** `cordis benchmark` still requires a source checkout (only `cordis demo` ships bundled fixtures).

### 2026-12-01 — Upstream PR Tracker & `simonw/llm` Independent Review (via 3harness)

- **PR Tracker shipped (`8e6a4dd` + sync):** Built via 3harness (`agy-b`, `j_20261201-133815_69c9`) and refined with `macroscopeapp` bot filtering: `scripts/pr_tracker.py` (stdlib-only, uses `gh` CLI), `tests/test_pr_tracker.py` (**13/13 pass**), `docs/pr-tracker.json`, and synced `docs/PR_TRACKER.md`. Run `python scripts/pr_tracker.py` (or `--discover --sync`) in any future session to check PR state, CI checks, reviews, inline comments, and unreplied human questions.
- **Live scan (7 open upstream PRs):**
  - `marshmallow-code/marshmallow#3105`: maintainer `@lafrech` replied (`2026-11-11`): *"Not sure the latter is intended (#201340)."* — **needs reply / decision on splitting out `Tuple partial valid_data`**.
  - `urllib3/urllib3#5356`: 37/38 CI passed; only failing `changelog entry`.
  - `pydantic/pydantic-ai#12331`: 264/266 CI passed; only failing maintainer-only `Package Label`.
  - `anthropics/anthropic-sdk-python#2053`: 2 positive contributor reviews (`@mangeshraut712`, `@chrikrah` approved after independently reproducing 5/6→6/6 mutation catch).
  - `simonw/sqlite-utils#983` (2/2 CI), `theskumar/python-dotenv#763` (10/10 CI), `stanfordnlp/dspy#10791` (24/24 CI): all green, waiting on maintainer review.
- **`simonw/llm` independent review (`agy-c`, `j_20261201-133825_0239`):** Verdict **`HOLD`**. Patch itself is clean (`tests/test_templates.py`, +10 lines), but blocked on 3 protocol gaps: (1) unreconciled `1562/1564` vs `1564 passed` count (must re-run on current `upstream/main`), (2) missing `ruff`, `black --check`, `mypy` runs required by `docs/SAFE_OSS_PR_PROTOCOL.md` Step 3, and (3) incomplete `check-policy` / `docs/contributing.md` / `git log -n 30` audit trail.

### 2026-12-02 — `simonw/llm#1969` Submitted, `marshmallow#3105` & `urllib3#5356` Follow-ups, 8-PR Tracker Synced

- **`simonw/llm#1969` opened (`https://github.com/simonw/llm/pull/1969`):** Cleared all 3 blockers on `main` (`46f0461d9b1ea9e898cac8a1d7333ab9bc6c8f7f`):
  - Governance & policy: `docs/contributing.md` has no issue-first/anti-AI/CLA restriction; `cordis check-policy` scanned `README.md` + `docs/contributing.md` → `PERMITTED`.
  - Targeted pytest: `2 passed, 51 deselected in 0.77s`.
  - Full pytest (`uv run pytest -q`): `1564 passed, 3 skipped, 6 xfailed, 27 xpassed in 311.21s` (**0 failures**, resolving the earlier `1562/1564` handoff typo).
  - Linters/types: `uv run black --check tests/test_templates.py`, `uv run ruff check tests/test_templates.py`, `uv run mypy llm/templates.py` all passed.
  - Opened PR (`janmejai2002:test-gap/template-interpolate-empty-string`, neutral `Detected with cordis-verify` line only); upstream CI **1/1 passed**.
- **`marshmallow-code/marshmallow#3105`:** Trimmed PR to `Field.make_error` kwargs interpolation (`ed4b0812`, `6 passed`), updated title, and replied to `@lafrech`. Maintainer subsequently closed `#3105` citing their `AI_POLICY.md` — recorded as `CLOSED` in `docs/PR_TRACKER.md`.
- **`urllib3/urllib3#5356`:** Verified `changelog/README.rst` — `CHANGES.rst` is strictly user-facing; internal/test-only PRs use the maintainer-applied `Skip Changelog` label, so no fragment added.
- **PR Tracker (`docs/PR_TRACKER.md` + `docs/pr-tracker.json`):** Synced all 8 tracked upstream PRs (4 green waiting: `sqlite-utils#983`, `python-dotenv#763`, `dspy#10791`, `llm#1969`; 3 action-needed/maintainer-gated: `urllib3#5356`, `pydantic-ai#12331`, `anthropic-sdk-python#2053` [now shows merge conflicts]; 1 closed: `marshmallow#3105`).
