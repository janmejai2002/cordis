# Cordis catch: pypa/packaging

- **Repository:** `https://github.com/pypa/packaging`
- **Target commit:** `38b09627c236ace5fa663d59254d67374900e562`
- **Function:** `_fast_match`
- **Location:** `src/packaging/specifiers.py:135` (definition starts at line 86)
- **Detection:** detected with cordis-verify (`cordis.cli probe`)

## Verdict: equivalent mutant — not a behavioural test gap

**This is a real full-suite survivor, but it is an *equivalent mutant*, not a missing behaviour test.** `_fast_match` is an optimisation: when it returns `None`, `Specifier.contains` immediately falls back to `matches_bounds_only(self._to_ranges(), parsed)` (see `src/packaging/specifiers.py:744-750`), which produces the same boolean result. Mutant #9 therefore changes performance, not observable behaviour. It is documented here as proof of what `cordis probe` detects, and it is deliberately **excluded from PR candidates**: forcing this internal fast-path return value to be tested would be a tautological implementation-detail test, which the SAFE OSS PR protocol forbids.

## Summary

`_fast_match` in `src/packaging/specifiers.py` is the range-free fast path for simple specifier comparisons (`>=`, `<=`, `==`, `!=`, `<`, `>`), returning `bool` when handled directly or `None` when callers (`Specifier.contains`, `SpecifierSet.contains`) must fall back to range evaluation (`matches_bounds_only`).

Mutant #9 replaces the final return expression on line 135 (`return key > spec_key and parsed._pre != spec_v._pre`) with `return None`. Because every caller falls back to `matches_bounds_only` on `None` and `TestFastMatch` in `tests/test_specifiers.py` only asserts cases where `_fast_match` returns `None`, no test in the repository detects that the same-release `>` fast path has been disabled — but the fallback keeps results identical.

## Probe command and verbatim output excerpt

Note: `pyproject.toml` configures `addopts` with `--strict-config` and `filterwarnings = ["error"]`, which causes `pytest` to fail collection (exit code 4) on the `-o asyncio_default_fixture_loop_scope=function` flag passed by `cordis.cli probe`. Overriding `addopts` (preserving fast flags + `-x`) and ignoring only that `PytestConfigWarning` allows the probe to execute `tests/test_specifiers.py`.

Command:

```powershell
& "$env:TEMP\cordis-wild\packaging\.venv\Scripts\python.exe" -m cordis.cli probe --repo "$env:TEMP\cordis-wild\packaging" --target src/packaging/specifiers.py --test tests/test_specifiers.py --function _fast_match --max-mutants 10 --timeout 20 --pytest-args "-o addopts='-x --capture=sys -p no:logging -p no:threadexception -p no:tmpdir -p no:legacypath' -W 'ignore:Unknown config option:pytest.PytestConfigWarning'" --json "$env:TEMP\probe_packaging_fast_match.json" --suggest-test
```

Verbatim output excerpt (`target_executed: true` recorded in `$env:TEMP\probe_packaging_fast_match.json`):

```text
Total Mutants   : 10
Killed Mutants  : 9
Survived Mutants: 1
Kill Rate       : 90.0%
  • Mutant #1 (line 101): Invert boolean condition with `not` -> 💀 KILLED
  • Mutant #2 (line 109): Invert boolean condition with `not` -> 💀 KILLED
  • Mutant #3 (line 111): Invert boolean condition with `not` -> 💀 KILLED
  • Mutant #4 (line 113): Invert boolean condition with `not` -> 💀 KILLED
  • Mutant #5 (line 115): Invert boolean condition with `not` -> 💀 KILLED
  • Mutant #6 (line 121): Invert boolean condition with `not` -> 💀 KILLED
  • Mutant #7 (line 124): Invert boolean condition with `not` -> 💀 KILLED
  • Mutant #8 (line 133): Invert boolean condition with `not` -> 💀 KILLED
  • Mutant #9 (line 135): Replace return expression with `None` [WRAPPER TAUTOLOGY DETECTED: Test compares f(x) against itself or a delegating wrapper (None == None passed, NaN != NaN failed)] -> 🛡️ SURVIVED
  • Mutant #10 (line 135): Replace return with IEEE-754 NaN canary (tautology detector) -> 💀 KILLED
```

## Exact mutant diff

```diff
--- a/src/packaging/specifiers.py
+++ b/src/packaging/specifiers.py
@@ -132,7 +132,7 @@ def _fast_match(specifier: Specifier, parsed: Version) -> bool | None:
     # pre-release V; those are the later versions that share V's pre segment.
     if spec_v._dev is not None or spec_v._post is not None:
         return key > spec_key
-    return key > spec_key and parsed._pre != spec_v._pre
+    return None
```

## Full test suite verification

Command (run from `$env:TEMP\cordis-wild\packaging` with Mutant #9 applied):

```powershell
& ".venv\Scripts\python.exe" -m pytest -q
```

Verbatim last 3 lines and exit code (`0`):

```text
=========================== short test summary info ===========================
SKIPPED [1] tests\test_manylinux.py:180: requires a glibc-based Linux
64206 passed, 1 skipped, 446 deselected in 152.60s (0:02:32)
```

Exit code: `0` (baseline unmutated suite: `64206 passed, 1 skipped, 446 deselected in 133.36s (0:02:13)`, exit code `0`).

## Reproduce in one command

Run from the Cordis repository root in Windows PowerShell 5.1:

```powershell
git clone --depth 1 https://github.com/pypa/packaging.git "$env:TEMP\cordis-wild\packaging"; python -m venv "$env:TEMP\cordis-wild\packaging\.venv"; & "$env:TEMP\cordis-wild\packaging\.venv\Scripts\python.exe" -m pip install -e "$env:TEMP\cordis-wild\packaging" pytest hypothesis pretend tomli_w; & "$env:TEMP\cordis-wild\packaging\.venv\Scripts\python.exe" -m cordis.cli probe --repo "$env:TEMP\cordis-wild\packaging" --target src/packaging/specifiers.py --test tests/test_specifiers.py --function _fast_match --max-mutants 10 --timeout 20 --pytest-args "-o addopts='-x --capture=sys -p no:logging -p no:threadexception -p no:tmpdir -p no:legacypath' -W 'ignore:Unknown config option:pytest.PytestConfigWarning'" --json "$env:TEMP\probe_packaging_fast_match.json" --suggest-test
```

## Scope / limits

- Single repository (`pypa/packaging`) at a single commit (`38b09627c236ace5fa663d59254d67374900e562`).
- Synthetic AST mutant (`Mutant #9` at `src/packaging/specifiers.py:135`); not a claim of an upstream functional bug. The mutant is **behaviourally equivalent** (`None` falls back to `matches_bounds_only`), so this is a fast-path/performance invariant, not a behavioural test gap.
- Independently reproduced on 2026-12-01: probe reported `Survived Mutants: 1`, and the full suite with the mutant applied reported `64206 passed, 1 skipped, 446 deselected`, exit code `0`.
- The 446 `property`-marked tests are deselected by default in `pyproject.toml` (`-m "not property"`), so the full-suite run reflects the default suite (`64206 passed, 1 skipped, 446 deselected`).
- No upstream PR or issue was submitted.

---

_Reproduction note: local user-profile names are shown as `<user>`; command output is otherwise verbatim._
