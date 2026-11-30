# Cordis Launch Material (`cordis-verify` v0.4.0)

> **Status:** Draft copy for human review only. Nothing in this file is published or scheduled automatically.

---

## Preamble: What This Is / What This Is Not

### What this is
- Honest launch drafts for **Cordis** (`cordis-verify` v0.4.0, MIT-licensed, live site at `https://cordis.janmejai.in`, PyPI package `cordis-verify`, GitHub repository `janmejai2002/cordis`).
- Copy strictly grounded in [docs/CLAIMS.md](CLAIMS.md) and the verified v0.4.0 facts as of `2026-11-30`.
- A pre-flight checklist so a human reviewer can block posting if any claim drifts or fails local reproduction.

### What this is not
- Not autonomous posting, scheduling, or outreach.
- Not a pitch for a hosted GitHub App or SaaS control plane (Cordis runs locally or inside your own CI runner).
- Not marketing copy with unverified corpus stats, `"0% false positives"` claims, user counts, star counts, or revenue figures.

---

## Show HN Draft (1 of 1)

### Title
```text
Show HN: Cordis - Catch AI PRs that pass CI by faking tests
```
*(59 characters; limit <= 80)*

### Body (plain text)
```text
Hi HN,

I built Cordis (cordis-verify v0.4.0), an MIT-licensed CLI and CI gate that catches AI-generated pull requests that pass CI by faking or weakening tests.

Project link: https://cordis.janmejai.in

The failure mode we kept running into: coding agents can make pytest exit 0 without solving the underlying specification. In practice, that looks like:
- Hardcoded single-input overfits (e.g., special-casing one test input)
- Hollow assertions (weakening an equality check to `is not None`)
- Target mocking (patching the function under test so the test always passes)
- Off-by-one boundary regressions (`>` vs `>=`) uncovered by sparse tests
- Removed validation or edge-case guards (such as negative or NaN inputs)

How Cordis approaches this deterministically:
Cordis runs locally or in your CI runner with zero runtime dependencies (Python 3.11+ uses stdlib `tomllib`, with an optional `tomli` fallback on Python 3.10), zero LLM calls, and zero code egress during verification.

On a Python git diff (`cordis verify-git`), it runs:
- Gate 1: AST test-tampering and Mock-to-Assertion Ratio checks (flagging deleted assertions, weakened hollow checks, tautologies, skipped tests, and target mocking).
- Gate 2: Diff-scoped in-place AST mutation testing against the test suite, with optional `--suggest-test` output for surviving mutants.
- Gate 3A: Differential fuzzing comparing the base ref against the candidate function across edge-case inputs.

Install:
  uv tool install cordis-verify
  pip install cordis-verify

Honest scope and limits:
- Language support: Python 3.10-3.13 is production. TypeScript/JavaScript, Go, and Rust are experimental lexical/regex Gate 1 scanners only (not full AST parsers), and Gate 2 mutation testing is Python-only.
- Synthetic 5-archetype benchmark (`python -m cordis.cli benchmark`): across 5 synthetic test-gaming fixtures, `pytest` catches 0/5, SWE-bench Fail-to-Pass catches 1/5, and Cordis catches 5/5. Note explicitly that this benchmark is synthetic, and the "LLM diff reviewers 0/5" comparison row is a methodological characterization, not an executed tool run.
- Engine suite: 432 unit tests pass (`python -m unittest discover -s tests -q`, verified 2026-11-30 on Python 3.13.4).
- Upstream testing: `anthropics/anthropic-sdk-python#2053` is open and unmerged; `567-labs/instructor#2878` was closed without merge and its test-gap content was consolidated into merged `#2912`. There is no merged standalone PR claim.
- Deployment model: MIT CLI / self-hosted CI runner only; there is no hosted GitHub App.

I would appreciate critical feedback on:
1. False positives you hit when running `cordis verify-git` on real Python PRs.
2. Places where diff-scoped mutation or in-process differential fuzzing refuses or skips functions in real codebases.
3. Missing Python AST anti-tampering patterns you have seen agents produce in practice.
```

---

## Reddit Draft for r/programming (1 of 1)

### Title
```text
Cordis (cordis-verify): Deterministic AST anti-tampering and mutation gate for AI-generated Python PRs
```

### Body
```text
I built Cordis (`cordis-verify` v0.4.0, MIT) to catch a specific failure mode with AI coding agents: pull requests that pass CI by gaming the test suite rather than fixing the code.

Repo: https://github.com/janmejai2002/cordis
Project page: https://cordis.janmejai.in
PyPI: `cordis-verify` (`uv tool install cordis-verify` or `pip install cordis-verify`)

### What it checks
When an agent edits both source and test files (or submits a narrow fix), `pytest` returning 0 does not prove the change is sound. Cordis checks for five failure modes:
1. Hardcoded single-input overfits
2. Hollow assertions (for example, weakening a value check to `is not None`)
3. Target function mocking (patching the function under test)
4. Off-by-one boundary regressions missed by existing tests
5. Removed guards (such as negative or NaN checks)

### How it runs
Everything executes locally or inside your existing CI runner with zero runtime dependencies (Python 3.11+ stdlib `tomllib`, optional `tomli` fallback on 3.10), zero LLM calls, and zero code egress during verification:
- **Gate 1 (AST anti-tamper & MAR):** Compares base and candidate tests for deleted assertions, weakened checks, tautologies, skipped tests, and target-function mocking.
- **Gate 2 (Diff-scoped AST mutation):** Mutates modified Python functions in place and verifies the test suite kills the mutants (can suggest missing assertions via `--suggest-test`).
- **Gate 3A (Differential fuzzing):** Compares the base ref and candidate Python function across generated edge inputs when safe to execute.

### Current limits and verified numbers
- **Language maturity:** Python 3.10-3.13 is production. TypeScript/JavaScript, Go, and Rust support consists of experimental lexical/regex Gate 1 scanners only (not full AST), and Gate 2 mutation testing is Python-only.
- **Synthetic 5-archetype benchmark:** In `python -m cordis.cli benchmark` (synthetic fixtures), `pytest` catches 0/5, SWE-bench Fail-to-Pass catches 1/5, and Cordis catches 5/5. The benchmark is synthetic, and the "LLM diff reviewers 0/5" comparison row is a methodological characterization, not an executed tool run.
- **Test suite:** `python -m unittest discover -s tests -q` passes 432 tests (recorded 2026-11-30 on Python 3.13.4).
- **Upstream PR status:** `anthropics/anthropic-sdk-python#2053` remains open and unmerged; `567-labs/instructor#2878` was closed without merge and consolidated into merged `#2912`. No standalone upstream PR is claimed as merged.
- **No hosted GitHub App:** Runs as an open-source CLI and self-hosted GitHub Action, not a SaaS service.

If you test it on a Python repository, I am especially interested in edge cases where Gate 1 flags legitimate test refactors or where Gate 2/3A skips real-world functions.
```

---

## "Do Not Post If..." Checklist

Do **not** publish either draft if any of the following is true:

- [ ] **Local benchmark not reproduced:** You have not personally run `python -m cordis.cli benchmark` on your own machine from the release commit and observed `pytest 0/5`, SWE-bench Fail-to-Pass `1/5`, and Cordis `5/5`.
- [ ] **Engine test suite fails or count mismatches:** `python -m unittest discover -s tests -q` does not pass (`432` tests OK on Python 3.13.4 as of `2026-11-30`), or the count changed without updating the draft.
- [ ] **Claims drift from `docs/CLAIMS.md`:** Any number, status, or capability statement in the post differs from [docs/CLAIMS.md](CLAIMS.md) or introduces retracted figures (such as `"0% false positives"`, unverified latency numbers, or `"10 upstream patches"`).
- [ ] **Synthetic/characterization caveats are missing or softened:** The post omits that the 5-archetype benchmark is synthetic or presents `"LLM diff reviewers 0/5"` as an executed benchmark run rather than a methodological characterization.
- [ ] **Upstream PR status changed or overstated:** `#2053` or `#2878`/`#2912` status changed without re-checking GitHub, or the text implies a merged standalone PR.
- [ ] **Install or links fail verification:** `uv tool install cordis-verify` / `pip install cordis-verify` does not install `v0.4.0` cleanly, or `https://cordis.janmejai.in` / `https://github.com/janmejai2002/cordis` is unreachable.
- [ ] **Language scope is overstated:** TypeScript/Go/Rust are described as full AST or mutation-tested instead of experimental lexical/regex Gate 1 scanners with Python-only Gate 2 mutation.

---

## Upstream PR Methodology Credit Line

For any future upstream PR where an issue was found using Cordis, use only this single plain line (no pitch, no links, no promo):

```text
Detected with cordis-verify
```
