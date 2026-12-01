# Cordis catch: theskumar/python-dotenv

- **Target repository:** `https://github.com/theskumar/python-dotenv`
- **Target commit SHA:** `4fbc6ff07215367ece731006855e732d1405992c`
- **Function:** `Literal.__eq__` (`--function __eq__`)
- **Location:** `src/dotenv/variables.py:36-39` (surviving mutants at line `39` and line `38`)

## Why the suite misses these mutants

`tests/test_variables.py` only tests `parse_variables` via positive equality (`assert list(result) == expected`), where every `Literal` instance matches an expected `Literal` of the same value. It never asserts negative equality between distinct `Literal` values (e.g. `Literal("a") != Literal("b")`) or cross-type comparison protocol behavior (`NotImplemented` fallback when comparing a `Literal` against a non-`Literal` object).

1. **Mutant #2 (`src/dotenv/variables.py:39`):** Replacing `return self.value == other.value` with `return float('nan')` makes `Literal.__eq__` return a truthy value (`bool(float('nan')) is True`) for any two `Literal` instances regardless of `.value`, and makes `Atom.__ne__` return `False`.
2. **Mutant #4 (`src/dotenv/variables.py:38`):** Replacing `return NotImplemented` with `return None` suppresses Python's `__eq__` reflection protocol for non-`Literal` right-hand operands.
3. **Mutant #5 (`src/dotenv/variables.py:38`):** Replacing `return NotImplemented` with `return float('nan')` makes a `Literal` compare equal (`True`) to non-`Literal` objects.

## Cordis probe command and verbatim output

Command run from the Cordis repository root:

```powershell
& "$env:TEMP\cordis-wild\python-dotenv\.venv\Scripts\python.exe" -m cordis.cli probe --repo "$env:TEMP\cordis-wild\python-dotenv" --target src/dotenv/variables.py --test tests/test_variables.py --function __eq__ --max-mutants 10 --timeout 20 --json "$env:TEMP\probe_python-dotenv.json" --suggest-test
```

Verbatim CLI output excerpt:

```text
Repository      : C:\Users\<user>\AppData\Local\Temp\cordis-wild\python-dotenv
Target Source   : src/dotenv/variables.py
Test Suite      : tests/test_variables.py
Target Function : __eq__
Max Mutants     : 10
Timeout (sec)   : 20.0
Offline Mode    : Zero tokens consumed (100% deterministic AST & pytest)
--------------------------------------------------------------------------------
Test Suite MAR  : 0.0000 [LOW] (Mocks: 0, Assertions: 1)

Total Mutants   : 6
Killed Mutants  : 3
Survived Mutants: 3
Kill Rate       : 50.0%
  • Mutant #1 (line 39): Replace return expression with `None` -> 💀 KILLED
  • Mutant #2 (line 39): Replace return with IEEE-754 NaN canary (tautology detector) -> 🛡️ SURVIVED
  • Mutant #3 (line 37): Remove unary `not` inversion -> 💀 KILLED
  • Mutant #4 (line 38): Replace return expression with `None` -> 🛡️ SURVIVED
  • Mutant #5 (line 38): Replace return with IEEE-754 NaN canary (tautology detector) -> 🛡️ SURVIVED
  • Mutant #6 (line 39): Flip `==` to `!=` -> 💀 KILLED
```

Verbatim JSON telemetry excerpt (`$env:TEMP\probe_python-dotenv.json`):

```json
  "passed": false,
  "total_mutants": 6,
  "killed_mutants": 3,
  "survived_mutants": 3,
  "kill_rate": 0.5,
  "target_executed": true,
```

## Exact mutant diffs and full-suite verification

Baseline full suite (clean `4fbc6ff07215367ece731006855e732d1405992c`, with `.venv\Scripts` and `C:\Program Files\Git\usr\bin` on `PATH` for `dotenv` and `printenv` used by `tests/test_cli.py`): `239 passed, 50 skipped, 31 warnings in 11.96s` (exit code `0`; 50 skipped are POSIX/optional-`ipython` tests).

### Verified Catch 1 — Mutant #2 (`src/dotenv/variables.py:39`)

```diff
diff --git a/src/dotenv/variables.py b/src/dotenv/variables.py
index 667f2f2..86e3ce3 100644
--- a/src/dotenv/variables.py
+++ b/src/dotenv/variables.py
@@ -36,7 +36,7 @@ class Literal(Atom):
     def __eq__(self, other: object) -> bool:
         if not isinstance(other, self.__class__):
             return NotImplemented
-        return self.value == other.value
+        return float('nan')
 
     def __hash__(self) -> int:
         return hash((self.__class__, self.value))
```

Full-suite command (run from `$env:TEMP\cordis-wild\python-dotenv`):

```powershell
$env:PATH = "$PWD\.venv\Scripts;C:\Program Files\Git\usr\bin;$env:PATH"; .venv\Scripts\python.exe -m pytest
```

Verbatim last 3 lines and exit code:

```text
-- Docs: https://docs.pytest.org/en/stable/how-to/capture-warnings.html
================ 239 passed, 50 skipped, 31 warnings in 16.05s ================
EXIT:0
```

### Verified Catch 2 — Mutant #4 (`src/dotenv/variables.py:38`)

```diff
diff --git a/src/dotenv/variables.py b/src/dotenv/variables.py
index 667f2f2..099b30d 100644
--- a/src/dotenv/variables.py
+++ b/src/dotenv/variables.py
@@ -35,7 +35,7 @@ class Literal(Atom):
 
     def __eq__(self, other: object) -> bool:
         if not isinstance(other, self.__class__):
-            return NotImplemented
+            return None
         return self.value == other.value
 
     def __hash__(self) -> int:
```

Full-suite command:

```powershell
$env:PATH = "$PWD\.venv\Scripts;C:\Program Files\Git\usr\bin;$env:PATH"; .venv\Scripts\python.exe -m pytest
```

Verbatim last 3 lines and exit code:

```text
-- Docs: https://docs.pytest.org/en/stable/how-to/capture-warnings.html
================ 239 passed, 50 skipped, 31 warnings in 14.83s ================
EXIT:0
```

### Verified Catch 3 — Mutant #5 (`src/dotenv/variables.py:38`)

```diff
diff --git a/src/dotenv/variables.py b/src/dotenv/variables.py
index 667f2f2..ba9d2a8 100644
--- a/src/dotenv/variables.py
+++ b/src/dotenv/variables.py
@@ -35,7 +35,7 @@ class Literal(Atom):
 
     def __eq__(self, other: object) -> bool:
         if not isinstance(other, self.__class__):
-            return NotImplemented
+            return float('nan')
         return self.value == other.value
 
     def __hash__(self) -> int:
```

Full-suite command:

```powershell
$env:PATH = "$PWD\.venv\Scripts;C:\Program Files\Git\usr\bin;$env:PATH"; .venv\Scripts\python.exe -m pytest
```

Verbatim last 3 lines and exit code:

```text
-- Docs: https://docs.pytest.org/en/stable/how-to/capture-warnings.html
================ 239 passed, 50 skipped, 31 warnings in 16.80s ================
EXIT:0
```

## Reproduction precondition (important)

`pytest` creates its temp directories under `%TEMP%`. These tests call `dotenv.find_dotenv(usecwd=True)`, which walks **up from that temp directory**. If any ancestor of `%TEMP%` contains a `.env` file (for example `C:\Users\<name>\.env`), two unrelated tests (`test_find_dotenv_no_file_raise`, `test_find_dotenv_no_file_no_raise`) fail even on an unmodified checkout.

Before reproducing, point `TEMP`/`TMP` at a clean directory that has no `.env` in its ancestry, e.g.:

```powershell
New-Item -ItemType Directory -Force -Path "C:\cordis-wild\tmp" | Out-Null
$env:TEMP = "C:\cordis-wild\tmp"; $env:TMP = "C:\cordis-wild\tmp"
```

With that precondition, the clean baseline is `239 passed, 50 skipped` and the mutant below still passes the full suite (independently reproduced on 2026-12-01: baseline exit `0`, mutant exit `0`).

## Reproduce in one command

From the Cordis repository root (Windows PowerShell 5.1):

```powershell
$r = "$env:TEMP\cordis-wild\python-dotenv-repro"; if (-not (Test-Path $r)) { git clone https://github.com/theskumar/python-dotenv.git $r; git -C $r checkout 4fbc6ff07215367ece731006855e732d1405992c; python -m venv "$r\.venv"; & "$r\.venv\Scripts\python.exe" -m pip install -e $r pytest click }; & "$r\.venv\Scripts\python.exe" -m cordis.cli probe --repo $r --target src/dotenv/variables.py --test tests/test_variables.py --function __eq__ --max-mutants 10 --timeout 20 --json "$env:TEMP\probe_python-dotenv_repro.json" --suggest-test; $f = "$r\src\dotenv\variables.py"; $orig = Get-Content -Raw -Encoding UTF8 $f; try { [System.IO.File]::WriteAllText($f, ($orig -replace '        return self\.value == other\.value', "        return float('nan')"), (New-Object System.Text.UTF8Encoding($false))); Push-Location $r; $env:PATH = "$PWD\.venv\Scripts;C:\Program Files\Git\usr\bin;$env:PATH"; .venv\Scripts\python.exe -m pytest; Write-Output "EXIT:$LASTEXITCODE"; Pop-Location } finally { git -C $r checkout -- src/dotenv/variables.py }
```

## Scope / limits

- One repository (`theskumar/python-dotenv`), one commit (`4fbc6ff07215367ece731006855e732d1405992c`).
- Synthetic AST mutants injected by `cordis probe` (not a claim of an active upstream bug).
- On Windows without POSIX utilities or `ipython`, 50 tests in the baseline suite are skipped (`239 passed, 50 skipped`), and `C:\Program Files\Git\usr\bin` is added to `PATH` so `tests/test_cli.py` can execute `printenv`.
- `%TEMP%` must not live under a directory that contains a `.env` file; otherwise two unrelated `find_dotenv` tests fail on an unmodified checkout. See "Reproduction precondition" above.
- No upstream PR or issue has been submitted.

---

_Reproduction note: local user-profile names are shown as `<user>`; command output is otherwise verbatim._
