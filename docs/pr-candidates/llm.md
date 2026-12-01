# PR Candidate: `simonw/llm` - `Template.interpolate` empty-string test gap

**Status:** DRAFT - HUMAN APPROVAL REQUIRED - NOT SUBMITTED

- **Target repository:** `https://github.com/simonw/llm`
- **Pinned commit SHA:** `46f0461d9b1ea9e898cac8a1d7333ab9bc6c8f7f`
- **Proposed branch:** `test-gap/interpolate-empty-string` (local only, not pushed)
- **PR target URL (if approved):** `https://github.com/simonw/llm/compare/main...test-gap/interpolate-empty-string`
- **Changed file:** `tests/test_templates.py` only
- **Patch:** [llm.patch](llm.patch)

---

## 1. Policy Audit & Disclosure

Command (from the Cordis repository root):

```powershell
python -m cordis.cli check-policy "$env:TEMP\cordis-pr\llm"
```

Verbatim result:

```text
✅ STATUS: PERMITTED
Advice: No anti-AI bans or mandatory issue prerequisites detected in governance files.
```

Manual review: `CONTRIBUTING.md` and the repository docs do not restrict AI-assisted contributions and do not require tooling disclosure. There is no `.github/PULL_REQUEST_TEMPLATE.md` or `AI_POLICY.md`. The single neutral line `Detected with cordis-verify` is therefore kept in the proposed PR body, with no URL and no promotional text.

---

## 2. Deduplication Evidence

```powershell
git -C "$env:TEMP\cordis-pr\llm" log -n 10 --oneline -- llm/templates.py tests/test_templates.py
```

```text
52788ea Handle integer locations in validation errors (#1861)
50faebf Show an error instead of a traceback when llm templates edit leaves an invalid template (#1852)
71141a8 Remove OpenAI models that have been shut down, closes #1696
1bd927f Replace runner.isolated_filesystem() with tmp_dir fixture
bd4d3f1 httpx2-pytest>=2, closes #1673
e374af4 Support -t multiple times to combine templates
c2838a4 Switch default model to GPT-5.6 Luna, closes #1576
c12fd50 Ruff >= 0.16.0 (#1557)
946e433 More docstrings and autoclass embeds in docs
c8889e0 Ran black
```

GitHub issue/PR search (`https://api.github.com/search/issues?q=repo:simonw/llm+interpolate`) returned 11 results, including:

```text
1455 open  Recognize ${braced} variables in template extract_vars
1799 open  Add inline fragments to prompt templates
1497 open  Recognize ${var} braced syntax in template variables
1539 open  Deduplicate variable names in Template MissingVariables error
432  open  Template with escaped vars fails
```

None covers preserving an empty string through `Template.interpolate` / `evaluate`. **No duplicate found.**

---

## 3. Exact Test Diff

```diff
diff --git a/tests/test_templates.py b/tests/test_templates.py
index 7a323a0..1b30a79 100644
--- a/tests/test_templates.py
+++ b/tests/test_templates.py
@@ -645,3 +645,13 @@ def test_templates_edit_invalid_yaml(templates_path, monkeypatch):
     result = runner.invoke(cli, ["templates", "edit", "broken"])
     assert result.exit_code == 1
     assert result.output.startswith("Error: Invalid YAML: ")
+
+
+def test_template_interpolate_empty_string_is_preserved():
+    assert Template.interpolate("", {}) == ""
+    assert Template.interpolate(None, {}) is None
+
+
+def test_template_evaluate_empty_system_is_preserved():
+    template = Template(name="t", prompt="$input", system="")
+    assert template.evaluate("hello", {}) == ("hello", "")
```

No production code is changed.

---

## 4. Verification (verbatim)

### (a) New tests pass on clean HEAD

```text
tests/test_templates.py::test_template_interpolate_empty_string_is_preserved PASSED
tests/test_templates.py::test_template_evaluate_empty_system_is_preserved PASSED
2 passed, 51 deselected in 0.66s
CLEAN_TARGETED_EXIT=0
```

### (b) New tests fail with the mutant applied

Mutant at `llm/templates.py:75`:

```diff
         if not text:
-            return text
+            return None
```

```text
FAILED tests/test_templates.py::test_template_interpolate_empty_string_is_preserved
FAILED tests/test_templates.py::test_template_evaluate_empty_system_is_preserved
2 failed, 51 deselected in 0.37s
MUTANT_TARGETED_EXIT=1
```

The source was restored with `git checkout -- llm/templates.py`; the target working tree then showed only `M tests/test_templates.py`.

### (c) Full suite passes on clean HEAD with the new tests

```powershell
.venv\Scripts\python.exe -m pytest -q
```

```text
1564 passed, 3 skipped, 6 xfailed, 27 xpassed in 428.21s (0:07:08)
FULL_WITH_TEST_EXIT=0
```

### (d) Kill rate

Both new tests fail on the single targeted mutant; the unmodified source passes all 1564 tests. **Targeted mutant kill rate: 2/2 tests fail on the mutant, 100%.**

An independent Cordis `probe` run on `Template.interpolate` reported 7 mutants, 6 killed, 1 survived (`Mutant #5`, the `return None` change above), with `target_executed=True`.

---

## 5. Go / No-Go Table

| Gate | Requirement | Pass? |
| :--- | :--- | :---: |
| **Policy** | `cordis check-policy` is `PERMITTED` and governance files were read | **YES** |
| **Deduplication** | No duplicate open/closed issue or PR | **YES** |
| **Full Suite** | New tests added; full upstream suite passes (`1564 passed`) | **YES** |
| **100% Kill Rate** | Both new tests fail on the targeted mutant and pass on HEAD | **YES** |
| **Diff Hygiene** | Test-only diff, one file, no formatting churn, zero artifacts | **YES** |
| **PR Copy** | Plain engineering explanation, no promo, observed outputs only | **YES** |

---

## 6. Proposed PR Title & Body

### Title

```text
test(templates): cover empty-string preservation in Template.interpolate
```

### Body

```markdown
## Summary

Add tests in `tests/test_templates.py` covering `Template.interpolate()` with an empty string and `Template.evaluate()` with `system=""`, asserting that the empty string is preserved rather than converted to `None`.

## What was uncovered

`Template.interpolate()` returns `text` unchanged for falsy input. Existing tests cover `system=None` and non-empty strings, but never `""`. As a result, changing `return text` to `return None` on that branch leaves the entire suite green, even though `evaluate()` passes the result straight through: a template created with `system=""` starts returning `None`, and callers that distinguish an empty system prompt from no system prompt see different input.

## Changes

- `tests/test_templates.py`: added `test_template_interpolate_empty_string_is_preserved` and `test_template_evaluate_empty_system_is_preserved`.
- No production code was modified.

## Verification

- New tests on clean HEAD: `2 passed, 51 deselected`.
- New tests with `interpolate`'s falsy branch returning `None`: `2 failed`, then source restored.
- Full suite on clean HEAD with the new tests: `1564 passed, 3 skipped, 6 xfailed, 27 xpassed`.

Detected with cordis-verify
```

---

## 7. Residual Risk

- This is a small edge case. A maintainer could reasonably reply that an empty system prompt and `None` are equivalent for their callers. The tests only assert the current, documented-by-code behaviour (`return text`), so they are safe to keep, but the PR should be dropped if a maintainer says the distinction is not meaningful.
- The full suite takes about 7 minutes on this host; CI may split it differently.
- No upstream PR, issue, or comment has been created.

---

_Reproduction note: local user-profile names are shown as `<user>`; command output is otherwise verbatim._
