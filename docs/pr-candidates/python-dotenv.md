# PR Candidate: `theskumar/python-dotenv` — `Literal.__eq__` and `__hash__` Test Gap

**Status:** DRAFT — HUMAN APPROVAL REQUIRED — NOT SUBMITTED

- **Target repository:** `https://github.com/theskumar/python-dotenv`
- **Pinned commit SHA:** `4fbc6ff07215367ece731006855e732d1405992c`
- **Proposed branch name:** `test-gap/literal-equality` (local only in scratch clone `$env:TEMP\cordis-pr\python-dotenv`; **not pushed**)
- **PR target URL (if approved):** `https://github.com/theskumar/python-dotenv/compare/main...test-gap/literal-equality`
- **Owned files changed in target repo:** `tests/test_variables.py` only (`git status --porcelain` -> ` M tests/test_variables.py`)

---

## 1. Policy Audit & Disclosure Decision

Command run from Cordis repository root:

```powershell
python -m cordis.cli check-policy "$env:TEMP\cordis-pr\python-dotenv"
```

Verbatim output:

```text
================================================================================
                 CORDIS PRE-FLIGHT REPOSITORY POLICY AUDIT                      
================================================================================
Target Repository : C:\Users\<user>\AppData\Local\Temp\cordis-pr\python-dotenv
Scanned Files     : 4 files found
  • CONTRIBUTING.md
  • README.md
  • .github/SECURITY.md
  • docs/contributing.md

✅ STATUS: PERMITTED
Advice: No anti-AI bans or mandatory issue prerequisites detected in governance files.
```

Manual governance review:
- Checked `CONTRIBUTING.md`, `docs/contributing.md` (points to `../CONTRIBUTING.md`), `.github/workflows/test.yml`, `pyproject.toml`, `ruff.toml`, `tox.ini`, and `.github/SECURITY.md`.
- `.github/PULL_REQUEST_TEMPLATE.md` and `AI_POLICY.md` do not exist in the repository.
- **Disclosure requirement:** None requested and none forbidden by repository governance files. Per protocol, keep the single neutral line `Detected with cordis-verify` in the proposed PR body.

---

## 2. Deduplication Evidence

Checked git history on the target files in `$env:TEMP\cordis-pr\python-dotenv` (`--depth 1` clone):

```powershell
git -C "$env:TEMP\cordis-pr\python-dotenv" log -n 40 --oneline -- src/dotenv/variables.py tests/test_variables.py
```

Result:
```text
4fbc6ff dotenv run: Use PATH on Windows to find the command to run (#742)
```

Checked full upstream file commit history via GitHub Commits API:
- `src/dotenv/variables.py`: 5 commits total (most recent `00cc7ae` on `2022-10-26`, `Modernize some code in variables.py`).
- `tests/test_variables.py`: 2 commits total (`17dba65` on `2020-11-15` and `02b6857` on `2025-06-24`, `style: upgrade to use ruff (#567)`).

Queried GitHub Issues and Pull Requests unauthenticated via `https://api.github.com/search/issues`:
- `repo:theskumar/python-dotenv+Literal`: `total=20` (none covering `Literal.__eq__`, `Literal.__hash__`, or equality tests in `tests/test_variables.py`).
- `repo:theskumar/python-dotenv+variables.py`: `total=5` (`#751`, `#750`, `#720`, `#736`, `#450` — all about `${VAR:-default}` expansion or `sh >= 2`).
- `repo:theskumar/python-dotenv+__eq__`: `total=0`.
- `repo:theskumar/python-dotenv+NotImplemented`: `total=0`.
- `repo:theskumar/python-dotenv+Atom`: `total=0`.
- `repo:theskumar/python-dotenv+Literal.__eq__`: `total=0`.
- `repo:theskumar/python-dotenv+test_variables`: `total=0`.
- `repo:theskumar/python-dotenv+in:title+test`: `total=34` (inspected open PR `#660` `added 3 tests to test_variables.py`, which adds `dotenv_values` interpolation/escaping tests and does not test `Literal.__eq__` or `Literal.__hash__`).

**Deduplication result:** No open or closed issue or PR covers this test gap.

---

## 3. Exact Test Diff

Patch file: [python-dotenv.patch](file:///C:/agy-work/3h-j_20261201-005853_c472/docs/pr-candidates/python-dotenv.patch)

```diff
diff --git a/tests/test_variables.py b/tests/test_variables.py
index 6f2b220..3050534 100644
--- a/tests/test_variables.py
+++ b/tests/test_variables.py
@@ -33,3 +33,12 @@ def test_parse_variables(value, expected):
     result = parse_variables(value)
 
     assert list(result) == expected
+
+
+def test_literal_equality():
+    assert Literal("a") == Literal("a")
+    assert Literal("a") != Literal("b")
+    assert (Literal("a") == Literal("b")) is False
+    assert Literal("a") != "a"
+    assert Literal("a").__eq__(object()) is NotImplemented
+    assert len({Literal("a"), Literal("a"), Literal("b")}) == 2
```

---

## 4. Verification Commands & Verbatim Outputs

### (a) New test passes on clean source

Command:
```powershell
Push-Location "$env:TEMP\cordis-pr\python-dotenv"
.venv\Scripts\python.exe -m pytest tests/test_variables.py -k test_literal_equality -v
```

Verbatim output:
```text
============================= test session starts =============================
platform win32 -- Python 3.13.4, pytest-9.2.0, pluggy-1.7.0 -- C:\Users\<user>\AppData\Local\Temp\cordis-pr\python-dotenv\.venv\Scripts\python.exe
cachedir: .pytest_cache
rootdir: C:\Users\<user>\AppData\Local\Temp\cordis-pr\python-dotenv
configfile: pyproject.toml
plugins: cov-7.1.0
collecting ... collected 7 items / 6 deselected / 1 selected

tests/test_variables.py::test_literal_equality PASSED                    [100%]

======================= 1 passed, 6 deselected in 0.09s =======================
EXIT_A:0
```

### (b) New test fails when mutants are applied to `src/dotenv/variables.py`

#### Mutant 1 (`src/dotenv/variables.py:39`: `return self.value == other.value` -> `return float('nan')`)

Diff applied temporarily and reverted with `git checkout -- src/dotenv/variables.py`:
```diff
--- a/src/dotenv/variables.py
+++ b/src/dotenv/variables.py
@@ -36,7 +36,7 @@ class Literal(Atom):
     def __eq__(self, other: object) -> bool:
         if not isinstance(other, self.__class__):
             return NotImplemented
-        return self.value == other.value
+        return float('nan')
```

Verbatim output:
```text
============================= test session starts =============================
platform win32 -- Python 3.13.4, pytest-9.2.0, pluggy-1.7.0 -- C:\Users\<user>\AppData\Local\Temp\cordis-pr\python-dotenv\.venv\Scripts\python.exe
cachedir: .pytest_cache
rootdir: C:\Users\<user>\AppData\Local\Temp\cordis-pr\python-dotenv
configfile: pyproject.toml
plugins: cov-7.1.0
collecting ... collected 7 items / 6 deselected / 1 selected

tests/test_variables.py::test_literal_equality FAILED                    [100%]

================================== FAILURES ===================================
____________________________ test_literal_equality ____________________________

    def test_literal_equality():
        assert Literal("a") == Literal("a")
>       assert Literal("a") != Literal("b")
E       AssertionError: assert Literal(value=a) != Literal(value=b)
E        +  where Literal(value=a) = Literal('a')
E        +  and   Literal(value=b) = Literal('b')

tests\test_variables.py:40: AssertionError
=========================== short test summary info ===========================
FAILED tests/test_variables.py::test_literal_equality - AssertionError: asser...
======================= 1 failed, 6 deselected in 0.14s =======================
EXIT_B1:1
```

#### Mutant 2 (`src/dotenv/variables.py:38`: `return NotImplemented` -> `return None`)

Diff applied temporarily and reverted with `git checkout -- src/dotenv/variables.py`:
```diff
--- a/src/dotenv/variables.py
+++ b/src/dotenv/variables.py
@@ -35,7 +35,7 @@ class Literal(Atom):
 
     def __eq__(self, other: object) -> bool:
         if not isinstance(other, self.__class__):
-            return NotImplemented
+            return None
         return self.value == other.value
```

Verbatim output:
```text
============================= test session starts =============================
platform win32 -- Python 3.13.4, pytest-9.2.0, pluggy-1.7.0 -- C:\Users\<user>\AppData\Local\Temp\cordis-pr\python-dotenv\.venv\Scripts\python.exe
cachedir: .pytest_cache
rootdir: C:\Users\<user>\AppData\Local\Temp\cordis-pr\python-dotenv
configfile: pyproject.toml
plugins: cov-7.1.0
collecting ... collected 7 items / 6 deselected / 1 selected

tests/test_variables.py::test_literal_equality FAILED                    [100%]

================================== FAILURES ===================================
____________________________ test_literal_equality ____________________________

    def test_literal_equality():
        assert Literal("a") == Literal("a")
        assert Literal("a") != Literal("b")
        assert (Literal("a") == Literal("b")) is False
        assert Literal("a") != "a"
>       assert Literal("a").__eq__(object()) is NotImplemented
E       AssertionError: assert None is NotImplemented
E        +  where None = __eq__(<object object at 0x000001DAEFDB1BA0>)
E        +    where __eq__ = Literal(value=a).__eq__
E        +      where Literal(value=a) = Literal('a')
E        +    and   <object object at 0x000001DAEFDB1BA0> = object()

tests\test_variables.py:43: AssertionError
=========================== short test summary info ===========================
FAILED tests/test_variables.py::test_literal_equality - AssertionError: asser...
======================= 1 failed, 6 deselected in 0.16s =======================
EXIT_B2:1
```

### (c) Full suite passes on clean HEAD (CI command from `tox.ini`, no `-k` filter)

Command (with `C:\Program Files\Git\usr\bin` on `PATH` for `printenv` on Windows):
```powershell
Push-Location "$env:TEMP\cordis-pr\python-dotenv"; $env:PATH = "$PWD\.venv\Scripts;C:\Program Files\Git\usr\bin;$env:PATH"; .venv\Scripts\python.exe -m pytest --cov --cov-report=term-missing
```

Verbatim output:
```text
============================= test session starts =============================
platform win32 -- Python 3.13.4, pytest-9.2.0, pluggy-1.7.0
rootdir: C:\Users\<user>\AppData\Local\Temp\cordis-pr\python-dotenv
configfile: pyproject.toml
testpaths: tests
plugins: cov-7.1.0
collected 289 items / 1 skipped

tests\test_cli.py ...............................s...................... [ 18%]
                                                                         [ 18%]
tests\test_fifo_dotenv.py s                                              [ 19%]
tests\test_is_interactive.py ..........                                  [ 22%]
tests\test_main.py ............................s.sss....s............... [ 40%]
..........sss....s......................ssssssssssss..............ssssss [ 65%]
..ssssssssssssssssssss.........                                          [ 76%]
tests\test_parser.py ................................................... [ 94%]
.......                                                                  [ 96%]
tests\test_utils.py .                                                    [ 96%]
tests\test_variables.py .......                                          [ 99%]
tests\test_zip_imports.py ..                                             [100%]

============================== warnings summary ===============================
tests/test_cli.py: 31 warnings
  C:\Users\<user>\AppData\Local\Temp\cordis-pr\python-dotenv\tests\conftest.py:8: DeprecationWarning: 'isolated_filesystem' is deprecated and will be removed in Click 9.0. Use 'tempfile.TemporaryDirectory' or pytest's 'tmp_path' fixture with absolute paths instead.
    with runner.isolated_filesystem():

-- Docs: https://docs.pytest.org/en/stable/how-to/capture-warnings.html
=============================== tests coverage ================================
_______________ coverage: platform win32, python 3.13.4-final-0 _______________

Name                      Stmts   Miss  Cover   Missing
-------------------------------------------------------
src\dotenv\__init__.py       21      2    90%   7-9
src\dotenv\__main__.py        3      3     0%   3-6
src\dotenv\cli.py           127     33    74%   14-19, 33-34, 138, 171-173, 196-211, 235-264
src\dotenv\ipython.py        21     21     0%   1-50
src\dotenv\main.py          245     13    95%   35, 91, 110, 168, 207-208, 220-221, 247, 363, 366, 508, 532
src\dotenv\parser.py        119      5    96%   93-97
src\dotenv\variables.py      54      7    87%   34, 54, 58, 62, 65-67
src\dotenv\version.py         1      0   100%
-------------------------------------------------------
TOTAL                       591     84    86%
================ 240 passed, 50 skipped, 31 warnings in 13.24s ================
EXIT_FULL:0
```

Baseline before adding `test_literal_equality`: `239 passed, 50 skipped, 31 warnings in 14.59s` (`src\dotenv\variables.py` coverage `76%`, missing `20-23, 34, 38, 42, 54, 58, 62, 65-67`). After adding `test_literal_equality`: `240 passed, 50 skipped` (`src\dotenv\variables.py` coverage `87%`, lines `20-23`, `38`, `42` now covered). The 50 skipped tests are Windows-expected POSIX/optional-`ipython` skips.

### (d) 100% Kill Rate (`cordis probe`)

Kill count: **8/8 mutants killed (100.0% kill rate)** across `Literal.__eq__` (6/6, up from 3/6) and `Literal.__hash__` (2/2, up from 0/2).

Commands & verbatim outputs:
```powershell
& "$env:TEMP\cordis-pr\python-dotenv\.venv\Scripts\python.exe" -m cordis.cli probe --repo "$env:TEMP\cordis-pr\python-dotenv" --target src/dotenv/variables.py --test tests/test_variables.py --function __eq__ --max-mutants 10 --timeout 20
& "$env:TEMP\cordis-pr\python-dotenv\.venv\Scripts\python.exe" -m cordis.cli probe --repo "$env:TEMP\cordis-pr\python-dotenv" --target src/dotenv/variables.py --test tests/test_variables.py --function __hash__ --max-mutants 10 --timeout 20
```

```text
Total Mutants   : 6
Killed Mutants  : 6
Survived Mutants: 0
Kill Rate       : 100.0%
  • Mutant #1 (line 39): Replace return expression with `None` -> 💀 KILLED
  • Mutant #2 (line 39): Replace return with IEEE-754 NaN canary (tautology detector) -> 💀 KILLED
  • Mutant #3 (line 37): Remove unary `not` inversion -> 💀 KILLED
  • Mutant #4 (line 38): Replace return expression with `None` -> 💀 KILLED
  • Mutant #5 (line 38): Replace return with IEEE-754 NaN canary (tautology detector) -> 💀 KILLED
  • Mutant #6 (line 39): Flip `==` to `!=` -> 💀 KILLED

✅ [Probe Verdict]: PASSED — 100% Mutation Kill Rate (No counterfeit/hollow tests).
```

```text
Total Mutants   : 2
Killed Mutants  : 2
Survived Mutants: 0
Kill Rate       : 100.0%
  • Mutant #1 (line 42): Replace return expression with `None` -> 💀 KILLED
  • Mutant #2 (line 42): Replace return with IEEE-754 NaN canary (tautology detector) -> 💀 KILLED

✅ [Probe Verdict]: PASSED — 100% Mutation Kill Rate (No counterfeit/hollow tests).
```

### Linters & Type Checkers (`ruff` / `mypy`)

- `.venv\Scripts\ruff.exe check src tests` -> `All checks passed!` (exit `0`)
- `.venv\Scripts\ruff.exe format --check src tests` -> `20 files already formatted` (exit `0`)
- `.venv\Scripts\mypy.exe --python-version={3.15,3.14,3.13,3.12,3.11,3.10} src/dotenv/variables.py tests/test_variables.py` -> `Success: no issues found in 2 source files` (exit `0` on all 6 Python versions). Note: repo-wide `mypy` on Windows has 1 pre-existing error in untouched `tests/test_fifo_dotenv.py:15` (`Module has no attribute "mkfifo"`).

---

## 5. Go / No-Go Sign-Off (`SAFE_OSS_PR_PROTOCOL.md`)

| Gate | Requirement | Pass? |
| :--- | :--- | :---: |
| **Policy** | `cordis check-policy` is `PERMITTED` (or required issue is already approved/linked) | YES (`STATUS: PERMITTED`) |
| **Deduplication** | No duplicate open/closed issue, PR, or consolidation PR exists | YES (verified via `git log`, Commits API, and GitHub Issues/PRs search) |
| **Full Suite** | `full_suite_verify=True` AND target repo's full test suite verified against the mutant and the fix | YES (`240 passed, 50 skipped` on clean HEAD; both mutants fail new test; 8/8 killed by `cordis probe`) |
| **Diff Hygiene** | Minimal, surgical diff; zero unrelated edits; zero leftover artifacts | YES (`git status --porcelain` shows only `tests/test_variables.py`; `ruff` and `mypy` pass) |
| **PR Copy** | Plain technical explanation; zero tool-marketing spam; only observed test results | YES (plain technical template below) |

---

## 6. Proposed PR Title & Body

**PR Title:**
`test(variables): cover Literal inequality, NotImplemented fallback, and hashing`

**PR Body:**
```markdown
### Summary
Add unit tests in `tests/test_variables.py` for `Literal.__eq__` and `Literal.__hash__` covering negative equality, Python's `NotImplemented` comparison fallback, and set deduplication.

### Problem
`tests/test_variables.py` previously exercised `Literal` only via positive `list(parse_variables(...)) == expected` comparisons. As a result, `Literal.__eq__` negative inequality (`Literal("a") != Literal("b")`), the `NotImplemented` fallback for non-`Literal` operands (`src/dotenv/variables.py:38`), `Atom.__ne__` (`src/dotenv/variables.py:19-23`), and `Literal.__hash__` (`src/dotenv/variables.py:41-42`) were untested.

### Changes
- Added `test_literal_equality` to `tests/test_variables.py` asserting:
  - Positive and negative equality between `Literal` instances (`==` and `!=`)
  - Inequality against non-`Literal` values (`Literal("a") != "a"`)
  - Direct `NotImplemented` return from `Literal("a").__eq__(object())`
  - Consistent hashing and equality in a `set` (`len({Literal("a"), Literal("a"), Literal("b")}) == 2`)

### Verification
- `pytest tests/test_variables.py -k test_literal_equality -v`: `1 passed, 6 deselected`
- `pytest --cov --cov-report=term-missing`: `240 passed, 50 skipped` (Windows environment; 50 POSIX/optional-`ipython` tests skipped)
- `ruff check src tests` and `ruff format --check src tests`: passed
- `mypy --python-version=3.15 src/dotenv/variables.py tests/test_variables.py`: `Success: no issues found in 2 source files`

Detected with cordis-verify
```

---

## 7. Residual Risk / Why a Maintainer Might Decline

- **Low complexity / small scope:** `Literal.__eq__` and `Literal.__hash__` are 7 lines of straightforward boilerplate; a maintainer may consider explicit tests for `__eq__`/`NotImplemented` unnecessary if they prefer testing `variables.py` behaviorally through `parse_variables`.
- **Direct `__eq__` dunder call:** Testing `Literal("a").__eq__(object()) is NotImplemented` calls a dunder method directly; a maintainer might prefer keeping only public operator assertions (`!=`), though without the direct check a `return None` bug in `__eq__` still passes `Literal("a") != "a"` via `Atom.__ne__`.
- **Sibling class `Variable`:** `Variable.__eq__` and `Variable.__hash__` in `src/dotenv/variables.py` have the same uncovered lines (`58`, `62`) and are left untouched here to keep this candidate strictly scoped to `Literal`.

---

_Reproduction note: local user-profile names are shown as `<user>`; command output is otherwise verbatim._
