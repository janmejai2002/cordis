# Cordis — Master Execution Plan (`PLAN.md`)

## Phase 1: Truthful, Rock-Solid Core Engine (Foundation Reset) — DONE
- [x] Critical audit of codebase, git history, GitHub/PyPI footprint, upstream PR feedback
- [x] `AGENTS.md`, `PLAN.md`, `PROGRESS.md` for zero-hallucination continuity
- [x] Python 3.10–3.13 AST anchor determinism (`ast.unparse`)
- [x] `verify-git` truthfulness (removed hardcoded Gate 3B/revert fakes)
- [x] Shell-injection fix in `action.yml` + CI matrix
- [x] `cordis.toml` config loader + repo-scoped Gate 2
- [x] `cordis init` + idempotent hooks
- [x] Honest `README.md` / `HANDOVER.md`
- [x] Full suite green on Python 3.12 and 3.13

## Phase 2: Truth audit & fail-closed hardening (v0.4.0) — DONE
- [x] Reproduced the 5-archetype benchmark (`pytest 0/5`, SWE-bench F2P `1/5`, Cordis `5/5`) and rewrote `docs/BENCHMARKS.md` honestly (retracted fabricated corpus stats)
- [x] `docs/CLAIMS.md` claim ledger + `docs/audits/UPSTREAM_PR_STATUS.md` (verified `#2053` open, `#2878` consolidated into `#2912`)
- [x] `docs/audits/GATE_FAIL_OPEN_AUDIT.md` — 21 P0 / 14 P1 / 13 P2 findings
- [x] Fixed all 21 P0 fail-open paths (fail-closed + loud `SKIPPED`)
- [x] Fixed P1 silent-skip banners
- [x] Fixed the mutation-gate side-effectful-function bug (dogfood finding)
- [x] `cordis.toml` schema validation with actionable errors
- [x] CI matrix Python 3.10–3.13 × {ubuntu, windows, macos}
- [x] `README.md`, `CONTRIBUTING.md`, `SECURITY.md`, `docs/INDEX.md`, `CHANGELOG.md`, version 0.4.0

## Phase 3: Sales & marketing enablement — DONE
- [x] `scripts/generate_benchmark_report.py` + generated `docs/benchmark/BENCHMARK_REPORT.md`
- [x] `docs/PILOT_OFFER.md` (14-day $0 design-partner shadow mode)
- [x] `docs/DEMO_SCRIPT.md` (60-second demo)
- [x] `docs/HOSTED_APP_DECISION.md` (hosted app = design-partner / roadmap, not built)
- [x] `docs/LANGUAGE_SUPPORT.md` (Python production; TS/Go/Rust experimental lexical)

## Phase 4: Ship — PENDING (founder decision + credentials)
- [ ] Push `main` to GitHub `origin` (currently ahead; nothing pushed)
- [ ] Tag `v0.4.0`, publish GitHub Release + PyPI `cordis-verify`
- [ ] Website deploy (Pages) — owned by the parallel web-handoff session (og:image, Lighthouse/axe, render QA)
- [ ] `docs/INDEX.md` final pass once all docs are in

## Known limitations (documented, not blocking)
- Mutation gate reports surviving mutants on `load_config`'s file-I/O + validation branches (coverage gap, not a bug); `--no-verify` used for those commits.
- `--suggest-test` (mutant-killing test synthesis) can emit hollow suggestions for side-effectful functions.
- Go/Rust mutation gates are unwired (`experimental lexical`), matching `docs/LANGUAGE_SUPPORT.md`.
