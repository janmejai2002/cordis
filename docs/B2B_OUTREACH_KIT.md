# Cordis B2B Outreach & Demo Kit

> **Scope & Truthfulness Policy:** Every claim, command, and proof point in this kit is strictly verified from the Cordis codebase (`cordis-verify` v0.3.0). Do **not** add unverified percentages, vanity badges, fabricated customer logos, or unverified runtime claims.

---

## Verified Facts Reference (Use Only These)

- **Architecture:** Zero external runtime dependencies (`dependencies = []` in `pyproject.toml`), pure Python stdlib (Python 3.10+ core, Python 3.11+ for `tomllib` config and `cordis/annotations.py`).
- **Privacy & Cost:** Runs 100% locally / inside your own CI runner with **zero LLM calls**, **zero external API tokens**, and **zero data retention** (no source code ever leaves your repo or runner).
- **What It Catches:**
  - **Gate 0 (`forge_guard.py`, `hooks.py`):** Blocks `--no-verify`, hook tampering, and output suppression in Claude Code `PreToolUse` / `Stop` hooks and git `pre-commit` hooks; checks CI actor provenance.
  - **Gate 1 (`ast_gate.py`):** Python `ast` + BLAKE2b structural anchors detecting deleted/weakened assertions (`assert x is not None`, `assert True`, `assert x == x`), `@pytest.mark.skip`, and high Mock-to-Assertion Ratio (MAR).
  - **Gate 2 (`mutator.py`):** Diff-scoped Python AST mutation gate (repo-scoped `pytest` execution + in-memory mutation fallback with `full_suite_verify=True`) and optional mutant-killing test synthesis (`--suggest-test`).
  - **Gate 3A (`fuzzer.py`):** 200-input differential property fuzzer (`base_ref` vs working tree/`target_ref`) for boundary and single-input overfit detection.
- **CI/CD Native Output:** GitHub Actions composite action (`action.yml`) with PR Markdown scorecards, inline GitHub Actions workflow annotations (`::error` / `::warning` / `::notice`), and **SARIF 2.1.0** export (`cordis/annotations.py` / `sarif-output`) for GitHub Code Scanning.
- **Real Upstream Catches:**
  - `anthropics/anthropic-sdk-python#2053`: Gate 2 caught a surviving mutant in `_sessions_token_from_secret` (`if not isinstance(parsed, dict): return None`) where existing tests checked invalid base64 and plaintext, but never valid base64-encoded non-dict JSON primitives/lists.
  - `567-labs/instructor#2878`: Gate 2 caught 5 surviving boundary/offset/depth mutants in `extract_json_from_codeblock` (1 MiB buffer bound, `index 0` skip on `consumed == 0`, work-budget bounds, and 128-level nesting limit).
- **Zero-Install Tryout:** `uvx cordis-verify verify-git --base-ref HEAD~1` inside a git repo with at least two commits (or from a source checkout: `python -m cordis.cli demo`), `uvx cordis-verify check-policy .` anywhere, or `cordis init` for local hooks + `cordis.toml`.

---

## 1. Cold-Email Sequences (3 Touches Each)

### Sequence A: Seed / Series A CTOs Adopting Cursor, Claude Code, or Antigravity Heavily

#### Touch 1 — Opener
**Subject:** Catching "counterfeit green" tests from Cursor / Claude Code PRs

Hi {{first_name}},

When coding agents hit a tricky edge case, they optimize for one thing: getting `pytest` to exit `0`. In practice that shows up in PR review as weakened assertions (`assert res is not None`), mocked-out internal logic, or single-input overfits that still pass coverage.

We built **Cordis (`cordis-verify`)**, a zero-dependency Python AST + in-memory mutation gate that runs deterministically in CI and locally via `PreToolUse` / `Stop` hooks. Zero LLM calls, zero code leaving your runner.

On real upstream AI SDKs, its diff-scoped mutator caught gaps like a missing non-dict JSON token guard test in `anthropic-sdk-python#2053` and 5 boundary/depth blind spots in `instructor#2878`.

Want to run `uvx cordis-verify verify-git --base-ref HEAD~1` on a recent commit (or from a source checkout: `python -m cordis.cli demo`), or want me to send the 15-line GitHub Actions workflow?

{{sender_name}}

#### Touch 2 — Technical Follow-Up (Day 3–4)
**Subject:** Re: Catching "counterfeit green" tests from Cursor / Claude Code PRs

Hi {{first_name}},

Quick technical note on how Cordis fits next to `pytest` without slowing down your CI pipeline:

1. **Diff-scoped, not repo-wide:** `cordis verify-git --base-ref origin/main` only inspects modified Python files and mutates functions touched in the PR.
2. **Anti-tamper + MAR audit:** Flags deleted assertions, `assert True`, newly added skips, and high mock-to-assertion ratios before a human opens the diff.
3. **Native GitHub output:** Emits inline GitHub Actions annotations, PR scorecard comments, and SARIF 2.1.0 for Code Scanning—with zero external dependencies or API keys.

If your team is already reviewing a lot of agent-authored Python PRs, happy to walk through a real diff on a 15-minute call or send a sample `cordis.toml`.

{{sender_name}}

#### Touch 3 — Breakup (Day 8–10)
**Subject:** Closing the loop on AI PR verification

Hi {{first_name}},

I'll stop nudging here—if agent-authored test quality isn't a bottleneck for {{company}} right now, totally understand.

If it comes up later, `uvx cordis-verify verify-git --base-ref HEAD~1` works offline in any git repo with two or more commits (or from a source checkout: `python -m cordis.cli demo`), and `cordis init` wires up local `pre-commit` and `.claude/settings.json` guards without overwriting existing hooks.

Feel free to reach out anytime.

{{sender_name}}

---

### Sequence B: VP Engineering / Platform Engineering Leads Dealing with Flaky or Hollow AI Tests in CI

#### Touch 1 — Opener
**Subject:** Stopping hollow AI tests before they merge to main

Hi {{first_name}},

Platform teams adopting AI coding tools usually hit the same review tax: PR volume goes up, tests are green, line coverage looks fine—and then bugs slip through because the generated tests either mock the function under test or assert `is not None` instead of behavior.

We built **Cordis (`cordis-verify`)** to gate that deterministically in CI:
- **AST anti-tamper & Mock-to-Assertion Ratio (MAR):** Detects assertion downgrades, tautologies, and over-mocked tests.
- **Diff-scoped AST mutation gate:** Mutates operators and return paths only in changed Python functions (`pytest` or in-memory fallback) to surface surviving mutants.
- **GitHub Actions annotations + SARIF 2.1.0:** Surfaces findings directly on the PR diff and Security tab.

Everything runs in pure Python stdlib on your own runner—no LLM calls, no SaaS proxy, zero data retention.

Open to testing it on one Python repo's PR workflow this week?

{{sender_name}}

#### Touch 2 — Technical Follow-Up (Day 3–4)
**Subject:** Re: Stopping hollow AI tests before they merge to main

Hi {{first_name}},

One detail platform leads usually ask about first is false positives and CI noise.

Two design choices in Cordis specifically address that:
- **Truthful gate reporting:** Gates that don't run (for example, non-Python files or unimportable functions in differential fuzzing) are explicitly reported as `SKIPPED` with a reason—never faked as `PASS`.
- **Full-suite fallback before flagging a survivor:** In-memory mutation verification includes `full_suite_verify=True` so a mutant killed by an integration test elsewhere in the file isn't misreported as a gap.

You can configure `exclude_paths`, `mar_threshold`, and `test_command` in a single `cordis.toml` and wire `action.yml` with `sarif-output` in one step.

Worth a quick look?

{{sender_name}}

#### Touch 3 — Breakup (Day 8–10)
**Subject:** Last note on CI test-quality gating

Hi {{first_name}},

Assuming CI guardrails for AI-authored tests aren't top of the queue for {{company}} this quarter, I'll close the loop here.

Whenever you want a deterministic check against weakened assertions and surviving diff mutants—without sending code to an external LLM—the MIT-licensed CLI is `pip install cordis-verify` (`cordis verify-git --base-ref HEAD~1` in a git repo, or from a source checkout: `python -m cordis.cli demo`).

Best,
{{sender_name}}

---

### Sequence C: DevTools & AI-Agent Startup Founders

#### Touch 1 — Opener
**Subject:** Mutation-testing your SDK / agent edge cases (`instructor#2878` example)

Hi {{first_name}},

When we ran Cordis's diff-scoped Python AST mutation gate across Tier-1 AI tooling repos, two concrete patterns showed up immediately:
- In `567-labs/instructor#2878`, existing tests executed `extract_json_from_codeblock`, yet 5 boundary and depth-limit mutants (1 MiB cap, index 0 offset, 128-level nesting) survived undetected.
- In `anthropics/anthropic-sdk-python#2053`, existing tests missed valid base64-encoded non-dict JSON payloads in `_sessions_token_from_secret`.

Because DevTools and agent frameworks live on parser, retry, and boundary invariants, line coverage alone misses these silent gaps.

**Cordis (`cordis-verify`)** runs zero-dependency Python AST anti-tamper checks, diff-scoped mutation, and 200-input differential fuzzing offline with zero LLM tokens—and outputs GitHub PR annotations + SARIF 2.1.0.

Want me to run `cordis probe` on one critical module in {{company}}'s repo and send you the surviving-mutant report?

{{sender_name}}

#### Touch 2 — Technical Follow-Up (Day 3–4)
**Subject:** Re: Mutation-testing your SDK / agent edge cases

Hi {{first_name}},

To make this concrete: you don't even need to wire CI to test Cordis on a single critical parser or router function.

One CLI command runs the mutation probe locally:
`cordis probe --source path/to/module.py --test tests/test_module.py --func target_fn --suggest-test`

It executes zero LLM calls, keeps all code 100% local, reports any surviving AST mutants, and drafts concrete mutant-killing test assertions with `--suggest-test`.

Happy to run a probe against a public module of yours and share the exact diff if helpful.

{{sender_name}}

#### Touch 3 — Breakup (Day 8–10)
**Subject:** Wrapping up — Cordis (`cordis-verify`)

Hi {{first_name}},

I won't clutter your inbox further. If you ever want an offline, deterministic check on agent-generated PRs or SDK boundary invariants, you can run `uvx cordis-verify verify-git --base-ref HEAD~1` inside any git repo (or from a source checkout: `python -m cordis.cli demo`).

Wishing you and the {{company}} team a smooth ship week.

{{sender_name}}

---

## 2. LinkedIn DM Templates (Strictly Under 350 Characters Each)

### DM 1 — CTO / Eng Lead (AI Coding Agent Adoption)
> **Length:** 345 characters

```text
Hey {{first_name}} — noticed your team ships heavily in Python. We built Cordis (cordis-verify): a zero-dep, offline Python AST + mutation gate that catches weakened assertions, mock abuse, and surviving mutants in AI-authored PRs (zero LLM calls, zero data retention, SARIF 2.1.0). Worth trying `uvx cordis-verify verify-git --base-ref HEAD~1`?
```

### DM 2 — DevTools / AI-Infra Founder (Upstream Catch Proof)
> **Length:** 328 characters

```text
Hi {{first_name}} — built an offline Python AST mutation & anti-tamper gate called Cordis (zero deps, zero LLM calls). It caught real boundary/guard test gaps in instructor#2878 and anthropic-sdk-python#2053 and outputs GitHub inline annotations + SARIF 2.1.0. Open to testing `cordis probe` on a critical module in {{company}}?
```

---

## 3. 60-Second YC / Live-Demo Narrative Script

> **Target pacing:** ~145 words (~55–60 seconds spoken at a natural pace). Pair live with `uvx cordis-verify verify-git --base-ref HEAD~1` (or from a source checkout: `python -m cordis.cli demo`).

**[0:00–0:15 — The Problem]**
"Coding agents like Cursor and Claude Code optimize for one signal: making `pytest` exit zero. When an agent hits an edge case, it can get a green CI check by weakening an assertion to `is not None`, mocking the function under test, or hardcoding one input. Standard CI and line coverage mark that green."

**[0:15–0:35 — The Product & Proof]**
"Cordis is a deterministic prosecutor for AI-authored PRs. Zero external dependencies, pure Python stdlib, zero LLM calls, and zero data leaving your runner. When I run `uvx cordis-verify verify-git --base-ref HEAD~1` (or from a source checkout: `python -m cordis.cli demo`), it audits test diffs for assertion tampering, injects diff-scoped AST mutants into changed functions, and fuzzes 200 boundary inputs against the base commit."

**[0:35–0:50 — Real Signal & Integration]**
"This isn't theoretical—our mutation gate caught real test blind spots upstream in `anthropic-sdk-python#2053` and `instructor#2878`. In CI, `action.yml` posts inline GitHub annotations and SARIF 2.1.0 directly on the PR."

**[0:50–0:60 — Close]**
"One command—`cordis init`—installs local git and Claude Code hooks so hollow tests get caught before human review."
