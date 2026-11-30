# Hosted GitHub App Decision Record (`cordis-verify` v0.3.0)

> **Decision Status:** **Not Built — `design partner / roadmap`**  
> **Current Go-To-Market:** **MIT-licensed core (`cordis-verify`) + shadow-mode pilot** on customer CI runners (not a paid hosted Check-Run service).

---

## 1. Explicit Product State

**A hosted Cordis GitHub App does NOT exist today.**

What is built and shipped in `cordis-verify` v0.3.0 is the MIT-licensed local and CI-runner verification engine:

- **CLI & Python library (`cordis/`):** `cordis verify-git`, `cordis probe`, `cordis init`, `cordis hooks`, `cordis demo`, `cordis benchmark`, and `cordis check-policy` (`pyproject.toml` declares `dependencies = []` on Python 3.11+, with an optional `tomli` fallback on Python 3.10).
- **Self-hosted GitHub Actions integration:** Composite action ([`action.yml`](../action.yml)), example workflow ([`.github/workflows/cordis.yml`](../.github/workflows/cordis.yml)), PR markdown scorecard formatter (`cordis/cli.py`), inline workflow annotations, and SARIF 2.1.0 export (`cordis/annotations.py`).
- **Local agent & git hooks:** Pre-commit and Claude Code `PreToolUse` / `Stop` lifecycle guards (`cordis/hooks.py`).

What does **not** exist in this repository:

- No GitHub App registration, JWT / installation-token auth flow, or OAuth integration.
- No webhook ingestion server, job queue, or multi-tenant execution workers.
- No GitHub Checks API (`check-runs`) publisher service, database-backed tenant control plane, or billing infrastructure.
- [`web/`](../web/) is a static site, not a hosted PR-verification service, and [`ROADMAP.md`](ROADMAP.md) tracks the 1-click GitHub Marketplace App as an unbuilt (`[ ]`) roadmap item.

---

## 2. Go-To-Market Decision: MIT Core + Shadow-Mode Pilot

Rather than launching or selling a paid hosted Check-Run service prematurely, the go-to-market model for `cordis-verify` v0.3.0 is:

1. **MIT Core (`cordis-verify` CLI & GitHub Action):** Teams install `cordis-verify` (`pip install cordis-verify` / `uvx cordis-verify`) or reference [`action.yml`](../action.yml) directly inside their own GitHub Actions runners and local developer environments.
2. **Shadow-Mode Pilot (Design Partners):** Design partners run `cordis verify-git` in non-blocking advisory mode on real pull requests — for example, setting `fail-on-blocked: 'false'` in [`action.yml`](../action.yml) while emitting `$GITHUB_STEP_SUMMARY`, PR comments, or SARIF 2.1.0 output — to audit catch rate, false-positive rate, and runtime overhead before turning on hard branch-protection blocks.
3. **Hosted GitHub App Status — `design partner / roadmap`:** A hosted Check-Run service will only be built if design-partner usage demonstrates clear demand for zero-workflow-edit installation over running inside existing CI runners.

---

## 3. Why Not a Hosted Check-Run Service Today

1. **Gate 2 & Gate 3A require the repository's own test runtime:**
   - Gate 2 (`cordis/mutator.py`) executes the repository's test suite (`pytest` / configured `test_command`) against diff-scoped AST mutants, and Gate 3A (`cordis/fuzzer.py`) imports and executes modified Python functions across a 200-input matrix.
   - A customer's existing CI runner already has the repo's dependencies, system libraries, private package registries, fixtures, and secrets configured. Replicating arbitrary build/test environments in a multi-tenant hosted sandbox is non-trivial infrastructure that does not exist yet.
2. **Zero-egress trust model:**
   - Today, `cordis-verify` runs offline with zero LLM calls, zero external runtime dependencies, and zero source code leaving the customer's machine or CI runner. Offering a hosted service changes the security boundary (source access tokens, ephemeral clones, tenant isolation, retention policies) and requires dedicated operational hardening before charging customers.
3. **Signal validation before control-plane spend:**
   - Running shadow-mode pilots via the MIT Action validates real-world precision across partner repositories immediately without maintaining hosted compute queues.

---

## 4. What Would Be Required to Build a Minimal Check-Run Service Later

If design-partner demand justifies a hosted GitHub App (starting either with Gate 1 static/AST checks only, or full Gate 2/3A execution), a minimal Check-Run service would require building:

1. **GitHub App Identity & Webhook Receiver:**
   - Registered GitHub App with `checks: write`, `pull_requests: read` (and `contents: read`), private-key JWT generation, installation access token exchange, and strict `X-Hub-Signature-256` HMAC verification on `pull_request`, `check_suite`, and `check_run` (`rerequested`) events.
2. **Async Job Queue & Idempotency:**
   - Durable queue keyed by `(installation_id, repository, head_sha)` to deduplicate force-pushes, cancel superseded runs, and respect GitHub API rate limits.
3. **Isolated Ephemeral Execution Sandbox:**
   - Container or microVM workers with strict CPU, memory, wall-clock, and egress-network limits to check out `base_sha` and `head_sha` without cross-tenant leakage.
   - *(Scope boundary)* Gate 1 (`ast_gate.py`, `ts_gate.py`, `polyglot_gate.py`) can run purely on fetched/checked-out source files without executing untrusted repo code, whereas Gate 2 (`mutator.py`) and Gate 3A (`fuzzer.py`) execute untrusted repository code and require full language-toolchain + test-dependency sandboxing.
4. **GitHub Checks API Publisher:**
   - Transition check runs through `queued` $\rightarrow$ `in_progress` $\rightarrow$ `completed` (`success`, `failure`, or `neutral` in shadow mode), converting findings from `cordis/annotations.py` into line-level Check-Run annotations and concise Markdown summaries.
5. **Tenant Config, Retention & Observability:**
   - Respect repository [`cordis.toml`](../README.md#project-configuration-cordistoml--ci) (`exclude_paths`, `mar_threshold`, `enabled_gates`), enforce zero persistent source retention after job completion, and record per-run telemetry and audit logs.
