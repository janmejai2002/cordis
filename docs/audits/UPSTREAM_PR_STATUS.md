# Upstream PR Status & `upstream_prs/` Audit

**Audit Date:** 2026-11-30  
**Scope:** Read-only verification of Cordis's upstream catch claims, `docs/BENCHMARKS.md`, and the `upstream_prs/` directory against authoritative GitHub PR status and repository artifacts.

---

## 1. Upstream Catch Claims — Honest Status Table

Authoritative PR metadata below was retrieved from the GitHub REST API on **2026-11-30** (`#2053`, `#2878`, `#2912`).

| Claim | URL | Live status | Merged? | Evidence in repo | Honest verdict |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **`anthropics/anthropic-sdk-python#2053`** (`_sessions_token_from_secret`, claimed `5/6 -> 6/6` mutant kill delta) | https://github.com/anthropics/anthropic-sdk-python/pull/2053 | **OPEN** (`state=open`, author `janmejai2002`, title `"test(environments): cover non-dict valid JSON secrets in _sessions_token_from_secret"`) | **No** (`merged=false`, `merged_at=null`) | `upstream_prs/08_anthropic_sdk_python_test_gap_pr.md`, `upstream_prs/patches/08_anthropic_sdk_python.patch`, `docs/WILD_HUNT_LEDGER.md` | **Unmerged open PR.** Real submitted PR targeting `src/anthropic/lib/environments/_worker.py`. Claimed `5/6 -> 6/6` delta is supported only by local brief/filtered pytest output (`1 passed, 38 deselected in 0.59s`) and cannot be independently re-verified from this repo without the fork/upstream checkout. |
| **`567-labs/instructor#2878`** (`extract_json_from_codeblock`, claimed `9/14 -> 14/14` mutant kill delta) | https://github.com/567-labs/instructor/pull/2878 | **CLOSED (without merge)** (`state=closed`, `closed_at=2026-11-05`, author `janmejai2002`, title `"test(json): cover 1MB, leading-object offset, and recursion depth boundaries in extract_json_from_codeblock"`) | **No directly** (`merged=false`); **yes indirectly via consolidation** into `#2912` | `upstream_prs/07_instructor_test_gap_pr.md`, `upstream_prs/patches/07_instructor.patch`, `docs/WILD_HUNT_LEDGER.md` | **Closed-unmerged, consolidated into merged `#2912`.** `#2878` itself was closed without being merged, so it must not be presented as a directly merged PR. Its test-gap content was incorporated via consolidation into `567-labs/instructor#2912`. Claimed `9/14 -> 14/14` delta is recorded in repo briefs/ledger (`23 passed -> 29 passed`), not independently re-verifiable from this repo without the upstream checkout. |
| **`567-labs/instructor#2912`** (consolidation PR incorporating `#2878`) | https://github.com/567-labs/instructor/pull/2912 | **MERGED** (`merged=true`, `merged_at=2026-11-05` by `jxnl-oai`, body states `"Consolidates #2700, #2890, #2878."`) | **Yes** (`merged=true`) | `PROGRESS.md`, `docs/OSS_PR_PLAN.md`, `docs/SAFE_OSS_PR_PROTOCOL.md`, `web/index.html` | **True upstream incorporation (indirect).** Confirms `#2878`'s test-gap contribution landed upstream through maintainer consolidation into `#2912` on `2026-11-05`, rather than as a standalone merge of `#2878`. |
| **`docs/BENCHMARKS.md`: "10 production patches verified with 100% mutant kill rates"** | `docs/BENCHMARKS.md` (lines 29, 97–109) | N/A (repo documentation claim) | **0/10 directly merged** (`#2053` open, `#2878` closed-unmerged -> `#2912` merged; 8 others have no submitted PR record in repo) | `upstream_prs/` (10 `.md` briefs + 10 `.patch` files in `upstream_prs/patches/`), `docs/REAL_GITHUB_BENCHMARK.md`, `docs/WILD_HUNT_LEDGER.md` | **Partially unsupported / overstated.** Repo contains 10 local test-diff `.patch` files and 10 `.md` briefs, not 10 merged or verified-submitted upstream PRs; `09_openai_python` reports `9/10` raw kill rate (1 equivalent mutant), not `10/10`; briefs `08` and `09` cite filtered (`deselected`) pytest runs; and none of the 10 deltas can be re-run from this repo alone. |

### Key Clarifications Required for External Claims
1. **`anthropics/anthropic-sdk-python#2053` is OPEN and UNMERGED** (`merged=false`, `merged_at=null`). It must not be described as accepted or merged.
2. **`567-labs/instructor#2878` was CLOSED WITHOUT BEING MERGED** (`merged=false`, `closed_at=2026-11-05`), and its test-gap content was **consolidated into the merged PR `567-labs/instructor#2912`** (`merged=true`, `merged_at=2026-11-05` by `jxnl-oai`, body: `"Consolidates #2700, #2890, #2878."`).

---

## 2. Complete Inventory of `upstream_prs/`

The `upstream_prs/` directory contains **20 files** total: **10 markdown briefs** at the top level and **10 `.patch` files** in `upstream_prs/patches/`.

- **Items `01`–`05`** use draft PR submission templates (`## 1. Upstream GitHub PR Submission Template`) paired with `git format-patch` files containing local commit headers (`From: janmejai2002 <janmejai2002@gmail.com>`, `Date: Tue, 3 Nov 2026`). None contain a GitHub PR number or PR URL.
- **Items `06`–`10`** use PR briefs (`# PR Brief:` / `# Pull Request:`) referencing external `findings/<repo>_fix.patch` paths from `C:\Users\Janmejai\cordis_live_lab` (recorded in `docs/WILD_HUNT_LEDGER.md`), paired with plain `diff --git` patch files in `upstream_prs/patches/` (no commit headers). Only `07` (`#2878`) and `08` (`#2053`) correspond to documented submitted upstream PRs.

| # | Target Repo & Function(s) | Brief File (`upstream_prs/`) | Patch File (`upstream_prs/patches/`) | Artifact Classification | Claimed Mutant Kill Delta | Repo-Recorded PR / Policy Context |
| :-: | :--- | :--- | :--- | :--- | :--- | :--- |
| **01** | `mahmoud/boltons`<br>`clamp()`, `cardinalize()` | `01_boltons_test_gap_pr.md` | `patches/01_boltons.patch` (commit `f0d4082`, base `d31d821`) | **Draft `.md` brief + local `format-patch` file** (no submitted PR recorded) | `clamp`: 2/3 -> 3/3<br>`cardinalize`: 0/3 -> 3/3 | No PR number or URL in repo. |
| **02** | `theskumar/python-dotenv`<br>`Reader.read()`, `parse_key()` | `02_python_dotenv_test_gap_pr.md` | `patches/02_python_dotenv.patch` (commit `a87b476`, base `bad5771`) | **Draft `.md` brief + local `format-patch` file** (no submitted PR recorded) | `read`: 0/4 -> 4/4<br>`parse_key`: 2/4 -> 4/4 | No PR number or URL in repo. |
| **03** | `pallets/click`<br>`_less_uses_raw_mode()` | `03_click_test_gap_pr.md` | `patches/03_click.patch` (commit `b1c74fd`, base `2247b35`) | **Draft `.md` brief + local `format-patch` file** (no submitted PR recorded) | 4/5 -> 5/5 | No PR number or URL in repo. `docs/OSS_PR_PLAN.md` marks `pallets/click` as `BLOCKED_POLICY` (Pallets LLM/AI ban). |
| **04** | `jlowin/fastmcp`<br>`normalize_timeout_to_seconds()`, `paginate_sequence()` | `04_fastmcp_test_gap_pr.md` | `patches/04_fastmcp.patch` (commit `c92a101`, base `588297e`) | **Draft `.md` brief + local `format-patch` file** (no submitted PR recorded) | `normalize_timeout_to_seconds`: 4/5 -> 5/5<br>`paginate_sequence`: 3/4 -> 4/4 | No PR number or URL in repo. `docs/OSS_PR_PLAN.md` lists `jlowin/fastmcp` on its exclusion list (closes unassigned external PRs per `#6227`). |
| **05** | `huggingface/smolagents`<br>`_get_json_schema_type()` | `05_smolagents_test_gap_pr.md` | `patches/05_smolagents.patch` (commit `b5d3c37`, base `96f33fa`) | **Draft `.md` brief + local `format-patch` file** (no submitted PR recorded) | 1/5 -> 5/5 | No PR number or URL in repo. `docs/OSS_PR_PLAN.md` marks `huggingface/smolagents` as `ISSUE_REQUIRED`. |
| **06** | `pydantic/pydantic-ai`<br>`uuid7()` | `06_pydantic_ai_test_gap_pr.md` | `patches/06_pydantic_ai.patch` (plain `diff --git`) | **Draft `.md` brief + local unified `.patch` file** (no submitted PR recorded) | 6/9 -> 9/9 (ledger) / 3 survived -> 9/9 killed (brief) | No PR number or URL in repo. |
| **07** | `567-labs/instructor`<br>`extract_json_from_codeblock()` | `07_instructor_test_gap_pr.md` | `patches/07_instructor.patch` (plain `diff --git`) | **Real submitted PR (`#2878`) + brief + local unified `.patch` file** | 9/14 -> 14/14 (`23 passed -> 29 passed`) | Submitted as `567-labs/instructor#2878`; **closed without merge** on `2026-11-05` and **consolidated into merged `#2912`** on `2026-11-05`. |
| **08** | `anthropics/anthropic-sdk-python`<br>`_sessions_token_from_secret()` | `08_anthropic_sdk_python_test_gap_pr.md` | `patches/08_anthropic_sdk_python.patch` (plain `diff --git`) | **Real submitted PR (`#2053`) + brief + local unified `.patch` file** | 5/6 -> 6/6 (`1 passed, 38 deselected`) | Submitted as `anthropics/anthropic-sdk-python#2053`; currently **OPEN / unmerged** (`merged=false`). |
| **09** | `openai/openai-python`<br>`_retry_delay()` | `09_openai_python_test_gap_pr.md` | `patches/09_openai_python.patch` (plain `diff --git`) | **Draft `.md` brief + local unified `.patch` file** (no submitted PR recorded) | 7/10 -> **9/10** (`1` equivalent mutant; `1 passed, 154 deselected`) | No PR number or URL in repo. `docs/OSS_PR_PLAN.md` places `openai/openai-python` on its exclusion/caution list. |
| **10** | `BerriAI/litellm`<br>`duration_in_seconds()` | `10_litellm_test_gap_pr.md` | `patches/10_litellm.patch` (plain `diff --git`) | **Draft `.md` brief + local unified `.patch` file** (no submitted PR recorded for this patch) | 7/10 -> 10/10 (`49 passed`) | No PR number or URL in `upstream_prs/` for this patch. (Elsewhere, `docs/OSS_PR_PLAN.md` references `litellm#49796` as a narrow-suite false-positive lesson.) |

---

## 3. Assessment of `docs/BENCHMARKS.md`: `"10 upstream patches 100% mutant kill rate"`

`docs/BENCHMARKS.md` states:
- Line 29: `Upstream Test Patches Verified: 10 production patches verified with 100% mutant kill rates.`
- Line 97: `## 📬 Upstream Test Patches (100% Mutant Kill Rate)`
- Lines 99–109: `All 10 verified upstream open-source patches are available in upstream_prs/:` followed by `01_boltons.patch` through `10_litellm.patch`.

Based on the contents of `upstream_prs/`, `docs/WILD_HUNT_LEDGER.md`, `PROGRESS.md`, and the GitHub PR facts, that claim is **not fully supported** as written for five concrete reasons:

1. **Local patches != merged or verified-submitted upstream PRs:** Having 10 `.patch` files in `upstream_prs/patches/` proves only that 10 local test diffs were drafted. Only **2** (`#2053`, `#2878`) have verified PR numbers in this audit: `#2053` remains **open/unmerged**, and `#2878` was **closed-unmerged** and consolidated into `#2912`. `PROGRESS.md` (line 7) explicitly notes `"0 directly merged (1 consolidated into 567-labs/instructor#2912)"`. For the other 8 patches (`01`–`06`, `09`, `10`), the repo provides no PR URL, no submission record, and no upstream review outcome.
2. **Not all 10 report a 100% raw mutant kill rate:** Both `upstream_prs/09_openai_python_test_gap_pr.md` (line 72) and `docs/WILD_HUNT_LEDGER.md` (lines 17, 140) report **9/10 mutants killed** for `openai-python` (`_retry_delay`), leaving 1 surviving mutant (`>` to `>= MAX_RETRY_AFTER_DELAY`, classified in the brief as mathematically equivalent). Reporting `"100% mutant kill rate"` across all 10 omits that `09_openai_python` is 9/10 raw (100% only of mutants judged non-equivalent).
3. **Filtered test runs in briefs `08` and `09`:** `08_anthropic_sdk_python_test_gap_pr.md` records `1 passed, 38 deselected in 0.59s`, and `09_openai_python_test_gap_pr.md` records `1 passed, 154 deselected in 0.22s`. As `docs/OSS_PR_PLAN.md` and `docs/SAFE_OSS_PR_PROTOCOL.md` document (citing `litellm#49796`), filtered single-test `pytest` runs do not prove that a mutant survives or is killed across an entire upstream repository suite.
4. **Not independently re-verifiable from this repo:** Neither the upstream repositories/forks nor the referenced `findings/<repo>_fix.patch` scratch workspace (`C:\Users\Janmejai\cordis_live_lab`) exist inside this repository. None of the 10 kill-rate deltas can be re-executed from this checkout alone.
5. **Minor path discrepancy in `docs/BENCHMARKS.md`:** Lines 99–109 state the `.patch` files are in `upstream_prs/` (e.g., `01_boltons.patch`), whereas they actually reside in `upstream_prs/patches/`.
