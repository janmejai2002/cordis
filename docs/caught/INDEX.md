# Cordis Wild-Catch Index (v0.4.0)

This index lists every upstream repository Cordis actually ran against for the v0.4.0 proof pass, and the honest outcome for each. It is deliberately small: only results that were reproduced on a real clone are listed.

## Method

For each repository:

1. Clone the upstream repo at a pinned commit and run `cordis check-policy`.
2. Run the repository's **full** test suite as a clean baseline.
3. Run `cordis probe` on a small pure-Python function.
4. Apply each surviving mutant to the source and run the **entire** suite again.
5. Keep the result only if the whole suite still passes with the mutant applied. A mutant killed by the full suite is discarded (the `litellm#49796` rule).

Every entry below was also independently re-run by the orchestrator on a separate clone. Reproduction commands live inside each linked document.

## Results

| Repository | Commit | Function | Outcome | Document |
| :--- | :--- | :--- | :--- | :--- |
| `theskumar/python-dotenv` | `4fbc6ff` | `Literal.__eq__` | **Behavioural test gap.** 3 probe survivors; the `float('nan')` and `return None` mutants survive `239 passed, 50 skipped`. | [python-dotenv.md](python-dotenv.md) |
| `simonw/sqlite-utils` | `cd69c76` | `hash_record` | **Behavioural test gap.** 1 survivor; `sort_keys=True -> False` makes hashes depend on dict insertion order and survives `1628 passed, 18 skipped`. `hash_record` feeds `hash_id`. | [sqlite-utils.md](sqlite-utils.md) |
| `simonw/llm` | `46f0461` | `Template.interpolate` | **Behavioural test gap.** 1 survivor; `return text -> None` changes `interpolate("")` from `""` to `None` and survives `1562 passed, 3 skipped, 6 xfailed, 27 xpassed`. | [llm.md](llm.md) |
| `pypa/packaging` | `38b0962` | `_fast_match` | **Equivalent mutant.** 1 survivor, but `None` falls back to `matches_bounds_only` with identical results. Performance-path only; not a behavioural gap and not a PR candidate. | [packaging.md](packaging.md) |
| `tox-dev/platformdirs` | current HEAD | - | **No catch.** The unmodified baseline suite fails 27 Windows registry tests on this host, so no valid full-suite comparison is possible. | none |
| `pydantic/pydantic-settings` | `9606359` | - | **No catch.** The unmodified baseline fails 12 symlink tests (`WinError 1314`: symlink privilege not held); the probed function did not execute. | none |
| `pydantic/pydantic-ai` | `bda9ec6` | - | **No catch.** `check-policy` returned `ISSUE_REQUIRED`, and the baseline suite cannot pass on this Windows host (`2 failed, 8 errors`, xdist worker crash). | none |

**Totals:** 7 repositories run. 3 verified behavioural test gaps, 1 equivalent mutant, 3 negative results.

## What these are not

- These are **not** claims of active upstream bugs. Every survivor is a synthetic AST mutant injected by `cordis probe`.
- These are **not** merged pull requests. The three behavioural gaps have draft, test-only PR candidates under [docs/pr-candidates/](../pr-candidates/), and none has been pushed or submitted.
- Scope is one commit per repository on Windows 11, Python 3.13.4. The linked documents record the exact environment preconditions (for example, `%TEMP%` must not sit under a directory containing a `.env`, or the host must allow symlinks).
