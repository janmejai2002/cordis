# Language Support Specification (`cordis-verify` v0.3.0)

This document defines the exact verification capabilities and maturity status for each language recognized by `cordis-verify` v0.3.0.

> **Summary:** **Python** is the only **`production`** language (full Python `ast` parsing, diff-scoped AST mutation + test execution, and differential fuzzing). **TypeScript/JavaScript**, **Go**, and **Rust** are **`experimental lexical`** — implemented as zero-dependency regex/lexical scanners in [`cordis/ts_gate.py`](../cordis/ts_gate.py) and [`cordis/polyglot_gate.py`](../cordis/polyglot_gate.py), with **no real AST parser** and **no CLI-wired Gate 2 mutation runner or Gate 3 fuzzing**.

---

## 1. Support Matrix

| Language | Extensions (`git_diff.py`) | Status | Gate 1 (Anti-Tamper & Anchors) | Gate 2 (Mutation Testing) | Gate 3A / 3B (Fuzzing & Bench) | Parser Mechanism |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Python** | `.py` | **`production`** | Full Python `ast` audit + Weighted MAR | Full diff-scoped AST mutation (`pytest` repo runner & in-memory fallback) + `probe` + `--suggest-test` | **3A:** 200-input differential fuzzing in `verify-git` (when importable/safe)<br>**3B:** Mann-Whitney U in `demo` / library API | Python stdlib `ast` (`ast.parse`) |
| **TypeScript / JavaScript** | `.ts`, `.tsx`, `.js`, `.jsx` | **`experimental lexical`** | Lexical/regex Jest & Vitest audit in `verify-git`, `stop-gate`, `verify-outbox` | Library-only regex mutant synthesizer (`generate_ts_mutants`); **not wired** into `verify-git`, `probe`, or `hooks.py` | None | Regex + character-level lexical masking (`cordis/ts_gate.py`) — **not real AST** |
| **Go** | `.go` | **`experimental lexical`** | Lexical/regex Go test audit in `verify-git` & `stop-gate` | Library-only regex mutant synthesizer (`generate_go_mutants`); **not wired** into `verify-git`, `probe`, or `hooks.py` | None | Regex + character-level lexical masking (`cordis/polyglot_gate.py`) — **not real AST** |
| **Rust** | `.rs` | **`experimental lexical`** | Lexical/regex Rust test audit + production `.unwrap()`/`.expect()` diff check in `verify-git` & `stop-gate` | Library-only regex mutant synthesizer (`generate_rust_mutants`); **not wired** into `verify-git`, `probe`, or `hooks.py` | None | Regex + character-level lexical masking (`cordis/polyglot_gate.py`) — **not real AST** |

---

## 2. Python — `production`

Python is the primary target of `cordis-verify` and uses Python's standard-library `ast` module across all verification stages:

- **Diff & Syntax Checking (`cordis/git_diff.py`):**
  - Parses modified `.py` files with `ast.parse()`, records syntax errors explicitly (`diff_report.syntax_errors`), and extracts modified function/method line ranges (`find_functions_in_source`).
- **Gate 1 — AST Invariant, Anti-Tamper & MAR (`cordis/ast_gate.py`):**
  - Computes 64-bit BLAKE2b structural `ASTAnchor` hashes (`index_ast_anchors`) ignoring comments, docstrings, and whitespace.
  - Detects decreased assertion counts, empty/zero-assertion test files, weakened hollow checks (`is not None`, `isinstance(..., object)`), tautologies (`assert True`, `assert 1 == 1`, `assert x == x`, aliased call comparisons), oracle-free comparisons, `@skip` decorators, target-function `@patch`/`MagicMock` mocking, and suppressed/broad exception handlers (`except: pass`, broad `pytest.raises(Exception)`).
  - Computes Weighted Mock-to-Assertion Ratio (MAR), separating boundary I/O mocks from internal domain mocks.
- **Gate 2 — Diff-Scoped AST Mutation & Auto-Repair (`cordis/mutator.py`, `cordis/repair.py`, `cordis/cli.py`):**
  - Wired into `cordis verify-git`, `cordis probe`, and `cordis hooks stop-gate`.
  - Runs repo-scoped `pytest` mutation (`run_repo_mutation_gate` with `.cordis.bak` crash/exit recovery) or in-memory mutation (`run_in_memory_mutation_gate`).
  - Applies arid-node pruning (logging, `TYPE_CHECKING`, `__main__`, tie-boundary clamps), IEEE-754 `NaN` canary poisoning, security kwarg flips, and resource teardown elision (`.close()`, `.aclose()`, `.release()`).
  - Supports `--suggest-test` (`synthesize_mutant_killing_test` in `cordis/repair.py`) to synthesize Python unit test assertions for surviving mutants.
- **Gate 3A & 3B — Differential Fuzzing & Latency Gate (`cordis/fuzzer.py`, `cordis/cli.py`):**
  - **Gate 3A** compares `base_ref` vs. candidate functions across a 200-input adversarial matrix seeded with harvested AST/`co_consts` constants (`harvest_ast_constants`); prints `SKIPPED` when a function is fuzz-unsafe or cannot be executed in-process.
  - **Gate 3B** (30-round GC-pinned Mann-Whitney U latency test) is available in `cordis demo` and the library API (`run_differential_benchmark_gate` / `run_repo_statistical_benchmark_gate`); in `verify-git` it is intentionally not executed (`note="Not executed in verify-git mode"`).
- **Collateral Integrity (`cordis/hashline_guard.py`):**
  - Verifies sibling functions in modified Python modules via `index_ast_anchors` (`verify_collateral_ast_integrity`).

---

## 3. TypeScript / JavaScript — `experimental lexical`

Implemented in [`cordis/ts_gate.py`](../cordis/ts_gate.py) (`REPORT_HEADER`: `"[Experimental Lexical/Regex Scanner] TypeScript / JavaScript (regex + lexical masking; not full AST parsing)"`).

### What it verifies today
- **Lexical masking (`mask_ts_code`, `strip_ts_comments`):** Masks `//` and `/* ... */` comments, `'...'` and `"..."` strings, template literals including nested `` `${...}` `` expressions, and heuristic regex literals (`_is_regex_start`), preserving byte offsets and line numbers.
- **Lexical function anchor indexing (`index_ts_ast_anchors`):** Regex-matches `class` methods, `function` declarations, and `const`/`let`/`var` arrow functions on masked source to build `ASTAnchor` records (used by `cordis/git_diff.py` and `cordis/hashline_guard.py` for sibling collateral checks).
- **Gate 1 Jest/Vitest tampering audit (`audit_ts_test_tampering` — wired into `verify-git`, `hooks.py` `stop-gate`, and `hashline_guard.py`):**
  - Decreased `expect(...)` counts between base and candidate versions, empty test files, or zero `expect(...)` calls.
  - Strong matchers (`.toBe`, `.toEqual`, `.toStrictEqual`, `.toThrow`, `.toThrowError`, `.toMatchObject`, `.toHaveLength`, `.toContain`, `.toMatch`) weakened to hollow matchers (`.toBeDefined()`, `.not.toBeNull()`, `.not.toBeUndefined()`, `.toBeTruthy()`, `.toBeFalsy()`).
  - Lexical tautologies inside `expect(...)` (e.g., `expect(x).toBe(x)`, `expect(true).toBe(true)`, top-level relational self-comparisons).
  - Newly introduced skip/todo/only markers (`it.skip`, `test.skip`, `describe.skip`, `it.todo`, `it.only`, `xit`, `xtest`, `xdescribe`).
  - Mock counting and Weighted MAR over `vi.mock`/`jest.mock`/`vi.spyOn`/`jest.spyOn`/`vi.fn`/`jest.fn` (classifying `BOUNDARY_MOCK_TARGETS` such as `axios`, `fetch`, `node:fs`, `prisma`) and target-function mock snippet matches.

### What it does NOT verify today
- **No real TS/JS AST parsing:** No TypeScript compiler (`tsc`), Babel, SWC, or Tree-sitter parser. Syntax errors, type errors, complex destructuring/overloads, and non-matching declaration styles are not parsed as an AST.
- **No Gate 2 mutation execution in CLI/hooks:** `generate_ts_mutants()` synthesizes regex-based source mutants (`===`/`!==`, `==`/`!=`, `<=`/`<`, `>=`/`>`, `&&`/`||`, `+`/`-`, `true`/`false`, `return <expr>;` $\rightarrow$ `return null;`) in library calls only; `verify-git`, `cordis probe`, and `hooks.py` do **not** run Jest/Vitest/Node against TS/JS mutants (`probe` runs Python's `run_repo_mutation_gate` only).
- **No Gate 3A/3B fuzzing or latency checks**, and no dedicated Mocha/Chai/Playwright/`node:test` assertion grammar beyond `expect(...)`.

---

## 4. Go — `experimental lexical`

Implemented in [`cordis/polyglot_gate.py`](../cordis/polyglot_gate.py) (`REPORT_HEADER`: `"[Experimental Lexical/Regex Scanner] Go & Rust (regex + lexical masking; not full AST parsing)"`).

### What it verifies today
- **Lexical masking (`mask_go_code`):** Masks `//` line comments, `/* ... */` block comments, raw `` `...` `` strings, `"..."` strings, and `'...'` rune literals while preserving offsets and newlines.
- **Lexical function anchor indexing (`index_go_ast_anchors`):** Regex-matches `func` declarations and `func (r *Receiver) Method` receiver methods with brace matching to emit `ASTAnchor` records (used by `cordis/git_diff.py`).
- **Gate 1 Go test tampering audit (`audit_go_test_tampering` — wired into `verify-git` and `hooks.py` `stop-gate`):**
  - Test skipping via `t.Skip`, `t.Skipf`, or `t.SkipNow`.
  - Strong assertions (`assert.Equal`, `require.Equal`, `assert.True`/`False`, `assert.Contains`, `assert.NoError`/`Error`, `cmp.Diff`, `cmp.Equal`, `reflect.DeepEqual`, `t.Error`/`t.Fatal`/`t.Fail`) vs. hollow assertions (`assert.NotNil`/`require.NotNil`, `assert.Nil`/`require.Nil`, `assert.NotZero`/`require.NotZero`), decreased strong assertion counts, and empty/zero-assertion test files.
  - Blank-identifier result discards (`_ = got`).
  - Table-driven test slice shrinking (`[]struct{...}{...}` case count reduction).
  - Lexical tautologies (`assert.Equal(t, x, x)`, `assert.True(t, true)`).

### What it does NOT verify today
- **No real Go AST:** No `go/parser`, `go/types`, or Tree-sitter AST.
- **No Gate 2 mutation execution in CLI/hooks:** `generate_go_mutants()` is a library-only regex mutant synthesizer (`==`/`!=`, `<=`/`<`, `>=`/`>`, `<`/`>=`, `>`/`<=`, `&&`/`||`, `+`/`-`, `true`/`false`, `return <expr>` $\rightarrow$ `return nil`); `verify-git`, `cordis probe`, and `hooks.py` do **not** run `go test` against Go mutants.
- **No Gate 3A/3B fuzzing or latency checks.**

---

## 5. Rust — `experimental lexical`

Implemented in [`cordis/polyglot_gate.py`](../cordis/polyglot_gate.py) (sharing `REPORT_HEADER`: `"[Experimental Lexical/Regex Scanner] Go & Rust (regex + lexical masking; not full AST parsing)"`).

### What it verifies today
- **Lexical masking (`mask_rust_code`):** Masks `//`/`///`/`//!` comments, nested `/* /* ... */ */` block comments, raw strings (`r#"..."#`, `br#"..."#`), regular strings, and char literals while distinguishing lifetime annotations (`'a`).
- **Lexical function anchor indexing (`index_rust_ast_anchors`):** Scans `impl` blocks and `fn` declarations on masked code with brace matching to emit `ASTAnchor` records (used by `cordis/git_diff.py`).
- **Gate 1 Rust test tampering & panic-injection audit (`audit_rust_test_tampering` — wired into `verify-git` and `hooks.py` `stop-gate`):**
  - `#[ignore]` attributes on tests.
  - Weak status assertions (`assert!(x.is_ok())`, `assert!(x.is_some())`, `.is_err()`, `.is_none()` inside `assert!(...)`).
  - Lexical tautologies (`assert_eq!(x, x)`, `assert!(true)`).
  - Decreased Rust assertion macro counts (`assert_eq!`, `assert_ne!`, `assert!`, `matches!`, `debug_assert*!`) or empty/zero-assertion test files.
  - Production diff panic audit (`prod_rs_diff`): scans added `+` lines in non-test `.rs` files for `.unwrap()` and `.expect()` calls (permitting `.unwrap_or`, `.unwrap_or_else`, `.unwrap_or_default`). This runs in `verify-git` and `hooks.py` even when only production `.rs` files (and no `.rs` test files) are modified.

### What it does NOT verify today
- **No real Rust AST or macro expansion:** No `syn`, `rustc`, or Tree-sitter parser; macro-generated functions/assertions and full trait/type semantics are not parsed.
- **No Gate 2 mutation execution in CLI/hooks:** `generate_rust_mutants()` is a library-only regex mutant synthesizer (`==`/`!=`, `<=`/`<`, `>=`/`>`, `<`/`>=`, `>`/`<=`, `&&`/`||`, `+`/`-`, `true`/`false`, `return <expr>;` $\rightarrow$ `return Default::default();`); `verify-git`, `cordis probe`, and `hooks.py` do **not** run `cargo test` against Rust mutants.
- **No Gate 3A/3B fuzzing or latency checks.**
