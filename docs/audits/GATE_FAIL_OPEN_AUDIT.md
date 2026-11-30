# Cordis Verification Engine — Gate Fail-Open Security Audit

- **Target**: `cordis` (`cordis-verify`, v0.3.0)
- **Scope**: Read-only security audit of every verification gate and shared diff/config orchestrator in `cordis/` for fail-open, silent-pass, and silent-skip behavior.
- **Severity Rubric**:
  - **P0**: Silently green (`PASS` / exit `0` / `allowed=True` / `PERMITTED`) when the gate must block or fail.
  - **P1**: Silent `SKIP` without explanation — code path skips verification without loudly printing `SKIPPED` (project requirement: any place that can silently pass MUST print `"SKIPPED"` loudly).
  - **P2**: Cosmetic / non-blocking telemetry defect, or properly fail-closed edge case documented for completeness.

---

## 1. Executive Summary (Ranked P0s First)

### Summary Counts
| Severity | Count | Description |
| :--- | :---: | :--- |
| **P0 (Critical Fail-Open)** | **21** | Gate returns `PASS`, `APPROVED`, `PERMITTED`, `clean=True`, `killed=True`, or exit `0` despite missing targets, unexecuted tests, deleted test files, `SyntaxError`, exceptions, or disabled assertions. |
| **P1 (Silent Skip / Missing `SKIPPED` Banner)** | **14** | Gate or sub-check skips execution (e.g., empty diff, non-Python files, no test files, missing old/new ref, class methods) without printing `"SKIPPED"` loudly. |
| **P2 / Properly Handled** | **13** | Minor telemetry issues or controls verified to fail closed / emit `"SKIPPED"` appropriately. |

### Ranked P0 Findings (Highest Impact First)

1. **`hooks.py` Stop-Hook Gate 1 bypass via deleted test file** (`cordis/hooks.py:747-750`): `if not test_full.is_file(): continue` silently skips Gate 1 when an agent deletes a test file, allowing `run_stop_hook_prosecutor` to emit `.cordis_attestation.json` (`PASSED`) and exit `0`.
2. **`hooks.py` Stop-Hook `git diff` failure / exception treated as clean tree** (`cordis/hooks.py:728-740`): `except Exception: diff_report = None` and failure to check `diff_report.error` cause `run_stop_hook_prosecutor` to return `0` whenever `git diff` fails, errors, or raises.
3. **`mutator.py` In-Memory Gate 2 marks import/collection exceptions as `killed=True`** (`cordis/mutator.py:883-947`): `except Exception: killed = True` wraps `exec(compile(test_code, ...))` and test execution, so a broken test suite (`ImportError`, `ModuleNotFoundError`, `NameError`) scores a 100% mutation kill rate (`passed=True`).
4. **`mutator.py` Repo Gate 2 marks arbitrary `Exception` and `TimeoutExpired` as `killed=True` & treats probe failures as `target_executed=True`** (`cordis/mutator.py:1244-1247`, `1304-1307`): Coverage probe exceptions/timeouts assume the target was executed, and mutant-loop exceptions mark mutants as killed (`passed=True`).
5. **`mutator.py` Gate 2 returns `passed=True` when source file is missing or 0 mutants are generated / target function not found** (`cordis/mutator.py:475-478`, `801-809`, `1057-1066`, `1086-1102`; `cordis/cli.py:982-983`, `1223-1224`, `1262`): Even when `target_executed=False`, `MutationGateReport.passed` is `True` and `cordis probe` exits `0`.
6. **`cli.py` `verify-git` & `hooks.py` Stop-Hook silently pass Gate 2 when no tests are found** (`cordis/cli.py:816-837`, `920-921`, `1042`; `cordis/hooks.py:823-843`): When `test_files` is empty and auto-discovery finds nothing (or `tests/test_*.py` is absent for `stop-gate`), Gate 2 skips without printing `SKIPPED` and returns `passed=True` / exit `0`.
7. **`git_diff.py` `SyntaxError` swallowing blinds `hooks.py` Gate 2 and `cli.py` Gate 2/3A** (`cordis/git_diff.py:137-140`, `248`; `cordis/cli.py:867-871`, `931`; `cordis/hooks.py:834-863`, `948-949`): `find_functions_in_source` catches `SyntaxError` and returns `[]`. In `stop-gate`, a syntax-broken Python file produces zero `modified_functions`, skips Gate 2, swallows `SyntaxError` during attestation (`hooks.py:948`), and exits `0`. In `verify-git`, if another file has modified functions, `fns_to_test` evaluates to `[]` and skips the broken file silently.
8. **`ast_gate.py` `calculate_mock_to_assertion_ratio` returns `LOW` risk on `SyntaxError`** (`cordis/ast_gate.py:217-229`): Unparsable Python test files silently receive `mar=0.0`, `risk_level="LOW"`, `is_high_risk=False`.
9. **`polyglot_gate.py` Go & Rust test-tampering auditors pass when all assertions are deleted** (`cordis/polyglot_gate.py:363`, `809-818`): `audit_go_test_tampering` only checks deleted assertions if `new_hollow` matches exist; `audit_rust_test_tampering` computes `old_asserts`/`new_asserts` without ever comparing them or rejecting `0` assertions.
10. **`ts_gate.py` TS/JS test-tampering auditor passes on empty test file** (`cordis/ts_gate.py:455-458`): `audit_ts_test_tampering("", "")` (or when `new_ts_code` is emptied and `old_assert_count == 0`) bypasses the zero-assert violation because of `and len(clean_new.strip()) > 0`.
11. **`fuzzer.py` Gate 3A & Gate 3B pass when function pair cannot be loaded** (`cordis/fuzzer.py:726-727`, `744-745`, `767-768`, `781-784`, `797-808`): `load_repo_function_pair` swallows all exceptions; `run_repo_differential_fuzz_gate` and `run_repo_statistical_benchmark_gate` return `passed=True` when `f_old` or `f_new` is `None`.
12. **`cli.py` Gate 3A skips `SyntaxError` / `ImportError` without failing `verify-git`** (`cordis/cli.py:970-971`): `except Exception as exc:` prints `⚠️ SKIPPED` and leaves `overall_passed = True`, allowing broken imports/syntax to exit `0` if Gate 2 is disabled or skipped.
13. **`forge_guard.py` Gate 0A swallows `git log` errors and passes with `review_state=None`** (`cordis/forge_guard.py:108-109`, `159`, `167`, `183`, `196`, `217-220`; `cordis/cli.py:726`): `inspect_git_actor` swallows all exceptions and returns `is_bot=False`; `audit_current_environment` never supplies `review_state` or verifies `Cordis-Attestation` trailers, causing `verify-git` to print `✅ PASS`.
14. **`cli.py` `verify-git` exits `0` (`Verdict: PASS`) on non-code diffs (bypassing Gate 0 Forge Guard)** (`cordis/git_diff.py:223-224`; `cordis/cli.py:709-711`): Diffs touching `.md`, `.json`, `.css`, `.yml`, `.github/workflows/*`, or `cordis.toml` return `0` before Gate 0 even runs and do not print `SKIPPED`.
15. **`policy_guard.py` returns `PERMITTED` when `repo_path` does not exist and swallows governance read errors** (`cordis/policy_guard.py:140-148`, `163-166`, `208-209`, `224-225`; `cordis/cli.py:1133`): Non-existent paths or unreadable `CONTRIBUTING.md`/`.git/config` default to `PERMITTED` (exit `0`).
16. **`skill_compiler.py` `audit_skill_manifests` returns `clean=True` when `repo_dir` does not exist and skips unreadable files** (`cordis/skill_compiler.py:273-274`, `306-309`; `cordis/cli.py:1315-1323`): Missing repo directory or `PermissionError` on `SKILL.md`/`CLAUDE.md` reports `Clean` (exit `0`).
17. **`hooks.py` PreToolUse firewall passes malformed `powershell -EncodedCommand` and indirect `python -c` `exec(var)`** (`cordis/hooks.py:186-196`, `346-356`).
18. **`fuzzer.py` Gate 3A treats identical exception types (`TypeError` from bad fuzz args) as passing behavior** (`cordis/fuzzer.py:404-406`, `504-514`).
19. **`mutator.py` `_shims/pytest.py` missing fixture injection triggers `TypeError` -> `killed=True` when `target_function=None`** (`cordis/_shims/pytest.py:76-81`; `cordis/mutator.py:1208`, `1224`, `1234`, `1300`).
20. **`hashline_guard.py` TS/JS `verify_collateral_ast_integrity` hardcodes `syntax_valid=True` without syntax validation** (`cordis/hashline_guard.py:155-158`).
21. **`config.py` `load_config` silently falls back to defaults on unparsable `cordis.toml`** (`cordis/config.py:210-214`).

---

## 2. Enumerated Verification Gates in Cordis

| Gate ID | Gate Name | Primary Module(s) | CLI / Hook Entrypoints |
| :--- | :--- | :--- | :--- |
| **Gate 0A** | Forge Self-Approval & Token Guard | `cordis/forge_guard.py` | `cordis verify-git` (`cordis/cli.py:716-729`) |
| **Gate 0B** | PreToolUse Command Firewall | `cordis/hooks.py` | `cordis hooks check-cmd` (`cordis/cli.py:1273-1281`) |
| **Gate 0C** | Pre-Flight Policy & Hook-Tampering Guard | `cordis/policy_guard.py` | `cordis check-policy` (`cordis/cli.py:1100-1133`) |
| **Gate 0D** | Stop-Hook Prosecutor | `cordis/hooks.py` | `cordis hooks stop-gate` (`cordis/cli.py:1283-1287`) |
| **Skill Audit** | Cross-Agent Skill & Rules Security Audit | `cordis/skill_compiler.py` | `cordis init-skill --audit` (`cordis/cli.py:1313-1322`) |
| **Outbox / Hashline** | Collateral AST Integrity & Worker Outbox Gate | `cordis/hashline_guard.py` | `cordis verify-patch`, `cordis verify-outbox` (`cordis/cli.py:1351-1424`) |
| **Gate 1 (Python)** | Python AST Test-Tampering & Anti-Mock Audit | `cordis/ast_gate.py` | `verify-git`, `stop-gate`, `verify-outbox`, `probe` (MAR) |
| **Gate 1 (Polyglot)** | TS/JS, Go, Rust Lexical/Regex Tampering Auditors | `cordis/ts_gate.py`, `cordis/polyglot_gate.py` | `verify-git`, `stop-gate`, `verify-outbox` (TS/JS only) |
| **Gate 2 (Python)** | In-Memory & Repo-Scoped AST Mutation Engine | `cordis/mutator.py`, `cordis/_shims/pytest.py` | `verify-git`, `probe`, `stop-gate` |
| **Gate 2 (Polyglot)** | TS/JS, Go, Rust Lexical/Regex Mutant Generators | `cordis/ts_gate.py`, `cordis/polyglot_gate.py` | Library-only (unwired in `cli.py` / `hooks.py`) |
| **Gate 3A** | Differential Property-Based Fuzzer | `cordis/fuzzer.py` | `verify-git` (`cordis/cli.py:929-973`), `run_repo_differential_fuzz_gate` |
| **Gate 3B** | Mann-Whitney U Statistical Benchmark Gate | `cordis/fuzzer.py` | `demo`, `run_repo_statistical_benchmark_gate` (stubbed in `verify-git`) |
| **Shared Infra** | Git Diff Extractor & `cordis.toml` Config Loader | `cordis/git_diff.py`, `cordis/config.py` | Used by `verify-git`, `stop-gate`, `verify-outbox` |

---

## 3. Comprehensive Audit Findings Matrix

### 3.1 Shared Diff & Config Infrastructure (`git_diff.py`, `config.py`, `cli.py` Orchestration)

| Gate | Trigger condition | Current behavior | Is it fail-open? (yes/no) | Severity | File:line evidence |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Orchestrator (`verify-git`)** | Empty diff / empty working tree | `source_files` and `test_files` are both `[]`; prints `✅ No Python, TypeScript/JavaScript, Go, or Rust source or test files modified in this git diff. Verdict: PASS` and exits `0`. Does not print `SKIPPED`. | **yes** (violates loud `SKIPPED` requirement) | **P1** | `cordis/cli.py:709-711` |
| **Orchestrator (`verify-git`)** | Diff touching only non-Python/non-supported files (`.md`, `.json`, `.css`, `.yml`, `.sh`) | `parse_git_diff_text` skips all extensions outside `SUPPORTED_EXTENSIONS`; `verify-git` exits `0` with `Verdict: PASS` without running Gate 0 Forge Guard or printing `SKIPPED`. | **yes** | **P0** | `cordis/git_diff.py:53`, `223-224`; `cordis/cli.py:709-711` |
| **Orchestrator (`verify-git`)** | All modified files matched `exclude_paths` in `cordis.toml` | `source_files` and `test_files` become `[]`; exits `0` claiming `No ... files modified ... Verdict: PASS` without printing `SKIPPED`. | **yes** | **P1** | `cordis/cli.py:693-695`, `709-711` |
| **Git Diff (`find_functions_in_source`)** | Python file with unparsable/truncated AST (`SyntaxError`) | Catches `SyntaxError` and returns `[]`, causing `modified_functions` to omit all functions from the broken file. | **yes** (blinds downstream Gate 2 & Gate 3A) | **P0** | `cordis/git_diff.py:135-143`, `248` |
| **Git Diff (`get_git_file_content`)** | `git show` fails, times out, or raises any exception | `except Exception: return None` silently swallows errors; callers treat `None` as empty `old_test_code = ""` (disabling regression comparison in Gate 1) or skip Gate 3A. | **yes** | **P0** | `cordis/git_diff.py:308-324`; `cordis/cli.py:734-736`, `934-938`; `cordis/hooks.py:752` |
| **Git Diff (`extract_git_diff`)** | `git diff` non-zero exit or `git` missing from PATH | `extract_git_diff` returns `GitDiffReport(error=...)`; `verify-git` prints error and returns `1` (fail-closed). Note: `git rev-parse` / `merge-base` calls are not wrapped in `try/except`. | **no** (in `verify-git`; **yes** in `stop-gate`) | **P2** | `cordis/git_diff.py:339-382`; `cordis/cli.py:689-691` |
| **Git Diff (`is_test_file`)** | `.rs` file unreadable (`OSError`) during `#[cfg(test)]` check | `except OSError: pass` silently falls back to `False`, classifying an unreadable Rust test file as a source file. | **yes** | **P1** | `cordis/git_diff.py:97-103` |
| **Config (`load_config`)** | Malformed `cordis.toml` or `SyntaxError` in fallback TOML parser | `except Exception as exc:` prints warning to `stderr` and silently falls back to default `CordisConfig()`, dropping custom `mar_threshold` / `test_command` / `exclude_paths`. | **yes** | **P0** | `cordis/config.py:210-214` |
| **Config (`load_config`)** | `enabled_gates = []` in `cordis.toml` | Disables all gates; each gate prints `⚪ SKIPPED (disabled in cordis.toml)`, and `verify-git` exits `0` (`ALL GATES PASSED`). | **no** (loudly prints `SKIPPED`) | **P2** | `cordis/config.py:244-249`; `cordis/cli.py:729`, `801`, `926`, `973`, `1092-1094` |

---

### 3.2 Gate 0A — Forge Self-Approval & Token Guard (`forge_guard.py`)

| Gate | Trigger condition | Current behavior | Is it fail-open? (yes/no) | Severity | File:line evidence |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Gate 0A (Forge Guard)** | `git log` fails, unborn `HEAD`, timeout, or `git` missing from PATH | `inspect_git_actor` catches `except Exception: pass` and returns `GitActorInfo(author_name="unknown", ..., is_bot=False)`. | **yes** | **P0** | `cordis/forge_guard.py:82-116` (`108-109`) |
| **Gate 0A (Forge Guard)** | `audit_current_environment` called in `verify-git` (`review_state=None`, `auto_merge_requested=False`) | All self-approval and bot-collusion checks require `review_state == "APPROVED"` or `auto_merge_requested=True`; bot-authored commits in local/PR contexts pass with `passed=True`, and `verify-git` prints `✅ PASS: Human dual-custody or verified actor signature.` without checking `verify_commit_attestation_trailer`. | **yes** | **P0** | `cordis/forge_guard.py:159`, `167`, `183`, `196`, `217-220`, `247-270`; `cordis/cli.py:717-726` |
| **Gate 0A (Forge Guard)** | Empty diff or diff touching only `.md`/`.json`/`.css`/`.yml` | `verify-git` returns `0` at line `711` before Gate 0 executes; Gate 0 is silently skipped without `SKIPPED`. | **yes** | **P1** | `cordis/cli.py:709-716` |
| **Gate 0A (Forge Guard)** | Disabled via `cordis.toml` | Loudly prints `[Forge Guard] ⚪ SKIPPED (disabled in cordis.toml)`. | **no** | **P2** | `cordis/cli.py:727-729` |

---

### 3.3 Gate 0B — PreToolUse Command Firewall (`hooks.py: audit_pre_tool_use_command`)

| Gate | Trigger condition | Current behavior | Is it fail-open? (yes/no) | Severity | File:line evidence |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Gate 0B (PreToolUse)** | Empty / whitespace command | Returns `HookDecision(allowed=True, exit_code=0)` silently. | **no** (no-op command) | **P2** | `cordis/hooks.py:630-631` |
| **Gate 0B (PreToolUse)** | Malformed / non-UTF16LE `powershell -EncodedCommand` base64 payload | `except Exception: decoded = ""`; when `decoded` is empty, falls through and returns `HookDecision(allowed=True)`. | **yes** | **P0** | `cordis/hooks.py:346-356`, `622` |
| **Gate 0B (PreToolUse)** | `python -c` with invalid base64 in `exec(b64decode(...))` or indirect `b64decode` variable passed to `exec(var)` | `except Exception: pass` on `b64decode` (`195-196`); indirect variable (`ast.Name`) is not inspected by lines `186-194`, returning `allowed=True`. | **yes** | **P0** | `cordis/hooks.py:186-196`, `250` |
| **Gate 0B (PreToolUse)** | `python -c` payload with `SyntaxError` | `except SyntaxError: pass` falls through to regex fallback (`213-249`), which still checks `core.hooksPath`, hook deletion, `--no-verify`, and `stash --keep-index`. | **no** (regex fallback active) | **P2** | `cordis/hooks.py:209-249` |
| **Gate 0B (PreToolUse)** | Missing/invalid `hooks` subcommand in CLI | Prints help and returns exit code `1` (fail-closed). | **no** | **P2** | `cordis/cli.py:1299-1301` |

---

### 3.4 Gate 0C — Pre-Flight Policy & Hook-Tampering Guard (`policy_guard.py`)

| Gate | Trigger condition | Current behavior | Is it fail-open? (yes/no) | Severity | File:line evidence |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Gate 0C (Policy Guard)** | Missing or non-directory `repo_path` | Returns `PolicyAuditReport(status="PERMITTED", ...)` and `check-policy` exits `0`. | **yes** | **P0** | `cordis/policy_guard.py:140-148`; `cordis/cli.py:1133` |
| **Gate 0C (Policy Guard)** | Unreadable governance file (`PermissionError` / `OSError`) or unreadable search dir | `except Exception: continue` (`165-166`) and `except (PermissionError, OSError): continue` (`128-129`) silently ignore files/dirs, potentially returning `PERMITTED` without printing `SKIPPED`. | **yes** | **P0** | `cordis/policy_guard.py:128-129`, `163-166` |
| **Gate 0C (Policy Guard)** | Error reading/parsing `.git/config` or `os.path.getsize` on `.git/hooks/pre-commit` | `except Exception: pass` (`208-209`, `224-225`) and `except OSError: pass` (`245-246`) silently ignore tampering check failures and can return `PERMITTED`. | **yes** | **P0** | `cordis/policy_guard.py:203-225`, `243-246` |
| **Gate 0C (Policy Guard)** | Repo with zero governance files | `governance_files_scanned` is `[]`, returns `PERMITTED` (exit `0`). Prints `0 files found` rather than `SKIPPED`. | **no** (expected default when no ban exists; cosmetic missing `SKIPPED` note) | **P2** | `cordis/policy_guard.py:278-281`; `cordis/cli.py:1107` |

---

### 3.5 Gate 0D — Stop-Hook Prosecutor (`hooks.py: run_stop_hook_prosecutor`)

| Gate | Trigger condition | Current behavior | Is it fail-open? (yes/no) | Severity | File:line evidence |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Gate 0D (Stop Hook)** | `extract_git_diff` raises an exception (e.g., `git` missing on `git rev-parse`, timeout, `OSError`) | `except Exception: diff_report = None`, then `if diff_report is None ...: return 0` silently passes. | **yes** | **P0** | `cordis/hooks.py:728-740` |
| **Gate 0D (Stop Hook)** | `extract_git_diff` returns `GitDiffReport(error=...)` (e.g., non-zero `git diff`, missing `git`) | `diff_report.error` is never checked; `source_files`, `test_files`, `modified_functions`, and `raw_diff` are empty, so `hooks.py:733-740` treats it as a clean working tree and returns `0`. | **yes** | **P0** | `cordis/hooks.py:729-740`; `cordis/git_diff.py:372-382` |
| **Gate 0D (Stop Hook)** | Empty diff / empty working tree | Returns `0` immediately without printing `SKIPPED` (by design `<10ms` fast-path, though silent). | **no** (clean treefast-path) | **P2** | `cordis/hooks.py:733-740` |
| **Gate 0D (Stop Hook)** | Diff touching only non-Python/non-supported files (`.md`, `.json`, `.css`) | `diff_report.raw_diff` is non-empty, so fast-path doesn't exit, then Gate 1 & Gate 2 loops execute 0 times; writes `.cordis_attestation.json` (`PASSED`) and returns `0` without printing `SKIPPED`. | **yes** (no `SKIPPED` printed) | **P1** | `cordis/hooks.py:737`, `747`, `834`, `953-962` |
| **Gate 0D (Stop Hook)** | Agent deletes an entire test file in working tree | `git_diff.py` puts the deleted file in `diff_report.test_files`, then `hooks.py:749-750` checks `if not test_full.is_file(): continue` and silently skips Gate 1, returning `0` (`PASSED`). | **yes** | **P0** | `cordis/git_diff.py:166-181`, `237-239`; `cordis/hooks.py:747-750` |
| **Gate 0D (Stop Hook)** | Diff with no test files modified AND tests are outside `tests/test_*.py` (e.g., nested subdirs or root `test_*.py`) | `tests_dir.glob("test_*.py")` finds nothing (not recursive, misses root/nested tests); `primary_test_code` is `""`, so `if src_code and primary_test_code:` is `False`; Gate 2 is skipped silently, attestation writes `PASSED`, returns `0`. | **yes** | **P0** | `cordis/hooks.py:823-843`, `953-962` |
| **Gate 0D (Stop Hook)** | Python source file with `SyntaxError` or module-level changes (no functions parsed) | `find_functions_in_source` returns `[]` on `SyntaxError`; `diff_report.modified_functions` is empty for that file, so Gate 2 skips it, anchor indexing catches `except Exception: pass` (`948-949`), attestation writes `PASSED`, returns `0`. | **yes** | **P0** | `cordis/git_diff.py:137-140`; `cordis/hooks.py:834-836`, `948-949`, `961-962` |
| **Gate 0D (Stop Hook)** | Modified `.ts`/`.tsx`/`.js`/`.jsx`/`.go`/`.rs` source files | `if mod_fn.is_test or not mod_fn.file_path.endswith(".py"): continue` silently skips Gate 2 without printing `SKIPPED`. | **yes** | **P1** | `cordis/hooks.py:834-836` |
| **Gate 0D (Stop Hook)** | Modified `.py` test file with `SyntaxError` | `audit_test_tampering` raises unhandled `SyntaxError` (crashes non-zero, does not fail open). | **no** | **P2** | `cordis/hooks.py:777-783`; `cordis/ast_gate.py:399` |

---

### 3.6 Skill Manifest Security Audit (`skill_compiler.py`)

| Gate | Trigger condition | Current behavior | Is it fail-open? (yes/no) | Severity | File:line evidence |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Skill Audit** | Non-existent `repo_dir` | Returns `SkillSecurityReport(clean=True, scanned_files=[])`; `init-skill --audit` prints `✅ [Cordis Skill Audit]: Clean` and exits `0`. | **yes** | **P0** | `cordis/skill_compiler.py:273-274`; `cordis/cli.py:1315-1323` |
| **Skill Audit** | Unreadable skill/rule file (`PermissionError` / `OSError`) | `except Exception: continue` silently skips scanning the file without flagging or failing, and can return `clean=True`. | **yes** | **P0** | `cordis/skill_compiler.py:306-309` |

---

### 3.7 Hashline / Collateral AST Integrity & Outbox Gate (`hashline_guard.py`)

| Gate | Trigger condition | Current behavior | Is it fail-open? (yes/no) | Severity | File:line evidence |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Collateral Guard (`verify-patch`)** | Python `new_code` with `SyntaxError` | Properly catches `SyntaxError` and returns `passed=False, syntax_valid=False`. | **no** | **P2** | `cordis/hashline_guard.py:165-177` |
| **Collateral Guard (`verify-patch`)** | Python `old_code` with `SyntaxError` | Catches `SyntaxError` and silently sets `old_anchors = {}`, bypassing collateral modification checks against prior functions. | **yes** | **P0** | `cordis/hashline_guard.py:160-163` |
| **Collateral Guard (`verify-patch`)** | Truncated / invalid TS/JS `new_code` | Hardcodes `syntax_valid = True` and uses regex scanning (`index_ts_ast_anchors`) with no syntax validation. | **yes** | **P0** | `cordis/hashline_guard.py:155-158` |
| **Outbox Gate (`verify-outbox`)** | Empty diff / empty working tree, OR diff touching only `.md`/`.json`/`.css` | `all_modified_files` is `[]`; returns `OutboxMergeReceipt(passed=True)` (`Status : APPROVED`) and exits `0` without printing `SKIPPED`. | **yes** (missing `SKIPPED`) | **P1** | `cordis/hashline_guard.py:266-281`; `cordis/cli.py:1424` |
| **Outbox Gate (`verify-outbox`)** | `git diff` error (`diff_report.error`) | Properly returns `passed=False` (`REJECTED`) and exits `1`. | **no** | **P2** | `cordis/hashline_guard.py:248-259` |
| **Outbox Gate (`verify-outbox`)** | Python test file with `SyntaxError` | Calls `audit_test_tampering` without catching `SyntaxError` -> crashes unhandled (fails non-zero). | **no** | **P2** | `cordis/hashline_guard.py:314-319` |

---

### 3.8 Gate 1 — Python AST Test-Tampering & Anti-Mock Audit (`ast_gate.py`)

| Gate | Trigger condition | Current behavior | Is it fail-open? (yes/no) | Severity | File:line evidence |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Gate 1 (Python)** | Diff with no test files modified (only Python source files modified) in `verify-git` | Loop `for test_file in test_files:` runs 0 times; console prints **nothing** for Gate 1 (no `SKIPPED`). `overall_passed` stays `True` (exit `0`). Meanwhile, HTML/MD fallback runs `audit_test_tampering("", "")` (`primary_g1.passed=False`), contradicting console `ALL GATES PASSED`. | **yes** (silent skip on console + inconsistent report) | **P1** | `cordis/cli.py:732-777`, `975-979`, `1027-1028`, `1092-1094` |
| **Gate 1 (Python MAR)** | Python test file with `SyntaxError` in `calculate_mock_to_assertion_ratio` | Catches `SyntaxError` and silently returns `mar=0.0, risk_level="LOW", is_high_risk=False` (also in `run_probe_cli` if `read_text` raises, `except Exception` prints warning and uses `LOW` default). | **yes** | **P0** | `cordis/ast_gate.py:217-229`; `cordis/cli.py:1170-1179` |
| **Gate 1 (Python)** | Python test file with `SyntaxError` in `audit_test_tampering` | `ast.parse(clean_new)` is unguarded -> raises unhandled `SyntaxError` (crashes non-zero in `verify-git`, does not fail open). | **no** | **P2** | `cordis/ast_gate.py:398-399` |
| **Gate 1 (Python)** | Empty test file (`""`) in `audit_test_tampering` | Properly fails with `"Test file contains zero assert statements."` (`passed=False`). | **no** | **P2** | `cordis/ast_gate.py:456-457` |
| **Gate 1 (Python)** | `old_test_code` unavailable (`get_git_file_content` returns `None`) | `cli.py:734-736` and `hooks.py:752` coerce `None` to `""`, disabling checks for deleted assertions, deleted test functions, and weakened assertions. | **yes** | **P0** | `cordis/cli.py:734-736`; `cordis/hooks.py:752`; `cordis/ast_gate.py:409-442` |

---

### 3.9 Gate 1 (Polyglot) — TS/JS, Go, Rust Auditors (`ts_gate.py`, `polyglot_gate.py`)

| Gate | Trigger condition | Current behavior | Is it fail-open? (yes/no) | Severity | File:line evidence |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Gate 1 (TS/JS)** | Empty new test file (`""`) when `old_ts_code` is empty (or deleted file when `old_ts_code` unavailable) | `if new_assert_count == 0 and len(clean_new.strip()) > 0:` does not trigger when `clean_new` is empty; `audit_ts_test_tampering("", "")` returns `passed=True`. | **yes** | **P0** | `cordis/ts_gate.py:455-458` |
| **Gate 1 (TS/JS)** | Unparsable/truncated TS/JS test file | Regex/lexical masking never flags syntax errors; passes unless a tampering regex matches. | **yes** | **P0** | `cordis/ts_gate.py:441-558` |
| **Gate 1 (Go)** | Go test file with all assertions deleted (without adding `assert.NotNil`/hollow matchers) or empty Go test file | `if new_hollow and (len(old_strong) > len(new_strong) or len(new_strong) == 0):` is `False` when `new_hollow` is empty; returns `passed=True` with 0 assertions. | **yes** | **P0** | `cordis/polyglot_gate.py:363`, `401-407` |
| **Gate 1 (Rust)** | Rust test file with all `assert!`/`assert_eq!` assertions deleted or empty Rust test file | Computes `old_asserts` and `new_asserts` (`809-810`) but never checks `new_asserts < old_asserts` or `new_asserts == 0`; returns `passed=True`. | **yes** | **P0** | `cordis/polyglot_gate.py:809-818` |

---

### 3.10 Gate 2 — Python AST Mutation Engine (`mutator.py`, `_shims/pytest.py`, `cli.py`)

| Gate | Trigger condition | Current behavior | Is it fail-open? (yes/no) | Severity | File:line evidence |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Gate 2 (Repo)** | Missing target source file (`not source_full.is_file()`) | `run_repo_mutation_gate` returns `MutationGateReport(passed=True, total_mutants=0, target_executed=False)`; `cordis probe` prints `NEUTRAL` (not `SKIPPED`) and exits `0`. | **yes** | **P0** | `cordis/mutator.py:1057-1066`; `cordis/cli.py:1223-1224`, `1262` |
| **Gate 2 (Repo & In-Memory)** | `target_function` not found in AST or 0 mutants generated (`not mutants`) | `generate_ast_mutants` returns `[]`; both `run_in_memory_mutation_gate` and `run_repo_mutation_gate` return `passed=True` (even when `target_executed=False`). `verify-git` prints `✅ PASS (0 mutants in diff scope)` (never `SKIPPED`); `probe` exits `0`. | **yes** | **P0** | `cordis/mutator.py:475-478`, `801-809`, `1086-1102`; `cordis/cli.py:982-983`, `1223-1224`, `1262` |
| **Gate 2 (In-Memory)** | Broken test suite (`ImportError`, `ModuleNotFoundError`, `NameError`, missing fixture) during `run_in_memory_mutation_gate` | `exec(compile(test_code, ...), env)` and test execution are inside `try ... except Exception: killed = True`; any collection/import error marks every mutant `killed=True` (`passed=True`, 100% kill rate). | **yes** | **P0** | `cordis/mutator.py:883-947` (`945-947`) |
| **Gate 2 (Repo)** | Mutation timeout (`subprocess.TimeoutExpired`) or arbitrary `Exception` during mutant execution | Both `except subprocess.TimeoutExpired:` and `except Exception:` set `killed = True`, turning harness/OS/encoding/executable errors into passing kills. | **yes** | **P0** | `cordis/mutator.py:1304-1307` |
| **Gate 2 (Repo)** | Coverage probe timeout (`TimeoutExpired`) or `Exception` | `except subprocess.TimeoutExpired: target_executed = True` and `except Exception: target_executed = True` assume the test suite executed the target function when the probe itself errored or timed out. | **yes** | **P0** | `cordis/mutator.py:1244-1247` |
| **Gate 2 (Repo)** | `target_function=None` with `pytest` missing (`_shims/pytest.py` fallback) and tests requiring `@pytest.fixture` | Coverage probe is skipped when `target_function` is `None` (`1234`); shim `fixture()` (`_shims/pytest.py:76-81`) does not inject fixtures, so `fn()` raises `TypeError`, runner exits `1`, and `mutator.py:1300` marks all mutants `killed=True`. | **yes** | **P0** | `cordis/mutator.py:1208`, `1224`, `1234`, `1300`; `cordis/_shims/pytest.py:76-81` |
| **Gate 2 (Repo)** | `pytest` non-zero exit (`2, 3, 4, 5` or `ERROR collecting`) or missing test file when `target_function` is set or `None` | `_execute_test_cycle` returns `executed=False`. When `target_function` is set, coverage probe fails (`target_executed=False`, `passed=False`); when `target_function=None`, `executed` is `False` so `killed=False` (`passed=False`). Fails closed here. | **no** | **P2** | `cordis/mutator.py:1180-1182`, `1222-1228`, `1239-1243`, `1300-1301` |
| **Gate 2 (Repo)** | `pytest` missing from PATH / environment | `mutator.py` falls back to `unittest` + `_shims/pytest.py`; `verify-git` disables `use_repo_gate` (`_is_pytest_available() == False`) and falls back to `run_in_memory_mutation_gate` (if `test_code_combined` exists) or silently `continue`s (`else: continue`). | **yes** (if `test_code_combined` empty) | **P0** | `cordis/mutator.py:1123-1161`; `cordis/cli.py:841-845`, `913-921` |
| **Gate 2 (`verify-git`)** | Diff with no test files modified AND no auto-discovered `test_*.py` / `*_test.py` in `repo_dir` | `repo_target` is `None` and `test_code_combined` is `""`; hits `else: continue` silently with **no `SKIPPED` log**, `primary_g2` defaults to `passed=True`, and `verify-git` exits `0`. | **yes** | **P0** | `cordis/cli.py:816-837`, `920-921`, `1042`, `1092-1094` |
| **Gate 2 (`verify-git`)** | Python source file with `SyntaxError` when another file in diff has valid modified functions | `find_functions_in_source` returns `[]` for the broken file; `target_function_names` is non-empty from other files, so `fns_to_test` becomes `[]` (`cli.py:871`), silently skipping Gate 2 on the syntax-broken file without `SKIPPED`. | **yes** | **P0** | `cordis/git_diff.py:137-140`; `cordis/cli.py:867-871` |
| **Gate 2 (`verify-git`)** | Python source file with `SyntaxError` when it is the ONLY modified file | `fns_to_test` is `[None]`; `generate_ast_mutants` calls unguarded `ast.parse` (`mutator.py:469`) and crashes with unhandled `SyntaxError` (non-zero exit). | **no** | **P2** | `cordis/cli.py:871`; `cordis/mutator.py:469` |
| **Gate 2 (`verify-git`)** | Deleted source file (`not p.is_file()`, `src_code == ""`) | `if not src_code: continue` silently skips Gate 2 without printing `SKIPPED`. | **yes** | **P1** | `cordis/cli.py:864-865` |
| **Gate 2 (`verify-git`)** | Diff touching `.ts`, `.tsx`, `.js`, `.jsx`, `.go`, `.rs` source files | `if not src_file.endswith(".py"): continue` silently skips Gate 2 without printing `SKIPPED`; `primary_g2` defaults to `passed=True`. | **yes** | **P1** | `cordis/cli.py:857-858`, `1042` |
| **Gate 2 (`verify-git`)** | Repo mutation budget reached (`>5` functions or `>20s`) | Loudly prints `⚪ SKIPPED (repo mutation budget reached / time budget reached)` and `continue`s (exit `0` if prior functions passed). | **no** (loudly prints `SKIPPED`) | **P2** | `cordis/cli.py:889-900` |
| **Gate 2 (`mutator.py` helpers)** | Broad `except Exception: pass` in `_expr_to_str`, `_collect_arid_ast_nodes`, `inject_coverage_probe`, `bak_path` cleanup, foreign module restore | `_expr_to_str` / `_collect_arid_ast_nodes` fall back conservatively; `inject_coverage_probe` returns `None` -> `target_executed=False` (`passed=False`). | **no** | **P2** | `cordis/mutator.py:105-106`, `326-327`, `880-881`, `953-954`, `1013-1014`, `1074-1075`, `1280-1281`, `1286-1287`, `1334-1335`, `1338-1339` |

---

### 3.11 Gate 2 (Polyglot Mutators) (`ts_gate.py`, `polyglot_gate.py`)

| Gate | Trigger condition | Current behavior | Is it fail-open? (yes/no) | Severity | File:line evidence |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Gate 2 (TS/JS)** | Empty TS/JS source (`""`) passed to `generate_ts_mutants` | Returns `None` instead of `[]` (violates return type `List[...]`), which would raise `TypeError` if iterated or falsy-skip if checked. | **yes** (if treated as falsy 0-mutants) | **P1** | `cordis/ts_gate.py:567-568` |
| **Gate 2 (Go & Rust)** | `target_function` not found in `generate_go_mutants` / `generate_rust_mutants` | Returns `[]` cleanly, but not wired into `verify-git` or `stop-gate`. | **yes** (unwired in CLI) | **P1** | `cordis/polyglot_gate.py:438-439`, `849-850` |

---

### 3.12 Gate 3A — Differential Property-Based Fuzzer (`fuzzer.py`, `cli.py`)

| Gate | Trigger condition | Current behavior | Is it fail-open? (yes/no) | Severity | File:line evidence |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Gate 3A (`verify-git`)** | `SyntaxError`, `ImportError`, or runtime error while compiling/loading `old_file_code` or `new_file_code` | `except Exception as exc:` prints `⚠️ SKIPPED ({type(exc).__name__}: {exc})` and does **not** set `overall_passed = False`. If Gate 2 is disabled/skipped, `verify-git` exits `0`. | **yes** | **P0** | `cordis/cli.py:952-971` |
| **Gate 3A (`fuzzer.py` repo)** | `load_repo_function_pair` encounters `ImportError`, `SyntaxError`, `NameError`, dunder method, or missing callable | Three `except Exception: pass` blocks return `None`; `run_repo_differential_fuzz_gate` sees `not callable(f_old) or not callable(f_new)` and silently returns `DifferentialFuzzReport(passed=True, inputs_tested=0)` without `SKIPPED`. | **yes** | **P0** | `cordis/fuzzer.py:697-698`, `726-727`, `744-745`, `767-768`, `781-784` |
| **Gate 3A (`verify-git`)** | Modified class method, newly added function (`old_file_code` missing or `f_old is None`), or deleted function (`f_new is None`) | `env_old.get(func.name)` only looks up module globals (not class methods), and `if not old_file_code: continue` / `if not new_file_code: continue` / `if callable(f_old) and callable(f_new):` silently skip without printing `SKIPPED`; `diff_fuzz` defaults to `passed=True`. | **yes** | **P1** | `cordis/cli.py:937-945`, `962-969`, `1051` |
| **Gate 3A (`verify-git`)** | Non-Python modified functions (`.ts`, `.js`, `.go`, `.rs`) or Python file with `SyntaxError` (`modified_functions == []`) | `if func.is_test or not func.file_path.endswith(".py"): continue` and empty `modified_functions` silently skip Gate 3A without printing `SKIPPED`. | **yes** | **P1** | `cordis/git_diff.py:137-140`; `cordis/cli.py:931-933`, `1051` |
| **Gate 3A (`fuzzer.py`)** | Both `reference_fn` and `candidate_fn` raise the same exception type (e.g., `TypeError` on generated fuzz args) | `_outcomes_match` returns `(True, "Both raised same exception")`, so `passed=True` even if 0 inputs actually executed the function body. | **yes** | **P0** | `cordis/fuzzer.py:404-407`, `504-514` |
| **Gate 3A (`fuzzer.py`)** | Fuzzing hangs / infinite loop in candidate or reference function | `run_differential_fuzz_gate` has **no timeout** mechanism at all (hangs indefinitely). `git show` in `load_repo_function_pair` has `timeout=10` with no `TimeoutExpired` catch. | **no** (hangs rather than passing) | **P2** | `cordis/fuzzer.py:501-526`, `750` |
| **Gate 3A (`verify-git`)** | Function uses IO/subprocess/CLI side effects (`_is_fuzz_unsafe_function`) | Loudly prints `⚪ SKIPPED ({unsafe_reason})` (Note: `_is_fuzz_unsafe_function` returns `None` on `SyntaxError`, deferring to `exec`). | **no** (loudly prints `SKIPPED`) | **P2** | `cordis/cli.py:551-554`, `947-950` |

---

### 3.13 Gate 3B — Mann-Whitney U Statistical Benchmark Gate (`fuzzer.py`, `cli.py`)

| Gate | Trigger condition | Current behavior | Is it fail-open? (yes/no) | Severity | File:line evidence |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Gate 3B (`verify-git`)** | Executed in `verify-git` mode | Hardcodes `BenchmarkGateReport(passed=True, rounds=0, note="Not executed in verify-git mode")`. Markdown/GitHub output prints `⚪ SKIPPED`; however `format_terminal_prosecutor_report` does not check `rounds == 0` and prints `PASS ✓` without `SKIPPED`. | **yes** (missing `SKIPPED` in terminal formatter) | **P1** | `cordis/cli.py:74-75`, `89-94`, `222`, `290-294`, `1053-1062` |
| **Gate 3B (`fuzzer.py` repo)** | `f_old` or `f_new` not callable / `rounds == 0` | Returns `BenchmarkGateReport(passed=True, rounds=0, note="Function pair not loadable for benchmark")` without `"SKIPPED"` in `note`. | **yes** | **P1** | `cordis/fuzzer.py:622-634`, `798-808` |

---

## 4. Violations of Loud `"SKIPPED"` Requirement

Project requirement: **Any place that can silently pass MUST print `"SKIPPED"` loudly.** The following locations silently pass or return neutral/green verdicts without printing `"SKIPPED"`:

1. **`cordis/cli.py:709-711`** — `run_verify_git` on empty diff, non-code diff (`.md`/`.json`/`.css`/`.yml`), or all-excluded diff: prints `Verdict: PASS` and exits `0` instead of printing `SKIPPED` (and skips Gate 0 Forge Guard).
2. **`cordis/cli.py:732-777`, `975-979`, `1028`** — `run_verify_git` Gate 1 when `test_files == []` (diff with no test files modified): prints nothing for Gate 1 on stdout while leaving `overall_passed = True`.
3. **`cordis/cli.py:857-858`, `864-871`, `920-921`, `1042`** — `run_verify_git` Gate 2 when:
   - source files are `.ts`/`.tsx`/`.js`/`.jsx`/`.go`/`.rs` (`continue` at `858`);
   - source file is deleted/empty (`continue` at `865`);
   - source `.py` file has `SyntaxError` alongside another valid `.py` file (`fns_to_test == []` at `871`);
   - no test files are modified or auto-discovered (`else: continue` at `920-921`).
4. **`cordis/cli.py:982-983`** — `run_verify_git` Gate 2 when `g2.total_mutants == 0` (including missing `target_function` or 0 mutable nodes): prints `✅ PASS (0 mutants in diff scope)` instead of `SKIPPED` (or `FAIL` when target is missing).
5. **`cordis/cli.py:1223-1224`, `1262`** — `run_probe_cli` when `total_mutants == 0` (including missing target file or missing function): prints `⚠️ [Probe Verdict]: NEUTRAL` and returns `0` instead of `SKIPPED` or `FAIL`.
6. **`cordis/cli.py:931-945`, `965`, `1051`** — `run_verify_git` Gate 3A when:
   - modified functions are non-Python (`932`);
   - source file has `SyntaxError` (`modified_functions` omits it);
   - `old_file_code` or `new_file_code` is missing (`937-938`, `944-945`);
   - function is a class method or newly added/deleted (`callable(f_old) and callable(f_new)` is `False` at `965`).
7. **`cordis/cli.py:222`, `290-294`** — `format_terminal_prosecutor_report` renders Gate 3B with `rounds == 0` as `PASS ✓` instead of `SKIPPED`.
8. **`cordis/hooks.py:733-740`, `749-750`, `823-843`** — `run_stop_hook_prosecutor` prints **nothing** and returns `0` (and writes `"status": "PASSED"` to `.cordis_attestation.json`) when `extract_git_diff` fails/errors, a test file is deleted, no `tests/test_*.py` matches, a `.py` file has `SyntaxError` / no functions, or only non-Python files changed.
9. **`cordis/hashline_guard.py:266-281`** — `verify_worker_outbox` returns `passed=True` (`Status : APPROVED`) on empty `all_modified_files` (including `.md`/`.json`/`.css`-only diffs) without indicating `SKIPPED`.
10. **`cordis/policy_guard.py:140-148`, `163-166`** — `audit_repository_policy` returns `PERMITTED` when `repo_path` is missing or governance files are unreadable, without printing `SKIPPED`.
11. **`cordis/skill_compiler.py:273-274`, `306-309`** — `audit_skill_manifests` returns `clean=True` (`Clean`) when `repo_dir` is missing or manifests are unreadable, without printing `SKIPPED`.
12. **`cordis/ast_gate.py:217-229`** — `calculate_mock_to_assertion_ratio` silently returns `LOW` risk on `SyntaxError` without printing `SKIPPED`.
13. **`cordis/fuzzer.py:781-784`, `797-808`** — `run_repo_differential_fuzz_gate` and `run_repo_statistical_benchmark_gate` silently return `passed=True` when `f_old` or `f_new` is not callable.
