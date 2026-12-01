# Changelog

All notable changes to Cordis (`cordis-verify`) are documented here.

## [0.4.1] — 2026-12-01

### Fixed

- **`cordis demo` from PyPI:** the six demo fixtures now ship as `cordis/demo_fixtures.py`, and
  `_import_experiment` falls back to the bundled copy when `experiments/` is absent. The 0.4.0
  wheel excluded `experiments/`, so `cordis demo` exited `1`.
- **Forge guard in CI:** ambient `GITHUB_ACTOR` is no longer treated as an independent reviewer,
  so `SINGLE_TOKEN_AUTO_MERGE` is reported correctly inside GitHub Actions. Added
  `tests/test_forge_guard_ci_env.py`.
- **Portable fail-closed test:** the unreadable `.git/config` simulation resolves symlinks and
  normalizes path case, so it passes on macOS and Windows.
- **Mobile site:** the poster-only hero canvas is hidden, mobile `.gate-pin` stays `position: relative`
  so `.gate-pin::before` backdrops no longer cover `#hero-poster`, and wide comparison tables get a visible swipe hint.

### Tests

- `python -m unittest discover -s tests -q` -> `Ran 440 tests ... OK`.

## [0.4.0] — 2026-11-30

### Security & correctness: fail-closed hardening

The entire verification pipeline was audited (see `docs/audits/GATE_FAIL_OPEN_AUDIT.md`)
and every fail-open path was closed. A gate that cannot produce a verdict now prints
`SKIPPED` loudly and never silently claims a green `PASS`.

- **Gate 2 (mutation engine)** no longer reports a 100% mutation kill rate on `ImportError`,
  coverage-probe failure, missing source, or missing fixtures — it fails closed.
- **`verify-git`** reports `SKIPPED` (not `PASS`) on no-code diffs and returns non-zero when
  a gate errors (syntax error, Gate 3A exception) instead of silently passing.
- **Side-effectful functions** (`subprocess`, file I/O, CLI entrypoints) are refused during
  in-memory mutation testing (loud `SKIPPED`) instead of executing the mutant and spawning
  garbage subprocesses.
- **Stop-hook** fails closed on unexpected git-diff exceptions and marks the attestation
  `SKIPPED` on deleted test files / skipped gates.
- **Gate 0A/0C + skill audit** fail closed on unknown git actors, missing/unreadable policy
  repos, and unreadable skill manifests.
- **Gate 1 + polyglot** flag unparsable Python (unknown risk), deleted Go/Rust assertions,
  and emptied TS/JS test files.
- **Gate 3A/3B** fail closed on unloadable function pairs and indistinguishable exceptions.
- **Config** reports a loud error and `parse_error` on unparsable `cordis.toml`, plus
  `validation_errors` for unknown keys and wrong-typed values.
- **Firewall** blocks undecodable `-EncodedCommand` and indirect `base64` `exec`.

### Truth audit

- `docs/BENCHMARKS.md` rewritten to be fully reproducible; fabricated corpus statistics
  (281,948 functions, 18,350 files, 0% false positives, "10 patches 100% kill") retracted.
- `docs/CLAIMS.md` added: every public claim mapped to a reproduction command.
- `docs/audits/UPSTREAM_PR_STATUS.md` added: `anthropics/anthropic-sdk-python#2053` is open/unmerged,
  `567-labs/instructor#2878` was closed-unmerged and consolidated into merged `#2912`.

### Release readiness

- CI test matrix expanded to Python 3.10–3.13 × {ubuntu, windows, macos}.
- `README.md`, `CONTRIBUTING.md`, `SECURITY.md` rewritten; `docs/INDEX.md` added.
- `cordis.toml` schema validation added.
- `scripts/generate_benchmark_report.py` + `docs/benchmark/BENCHMARK_REPORT.md` (generated from
  real `python -m cordis.cli benchmark` output).
- `docs/PILOT_OFFER.md`, `docs/DEMO_SCRIPT.md`, `docs/HOSTED_APP_DECISION.md`,
  `docs/LANGUAGE_SUPPORT.md` added.

## [0.3.0] — 2026-11-07

- Core engine: Gate 1 test-tampering audit, Gate 2 AST mutation, Gate 3A differential fuzzing.
- Zero runtime dependencies; `verify-git`, `probe`, `demo`, `init`, `hooks`, `check-policy` CLI.
- GitHub Actions integration (`action.yml`) with annotations + SARIF 2.1.0.

## [0.2.2] — earlier

- Prior PyPI release (superseded).
