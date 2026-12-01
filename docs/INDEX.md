# Cordis Documentation Index

Index of every document in `docs/`.

## Getting Started & Reference
- [QUICKSTART.md](QUICKSTART.md) — 60-second installation, `demo`, `init`, and `verify-git` walkthrough.
- [CLI_REFERENCE.md](CLI_REFERENCE.md) — Full CLI reference for `cordis` / `cordis-verify` subcommands and flags.
- [CI_CD_INTEGRATION.md](CI_CD_INTEGRATION.md) — GitHub Actions workflow setup, PR comment output, and ForgeGuard CI configuration.
- [ARCHITECTURE.md](ARCHITECTURE.md) — Technical specification of Gates 0–3, hooks, repair synthesizer, memory ledger, and polyglot scanners.
- [ROADMAP.md](ROADMAP.md) — Planned milestones for Tree-sitter polyglot AST support, hosted execution, and ecosystem integrations.

## Verification Claims, Benchmarks & Audits
- [CLAIMS.md](CLAIMS.md) — Authoritative ledger of verified public claims, reproduction commands, measured values, and retracted claims.
- [BENCHMARKS.md](BENCHMARKS.md) — Reproducible 5-archetype synthetic benchmark results and verified upstream PR statuses.
- [benchmark/BENCHMARK_REPORT.md](benchmark/BENCHMARK_REPORT.md) — Auto-generated benchmark report capturing exact `python -m cordis.cli benchmark` stdout (`scripts/generate_benchmark_report.py`).
- [REAL_GITHUB_BENCHMARK.md](REAL_GITHUB_BENCHMARK.md) — Empirical benchmark notes across shallow-cloned public GitHub repositories.
- [WILD_HUNT_LEDGER.md](WILD_HUNT_LEDGER.md) — Master ledger from the wild invariant hunt across five Python AI/developer repositories.
- [RESEARCH_PAPER.md](RESEARCH_PAPER.md) — Research paper on Counterfeit Red failure modes, reward-hacking, and AST mutation verification.
- [audits/GATE_FAIL_OPEN_AUDIT.md](audits/GATE_FAIL_OPEN_AUDIT.md) — Read-only security audit of Cordis gates for fail-open, silent-pass, and silent-skip edge cases.
- [audits/UPSTREAM_PR_STATUS.md](audits/UPSTREAM_PR_STATUS.md) — Audit of `upstream_prs/` briefs, local patches, and GitHub API status for `#2053`, `#2878`, and `#2912`.

## Upstream OSS Workflow & Governance
- [OSS_PR_PLAN.md](OSS_PR_PLAN.md) — Execution plan and repository selection rules for upstream open-source test-gap contributions.
- [SAFE_OSS_PR_PROTOCOL.md](SAFE_OSS_PR_PROTOCOL.md) — Mandatory pre-submission rules and policy checks for any upstream OSS pull request.

## Proof Engine & PR Candidates (v0.4.0)
- [caught/INDEX.md](caught/INDEX.md) - Which upstream repositories were actually run, which catches survived the full suite, and which were negative or equivalent.
- [caught/python-dotenv.md](caught/python-dotenv.md) - Full-suite survivor in `Literal.__eq__` (behavioural test gap), with reproduction preconditions.
- [caught/sqlite-utils.md](caught/sqlite-utils.md) - Full-suite survivor in `hash_record` key-order handling (behavioural test gap).
- [caught/llm.md](caught/llm.md) - Full-suite survivor in `Template.interpolate` for the empty-string input.
- [caught/packaging.md](caught/packaging.md) - Full-suite survivor that is explicitly labelled an equivalent fast-path mutant, not a test gap.
- [pr-candidates/python-dotenv.md](pr-candidates/python-dotenv.md) - Draft test-only PR for `Literal` equality, with policy, dedupe, and kill-rate evidence. Not submitted.
- [pr-candidates/sqlite-utils.md](pr-candidates/sqlite-utils.md) - Draft test-only PR for `hash_record` key-order invariance. Not submitted.
- [pr-candidates/llm.md](pr-candidates/llm.md) - Draft test-only PR for empty-string preservation in `Template.interpolate`. Not submitted.
- [LAUNCH.md](LAUNCH.md) - One Show HN draft, one r/programming draft, and a human posting checklist.
- [PRODUCT_HUNT.md](PRODUCT_HUNT.md) - Draft Product Hunt listing and launch-day checklist.

## Website, Brand & Outreach
- [DESIGN_BRIEF.md](DESIGN_BRIEF.md) — Phase 1 synthesis and copy/design constraints for the `web/` marketing site.
- [ART_DIRECTION.md](ART_DIRECTION.md) — Art Direction v3 ("The Case File") decision record superseding earlier dark-neon styling.
- [WEBSITE_DEPLOY.md](WEBSITE_DEPLOY.md) — Deployment guide for publishing `web/` to GitHub Pages (`cordis.janmejai.in`).
- [B2B_OUTREACH_KIT.md](B2B_OUTREACH_KIT.md) — Verified-facts B2B outreach and demo messaging kit constrained by `CLAIMS.md`.
- [PILOT_OFFER.md](PILOT_OFFER.md) — $0 14-day design-partner shadow-mode pilot offer, non-blocking CI setup, and honest scope boundaries.
- [DEMO_SCRIPT.md](DEMO_SCRIPT.md) — 60-second live demo script using `demo`, `verify-git`, and `benchmark` with verified numbers.

## Historical Snapshots & Specifications
- [CORDIS_V0.3.0_CORE_ENGINE_CODEBASE.md](CORDIS_V0.3.0_CORE_ENGINE_CODEBASE.md) — Reference snapshot of v0.3.0 core engine source code.
- [CORDIS_WAVE4_UPGRADE_BUNDLE.md](CORDIS_WAVE4_UPGRADE_BUNDLE.md) — Wave 4 upgrade specification covering stream gate, polyglot gate, and invariant hardening.
- [CORDIS_WAVE4_CODE_SNAPSHOT.md](CORDIS_WAVE4_CODE_SNAPSHOT.md) — Wave 4 implementation code snapshot (`stream_gate.py`, `polyglot_gate.py`, and related modules).
