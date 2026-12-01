# Cordis Release Notes — v0.4.1 (2026-12-01)

`cordis-verify` 0.4.1 is a correctness and packaging release. No API changes.

## Fixed

- **`cordis demo` works from PyPI again.** The published 0.4.0 wheel excluded `experiments/`, so `cordis demo` exited `1` with `requires 'experiments/demo_fixtures.py'`. The six demo fixtures now ship as `cordis/demo_fixtures.py`, and `_import_experiment` falls back to the bundled copy when `experiments/` is absent. Verified by building the wheel, installing it into a clean venv, and running `cordis demo` outside the source tree (exit `0`).
- **Forge guard CI false negative.** `audit_forge_guard` treated the ambient `GITHUB_ACTOR` (the human who pushed) as an independent reviewer, so `SINGLE_TOKEN_AUTO_MERGE` was suppressed only in GitHub Actions. It now requires an explicit human reviewer with `APPROVED` state. Added `tests/test_forge_guard_ci_env.py`.
- **Portable fail-closed test.** The unreadable `.git/config` simulation now resolves symlinks and normalizes path case, so it passes on macOS and Windows runners instead of only Linux.
- **Mobile hero poster occlusion.** In `@media (max-width: 600px)`, `.gate-pin` previously switched to `position: static`, causing all four `.gate-pin::before` (`position: absolute; inset: 0`) backdrops to anchor to `.stage-viewport` and paint over `#hero-poster`. Keeping `.gate-pin` `position: relative` with `left: auto; top: auto; isolation: isolate` fixes the 390 px render.

## Verified

- `python -m unittest discover -s tests -q` -> `Ran 440 tests ... OK` (Python 3.13.4).
- `node --test web/app.test.js` -> 28 passed.
- Clean-venv wheel install -> `cordis demo --output-html ...` exit `0`.

## Known limits

- `cordis benchmark` still requires a source checkout because `experiments/` is intentionally not shipped.
- Three GitHub Actions matrix cells (Python 3.10 only) still hit two pre-existing, runner-specific test failures that do not reproduce locally on Python 3.10.22. They are tracked separately.

## Upstream

- First upstream test-gap PR: [`theskumar/python-dotenv#763`](https://github.com/theskumar/python-dotenv/pull/763) (test-only; `Detected with cordis-verify`). No other upstream PRs are open.
