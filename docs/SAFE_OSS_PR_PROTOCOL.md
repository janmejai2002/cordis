# Safe Upstream Open-Source PR Protocol

> **Purpose:** Mandatory pre-submission checklist for any upstream open-source pull request created with or informed by Cordis. Every rule below comes directly from real maintainer feedback, bot auto-closures, and false-positive incidents observed during Cordis's upstream audit work.

---

## Non-Negotiable Rules (Hard Stops)

1. **Zero unsolicited PRs on issue-gated or anti-AI repositories.**
2. **Zero unverified surviving-mutant claims** — every candidate gap must survive the target repository's **full** test suite (`full_suite_verify=True` in Cordis + full upstream `pytest` / test run), never just a filtered test file or single test method.
3. **Zero tool-marketing spam** in PR titles, descriptions, code comments, or commit messages.
4. **Zero unrequested refactors** — keep every PR surgical, minimal, and human-reviewed line by line.

---

## Pre-Submission Checklist (Execute in Order)

### Step 1: Governance & Policy Audit (`cordis check-policy`)
Before cloning deeply, designing a patch, or writing a PR brief:

- [ ] Read `CONTRIBUTING.md`, `PULL_REQUEST_TEMPLATE.md`, `AI_POLICY.md` / `POLICY.md`, `GOVERNANCE.md`, and `README.md` in full.
- [ ] Run Cordis's automated governance scraper (`cordis/policy_guard.py`) against the local checkout:
  ```bash
  cordis check-policy /path/to/target-repo
  # or with structured JSON output:
  cordis check-policy --repo /path/to/target-repo --json policy_audit.json
  ```
- [ ] Interpret the verdict strictly:
  - **`BLOCKED_POLICY` (`ai_banned == True`)**: **STOP IMMEDIATELY.** Do not open an issue or PR. Respect explicit project bans on AI-assisted or AI-generated contributions (e.g., Pallets / anti-AI policies).
  - **`ISSUE_REQUIRED` (`issue_required == True`)**: **DO NOT open an unsolicited PR.** Open or link an approved issue first and wait for maintainer confirmation before submitting code.
  - **`PERMITTED`**: Proceed to Step 2, while still honoring any unwritten conventions in recent merged PRs.

> **Why this exists:** Unsolicited PRs without required issue links trigger automated bot closures and maintainer friction—including documented auto-closures for missing issue links and a ban warning received on `fastapi/sqlmodel#2126`.

---

### Step 2: Duplicate & Prior-Art Search (Issues, PRs, Discussions)
Even when `check-policy` returns `PERMITTED`, check whether the topic is already tracked or previously rejected:

- [ ] Search **open AND closed issues** for the target module, function name, and failure mode.
- [ ] Search **open AND closed pull requests** (some maintainers consolidate small test/hardening PRs into tracking PRs, e.g. `567-labs/instructor#2912`).
- [ ] Search **GitHub Discussions** and recent git log (`git log -n 30 --oneline -- <target_file>`) to understand whether the edge case is intentional, deprecated, or actively being rewritten.
- [ ] If an open issue or PR already covers the behavior, comment constructively on that thread instead of opening a competing PR.

---

### Step 3: Full-Suite Mutation & Execution Verification (`full_suite_verify=True`)
Never report or submit a PR based on a narrow or filtered test run alone:

- [ ] Confirm the target function actually executed during the baseline test run (`target_executed == True`).
- [ ] Run Cordis Gate 2 with **`full_suite_verify=True`** (the default in `cordis/mutator.py` `run_in_memory_mutation_gate`) so that if a mutant survives a narrowed test-method/class selection, Cordis falls back to running all remaining `TestCase` methods/classes before declaring a survivor.
- [ ] **Run the target repository's FULL test suite** (e.g., `pytest` across the whole repo, or the exact CI test command from `.github/workflows/`) with **each candidate mutant applied**, before claiming a mutant survived upstream:
  - **Do not** run only `pytest tests/unit/.../test_foo.py -k bar` and assume a mutant is uncovered.
  - Verify whether integration tests, wrapper tests, or parameterized suites in another directory already kill that mutant.
- [ ] Confirm **100% kill rate on all killable mutants** after adding your test (and explicitly identify any equivalent mutant—do not write tautological tests to force an equivalent mutant to fail).
- [ ] Run the repository's linters, type-checkers, and formatters (`ruff`, `mypy`, `pyright`, `black`, etc.) exactly as configured in CI.

> **Why this exists (`litellm#49796` lesson):** Narrowly scoped test selection can miss a test in another method, `TestCase`, or file that invokes the target function indirectly via a wrapper—producing a false-positive "surviving mutant" report. `full_suite_verify=True` and a full-repo test run eliminate this failure mode before you ever waste a maintainer's time.

---

### Step 4: Surgical, Human-Reviewed Diff & Clean PR Hygiene
Before pushing a branch or clicking **Create pull request**:

- [ ] **Surgical diff only:** Inspect `git diff` line by line.
  - Touch only the minimal test file (or bugfix + test) required.
  - Zero unrelated formatting changes, import re-ordering, docstring rewrites, or drive-by refactors.
  - Zero leftover temporary files (`.cordis.bak`, `cordis_report.*`, `policy_audit.json`, scratch scripts).
- [ ] **Human verification of every line:** Read every assertion, fixture, and edge case yourself. Confirm:
  - Tests fail on the broken/mutated behavior and pass on the fixed/real behavior.
  - No `assert x is not None` / tautological `f(x) == f(x)` / over-mocked internals that mask real execution.
  - Tests are deterministic (no wall-clock flakiness, network calls, or hardcoded local paths).
- [ ] **Zero tool-marketing spam in PR text:**
  - Describe the **concrete bug, boundary condition, or missing invariant** in plain engineering terms (`what fails`, `why it matters`, `how the test verifies it`).
  - **Do not** paste promotional banners, product pitches, "Discovered by X" marketing footers, shields/badges, or unrequested links to Cordis.
  - Only mention tools if the repository's PR template explicitly asks for AI/tooling disclosure—and keep disclosure factual and concise.
- [ ] **Exact reproduction evidence:** Include only real, observed command outputs (exact test command and pass count you ran after your final edit).

---

## Final Go / No-Go Sign-Off

Proceed with opening the upstream PR **only if every box below is `YES`**:

| Gate | Requirement | Pass? |
| :--- | :--- | :---: |
| **Policy** | `cordis check-policy` is `PERMITTED` (or required issue is already approved/linked) | [ ] |
| **Deduplication** | No duplicate open/closed issue, PR, or consolidation PR exists | [ ] |
| **Full Suite** | `full_suite_verify=True` AND target repo's full test suite verified against the mutant and the fix | [ ] |
| **Diff Hygiene** | Minimal, surgical diff; zero unrelated edits; zero leftover artifacts | [ ] |
| **PR Copy** | Plain technical explanation; zero tool-marketing spam; only observed test results | [ ] |
