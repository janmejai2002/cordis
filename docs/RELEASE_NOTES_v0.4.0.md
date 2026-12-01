# Cordis v0.4.0 — Fail-Closed Adversarial Verification

**`cordis-verify` v0.4.0** — the first release after a full adversarial audit of the engine itself.

Cordis catches AI pull requests that pass CI by faking tests: hollow assertions, test tampering, mock abuse, and surviving AST mutants — deterministically, in your own CI runner, with zero LLM tokens.

## What changed

### Fail-closed hardening (the headline)
Every verification gate was audited (`docs/audits/GATE_FAIL_OPEN_AUDIT.md`: **21 P0 / 14 P1 / 13 P2** findings) and all 21 P0 fail-open paths were closed. A gate that cannot produce a verdict now prints `SKIPPED` loudly and never silently claims a green `PASS`:

- **Gate 2 (mutation)** no longer reports a 100% kill rate on `ImportError`, coverage-probe failure, missing source, or missing fixtures.
- **`verify-git`** reports `SKIPPED` (not `PASS`) on no-code diffs and returns non-zero when a gate errors.
- **Side-effectful functions** (`subprocess`, file I/O, CLI entrypoints) are refused during mutation testing instead of executing the mutant.
- **Stop-hook** fails closed on unexpected git-diff exceptions and marks attestations `SKIPPED` on deleted tests / skipped gates.
- **Gate 0A/0C + skill audit** fail closed on unknown actors, missing/unreadable policy repos, and unreadable skill manifests.
- **Gate 1 + polyglot** flag unparsable Python, deleted Go/Rust assertions, and emptied TS/JS tests.
- **Gate 3A/3B** fail closed on unloadable function pairs and indistinguishable exceptions.
- **Config** reports `parse_error` + `validation_errors` for unparsable TOML, unknown keys, and wrong types.
- **Firewall** blocks undecodable `-EncodedCommand` and indirect `base64` `exec`.

### Truth audit
- `docs/BENCHMARKS.md` rewritten to be fully reproducible — fabricated corpus statistics ("281,948 functions", "0% false positives", "10 patches 100% kill") **retracted**.
- `docs/CLAIMS.md` — every public claim mapped to a reproduction command.
- `docs/audits/UPSTREAM_PR_STATUS.md` — `#2053` open/unmerged; `#2878` closed-unmerged → consolidated into merged `#2912`.

### Release readiness
- CI matrix: Python **3.10–3.13 × {ubuntu, windows, macos}**.
- `README.md`, `CONTRIBUTING.md`, `SECURITY.md`, `docs/INDEX.md`, `CHANGELOG.md`.
- `cordis.toml` schema validation.
- `scripts/generate_benchmark_report.py` + generated `docs/benchmark/BENCHMARK_REPORT.md`.
- `docs/PILOT_OFFER.md`, `docs/DEMO_SCRIPT.md`, `docs/HOSTED_APP_DECISION.md`, `docs/LANGUAGE_SUPPORT.md`.

## Verification

```
python -m unittest discover -s tests -q   # Ran 432 tests ... OK (Python 3.13)
python -m cordis.cli benchmark            # pytest 0/5 · SWE-bench F2P 1/5 · Cordis 5/5
node --test web/app.test.js               # 23/23 pass
```

Lighthouse on the marketing site: **Accessibility 100 · Best Practices 100 · SEO 100**.

## Install

```bash
uvx cordis-verify demo        # or: uv tool install cordis-verify
pip install cordis-verify
```

> **Update (2026-12-01):** the published `0.4.0` wheel excludes `experiments/`, so `uvx cordis-verify demo` exits `1`. From PyPI, run `uvx cordis-verify verify-git --base-ref HEAD~1` (or `check-policy .`). The self-contained demo requires a source checkout on the published wheel: `python -m cordis.cli demo`.
>
> **Fixed on `main`:** the demo fixtures now ship as `cordis/demo_fixtures.py` and `_import_experiment` falls back to them. A wheel built from `main` runs `cordis demo` with exit `0`; the next release restores the one-command demo from PyPI.

**Honest scope:** Python is production (full AST mutation + fuzzing). TypeScript/Go/Rust are experimental lexical scanners. The hosted GitHub App is explicitly *not* built — the go-to-market is the MIT core + a shadow-mode pilot.
