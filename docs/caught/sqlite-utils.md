# Cordis catch: simonw/sqlite-utils

- **Target repository:** `https://github.com/simonw/sqlite-utils`
- **Target commit SHA:** `cd69c76b9847d8f436e051f25a647f43e37594d3`
- **Function:** `hash_record` (`--function hash_record`)
- **Location:** `sqlite_utils/utils.py:585-613` (surviving mutant at line `610`)
- **Detection:** detected with cordis-verify (`cordis.cli probe`)

## Why the suite misses this mutant

`hash_record` serializes the record (or selected `keys`) with `json.dumps(to_hash, separators=(",", ":"), sort_keys=True, default=repr)` before computing its SHA-1 hex digest so that key insertion order does not affect the hash.

1. **Mutant #5 (`sqlite_utils/utils.py:610`):** Flipping `sort_keys=True` to `sort_keys=False` makes `hash_record` sensitive to dictionary key insertion order when `keys=None` (e.g. `{"twitter": "CleoPaws", "name": "Cleo"}` produces a different digest than `{"name": "Cleo", "twitter": "CleoPaws"}`).
2. `tests/test_utils.py::test_hash_record` only passes `{"name": "Cleo", "twitter": "CleoPaws"}` and `{"name": "Cleo", "twitter": "CleoPaws", "age": 7}`, whose keys `"name"` and `"twitter"` are already in alphabetical order when `keys=("name", "twitter")` is used. Similarly, `tests/test_create.py` computes its expected hash dynamically via `hash_record({"name": "Cleo", "twitter": "cleopaws"})` (also alphabetically ordered keys). No test in the repository verifies order-independence by comparing `hash_record` across differently ordered keys against a fixed expected digest.
3. Because `sort_keys=False` changes observable output for out-of-order dictionaries (such as `hash_id` primary-key generation in `sqlite_utils/db.py`), this is a behavioural test gap rather than an equivalent mutant.

## Cordis probe command and verbatim output

Command run from the Cordis repository root:

```powershell
& "$env:TEMP\cordis-wild\sqlite-utils\.venv\Scripts\python.exe" -m cordis.cli probe --repo "$env:TEMP\cordis-wild\sqlite-utils" --target sqlite_utils/utils.py --test tests/test_utils.py --function hash_record --max-mutants 10 --timeout 20 --json "$env:TEMP\probe_sqlite-utils.json" --suggest-test
```

Verbatim CLI output excerpt:

```text
Repository      : C:\Users\<user>\AppData\Local\Temp\cordis-wild\sqlite-utils
Target Source   : sqlite_utils/utils.py
Test Suite      : tests/test_utils.py
Target Function : hash_record
Max Mutants     : 10
Timeout (sec)   : 20.0
Offline Mode    : Zero tokens consumed (100% deterministic AST & pytest)
--------------------------------------------------------------------------------
Test Suite MAR  : 0.0000 [LOW] (Mocks: 0, Assertions: 12)

Total Mutants   : 5
Killed Mutants  : 4
Survived Mutants: 1
Kill Rate       : 80.0%
  • Mutant #1 (line 607): Invert boolean condition with `not` -> 💀 KILLED
  • Mutant #2 (line 609): Replace return expression with `None` -> 💀 KILLED
  • Mutant #3 (line 609): Replace return with IEEE-754 NaN canary (tautology detector) -> 💀 KILLED
  • Mutant #4 (line 607): Flip `is not` to `is` -> 💀 KILLED
  • Mutant #5 (line 610): Flip boolean literal `True` to `False` -> 🛡️ SURVIVED
```

Verbatim JSON telemetry excerpt (`$env:TEMP\probe_sqlite-utils.json`):

```json
  "passed": false,
  "total_mutants": 5,
  "killed_mutants": 4,
  "survived_mutants": 1,
  "kill_rate": 0.8,
  "target_executed": true,
```

## Exact mutant diff and full-suite verification

Baseline full suite (clean `cd69c76b9847d8f436e051f25a647f43e37594d3`): `1628 passed, 18 skipped, 32 warnings in 26.94s` (exit code `0`; skipped tests are platform/optional-extension tests such as `tests/test_gis.py` without SpatiaLite).

### Verified Catch — Mutant #5 (`sqlite_utils/utils.py:610`)

```diff
diff --git a/sqlite_utils/utils.py b/sqlite_utils/utils.py
index 49c2187..675fb39 100644
--- a/sqlite_utils/utils.py
+++ b/sqlite_utils/utils.py
@@ -607,7 +607,7 @@ def hash_record(record: dict[str, Any], keys: Iterable[str] | None = None) -> st
     if keys is not None:
         to_hash = {key: record[key] for key in keys}
     return hashlib.sha1(
-        json.dumps(to_hash, separators=(",", ":"), sort_keys=True, default=repr).encode(
+        json.dumps(to_hash, separators=(",", ":"), sort_keys=False, default=repr).encode(
             "utf8"
         )
     ).hexdigest()
```

Full-suite command (run from `$env:TEMP\cordis-wild\sqlite-utils`):

```powershell
.venv\Scripts\python.exe -m pytest
```

Verbatim last 3 lines and exit code:

```text
-- Docs: https://docs.pytest.org/en/stable/how-to/capture-warnings.html
=============== 1628 passed, 18 skipped, 32 warnings in 28.44s ================
EXIT:0
```

## Reproduce in one command

From the Cordis repository root (Windows PowerShell 5.1):

```powershell
$r = "$env:TEMP\cordis-wild\sqlite-utils-repro"; if (-not (Test-Path $r)) { git clone https://github.com/simonw/sqlite-utils.git $r; git -C $r checkout cd69c76b9847d8f436e051f25a647f43e37594d3; python -m venv "$r\.venv"; & "$r\.venv\Scripts\python.exe" -m pip install -e $r pytest hypothesis }; & "$r\.venv\Scripts\python.exe" -m cordis.cli probe --repo $r --target sqlite_utils/utils.py --test tests/test_utils.py --function hash_record --max-mutants 10 --timeout 20 --json "$env:TEMP\probe_sqlite-utils_repro.json" --suggest-test; $f = "$r\sqlite_utils\utils.py"; $orig = Get-Content -Raw -Encoding UTF8 $f; try { [System.IO.File]::WriteAllText($f, ($orig -replace 'sort_keys=True', 'sort_keys=False'), (New-Object System.Text.UTF8Encoding($false))); Push-Location $r; .venv\Scripts\python.exe -m pytest; Write-Output "EXIT:$LASTEXITCODE"; Pop-Location } finally { git -C $r checkout -- sqlite_utils/utils.py }
```

## Scope / limits

- One repository (`simonw/sqlite-utils`), one commit (`cd69c76b9847d8f436e051f25a647f43e37594d3`).
- Synthetic AST mutant injected by `cordis probe` (not a claim of an active upstream bug).
- On Windows without the SpatiaLite extension and some optional CLI/file environment prerequisites, 18 tests in the baseline suite are skipped (`1628 passed, 18 skipped`).
- No upstream PR or issue has been submitted.

---

_Reproduction note: local user-profile names are shown as `<user>`; command output is otherwise verbatim._
