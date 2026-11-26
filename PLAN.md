# Cordis — Master Execution Plan (`PLAN.md`)

## Phase 1: Truthful, Rock-Solid Core Engine (Foundation Reset)
- [x] Full critical audit of codebase, git history, GitHub/PyPI footprint, and upstream PR feedback
- [x] Establish `AGENTS.md`, `PLAN.md`, and `PROGRESS.md` for zero-hallucination continuity
- [x] Fix Python 3.10–3.13 AST anchor hash determinism in `cordis/ast_gate.py` (`ast.unparse` instead of version-unstable `ast.dump`) and fix failing `test_compute_node_hash_and_index_ast_anchors`
- [x] Fix `verify-git` truthfulness & reporting in `cordis/cli.py` and `cordis/html_report.py` (removed hardcoded Gate 3B/revert fakes, aggregated multi-file reports, surfaced Gate 3A skip reasons, prevented recursive self-fuzzing)
- [x] Fix shell command injection (`eval "$CMD"`) in `action.yml` and add push + Python 3.11/3.12/3.13 matrix CI in `.github/workflows/cordis.yml`
- [x] Add `cordis.toml` project config loader (`cordis/config.py`) and bounded repo-scoped Gate 2 (`run_repo_mutation_gate` with `-x` fail-fast & stem-matched tests)
- [x] Build 1-command local developer guard (`cordis init` in `cordis/init_cmd.py` + idempotent hooks in `cordis/hooks.py`)
- [x] Rewrite `README.md` and `HANDOVER.md` without vanity metrics or version drift
- [x] Run full test suite on both Python 3.12 (`uv run pytest -q`: 369 passed) and Python 3.13 (`python -m unittest`: 369 passed), plus live CLI verification

## Phase 2: Repo Hygiene & Honest Release (`v0.3.0`)
- [ ] Integrate user's updated product/strategy document and NotebookLM research notes (once provided) ← next
- [ ] Decide fate of pre-existing uncommitted polyglot study / PR blueprint files with user (archive to `experiments/` vs drop)
- [ ] Separate one-off research scripts (`polyglot_study.py`, `ai_repo_audit.py`, `real_repo_benchmark.py`, `wild_audit.py`, `model_eval.py`) out of core runtime package
- [ ] Push verified `main`, tag `v0.3.0`, and publish to GitHub Releases & PyPI (`cordis-verify`)

## Phase 3: Commercial Product Wedge (GitHub App + Monetization)
- [ ] Build hosted GitHub App (isolated ephemeral sandbox execution, inline PR Check Run annotations, Stripe billing for private repos)
- [ ] Add optional Tree-sitter backend for real TypeScript/Go/Rust AST parsing
