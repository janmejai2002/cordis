# Contributing to Cordis

Thank you for contributing to Cordis (`cordis-verify`). Cordis is an adversarial verification engine for pull requests and AI-authored code, and every contribution is held to the same verification gates.

## Design Principles & Scope

1. **Zero Runtime Dependencies**: `pyproject.toml` declares `dependencies = []`. Core engine modules under `cordis/` must run on the Python 3.10+ standard library without adding third-party runtime packages (`cordis/config.py` uses stdlib `tomllib` on Python 3.11+ with an optional `tomli` fallback and built-in minimal TOML parser for Python 3.10).
2. **Honest Language Scope**:
   - **Python (Production)**: Gate 1 AST anti-tamper & MAR (`cordis/ast_gate.py`), Gate 2 diff-scoped AST mutation (`cordis/mutator.py`), and Gate 3A differential fuzzing (`cordis/fuzzer.py`) are production-ready.
   - **TypeScript / JavaScript / Go / Rust (Experimental Lexical)**: `cordis/ts_gate.py` and `cordis/polyglot_gate.py` are experimental lexical/regex scanners, not full AST parsers. Gate 2 mutation in `verify-git` is Python-only. Do not misrepresent experimental lexical checks as full AST verification.
3. **Fail Closed, Never Fail Open**: Gates must never silently return `PASS` or exit `0` when an input cannot be parsed, a test suite is missing, or a sub-check is skipped.
4. **AI-Authored & AI-Assisted PRs**: Pull requests authored or assisted by coding agents are held to the exact same human review standards, unit tests, and Cordis self-checks below. No unverified claims, weakened assertions, or bypassed hooks.

## Development Setup

```powershell
git clone https://github.com/janmejai2002/cordis.git
cd cordis

# Optional editable install with dev test tools (or run directly with python -m)
uv pip install -e ".[dev]"
```

## Required Pre-Submit Self-Checks

Before opening or updating any pull request (human-authored or AI-assisted), run **both** the Cordis self-check on your diff and the full engine test suite:

```powershell
# 1. Run Cordis against your changes (adjust --base-ref if comparing against main)
python -m cordis.cli verify-git --base-ref HEAD~1

# 2. Run the full unit test suite (all tests must pass)
python -m unittest discover -s tests -q
```

If you also want to verify the 5-archetype benchmark fixtures or CLI demo:

```powershell
python -m cordis.cli benchmark
python -m cordis.cli demo
```

## Testing Guidelines

- Every code change must leave `python -m unittest discover -s tests -q` passing with zero failures or skipped assertions.
- When adding a new Gate 1 check (`cordis/ast_gate.py`, `cordis/ts_gate.py`, `cordis/polyglot_gate.py`) or Gate 2 mutation operator (`cordis/mutator.py`), include both:
  - An adversarial test case proving the counterfeit pattern or mutant is caught.
  - A regression test confirming legitimate maintainer code is not flagged as a false positive.
- If your PR cites any benchmark count, test count, or claim, ensure it matches [docs/CLAIMS.md](docs/CLAIMS.md) or includes the exact reproduction command.

## Submitting a Pull Request

1. Create a focused branch for your change.
2. Run `python -m cordis.cli verify-git --base-ref HEAD~1` and `python -m unittest discover -s tests -q`.
3. Commit with clear, accurate messages (do not commit generated report files like `cordis_report.html` unless requested).
4. Open a pull request. CI (`.github/workflows/cordis.yml`) runs the unit test matrix and `cordis.cli verify-git` automatically.
