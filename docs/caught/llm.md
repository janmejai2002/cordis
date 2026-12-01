# Cordis catch: simonw/llm

- **Target repository:** `https://github.com/simonw/llm`
- **Target commit SHA:** `46f0461d9b1ea9e898cac8a1d7333ab9bc6c8f7f`
- **Function:** `Template.interpolate` (`--function interpolate`)
- **Location:** `llm/templates.py:75` (definition starts at line 72)
- **Detection:** detected with cordis-verify (`cordis.cli probe`)

## Why the suite misses this mutant

`Template.interpolate(cls, text: str | None, params: dict[str, Any]) -> str | None` begins with an early return for falsy inputs:

```python
if not text:
    return text
```

When `text` is `None`, returning `text` and returning `None` are identical. When `text` is `""` (an empty string), the unmutated code returns `""`, whereas Mutant #5 (`return None`) returns `None`. Callers passing `system=""` to `Template(...).evaluate(...)` or calling `Template.interpolate("", ...)` directly receive `None` instead of `""`.

`tests/test_templates.py` (and the rest of the repository test suite) only exercises `Template.evaluate` with `system=None` or non-empty `system` strings, and never calls `Template.interpolate("", ...)` or `Template(..., system="").evaluate(...)`, so Mutant #5 passes both `tests/test_templates.py` and the full suite.

Other pure-Python functions probed in `llm/templates.py` against `tests/test_templates.py` (`--timeout 90`, both `target_executed: true`):
- `Template.evaluate`: 7/7 mutants killed (`100.0%` kill rate).
- `Template.extract_vars`: 2/2 mutants killed (`100.0%` kill rate).

(`llm/serialization.py` contains only `TypedDict` definitions and no functions.)

## Cordis probe command and verbatim output

Note: `tests/test_templates.py` takes ~33.6s to execute in this environment, so `--timeout 90` is used (the default `--timeout 20` times out during the coverage probe).

Command run from the Cordis repository root:

```powershell
& "$env:TEMP\cordis-wild\llm\.venv\Scripts\python.exe" -m cordis.cli probe --repo "$env:TEMP\cordis-wild\llm" --target llm/templates.py --test tests/test_templates.py --function interpolate --max-mutants 10 --timeout 90 --json "$env:TEMP\probe_llm_interpolate.json" --suggest-test
```

Verbatim CLI output:

```text
================================================================================
             CORDIS HEADLESS PROBE: ZERO-TOKEN MUTATION GATE                    
================================================================================
Repository      : C:\Users\<user>\AppData\Local\Temp\cordis-wild\llm
Target Source   : llm/templates.py
Test Suite      : tests/test_templates.py
Target Function : interpolate
Max Mutants     : 10
Timeout (sec)   : 90.0
Offline Mode    : Zero tokens consumed (100% deterministic AST & pytest)
--------------------------------------------------------------------------------
Test Suite MAR  : 0.1282 [MODERATE] (Mocks: 5, Assertions: 39)

Total Mutants   : 7
Killed Mutants  : 6
Survived Mutants: 1
Kill Rate       : 85.7%
  • Mutant #1 (line 80): Invert boolean condition with `not` -> 💀 KILLED
  • Mutant #2 (line 84): Replace return expression with `None` -> 💀 KILLED
  • Mutant #3 (line 84): Replace return with IEEE-754 NaN canary (tautology detector) -> 💀 KILLED
  • Mutant #4 (line 74): Remove unary `not` inversion -> 💀 KILLED
  • Mutant #5 (line 75): Replace return expression with `None` [WRAPPER TAUTOLOGY DETECTED: Test compares f(x) against itself or a delegating wrapper (None == None passed, NaN != NaN failed)] -> 🛡️ SURVIVED
  • Mutant #6 (line 75): Replace return with IEEE-754 NaN canary (tautology detector) -> 💀 KILLED
  • Mutant #7 (line 79): Flip `not in` to `in` -> 💀 KILLED

================================================================================
          CORDIS COUNTEREXAMPLE-GUIDED TEST REPAIR SKELETON                     
================================================================================
def test_interpolate_cordis_invariants():
    """Auto-generated invariant assertions by Cordis v3.0 to kill surviving AST mutants."""
    pass
================================================================================

🛑 [Probe Verdict]: FAILED — 1 mutant(s) survived! Test suite is hollow.

Saved probe findings JSON: C:\Users\<user>\AppData\Local\Temp\probe_llm_interpolate.json
```

Verbatim JSON telemetry excerpt (`$env:TEMP\probe_llm_interpolate.json`):

```json
  "passed": false,
  "total_mutants": 7,
  "killed_mutants": 6,
  "survived_mutants": 1,
  "kill_rate": 0.8571,
  "target_executed": true,
```

## Exact mutant diff

```diff
diff --git a/llm/templates.py b/llm/templates.py
index 1919e04..9e47127 100644
--- a/llm/templates.py
+++ b/llm/templates.py
@@ -72,7 +72,7 @@ class Template(BaseModel):
     def interpolate(cls, text: str | None, params: dict[str, Any]) -> str | None:
         """Substitute template variables in text with values from params, raising MissingVariables if any are absent."""
         if not text:
-            return text
+            return None
         # Confirm all variables in text are provided
         string_template = string.Template(text)
         vars = cls.extract_vars(string_template)
```

## Full test suite verification

Baseline full suite on unmodified `46f0461d9b1ea9e898cac8a1d7333ab9bc6c8f7f` (run from `$env:TEMP\cordis-wild\llm` via `.venv\Scripts\python.exe -m pytest -q`):

```text
........................................................................ [ 99%]
..............                                                           [100%]
1562 passed, 3 skipped, 6 xfailed, 27 xpassed in 389.53s (0:06:29)
EXIT:0
```

Command run from `$env:TEMP\cordis-wild\llm` with Mutant #5 applied:

```powershell
.venv\Scripts\python.exe -m pytest -q
```

Verbatim last 3 lines and exit code:

```text
........................................................................ [ 99%]
..............                                                           [100%]
1562 passed, 3 skipped, 6 xfailed, 27 xpassed in 347.86s (0:05:47)
```

Exit code: `0` (`EXIT:0`).

## Reproduce in one command

From the Cordis repository root (Windows PowerShell 5.1):

```powershell
$r = "$env:TEMP\cordis-wild\llm-repro"; if (-not (Test-Path $r)) { git clone https://github.com/simonw/llm.git $r; git -C $r checkout 46f0461d9b1ea9e898cac8a1d7333ab9bc6c8f7f; python -m venv "$r\.venv"; & "$r\.venv\Scripts\python.exe" -m pip install -e $r pytest numpy "httpx2-pytest>=2" pytest-asyncio pytest-recording syrupy "llm-echo==0.3a3" }; & "$r\.venv\Scripts\python.exe" -m cordis.cli probe --repo $r --target llm/templates.py --test tests/test_templates.py --function interpolate --max-mutants 10 --timeout 90 --json "$env:TEMP\probe_llm_repro.json" --suggest-test; $f = "$r\llm\templates.py"; $orig = Get-Content -Raw -Encoding UTF8 $f; try { [System.IO.File]::WriteAllText($f, ($orig -replace '        if not text:\r?\n            return text', "        if not text:`r`n            return None"), (New-Object System.Text.UTF8Encoding($false))); Push-Location $r; .venv\Scripts\python.exe -m pytest -q; Write-Output "EXIT:$LASTEXITCODE"; Pop-Location } finally { git -C $r checkout -- llm/templates.py }
```

## Scope / limits

- One repository (`simonw/llm`), one commit (`46f0461d9b1ea9e898cac8a1d7333ab9bc6c8f7f`).
- Synthetic AST mutant (`Mutant #5` at `llm/templates.py:75`); not a claim of an active upstream bug.
- `tests/test_templates.py` takes ~33.6s on this machine, so `cordis.cli probe` was invoked with `--timeout 90`.
- Baseline and mutant full-suite runs on Windows both reported `1562 passed, 3 skipped, 6 xfailed, 27 xpassed` (exit `0`).
- No upstream PR or issue has been submitted.

---

_Reproduction note: local user-profile names are shown as `<user>`; command output is otherwise verbatim._
