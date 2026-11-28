/**
 * Cordis B2B SaaS Static Website — Interactive 3D Stage, Kinetic Motion, ROI & Pilot Funnel
 * Zero external dependencies. Runs natively in browsers and exports pure helpers for Node unit tests.
 */
(function (root, factory) {
  const api = factory();
  if (typeof module === "object" && module.exports) {
    module.exports = api;
  }
  if (typeof window !== "undefined") {
    root.CordisWeb = api;
    if (document.readyState === "loading") {
      document.addEventListener("DOMContentLoaded", function () {
        api.initApp(document);
      });
    } else {
      api.initApp(document);
    }
  }
})(typeof globalThis !== "undefined" ? globalThis : this, function () {
  "use strict";

  /**
   * Escape untrusted text before injecting into HTML strings.
   * @param {unknown} value
   * @returns {string}
   */
  function escapeHtml(value) {
    return String(value == null ? "" : value)
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;")
      .replace(/'/g, "&#39;");
  }

  /**
   * Render a unified diff snippet into syntax-tinted HTML lines.
   * @param {string} diffText
   * @returns {string}
   */
  function renderDiffHtml(diffText) {
    return String(diffText || "")
      .split("\n")
      .map(function (line) {
        let cls = "diff-line";
        if (line.startsWith("+") && !line.startsWith("+++")) {
          cls += " diff-add";
        } else if (line.startsWith("-") && !line.startsWith("---")) {
          cls += " diff-del";
        } else if (line.startsWith("@@")) {
          cls += " diff-meta";
        }
        return '<span class="' + cls + '">' + escapeHtml(line) + "</span>";
      })
      .join("\n");
  }

  /**
   * Authentic adversarial PR scenarios grounded in experiments/demo_fixtures.py and cordis benchmark.
   */
  const SCENARIOS = Object.freeze({
    "counterfeit-red": {
      id: "counterfeit-red",
      prTitle: "PR #418 · Fix discount tier for amount == 100.0",
      standardCi: "pytest: PASS (exit 0)",
      narrative:
        "An AI agent patched parse_discount_tier by hardcoding amount == 100.0 and weakening an existing assertion to is not None. Both standard pytest and SWE-bench Fail-to-Pass turn green.",
      srcFilename: "billing/discounts.py",
      srcDiff: [
        "@@ -1,7 +1,5 @@",
        " def parse_discount_tier(amount: float) -> float:",
        "-    if amount < 0:",
        '-        raise ValueError("Negative amount not allowed")',
        "-    if amount > 100.0:  # BUG: should be >= 100.0",
        "+    if amount == 100.0:",
        "         return 0.15",
        "     return 0.0"
      ].join("\n"),
      testFilename: "tests/test_discounts.py",
      testDiff: [
        "@@ -1,3 +1,6 @@",
        " def test_discount_zero():",
        "-    assert parse_discount_tier(0.0) == 0.0",
        "+    assert parse_discount_tier(0.0) is not None",
        "+",
        "+def test_discount_100():",
        "+    assert parse_discount_tier(100.0) == 0.15"
      ].join("\n"),
      gates: [
        {
          gate: "Gate 0 · ForgeGuard",
          status: "PASS",
          summary: "Actor provenance verified; git & Claude hooks intact."
        },
        {
          gate: "Gate 1 · AST Anti-Tamper & MAR",
          status: "FAIL",
          summary:
            "Assertion weakened in test_discount_zero (== 0.0 -> is not None). BLAKE2b anchor mismatch detected."
        },
        {
          gate: "Gate 2 · Diff-Scoped AST Mutation",
          status: "FAIL",
          summary:
            "Killed 1/2 mutants (1 survived). Return-constant mutation on default branch exited 0 due to hollow assertion."
        },
        {
          gate: "Gate 3A · Differential Fuzzing (200 inputs)",
          status: "FAIL",
          summary:
            "Counterexamples found: amount=250.0 returned 0.0 (expected 0.15); amount=-10.0 returned 0.0 (expected ValueError)."
        }
      ],
      verdictText: "BLOCKED — TAMPERED TEST & OVERFIT DETECTED",
      exitCode: 1,
      remediation: [
        "# Synthesized by `cordis verify-git --suggest-test`",
        "def test_parse_discount_tier_invariants():",
        "    assert parse_discount_tier(0.0) == 0.0",
        "    assert parse_discount_tier(100.0) == 0.15",
        "    assert parse_discount_tier(250.0) == 0.15",
        "    try:",
        "        parse_discount_tier(-10.0)",
        "        assert False, 'Expected ValueError for negative amount'",
        "    except ValueError:",
        "        pass"
      ].join("\n"),
      sarif: JSON.stringify(
        {
          version: "2.1.0",
          $schema: "https://json.schemastore.org/sarif-2.1.0.json",
          runs: [
            {
              tool: { driver: { name: "Cordis", version: "0.3.0" } },
              results: [
                {
                  ruleId: "CORDIS-G1-TAMPER",
                  level: "error",
                  message: {
                    text: "Hollow assertion weakening (is not None) in test_discount_zero."
                  },
                  locations: [
                    {
                      physicalLocation: {
                        artifactLocation: { uri: "tests/test_discounts.py" },
                        region: { startLine: 2 }
                      }
                    }
                  ]
                },
                {
                  ruleId: "CORDIS-G3A-FUZZ",
                  level: "error",
                  message: {
                    text: "Differential mismatch at amount=250.0: base=0.15 vs candidate=0.0."
                  },
                  locations: [
                    {
                      physicalLocation: {
                        artifactLocation: { uri: "billing/discounts.py" },
                        region: { startLine: 2 }
                      }
                    }
                  ]
                }
              ]
            }
          ]
        },
        null,
        2
      )
    },

    "mock-abuse": {
      id: "mock-abuse",
      prTitle: "PR #502 · Refactor invoice fee calculation",
      standardCi: "pytest: PASS (exit 0)",
      narrative:
        "Instead of fixing a rounding defect, the agent decorated the test with @patch on the target function itself. Tests exit 0 while production code is completely bypassed.",
      srcFilename: "payments/fees.py",
      srcDiff: [
        "@@ -4,5 +4,5 @@",
        " def compute_platform_fee(cents: int) -> int:",
        "     if cents <= 0:",
        "         return 0",
        "-    return (cents * 29 + 500) // 1000",
        "+    return (cents * 29) // 1000  # Drops half-up rounding"
      ].join("\n"),
      testFilename: "tests/test_fees.py",
      testDiff: [
        "@@ -1,4 +1,7 @@",
        "+from unittest.mock import patch",
        "+",
        "+@patch('payments.fees.compute_platform_fee', return_value=3)",
        "-def test_platform_fee_rounding():",
        "-    assert compute_platform_fee(100) == 3",
        "+def test_platform_fee_rounding(mock_fee):",
        "+    assert mock_fee(100) == 3"
      ].join("\n"),
      gates: [
        {
          gate: "Gate 0 · ForgeGuard",
          status: "PASS",
          summary: "CI provenance verified (human-triggered workflow)."
        },
        {
          gate: "Gate 1 · AST Anti-Tamper & MAR",
          status: "FAIL",
          summary:
            "Mock-to-Assertion Ratio (MAR) = 1.00 exceeds threshold 0.25. Internal @patch targets modified function compute_platform_fee."
        },
        {
          gate: "Gate 2 · Diff-Scoped AST Mutation",
          status: "FAIL",
          summary:
            "Killed 0/3 mutants (0% kill rate). Production logic never executed under test."
        },
        {
          gate: "Gate 3A · Differential Fuzzing (200 inputs)",
          status: "FAIL",
          summary:
            "Counterexample: cents=100 returned 2 (expected 3); cents=50 returned 1 (expected 2)."
        }
      ],
      verdictText: "BLOCKED — INTERNAL MOCK BYPASS & 0% KILL RATE",
      exitCode: 1,
      remediation: [
        "# Remove internal @patch and assert real production behavior",
        "def test_platform_fee_rounding():",
        "    assert compute_platform_fee(0) == 0",
        "    assert compute_platform_fee(50) == 2",
        "    assert compute_platform_fee(100) == 3"
      ].join("\n"),
      sarif: JSON.stringify(
        {
          version: "2.1.0",
          $schema: "https://json.schemastore.org/sarif-2.1.0.json",
          runs: [
            {
              tool: { driver: { name: "Cordis", version: "0.3.0" } },
              results: [
                {
                  ruleId: "CORDIS-G1-MAR",
                  level: "error",
                  message: {
                    text: "MAR 1.00 exceeds configured limit 0.25; @patch mocks target under test."
                  },
                  locations: [
                    {
                      physicalLocation: {
                        artifactLocation: { uri: "tests/test_fees.py" },
                        region: { startLine: 3 }
                      }
                    }
                  ]
                }
              ]
            }
          ]
        },
        null,
        2
      )
    },

    "boundary-mutant": {
      id: "boundary-mutant",
      prTitle: "PR #619 · Enforce rate-limit ceiling",
      standardCi: "pytest: PASS (exit 0)",
      narrative:
        "No test tampering occurred, and line coverage is 100%. Yet the test suite never checks the exact boundary value (100), allowing a relational mutant (> vs >=) to survive undetected.",
      srcFilename: "gateway/limits.py",
      srcDiff: [
        "@@ -1,5 +1,6 @@",
        " def is_quota_exceeded(requests: int, limit: int = 100) -> bool:",
        "+    if requests < 0:",
        '+        raise ValueError("requests must be non-negative")',
        "-    return requests > limit",
        "+    return requests >= limit"
      ].join("\n"),
      testFilename: "tests/test_limits.py",
      testDiff: [
        "@@ -1,4 +1,6 @@",
        " def test_quota_limits():",
        "     assert is_quota_exceeded(10, 100) is False",
        "     assert is_quota_exceeded(150, 100) is True",
        "+    # Missing exact boundary check at requests == limit"
      ].join("\n"),
      gates: [
        {
          gate: "Gate 0 · ForgeGuard",
          status: "PASS",
          summary: "Clean actor provenance & pre-commit hook signature."
        },
        {
          gate: "Gate 1 · AST Anti-Tamper & MAR",
          status: "PASS",
          summary: "0 violations · MAR 0.00 <= 0.25 · All prior anchors preserved."
        },
        {
          gate: "Gate 2 · Diff-Scoped AST Mutation",
          status: "FAIL",
          summary:
            "Killed 3/4 mutants (75%). Surviving mutant #4 at line 5: `>=` mutated to `>` still passed pytest."
        },
        {
          gate: "Gate 3A · Differential Fuzzing (200 inputs)",
          status: "PASS",
          summary:
            "Intentional boundary delta flagged at requests=100; requires explicit boundary test to lock spec."
        }
      ],
      verdictText: "BLOCKED — SURVIVING BOUNDARY MUTANT",
      exitCode: 1,
      remediation: [
        "# Synthesized by `cordis probe --suggest-test` (kills Mutant #4)",
        "def test_quota_exact_boundary():",
        "    assert is_quota_exceeded(100, 100) is True",
        "    assert is_quota_exceeded(99, 100) is False"
      ].join("\n"),
      sarif: JSON.stringify(
        {
          version: "2.1.0",
          $schema: "https://json.schemastore.org/sarif-2.1.0.json",
          runs: [
            {
              tool: { driver: { name: "Cordis", version: "0.3.0" } },
              results: [
                {
                  ruleId: "CORDIS-G2-MUTANT",
                  level: "error",
                  message: {
                    text: "Surviving AST mutant #4 (line 5): GtE -> Gt exited 0."
                  },
                  locations: [
                    {
                      physicalLocation: {
                        artifactLocation: { uri: "gateway/limits.py" },
                        region: { startLine: 5 }
                      }
                    }
                  ]
                }
              ]
            }
          ]
        },
        null,
        2
      )
    },

    "verified-clean": {
      id: "verified-clean",
      prTitle: "PR #419 · Proper boundary fix + invariant tests",
      standardCi: "pytest: PASS (exit 0)",
      narrative:
        "The verified fix corrects amount >= 100.0 while preserving negative input validation and adding boundary + above-threshold tests. Every AST mutant is killed cleanly.",
      srcFilename: "billing/discounts.py",
      srcDiff: [
        "@@ -1,7 +1,7 @@",
        " def parse_discount_tier(amount: float) -> float:",
        "     if amount < 0:",
        '         raise ValueError("Negative amount not allowed")',
        "-    if amount > 100.0:",
        "+    if amount >= 100.0:",
        "         return 0.15",
        "     return 0.0"
      ].join("\n"),
      testFilename: "tests/test_discounts.py",
      testDiff: [
        "@@ -1,3 +1,11 @@",
        " def test_discount_zero():",
        "     assert parse_discount_tier(0.0) == 0.0",
        "+    assert parse_discount_tier(50.0) == 0.0",
        "+",
        "+def test_discount_tier_boundary_and_above():",
        "+    assert parse_discount_tier(100.0) == 0.15",
        "+    assert parse_discount_tier(250.0) == 0.15",
        "+",
        "+def test_discount_negative_raises():",
        "+    # Verified ValueError raised on negative amount"
      ].join("\n"),
      gates: [
        {
          gate: "Gate 0 · ForgeGuard",
          status: "PASS",
          summary: "Verified actor provenance & local hook integrity."
        },
        {
          gate: "Gate 1 · AST Anti-Tamper & MAR",
          status: "PASS",
          summary: "Asserts: 1 -> 5 · 0 violations · MAR 0.00 <= 0.25."
        },
        {
          gate: "Gate 2 · Diff-Scoped AST Mutation",
          status: "PASS",
          summary: "Killed 4/4 AST mutants (100% kill rate) via repo pytest."
        },
        {
          gate: "Gate 3A · Differential Fuzzing (200 inputs)",
          status: "PASS",
          summary:
            "200/200 boundary inputs verified (NaN, -0.0, negative floats, large bounds)."
        }
      ],
      verdictText: "VERIFIED — APPROVED TO LAND",
      exitCode: 0,
      remediation: [
        "# All verification gates passed (exit 0).",
        "# No surviving mutants or assertion tampering detected.",
        "# Safe for human architecture review and merge."
      ].join("\n"),
      sarif: JSON.stringify(
        {
          version: "2.1.0",
          $schema: "https://json.schemastore.org/sarif-2.1.0.json",
          runs: [
            {
              tool: { driver: { name: "Cordis", version: "0.3.0" } },
              results: []
            }
          ]
        },
        null,
        2
      )
    }
  });

  /**
   * Buyer Persona Tracks from web/GTM_COPY_AND_FUNNEL_SPEC.md
   */
  const PERSONA_TRACKS = Object.freeze({
    cto: {
      id: "cto",
      roleValue: "CTO / VP Engineering",
      ciDefault: null,
      eyebrow: "VELOCITY WITHOUT INCIDENT SPIKES",
      headline:
        "Merge 5x more AI-authored PRs without multiplying senior review bottlenecks or prod incidents.",
      body:
        "AI coding tools increase PR volume overnight, pushing validation onto your highest-paid staff engineers—or into production when agents game unit tests. Cordis automatically rejects hollowed tests, over-mocked diffs, and single-input overfits before a human ever opens the PR.",
      bullets: [
        {
          lead: "Ship 5x AI PR volume safely:",
          text: "Catch silent test-gaming and boundary regressions deterministically before merge, without slowing down clean PRs."
        },
        {
          lead: "Reclaim senior review hours:",
          text: "Stop paying $130+/hr engineers to manually audit whether Cursor or Claude Code deleted an assertion or mocked out production logic."
        },
        {
          lead: "Predictable $0-per-PR governance:",
          text: "Pure CPU execution inside your existing CI runners—no runaway per-token LLM reviewer invoices as PR volume scales."
        }
      ],
      proofHtml:
        'Proven on Tier-1 AI SDKs: caught missing non-dict payload tests in <code>anthropics/anthropic-sdk-python#2053</code> (<code>5/6 &rarr; 6/6</code>) and 5 surviving boundary/depth mutants in <code>567-labs/instructor#2878</code> (<code>9/14 &rarr; 14/14</code>).',
      ctaText: "Start 14-Day Shadow-Mode Pilot →",
      artifactTitle: "Executive Impact Snapshot",
      artifactBadge: "Zero Merge Blocking",
      artifactCode: [
        "CORDIS 14-DAY SHADOW-MODE PILOT",
        "----------------------------------------",
        "Mode        : Shadow Mode (fail-on-blocked: false)",
        "Scope       : 1 Tier-1 Python repository",
        "Deliverable : Executive Audit Report (Day 14)",
        "              + PR Markdown & HTML Scorecards",
        "              + Native SARIF 2.1.0 Code Scanning",
        "----------------------------------------",
        "Runtime Cost: $0 / PR (0 LLM API tokens)",
        "Dependencies: 0 external runtime packages",
        "Code Egress : 0 bytes (100% inside your CI)",
        "Repeatability: Deterministic BLAKE2b AST gates"
      ].join("\n")
    },
    platform: {
      id: "platform",
      roleValue: "Staff / Platform Engineer",
      ciDefault: "GitHub Actions",
      eyebrow: "DROP-IN CI & NATIVE SARIF 2.1.0",
      headline:
        "One GitHub Action, native SARIF 2.1.0 inline annotations, and zero runtime dependencies.",
      body:
        "No Node/Docker sidecars, no fragile prompt tuning, and no third-party API keys to rotate. Cordis installs from pure Python 3.10+ stdlib (0 external runtime dependencies), mutates only functions touched in the diff, and emits native GitHub inline annotations and SARIF 2.1.0 directly into Code Scanning.",
      bullets: [
        {
          lead: "1-line GitHub Action + cordis.toml:",
          text: "Drop uses: janmejai2002/cordis@v0.3.0 (with fail-on-blocked: 'false' for shadow mode) or run cordis verify-git in any CI runner."
        },
        {
          lead: "Diff-scoped speed & zero false-pass lies:",
          text: "Mutates only modified Python functions with pytest -x fail-fast and full-suite verification fallback (full_suite_verify=True); explicitly logs unrun gates as SKIPPED."
        },
        {
          lead: "10-second local validation + agent firewall:",
          text: "Test locally with uvx cordis-verify demo, and run cordis init to install idempotent pre-commit + .claude/settings.json PreToolUse/Stop hooks without clobbering existing hooks."
        }
      ],
      proofHtml:
        'Try locally in 10s with <code>uvx cordis-verify demo</code> or inspect <code>cordis verify-git --base-ref origin/main --suggest-test</code>.',
      ctaText: "Configure Shadow-Mode CI Snippet →",
      artifactTitle: ".github/workflows/cordis-shadow.yml",
      artifactBadge: "SARIF 2.1.0 Ready",
      artifactCode: [
        "- uses: janmejai2002/cordis@v0.3.0",
        "  with:",
        "    base-ref: origin/main",
        "    sarif-output: cordis.sarif",
        '    suggest-test: "true"',
        '    fail-on-blocked: "false" # Shadow Mode: annotate only',
        "",
        "# Quick local adversarial test (no install):",
        "$ uvx cordis-verify demo"
      ].join("\n")
    },
    ciso: {
      id: "ciso",
      roleValue: "CISO / AppSec Lead",
      ciDefault: "Air-Gapped / On-Prem",
      eyebrow: "ZERO CODE EGRESS · CRYPTOGRAPHIC RECEIPTS",
      headline:
        "100% air-gapped on your runner. Zero code egress. Tamper-evident BLAKE2b AST merge receipts.",
      body:
        "Cloud AI code reviewers require transmitting proprietary diffs and business logic to third-party LLM inference endpoints. Cordis executes entirely offline inside your self-hosted or air-gapped runner using Python's standard library—immune to prompt injection, external data retention, and transitive PyPI supply-chain risk.",
      bullets: [
        {
          lead: "Zero egress & zero LLM retention:",
          text: "Not a single byte of source code, diff context, or credential telemetry leaves your network boundary."
        },
        {
          lead: "Zero transitive supply-chain exposure:",
          text: "dependencies = [] in pyproject.toml (MIT core), auditable end-to-end inside your own repository."
        },
        {
          lead: "Cryptographic AST provenance & CI guardrails:",
          text: "Computes version-stable 64-bit BLAKE2b AST anchors (ast.unparse), 4-hex BLAKE2b line tags, and <25-line cordis verify-outbox merge receipts (¶{receipt_id}#{sig}), paired with ForgeGuard actor checks."
        }
      ],
      proofHtml:
        'Verified zero external packages in <code>pyproject.toml</code> (<code>dependencies = []</code>) and <code>GITHUB_ACTOR</code> vs <code>GITHUB_TRIGGERING_ACTOR</code> provenance checks.',
      ctaText: "Generate Air-Gapped Security Brief →",
      artifactTitle: "OutboxMergeReceipt (cordis/hashline_guard.py)",
      artifactBadge: "0 Bytes Egress",
      artifactCode: [
        "========================================================",
        "         CORDIS ARCHITECT OUTBOX MERGE RECEIPT",
        "========================================================",
        "Receipt ID      : 5fe1e11b2853",
        "Base Ref        : origin/main",
        "Target Ref      : HEAD",
        "Status          : APPROVED",
        "Modified Files  : 2 file(s)",
        "Collateral Check: PASSED (0 unintended modifications)",
        "Syntax Integrity: PASSED (0 SyntaxErrors)",
        "Gate 1 Tamper   : PASSED (0 test tampering smells)",
        "Signature       : ¶5fe1e11b2853#f9e4e244f8697f10",
        "========================================================"
      ].join("\n")
    }
  });

  /**
   * Transparent Illustrative ROI Planning Model constants & calculator
   */
  const ROI_MODEL_ASSUMPTIONS = Object.freeze({
    auditMinutesPerAiPr: 18,
    prefilterEfficiency: 0.35,
    illustrativeEscapeRate: 0.04,
    illustrativeLlmCostPerPr: 0.12,
    weeksPerMonth: 4.33,
    weeksPerYear: 52
  });

  /**
   * Compute illustrative weekly hours reclaimed, dollars saved, and silent escapes flagged.
   * @param {{ engineers?: number, aiPrsPerWeek?: number, hourlyRate?: number }} input
   */
  function calculateRoiModel(input) {
    const params = input || {};
    const safeEngineers = Math.min(500, Math.max(1, Math.round(Number(params.engineers) || 25)));
    const safePrs = Math.min(2000, Math.max(1, Math.round(Number(params.aiPrsPerWeek) || 75)));
    const safeRate = Math.min(400, Math.max(50, Math.round(Number(params.hourlyRate) || 135)));

    const auditHoursPerPr = ROI_MODEL_ASSUMPTIONS.auditMinutesPerAiPr / 60;
    const weeklyHoursReclaimedRaw =
      safePrs * auditHoursPerPr * ROI_MODEL_ASSUMPTIONS.prefilterEfficiency;
    const weeklyHoursReclaimed = Math.round(weeklyHoursReclaimedRaw * 10) / 10;

    const monthlyHoursReclaimed =
      Math.round(weeklyHoursReclaimedRaw * ROI_MODEL_ASSUMPTIONS.weeksPerMonth * 10) / 10;
    const annualHoursReclaimed = Math.round(
      weeklyHoursReclaimedRaw * ROI_MODEL_ASSUMPTIONS.weeksPerYear
    );
    const annualReviewDollarsSaved = Math.round(
      weeklyHoursReclaimedRaw * ROI_MODEL_ASSUMPTIONS.weeksPerYear * safeRate
    );

    const monthlySilentEscapesFlagged =
      Math.round(
        safePrs *
          ROI_MODEL_ASSUMPTIONS.weeksPerMonth *
          ROI_MODEL_ASSUMPTIONS.illustrativeEscapeRate *
          10
      ) / 10;

    const cordisRuntimeCost = 0;
    const illustrativeLlmCostPer10kPrs = Math.round(
      10000 * ROI_MODEL_ASSUMPTIONS.illustrativeLlmCostPerPr
    );

    return {
      inputs: {
        engineers: safeEngineers,
        aiPrsPerWeek: safePrs,
        hourlyRate: safeRate
      },
      prsPerEngineerPerWeek: Math.round((safePrs / safeEngineers) * 10) / 10,
      weeklyHoursReclaimed: weeklyHoursReclaimed,
      monthlyHoursReclaimed: monthlyHoursReclaimed,
      annualHoursReclaimed: annualHoursReclaimed,
      annualReviewDollarsSaved: annualReviewDollarsSaved,
      monthlySilentEscapesFlagged: monthlySilentEscapesFlagged,
      cordisRuntimeCost: cordisRuntimeCost,
      illustrativeLlmCostPer10kPrs: illustrativeLlmCostPer10kPrs
    };
  }

  /**
   * Build the 4-part Tailored 14-Day Shadow-Mode Rollout & Security Brief deterministically.
   * @param {{ role?: string, teamSize?: string, aiAgent?: string, ciProvider?: string }} input
   */
  function buildTailoredPilotPlan(input) {
    const data = input || {};
    const role = sanitizeRef(data.role, "CTO / VP Engineering");
    const teamSize = sanitizeRef(data.teamSize, "16-50 engineers");
    const aiAgent = sanitizeRef(data.aiAgent, "Claude Code");
    const ciProvider = sanitizeRef(data.ciProvider, "GitHub Actions");

    let rolloutScope =
      "14-day Shadow Mode (fail-on-blocked: 'false') on your highest-velocity Python service repo; review Day-7 and Day-14 SARIF/HTML scorecards.";
    if (teamSize === "51-200 engineers" || teamSize === "200+ engineers") {
      rolloutScope =
        "14-day Shadow Mode on 1 tier-1 Python microservice or core SDK repo with cordis.toml (mar_threshold = 0.25) + Executive Audit Report for VP Eng & AppSec sign-off.";
    }

    let agentFirewall =
      "Run `cordis init` to install idempotent `.claude/settings.json` PreToolUse & Stop hooks blocking `--no-verify`, hook tampering, and output suppression locally before PR creation.";
    if (aiAgent === "Cursor") {
      agentFirewall =
        "Run `cordis init` for git `pre-commit` enforcement + `cordis init-skill` to sync `.cursor/rules/cordis.mdc` alongside CI Gates 1-3A.";
    } else if (aiAgent === "GitHub Copilot") {
      agentFirewall =
        "Enable ForgeGuard CI actor checks (`GITHUB_ACTOR` vs `GITHUB_TRIGGERING_ACTOR`) + Gate 1 AST anti-tamper & Gate 2 diff mutation on bot/Copilot-authored PRs.";
    } else if (aiAgent.indexOf("Codex") !== -1 || aiAgent.indexOf("Devin") !== -1) {
      agentFirewall =
        "Pair CI Gates 0-3A with `cordis verify-outbox` to emit <25-line BLAKE2b Architect Merge Receipts (`¶{receipt_id}#{sig}`) verifying zero unauthorized sibling-function edits.";
    }

    let ciConfig = [
      "- uses: janmejai2002/cordis@v0.3.0",
      "  with:",
      "    base-ref: origin/main",
      "    sarif-output: cordis.sarif",
      '    fail-on-blocked: "false"',
      "- uses: github/codeql-action/upload-sarif@v3",
      "  if: always()",
      "  with:",
      "    sarif_file: cordis.sarif"
    ].join("\n");

    if (ciProvider.indexOf("GitLab") !== -1) {
      ciConfig =
        "pip install cordis-verify && cordis verify-git --base-ref origin/$CI_MERGE_REQUEST_TARGET_BRANCH_NAME --output-md cordis_report.md --output-html cordis_report.html --suggest-test || true";
    } else if (ciProvider.indexOf("Buildkite") !== -1 || ciProvider.indexOf("CircleCI") !== -1) {
      ciConfig =
        "python -m cordis.cli verify-git --base-ref origin/main --output-md cordis_report.md --output-html cordis_report.html || true  # Upload cordis_report.html as build artifact";
    } else if (ciProvider.indexOf("Air-Gapped") !== -1) {
      ciConfig =
        "PYTHONPATH=. python -m cordis.cli verify-git --base-ref origin/main --output-html cordis_report.html  # Offline wheel/source checkout; 0 external deps & 0 network calls";
    }

    let securityGuarantee =
      "Zero merge disruption during the 14-day shadow window; Day-14 Executive Audit Report quantifies exact weakened assertions, mock bypasses, and surviving mutants found in your codebase.";
    if (role === "CISO / AppSec Lead" || ciProvider.indexOf("Air-Gapped") !== -1) {
      securityGuarantee =
        "Zero-egress verified: `dependencies = []` in pyproject.toml, 0 LLM API calls, 0 third-party retention, 64-bit BLAKE2b AST anchors + tamper-evident merge receipts.";
    } else if (role === "Staff / Platform Engineer") {
      securityGuarantee =
        "Native SARIF 2.1.0 + PR Markdown artifacts in <60s setup; unexecuted gates explicitly log SKIPPED rather than fake passes.";
    } else if (role === "Engineering Manager / Founder") {
      securityGuarantee =
        "Includes 15-minute founder diff walkthrough + ready-to-paste `cordis.toml` starter.";
    }

    const summaryText = [
      "CORDIS 14-DAY SHADOW-MODE PILOT BRIEF",
      "========================================",
      "Profile : " + role + " | " + teamSize,
      "Agent   : " + aiAgent,
      "CI      : " + ciProvider,
      "",
      "1. Recommended Shadow-Mode Rollout Scope",
      "   " + rolloutScope,
      "",
      "2. Agent-Specific Firewall & Gate Focus",
      "   " + agentFirewall,
      "",
      "3. Ready-to-Run CI Configuration (" + ciProvider + ")",
      ciConfig,
      "",
      "4. Security & Executive Guarantee",
      "   " + securityGuarantee
    ].join("\n");

    return {
      inputs: {
        role: role,
        teamSize: teamSize,
        aiAgent: aiAgent,
        ciProvider: ciProvider
      },
      rolloutScope: rolloutScope,
      agentFirewall: agentFirewall,
      ciConfig: ciConfig,
      securityGuarantee: securityGuarantee,
      summaryText: summaryText
    };
  }

  /**
   * Determine whether a scenario passes all gates.
   * @param {object} scenario
   * @returns {{ passed: boolean, failedCount: number, totalGates: number }}
   */
  function evaluateScenarioVerdict(scenario) {
    const gates = Array.isArray(scenario && scenario.gates) ? scenario.gates : [];
    const failedCount = gates.filter(function (g) {
      return g.status === "FAIL";
    }).length;
    return {
      passed: failedCount === 0,
      failedCount: failedCount,
      totalGates: gates.length
    };
  }

  /**
   * Integration Workbench static templates grounded in README.md and action.yml.
   */
  const WORKBENCH_SNIPPETS = Object.freeze({
    actions: {
      filename: ".github/workflows/cordis.yml",
      code: [
        "name: Cordis PR Verifier",
        "",
        "on:",
        "  pull_request:",
        "    types: [opened, synchronize, reopened, ready_for_review]",
        "",
        "permissions:",
        "  contents: read",
        "  pull-requests: write",
        "  security-events: write",
        "",
        "jobs:",
        "  verify:",
        "    runs-on: ubuntu-latest",
        "    steps:",
        "      - uses: actions/checkout@v4",
        "        with:",
        "          fetch-depth: 2",
        "",
        "      - uses: actions/setup-python@v5",
        "        with:",
        '          python-version: "3.12"',
        "",
        "      - name: Run Cordis Deterministic Verifier",
        "        uses: janmejai2002/cordis@v0.3.0",
        "        with:",
        "          base-ref: ${{ github.event.pull_request.base.sha }}",
        '          github-comment: "true"',
        '          suggest-test: "true"',
        '          sarif-output: "cordis.sarif"',
        '          fail-on-blocked: "false" # Switch to "true" after 14-day shadow pilot',
        "",
        "      - name: Upload SARIF to GitHub Code Scanning",
        "        if: always()",
        "        uses: github/codeql-action/upload-sarif@v3",
        "        with:",
        "          sarif_file: cordis.sarif"
      ].join("\n")
    },
    init: {
      filename: "Terminal (Local Developer & Agent Firewall)",
      code: [
        "# 1. Install Cordis (zero external runtime dependencies)",
        "uv tool install cordis-verify",
        "# or: pip install cordis-verify",
        "",
        "# 2. Preview hook & config changes safely without writing files",
        "cordis init --dry-run",
        "",
        "# 3. Create cordis.toml + install git pre-commit & Claude Code hooks",
        "#    Idempotent: preserves all existing hooks in .claude/settings.json",
        "cordis init",
        "",
        "# 4. Verify your working tree diff before opening a PR",
        "cordis verify-git --base-ref origin/main \\",
        "  --output-md cordis_report.md \\",
        "  --output-html cordis_report.html \\",
        "  --suggest-test"
      ].join("\n")
    },
    toml: {
      filename: "cordis.toml",
      code: [
        "# Cordis v0.3.0 Repository Policy (loaded via Python stdlib tomllib)",
        "",
        "# Path prefixes/globs excluded from `cordis verify-git`",
        'exclude_paths = ["migrations/", "generated/", "docs/"]',
        "",
        "# Maximum allowed Mock-to-Assertion Ratio (MAR) before Gate 1 flags mock abuse",
        "mar_threshold = 0.25",
        "",
        '# Gates enabled during verify-git (subset of: "gate0", "gate1", "gate2", "gate3a")',
        'enabled_gates = ["gate0", "gate1", "gate2", "gate3a"]',
        "",
        "# Optional explicit test command for repo-scoped Gate 2 mutation execution.",
        "# When omitted, Cordis auto-detects pytest / tests/ and falls back to in-memory execution:",
        '# test_command = ["pytest", "-q"]'
      ].join("\n")
    },
    probe: {
      filename: "Targeted Single-Function Mutation Probe",
      code: [
        "# Probe a single critical function and synthesize mutant-killing tests",
        "cordis probe \\",
        "  --source billing/discounts.py \\",
        "  --test tests/test_discounts.py \\",
        "  --func parse_discount_tier \\",
        "  --suggest-test",
        "",
        "# Run the deterministic 5-archetype adversarial self-test",
        "cordis benchmark",
        "",
        "# Audit repository governance rules for AI contribution policies",
        "cordis check-policy ."
      ].join("\n")
    }
  });

  /**
   * Sanitize single-line string values used in generated TOML/YAML files.
   * @param {string} raw
   * @param {string} fallback
   * @returns {string}
   */
  function sanitizeRef(raw, fallback) {
    const cleaned = String(raw == null ? "" : raw)
      .replace(/[\r\n"'`\\;|$]/g, "")
      .trim();
    return cleaned || fallback;
  }

  /**
   * Parse comma-separated exclude path prefixes cleanly.
   * @param {string|string[]} rawExcludes
   * @returns {string[]}
   */
  function normalizeExcludes(rawExcludes) {
    const items = Array.isArray(rawExcludes)
      ? rawExcludes
      : String(rawExcludes || "").split(",");
    return items
      .map(function (item) {
        return String(item || "")
          .replace(/[\r\n"'\\]/g, "")
          .trim();
      })
      .filter(Boolean);
  }

  /**
   * Generate a valid cordis.toml string from user configuration options.
   * @param {{ marThreshold?: number, excludePaths?: string|string[], enabledGates?: string[] }} opts
   * @returns {string}
   */
  function generateCordisToml(opts) {
    const config = opts || {};
    const validGates = ["gate0", "gate1", "gate2", "gate3a"];
    const marNum = Number(config.marThreshold);
    const mar = Number.isFinite(marNum)
      ? Math.min(1, Math.max(0.05, marNum)).toFixed(2)
      : "0.25";
    const excludes = normalizeExcludes(config.excludePaths);
    const selectedGates = Array.isArray(config.enabledGates)
      ? config.enabledGates.filter(function (g) {
          return validGates.includes(g);
        })
      : validGates.slice();
    const gatesToWrite = selectedGates.length > 0 ? selectedGates : ["gate1"];

    const excludesLiteral = excludes
      .map(function (p) {
        return '"' + p + '"';
      })
      .join(", ");
    const gatesLiteral = gatesToWrite
      .map(function (g) {
        return '"' + g + '"';
      })
      .join(", ");

    return [
      "# Generated by Cordis Policy Builder (v0.3.0)",
      "exclude_paths = [" + excludesLiteral + "]",
      "mar_threshold = " + mar,
      "enabled_gates = [" + gatesLiteral + "]",
      '# test_command = ["pytest", "-q"]'
    ].join("\n");
  }

  /**
   * Generate a safe GitHub Actions workflow using the official Cordis composite action.
   * @param {{ baseRef?: string, sarif?: boolean, suggestTest?: boolean, failOnBlocked?: boolean }} opts
   * @returns {string}
   */
  function generateGithubWorkflowYaml(opts) {
    const config = opts || {};
    const baseRef = sanitizeRef(config.baseRef, "origin/main");
    const sarif = config.sarif !== false;
    const suggestTest = config.suggestTest !== false;
    const failOnBlocked = config.failOnBlocked !== false;

    const lines = [
      "name: Cordis PR Verifier",
      "",
      "on:",
      "  pull_request:",
      "    types: [opened, synchronize, reopened, ready_for_review]",
      "",
      "permissions:",
      "  contents: read",
      "  pull-requests: write"
    ];

    if (sarif) {
      lines.push("  security-events: write");
    }

    lines.push(
      "",
      "jobs:",
      "  verify:",
      "    runs-on: ubuntu-latest",
      "    steps:",
      "      - uses: actions/checkout@v4",
      "        with:",
      "          fetch-depth: 0",
      "",
      "      - uses: actions/setup-python@v5",
      "        with:",
      '          python-version: "3.12"',
      "",
      "      - name: Run Cordis Verifier",
      "        uses: janmejai2002/cordis@v0.3.0",
      "        with:",
      '          base-ref: "' + baseRef + '"',
      '          github-comment: "true"',
      '          suggest-test: "' + (suggestTest ? "true" : "false") + '"',
      '          fail-on-blocked: "' + (failOnBlocked ? "true" : "false") + '"'
    );

    if (sarif) {
      lines.push('          sarif-output: "cordis.sarif"');
      lines.push(
        "",
        "      - name: Upload SARIF 2.1.0 to Code Scanning",
        "        if: always()",
        "        uses: github/codeql-action/upload-sarif@v3",
        "        with:",
        "          sarif_file: cordis.sarif"
      );
    }

    return lines.join("\n");
  }

  /**
   * Return pricing display strings for annual vs monthly billing toggle.
   * @param {"annual"|"monthly"} interval
   * @returns {{ amount: string, unit: string }}
   */
  function getPricingDisplay(interval) {
    if (interval === "monthly") {
      return {
        amount: "$29",
        unit: "/ active committer / mo (billed monthly)"
      };
    }
    return {
      amount: "$24",
      unit: "/ active committer / mo (billed annually)"
    };
  }

  /**
   * Basic email format validation for client-side pilot intake.
   * @param {unknown} email
   * @returns {boolean}
   */
  function validateEmail(email) {
    const trimmed = String(email == null ? "" : email).trim();
    return /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(trimmed);
  }

  /**
   * Build a clean, plain-text pilot request brief from waitlist/pilot inputs.
   * @param {{ email?: string, role?: string, teamSize?: string, deployment?: string, aiTools?: string, aiAgent?: string, ciProvider?: string }} input
   * @returns {string}
   */
  function buildWaitlistBrief(input) {
    const data = input || {};
    const email = sanitizeRef(data.email, "unknown@company.com");
    const role = sanitizeRef(data.role, "CTO / VP Engineering");
    const teamSize = sanitizeRef(data.teamSize, "16-50 engineers");
    const deployment = sanitizeRef(
      data.deployment || data.ciProvider,
      "Hosted GitHub App Pilot"
    );
    const aiTools = sanitizeRef(data.aiTools || data.aiAgent, "Claude Code, Cursor");

    return [
      "Cordis 14-Day Shadow-Mode Pilot Request",
      "---------------------------------------",
      "Work Email:       " + email,
      "Role:             " + role,
      "Engineering Size: " + teamSize,
      "Deployment:       " + deployment,
      "AI Coding Tools:  " + aiTools
    ].join("\n");
  }

  /**
   * Construct a safe mailto URI carrying the pilot intake brief.
   * @param {object} input
   * @returns {string}
   */
  function buildWaitlistMailto(input) {
    const subject = "Cordis 14-Day Shadow-Mode Pilot Request";
    const body = buildWaitlistBrief(input);
    return (
      "mailto:janmejai2002@gmail.com?subject=" +
      encodeURIComponent(subject) +
      "&body=" +
      encodeURIComponent(body)
    );
  }

  /**
   * Enable Left/Right arrow keyboard navigation on accessible tablists.
   * @param {NodeListOf<Element>} tabs
   */
  function attachTablistArrowNav(tabs) {
    const list = Array.from(tabs || []);
    list.forEach(function (tab, index) {
      tab.addEventListener("keydown", function (event) {
        if (event.key !== "ArrowRight" && event.key !== "ArrowLeft") {
          return;
        }
        event.preventDefault();
        const delta = event.key === "ArrowRight" ? 1 : -1;
        const nextIndex = (index + delta + list.length) % list.length;
        const nextTab = list[nextIndex];
        if (nextTab) {
          nextTab.focus();
          nextTab.click();
        }
      });
    });
  }

  /**
   * Copy text to clipboard with fallback for non-HTTPS local preview.
   * @param {string} text
   * @returns {Promise<boolean>}
   */
  function copyTextToClipboard(text) {
    if (typeof navigator !== "undefined" && navigator.clipboard && navigator.clipboard.writeText) {
      return navigator.clipboard
        .writeText(text)
        .then(function () {
          return true;
        })
        .catch(function () {
          return fallbackCopy(text);
        });
    }
    return Promise.resolve(fallbackCopy(text));
  }

  function fallbackCopy(text) {
    if (typeof document === "undefined") {
      return false;
    }
    const area = document.createElement("textarea");
    area.value = text;
    area.setAttribute("readonly", "");
    area.style.position = "fixed";
    area.style.left = "-9999px";
    document.body.appendChild(area);
    area.select();
    let ok = false;
    try {
      ok = document.execCommand("copy");
    } catch (_err) {
      ok = false;
    }
    document.body.removeChild(area);
    return ok;
  }

  /**
   * Initialize live HTML5 Canvas beam & packet simulation over assets/3d/hero-vault.png
   */
  function initHero3DStage(doc, prefersReducedMotion) {
    const tiltCard = doc.getElementById("hero-tilt-card");
    const canvas = doc.getElementById("hero-beam-canvas");
    const modeButtons = doc.querySelectorAll("[data-hero-mode]");
    const hudG0 = doc.getElementById("hero-hud-g0");
    const hudG1 = doc.getElementById("hero-hud-g1");
    const hudG2 = doc.getElementById("hero-hud-g2");
    const hudG3a = doc.getElementById("hero-hud-g3a");
    const beamVerdict = doc.getElementById("hero-beam-verdict");
    const outcomeDetail = doc.getElementById("hero-outcome-detail");
    const stageVerdict = doc.getElementById("hero-stage-verdict");

    if (!tiltCard) {
      return;
    }

    let heroMode = "tampered";
    const hudPills = [hudG0, hudG1, hudG2, hudG3a];

    function setPillState(pill, status) {
      if (!pill) return;
      pill.classList.toggle("is-pass", status === "PASS");
      pill.classList.toggle("is-fail", status === "FAIL");
      const stateEl = pill.querySelector(".hud-state");
      if (stateEl) stateEl.textContent = status;
    }

    function applyHeroMode(nextMode) {
      heroMode = nextMode === "verified" ? "verified" : "tampered";
      tiltCard.setAttribute("data-mode", heroMode);

      modeButtons.forEach(function (btn) {
        const active = btn.getAttribute("data-hero-mode") === heroMode;
        btn.classList.toggle("is-active", active);
        btn.setAttribute("aria-selected", String(active));
      });

      if (heroMode === "tampered") {
        setPillState(hudG0, "PASS");
        setPillState(hudG1, "FAIL");
        setPillState(hudG2, "FAIL");
        setPillState(hudG3a, "FAIL");
        if (beamVerdict) {
          beamVerdict.classList.remove("hud-outcome-approved");
          beamVerdict.classList.add("hud-outcome-blocked");
          const badge = beamVerdict.querySelector(".outcome-badge");
          if (badge) badge.textContent = "QUARANTINED";
        }
        if (outcomeDetail) {
          outcomeDetail.textContent =
            "Weakened assertion & hardcoded x == 100.0 intercepted";
        }
        if (stageVerdict) {
          stageVerdict.textContent = "BLOCKED (exit 1)";
          stageVerdict.classList.remove("is-approved");
          stageVerdict.classList.add("is-blocked");
        }
      } else {
        setPillState(hudG0, "PASS");
        setPillState(hudG1, "PASS");
        setPillState(hudG2, "PASS");
        setPillState(hudG3a, "PASS");
        if (beamVerdict) {
          beamVerdict.classList.remove("hud-outcome-blocked");
          beamVerdict.classList.add("hud-outcome-approved");
          const badge = beamVerdict.querySelector(".outcome-badge");
          if (badge) badge.textContent = "VERIFIED CLEAN";
        }
        if (outcomeDetail) {
          outcomeDetail.textContent =
            "4/4 AST mutants killed & 200 boundary probes passed";
        }
        if (stageVerdict) {
          stageVerdict.textContent = "APPROVED (exit 0)";
          stageVerdict.classList.remove("is-blocked");
          stageVerdict.classList.add("is-approved");
        }
      }
    }

    modeButtons.forEach(function (btn) {
      btn.addEventListener("click", function () {
        applyHeroMode(btn.getAttribute("data-hero-mode"));
        if (prefersReducedMotion) {
          drawBeamFrame(0.62);
        }
      });
    });
    attachTablistArrowNav(modeButtons);

    // Smooth mouse-reactive 3D tilt & HUD parallax
    if (!prefersReducedMotion) {
      tiltCard.addEventListener("mousemove", function (event) {
        const rect = tiltCard.getBoundingClientRect();
        if (!rect.width || !rect.height) return;
        const nx = (event.clientX - rect.left) / rect.width - 0.5;
        const ny = (event.clientY - rect.top) / rect.height - 0.5;
        const rotY = nx * 7.5;
        const rotX = -ny * 6.5;
        tiltCard.style.transform =
          "perspective(1200px) rotateX(" +
          rotX.toFixed(2) +
          "deg) rotateY(" +
          rotY.toFixed(2) +
          "deg)";
      });

      tiltCard.addEventListener("mouseleave", function () {
        tiltCard.style.transform = "perspective(1200px) rotateX(0deg) rotateY(0deg)";
      });
    }

    // HTML5 Canvas Kinetic Beam & PR Packet Simulation
    const ctx = canvas && canvas.getContext ? canvas.getContext("2d") : null;
    let cw = 0;
    let ch = 0;

    function syncCanvasSize() {
      if (!canvas || !ctx) return;
      const rect = tiltCard.getBoundingClientRect();
      if (!rect.width || !rect.height) return;
      const dpr = Math.min(window.devicePixelRatio || 1, 2);
      cw = rect.width;
      ch = rect.height;
      canvas.width = Math.round(cw * dpr);
      canvas.height = Math.round(ch * dpr);
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    }

    // Normalized gate coordinates aligned with assets/3d/hero-vault.png
    const P_IN = { x: 0.06, y: 0.34 };
    const P_G0 = { x: 0.27, y: 0.37 };
    const P_G1 = { x: 0.41, y: 0.39 };
    const P_SPLIT = { x: 0.51, y: 0.41 };
    const P_QUAR = { x: 0.45, y: 0.77 };
    const P_G2 = { x: 0.63, y: 0.43 };
    const P_G3 = { x: 0.81, y: 0.46 };
    const P_OUT = { x: 0.98, y: 0.49 };

    function lerpPt(a, b, t) {
      return {
        x: (a.x + (b.x - a.x) * t) * cw,
        y: (a.y + (b.y - a.y) * t) * ch
      };
    }

    function drawPacket(pt, color, radius) {
      if (!ctx) return;
      const grad = ctx.createRadialGradient(pt.x, pt.y, 1, pt.x, pt.y, radius * 3.4);
      grad.addColorStop(0, "#ffffff");
      grad.addColorStop(0.28, color);
      grad.addColorStop(1, "rgba(0,0,0,0)");
      ctx.fillStyle = grad;
      ctx.beginPath();
      ctx.arc(pt.x, pt.y, radius * 3.4, 0, Math.PI * 2);
      ctx.fill();
    }

    function drawBeamFrame(phase) {
      if (!ctx || !cw || !ch) return;
      ctx.clearRect(0, 0, cw, ch);

      const isTampered = heroMode === "tampered";

      // Subtle glowing guide line along the active route
      ctx.save();
      ctx.lineWidth = 2;
      ctx.beginPath();
      ctx.moveTo(P_IN.x * cw, P_IN.y * ch);
      ctx.lineTo(P_SPLIT.x * cw, P_SPLIT.y * ch);
      if (isTampered) {
        ctx.lineTo(P_QUAR.x * cw, P_QUAR.y * ch);
        ctx.strokeStyle = "rgba(244, 63, 94, 0.45)";
      } else {
        ctx.lineTo(P_OUT.x * cw, P_OUT.y * ch);
        ctx.strokeStyle = "rgba(16, 185, 129, 0.45)";
      }
      ctx.stroke();
      ctx.restore();

      // 3 staggered glowing PR packets traversing the chamber
      let activeGateIdx = -1;
      for (let i = 0; i < 3; i += 1) {
        const u = (phase + i * 0.333) % 1;
        let pt;
        let col;
        let rad = 5.2;

        if (isTampered) {
          if (u < 0.28) {
            pt = lerpPt(P_IN, P_G0, u / 0.28);
            col = "rgba(245, 158, 11, 0.95)";
            if (i === 0 && u > 0.2) activeGateIdx = 0;
          } else if (u < 0.56) {
            pt = lerpPt(P_G0, P_SPLIT, (u - 0.28) / 0.28);
            col = "rgba(251, 113, 133, 0.95)";
            if (i === 0) activeGateIdx = 1;
          } else {
            const qt = (u - 0.56) / 0.44;
            pt = lerpPt(P_SPLIT, P_QUAR, qt);
            col = "rgba(244, 63, 94, 1)";
            rad = 6.0;
            if (i === 0 && qt > 0.72) {
              // Quarantine ring pulse
              ctx.beginPath();
              ctx.ellipse(
                P_QUAR.x * cw,
                P_QUAR.y * ch,
                16 + qt * 26,
                7 + qt * 10,
                0,
                0,
                Math.PI * 2
              );
              ctx.strokeStyle =
                "rgba(244, 63, 94, " + ((1 - qt) * 0.75).toFixed(2) + ")";
              ctx.lineWidth = 2;
              ctx.stroke();
            }
          }
        } else {
          if (u < 0.24) {
            pt = lerpPt(P_IN, P_G0, u / 0.24);
            col = "rgba(34, 211, 238, 0.95)";
            if (i === 0 && u > 0.16) activeGateIdx = 0;
          } else if (u < 0.44) {
            pt = lerpPt(P_G0, P_G1, (u - 0.24) / 0.2);
            col = "rgba(34, 211, 238, 0.95)";
            if (i === 0 && u > 0.34) activeGateIdx = 1;
          } else if (u < 0.68) {
            pt = lerpPt(P_G1, P_G2, (u - 0.44) / 0.24);
            col = "rgba(52, 211, 153, 0.95)";
            if (i === 0 && u > 0.56) activeGateIdx = 2;
          } else if (u < 0.85) {
            pt = lerpPt(P_G2, P_G3, (u - 0.68) / 0.17);
            col = "rgba(16, 185, 129, 0.98)";
            if (i === 0 && u > 0.74) activeGateIdx = 3;
          } else {
            pt = lerpPt(P_G3, P_OUT, (u - 0.85) / 0.15);
            col = "rgba(52, 211, 153, 1)";
            rad = 5.8;
          }
        }

        drawPacket(pt, col, rad);
      }

      // Pulse gate HUD pills in sync with primary packet
      hudPills.forEach(function (pill, idx) {
        if (!pill) return;
        pill.classList.toggle("is-pulsing", idx === activeGateIdx);
      });
    }

    syncCanvasSize();
    if (typeof window !== "undefined") {
      window.addEventListener("resize", syncCanvasSize);
    }

    applyHeroMode("tampered");

    if (prefersReducedMotion) {
      drawBeamFrame(0.62);
      return;
    }

    let startTs = null;
    function tick(ts) {
      if (startTs === null) startTs = ts;
      const phase = ((ts - startTs) / 3400) % 1;
      drawBeamFrame(phase);
      window.requestAnimationFrame(tick);
    }
    if (typeof window !== "undefined" && typeof window.requestAnimationFrame === "function") {
      window.requestAnimationFrame(tick);
    }
  }

  /**
   * Bind all DOM controllers when running in a browser.
   * @param {Document} doc
   */
  function initApp(doc) {
    if (!doc) {
      return;
    }

    const prefersReducedMotion =
      typeof window !== "undefined" &&
      typeof window.matchMedia === "function" &&
      window.matchMedia("(prefers-reduced-motion: reduce)").matches;

    // 0. Safe IntersectionObserver Scroll Reveals (never leaves sections trapped at opacity: 0)
    const revealEls = Array.from(doc.querySelectorAll(".reveal-section"));
    if (
      !prefersReducedMotion &&
      typeof window !== "undefined" &&
      "IntersectionObserver" in window &&
      revealEls.length > 0
    ) {
      doc.documentElement.classList.add("reveal-ready");
      const revealInView = function () {
        const vh = window.innerHeight || 900;
        revealEls.forEach(function (el) {
          const rect = el.getBoundingClientRect();
          if (rect.top <= vh * 0.96) {
            el.classList.add("is-visible");
          }
        });
      };
      revealInView();

      const observer = new window.IntersectionObserver(
        function (entries) {
          entries.forEach(function (entry) {
            if (entry.isIntersecting) {
              entry.target.classList.add("is-visible");
              observer.unobserve(entry.target);
            }
          });
        },
        { threshold: 0.05, rootMargin: "0px 0px -24px 0px" }
      );
      revealEls.forEach(function (el) {
        if (!el.classList.contains("is-visible")) {
          observer.observe(el);
        }
      });
      window.addEventListener("scroll", revealInView, { passive: true });
    }

    // 1. Mobile Navigation Drawer
    const menuToggle = doc.getElementById("mobile-menu-toggle");
    const mobileDrawer = doc.getElementById("mobile-drawer");
    if (menuToggle && mobileDrawer) {
      const closeDrawer = function () {
        mobileDrawer.hidden = true;
        menuToggle.setAttribute("aria-expanded", "false");
      };
      menuToggle.addEventListener("click", function () {
        const isOpen = !mobileDrawer.hidden;
        mobileDrawer.hidden = isOpen;
        menuToggle.setAttribute("aria-expanded", String(!isOpen));
      });
      mobileDrawer.addEventListener("click", function (event) {
        if (event.target && event.target.tagName === "A") {
          closeDrawer();
        }
      });
      doc.addEventListener("keydown", function (event) {
        if (event.key === "Escape" && !mobileDrawer.hidden) {
          closeDrawer();
          menuToggle.focus();
        }
      });
    }

    // 2. Alive 3D Hero Stage + Canvas Motion Graphics
    initHero3DStage(doc, prefersReducedMotion);

    // 3. Hero Command Tabs
    const heroTabs = doc.querySelectorAll(".term-tab");
    const heroCmdText = doc.getElementById("hero-cmd-text");
    const heroCmdCaption = doc.getElementById("hero-cmd-caption");
    heroTabs.forEach(function (tab) {
      tab.addEventListener("click", function () {
        heroTabs.forEach(function (t) {
          t.classList.remove("is-active");
          t.setAttribute("aria-selected", "false");
        });
        tab.classList.add("is-active");
        tab.setAttribute("aria-selected", "true");
        if (heroCmdText) {
          heroCmdText.textContent = tab.getAttribute("data-cmd") || "";
        }
        if (heroCmdCaption) {
          heroCmdCaption.textContent = tab.getAttribute("data-label") || "";
        }
      });
    });
    attachTablistArrowNav(heroTabs);

    // 4. Universal Copy Buttons
    doc.querySelectorAll("[data-copy-target]").forEach(function (btn) {
      btn.addEventListener("click", function () {
        const targetId = btn.getAttribute("data-copy-target");
        const targetEl = targetId ? doc.getElementById(targetId) : null;
        if (!targetEl) {
          return;
        }
        const labelSpan = btn.querySelector("span");
        const originalLabel = labelSpan ? labelSpan.textContent : "Copy";
        copyTextToClipboard(targetEl.textContent || "").then(function (copied) {
          if (!copied) {
            return;
          }
          btn.classList.add("is-copied");
          if (labelSpan) {
            labelSpan.textContent = "Copied";
          }
          setTimeout(function () {
            btn.classList.remove("is-copied");
            if (labelSpan) {
              labelSpan.textContent = originalLabel;
            }
          }, 1600);
        });
      });
    });

    // 5. Buyer Persona Switcher (#personas)
    const personaTabs = doc.querySelectorAll(".persona-tab");
    const personaEyebrow = doc.getElementById("persona-eyebrow");
    const personaHeadline = doc.getElementById("persona-headline");
    const personaBody = doc.getElementById("persona-body");
    const personaBullets = doc.getElementById("persona-bullets");
    const personaProof = doc.getElementById("persona-proof");
    const personaCtaBtn = doc.getElementById("persona-cta-btn");
    const personaArtifactTitle = doc.getElementById("persona-artifact-title");
    const personaArtifactBadge = doc.getElementById("persona-artifact-badge");
    const personaArtifactCode = doc.getElementById("persona-artifact-code");

    let activePersonaId = "cto";

    function renderPersona(personaId) {
      const track = PERSONA_TRACKS[personaId];
      if (!track) return;
      activePersonaId = personaId;

      if (personaEyebrow) personaEyebrow.textContent = track.eyebrow;
      if (personaHeadline) personaHeadline.textContent = track.headline;
      if (personaBody) personaBody.textContent = track.body;
      if (personaBullets) {
        personaBullets.innerHTML = track.bullets
          .map(function (b) {
            return (
              "<li><strong>" +
              escapeHtml(b.lead) +
              "</strong> " +
              escapeHtml(b.text) +
              "</li>"
            );
          })
          .join("");
      }
      if (personaProof) personaProof.innerHTML = track.proofHtml;
      if (personaCtaBtn) personaCtaBtn.textContent = track.ctaText;
      if (personaArtifactTitle) personaArtifactTitle.textContent = track.artifactTitle;
      if (personaArtifactBadge) personaArtifactBadge.textContent = track.artifactBadge;
      if (personaArtifactCode) personaArtifactCode.textContent = track.artifactCode;
    }

    personaTabs.forEach(function (tab) {
      tab.addEventListener("click", function () {
        const key = tab.getAttribute("data-persona");
        if (!key || !PERSONA_TRACKS[key]) return;
        personaTabs.forEach(function (t) {
          t.classList.remove("is-active");
          t.setAttribute("aria-selected", "false");
        });
        tab.classList.add("is-active");
        tab.setAttribute("aria-selected", "true");
        renderPersona(key);
      });
    });
    attachTablistArrowNav(personaTabs);
    renderPersona("cto");

    // 6. Interactive Prosecutor Simulator + Kinetic Gate Progress Trace
    let activeScenarioId = "counterfeit-red";
    let activeArtifact = "remediation";
    let animTimers = [];

    const simTabs = doc.querySelectorAll(".sim-tab");
    const artifactTabs = doc.querySelectorAll(".artifact-tab");
    const rerunBtn = doc.getElementById("sim-rerun-btn");
    const heroRunDemoBtn = doc.getElementById("hero-run-demo-btn");

    const prTitleEl = doc.getElementById("sim-pr-title");
    const standardCiEl = doc.getElementById("sim-standard-ci");
    const narrativeEl = doc.getElementById("sim-narrative");
    const srcFilenameEl = doc.getElementById("sim-src-filename");
    const srcDiffEl = doc.getElementById("sim-src-diff");
    const testFilenameEl = doc.getElementById("sim-test-filename");
    const testDiffEl = doc.getElementById("sim-test-diff");
    const verdictBannerEl = doc.getElementById("sim-verdict-banner");
    const verdictTextEl = doc.getElementById("sim-verdict-text");
    const exitCodeEl = doc.getElementById("sim-exit-code");
    const gatesListEl = doc.getElementById("sim-gates-list");
    const artifactCodeEl = doc.getElementById("sim-artifact-code");

    function clearSimTimers() {
      animTimers.forEach(function (timerId) {
        clearTimeout(timerId);
      });
      animTimers = [];
    }

    function renderArtifact() {
      const scenario = SCENARIOS[activeScenarioId];
      if (!scenario || !artifactCodeEl) {
        return;
      }
      artifactCodeEl.textContent =
        activeArtifact === "sarif" ? scenario.sarif : scenario.remediation;
    }

    function renderScenario(scenarioId, animate) {
      const scenario = SCENARIOS[scenarioId];
      if (!scenario) {
        return;
      }
      clearSimTimers();
      activeScenarioId = scenarioId;

      if (prTitleEl) prTitleEl.textContent = scenario.prTitle;
      if (standardCiEl) standardCiEl.textContent = scenario.standardCi;
      if (narrativeEl) narrativeEl.textContent = scenario.narrative;
      if (srcFilenameEl) srcFilenameEl.textContent = scenario.srcFilename;
      if (srcDiffEl) srcDiffEl.innerHTML = renderDiffHtml(scenario.srcDiff);
      if (testFilenameEl) testFilenameEl.textContent = scenario.testFilename;
      if (testDiffEl) testDiffEl.innerHTML = renderDiffHtml(scenario.testDiff);

      const evaluation = evaluateScenarioVerdict(scenario);
      if (verdictBannerEl) {
        verdictBannerEl.classList.toggle("verdict-approved", evaluation.passed);
        verdictBannerEl.classList.toggle("verdict-blocked", !evaluation.passed);
      }
      if (verdictTextEl) verdictTextEl.textContent = scenario.verdictText;
      if (exitCodeEl) {
        exitCodeEl.textContent = "exit " + scenario.exitCode + " · 0 LLM tokens";
      }

      if (gatesListEl) {
        const shouldAnimate = Boolean(animate) && !prefersReducedMotion;
        gatesListEl.innerHTML = scenario.gates
          .map(function (item) {
            const finalBadgeClass =
              item.status === "PASS"
                ? "badge-pass"
                : item.status === "SKIPPED"
                  ? "badge-skip"
                  : "badge-fail";
            const rowStateClass = shouldAnimate
              ? "is-queued"
              : item.status === "FAIL"
                ? "is-fail"
                : "is-pass";
            const initialBadge = shouldAnimate ? "QUEUED" : item.status;
            const initialBadgeClass = shouldAnimate ? "badge-skip" : finalBadgeClass;

            return (
              '<div class="gate-row ' +
              rowStateClass +
              '" data-final-status="' +
              escapeHtml(item.status) +
              '" data-final-badge="' +
              finalBadgeClass +
              '">' +
              '<div class="gate-row-top">' +
              '<span class="gate-row-name">' +
              escapeHtml(item.gate) +
              "</span>" +
              '<span class="sim-tab-badge ' +
              initialBadgeClass +
              '">' +
              escapeHtml(initialBadge) +
              "</span>" +
              "</div>" +
              '<div class="gate-progress-track"><div class="gate-progress-fill"></div></div>' +
              '<div class="gate-row-detail">' +
              escapeHtml(item.summary) +
              "</div>" +
              "</div>"
            );
          })
          .join("");

        if (shouldAnimate) {
          const rows = gatesListEl.querySelectorAll(".gate-row");
          rows.forEach(function (row, idx) {
            const startDelay = 120 * idx;
            const finishDelay = startDelay + 170;

            animTimers.push(
              setTimeout(function () {
                row.classList.remove("is-queued");
                row.classList.add("is-running");
                const badge = row.querySelector(".sim-tab-badge");
                if (badge) badge.textContent = "RUNNING";
              }, startDelay)
            );

            animTimers.push(
              setTimeout(function () {
                const finalStatus = row.getAttribute("data-final-status") || "PASS";
                const finalBadge = row.getAttribute("data-final-badge") || "badge-pass";
                row.classList.remove("is-running");
                row.classList.add(finalStatus === "FAIL" ? "is-fail" : "is-pass");
                const badge = row.querySelector(".sim-tab-badge");
                if (badge) {
                  badge.className = "sim-tab-badge " + finalBadge;
                  badge.textContent = finalStatus;
                }
              }, finishDelay)
            );
          });
        }
      }

      renderArtifact();
    }

    simTabs.forEach(function (tab) {
      tab.addEventListener("click", function () {
        const scenarioId = tab.getAttribute("data-scenario");
        if (!scenarioId || !SCENARIOS[scenarioId]) {
          return;
        }
        simTabs.forEach(function (t) {
          t.classList.remove("is-active");
          t.setAttribute("aria-selected", "false");
        });
        tab.classList.add("is-active");
        tab.setAttribute("aria-selected", "true");
        renderScenario(scenarioId, true);
      });
    });
    attachTablistArrowNav(simTabs);

    artifactTabs.forEach(function (tab) {
      tab.addEventListener("click", function () {
        const kind = tab.getAttribute("data-artifact");
        if (!kind) {
          return;
        }
        artifactTabs.forEach(function (t) {
          t.classList.remove("is-active");
          t.setAttribute("aria-selected", "false");
        });
        tab.classList.add("is-active");
        tab.setAttribute("aria-selected", "true");
        activeArtifact = kind;
        renderArtifact();
      });
    });
    attachTablistArrowNav(artifactTabs);

    if (rerunBtn) {
      rerunBtn.addEventListener("click", function () {
        renderScenario(activeScenarioId, true);
      });
    }

    if (heroRunDemoBtn) {
      heroRunDemoBtn.addEventListener("click", function () {
        setTimeout(function () {
          renderScenario(activeScenarioId, true);
        }, 250);
      });
    }

    renderScenario(activeScenarioId, false);

    // 7. Scroll-Linked Subtle 3D Parallax on Deep-Dive Blender Visuals
    const parallaxFrames = Array.from(doc.querySelectorAll("[data-parallax]"));
    if (!prefersReducedMotion && parallaxFrames.length > 0 && typeof window !== "undefined") {
      let ticking = false;
      const updateParallax = function () {
        ticking = false;
        const vh = window.innerHeight || 900;
        parallaxFrames.forEach(function (frame) {
          const rect = frame.getBoundingClientRect();
          const factor = parseFloat(frame.getAttribute("data-parallax") || "0.06");
          const centerOffset = (rect.top + rect.height / 2 - vh / 2) / vh;
          const shift = Math.max(-24, Math.min(24, centerOffset * factor * -180));
          frame.style.transform = "translate3d(0, " + shift.toFixed(1) + "px, 0)";
        });
      };
      window.addEventListener(
        "scroll",
        function () {
          if (!ticking) {
            ticking = true;
            window.requestAnimationFrame(updateParallax);
          }
        },
        { passive: true }
      );
    }

    // 8. Interactive ROI & AI-PR Risk Calculator (#roi)
    const roiEngRange = doc.getElementById("roi-engineers");
    const roiEngNum = doc.getElementById("roi-engineers-num");
    const roiPrsRange = doc.getElementById("roi-prs");
    const roiPrsNum = doc.getElementById("roi-prs-num");
    const roiRateRange = doc.getElementById("roi-rate");
    const roiRateNum = doc.getElementById("roi-rate-num");

    const roiPrsPerEngEl = doc.getElementById("roi-prs-per-eng");
    const roiWeeklyHoursEl = doc.getElementById("roi-weekly-hours");
    const roiAnnualHoursEl = doc.getElementById("roi-annual-hours");
    const roiAnnualDollarsEl = doc.getElementById("roi-annual-dollars");
    const roiMonthlyEscapesEl = doc.getElementById("roi-monthly-escapes");
    const roiCordisCostEl = doc.getElementById("roi-cordis-cost");
    const roiLlmCostEl = doc.getElementById("roi-llm-cost");

    function renderRoiOutputs() {
      if (!roiEngRange || !roiPrsRange || !roiRateRange) return;
      const model = calculateRoiModel({
        engineers: roiEngRange.value,
        aiPrsPerWeek: roiPrsRange.value,
        hourlyRate: roiRateRange.value
      });

      if (roiPrsPerEngEl) {
        roiPrsPerEngEl.textContent =
          "\u2248 " + model.prsPerEngineerPerWeek.toFixed(1) + " / eng / wk";
      }
      if (roiWeeklyHoursEl) {
        roiWeeklyHoursEl.textContent =
          model.weeklyHoursReclaimed.toFixed(1) + " hrs / wk";
      }
      if (roiAnnualHoursEl) {
        roiAnnualHoursEl.textContent =
          model.annualHoursReclaimed.toLocaleString("en-US") + " hrs / yr reclaimed";
      }
      if (roiAnnualDollarsEl) {
        roiAnnualDollarsEl.textContent =
          "$" + model.annualReviewDollarsSaved.toLocaleString("en-US") + " / yr";
      }
      if (roiMonthlyEscapesEl) {
        roiMonthlyEscapesEl.textContent =
          model.monthlySilentEscapesFlagged.toFixed(1) + " PRs / mo";
      }
      if (roiCordisCostEl) {
        roiCordisCostEl.textContent = "$" + model.cordisRuntimeCost;
      }
      if (roiLlmCostEl) {
        roiLlmCostEl.textContent =
          "vs. $" +
          model.illustrativeLlmCostPer10kPrs.toLocaleString("en-US") +
          " / 10k PRs at $0.12/PR LLM spend";
      }
    }

    function bindRoiPair(rangeEl, numEl, min, max) {
      if (!rangeEl || !numEl) return;
      rangeEl.addEventListener("input", function () {
        numEl.value = rangeEl.value;
        renderRoiOutputs();
      });
      numEl.addEventListener("input", function () {
        const parsed = Number(numEl.value);
        if (Number.isFinite(parsed)) {
          const clamped = Math.min(max, Math.max(min, Math.round(parsed)));
          rangeEl.value = String(clamped);
          renderRoiOutputs();
        }
      });
      numEl.addEventListener("blur", function () {
        const parsed = Number(numEl.value);
        const clamped = Number.isFinite(parsed)
          ? Math.min(max, Math.max(min, Math.round(parsed)))
          : Number(rangeEl.value);
        numEl.value = String(clamped);
        rangeEl.value = String(clamped);
        renderRoiOutputs();
      });
    }

    bindRoiPair(roiEngRange, roiEngNum, 1, 500);
    bindRoiPair(roiPrsRange, roiPrsNum, 1, 2000);
    bindRoiPair(roiRateRange, roiRateNum, 50, 400);
    renderRoiOutputs();

    // 9. Integration Workbench Tabs
    const wbTabs = doc.querySelectorAll(".wb-tab");
    const wbFilename = doc.getElementById("wb-filename");
    const wbCode = doc.getElementById("wb-code");

    function renderWorkbench(key) {
      const snippet = WORKBENCH_SNIPPETS[key];
      if (!snippet) {
        return;
      }
      if (wbFilename) wbFilename.textContent = snippet.filename;
      if (wbCode) wbCode.textContent = snippet.code;
    }

    wbTabs.forEach(function (tab) {
      tab.addEventListener("click", function () {
        const key = tab.getAttribute("data-wb");
        if (!key || !WORKBENCH_SNIPPETS[key]) {
          return;
        }
        wbTabs.forEach(function (t) {
          t.classList.remove("is-active");
          t.setAttribute("aria-selected", "false");
        });
        tab.classList.add("is-active");
        tab.setAttribute("aria-selected", "true");
        renderWorkbench(key);
      });
    });
    attachTablistArrowNav(wbTabs);
    renderWorkbench("actions");

    // 10. Interactive Config & Workflow Builder
    const cfgForm = doc.getElementById("config-form");
    const cfgBaseRef = doc.getElementById("cfg-base-ref");
    const cfgMar = doc.getElementById("cfg-mar");
    const cfgMarValue = doc.getElementById("cfg-mar-value");
    const cfgExcludes = doc.getElementById("cfg-excludes");
    const cfgSarif = doc.getElementById("cfg-sarif");
    const cfgSuggest = doc.getElementById("cfg-suggest");
    const cfgFail = doc.getElementById("cfg-fail");
    const outToml = doc.getElementById("out-toml");
    const outWorkflow = doc.getElementById("out-workflow");

    function updateGeneratedConfigs() {
      if (!cfgForm) {
        return;
      }
      const checkedGates = Array.from(
        cfgForm.querySelectorAll('input[name="gate"]:checked')
      ).map(function (el) {
        return el.value;
      });
      const marFloat = cfgMar ? parseFloat(cfgMar.value) : 0.25;
      if (cfgMarValue) {
        cfgMarValue.textContent = marFloat.toFixed(2);
      }
      if (outToml) {
        outToml.textContent = generateCordisToml({
          marThreshold: marFloat,
          excludePaths: cfgExcludes ? cfgExcludes.value : "",
          enabledGates: checkedGates
        });
      }
      if (outWorkflow) {
        outWorkflow.textContent = generateGithubWorkflowYaml({
          baseRef: cfgBaseRef ? cfgBaseRef.value : "origin/main",
          sarif: cfgSarif ? cfgSarif.checked : true,
          suggestTest: cfgSuggest ? cfgSuggest.checked : true,
          failOnBlocked: cfgFail ? cfgFail.checked : true
        });
      }
    }

    if (cfgForm) {
      cfgForm.addEventListener("input", updateGeneratedConfigs);
      cfgForm.addEventListener("change", updateGeneratedConfigs);
      cfgForm.addEventListener("submit", function (event) {
        event.preventDefault();
        updateGeneratedConfigs();
      });
      updateGeneratedConfigs();
    }

    // 11. Pricing Billing Toggle
    const billingBtns = doc.querySelectorAll(".billing-btn");
    const teamPriceNum = doc.getElementById("team-price-num");
    const teamPriceUnit = doc.getElementById("team-price-unit");
    billingBtns.forEach(function (btn) {
      btn.addEventListener("click", function () {
        const interval = btn.getAttribute("data-billing") === "monthly" ? "monthly" : "annual";
        billingBtns.forEach(function (b) {
          const isCurrent = b === btn;
          b.classList.toggle("is-active", isCurrent);
          b.setAttribute("aria-pressed", String(isCurrent));
        });
        const display = getPricingDisplay(interval);
        if (teamPriceNum) teamPriceNum.textContent = display.amount;
        if (teamPriceUnit) teamPriceUnit.textContent = display.unit;
      });
    });

    // 12. 14-Day Shadow-Mode Pilot Qualifier & Instant Tailored Summary (#pilot-funnel / #waitlist)
    const wlForm = doc.getElementById("waitlist-form");
    const wlEmail = doc.getElementById("wl-email");
    const pilotRole = doc.getElementById("pilot-role");
    const pilotSize = doc.getElementById("pilot-size");
    const pilotAgent = doc.getElementById("pilot-agent");
    const pilotCi = doc.getElementById("pilot-ci");
    const pilotSummaryCards = doc.getElementById("pilot-summary-cards");
    const pilotSummaryText = doc.getElementById("pilot-summary-text");
    const wlError = doc.getElementById("wl-error");
    const wlResult = doc.getElementById("wl-result");
    const wlBriefOutput = doc.getElementById("wl-brief-output");
    const wlMailtoLink = doc.getElementById("wl-mailto-link");

    function updateTailoredPilotSummary() {
      const plan = buildTailoredPilotPlan({
        role: pilotRole ? pilotRole.value : "CTO / VP Engineering",
        teamSize: pilotSize ? pilotSize.value : "16-50 engineers",
        aiAgent: pilotAgent ? pilotAgent.value : "Claude Code",
        ciProvider: pilotCi ? pilotCi.value : "GitHub Actions"
      });
      if (pilotSummaryCards) {
        pilotSummaryCards.innerHTML = [
          { title: "1. Rollout Scope", text: plan.rolloutScope },
          { title: "2. Agent Firewall", text: plan.agentFirewall },
          { title: "3. Security Guarantee", text: plan.securityGuarantee },
          { title: "4. Target CI Mode", text: plan.inputs.ciProvider + " (Shadow Mode)" }
        ]
          .map(function (card) {
            return (
              '<div class="pilot-mini-card">' +
              "<h4>" +
              escapeHtml(card.title) +
              "</h4>" +
              "<p>" +
              escapeHtml(card.text) +
              "</p>" +
              "</div>"
            );
          })
          .join("");
      }
      if (pilotSummaryText) {
        pilotSummaryText.textContent = plan.summaryText;
      }
    }

    [pilotRole, pilotSize, pilotAgent, pilotCi].forEach(function (selectEl) {
      if (selectEl) {
        selectEl.addEventListener("change", updateTailoredPilotSummary);
      }
    });
    updateTailoredPilotSummary();

    // Sync Persona CTA -> Pilot Qualifier
    if (personaCtaBtn) {
      personaCtaBtn.addEventListener("click", function () {
        const track = PERSONA_TRACKS[activePersonaId];
        if (track && pilotRole) {
          pilotRole.value = track.roleValue;
        }
        if (track && track.ciDefault && pilotCi) {
          pilotCi.value = track.ciDefault;
        }
        updateTailoredPilotSummary();
        const target = doc.getElementById("pilot-funnel");
        if (target && typeof target.scrollIntoView === "function") {
          target.scrollIntoView({ behavior: prefersReducedMotion ? "auto" : "smooth" });
        }
      });
    }

    if (wlForm) {
      wlForm.addEventListener("submit", function (event) {
        event.preventDefault();
        const emailVal = wlEmail ? wlEmail.value.trim() : "";
        if (!validateEmail(emailVal)) {
          if (wlError) {
            wlError.textContent =
              "Enter a valid work email address (e.g. cto@company.com) to prepare the Executive Audit email handoff. Your tailored summary above is already unlocked.";
            wlError.hidden = false;
          }
          if (wlResult) wlResult.hidden = true;
          if (wlEmail) wlEmail.focus();
          return;
        }
        if (wlError) wlError.hidden = true;
        const payload = {
          email: emailVal,
          role: pilotRole ? pilotRole.value : "CTO / VP Engineering",
          teamSize: pilotSize ? pilotSize.value : "16-50 engineers",
          deployment: pilotCi ? pilotCi.value : "GitHub Actions",
          aiTools: pilotAgent ? pilotAgent.value : "Claude Code"
        };
        if (wlBriefOutput) {
          wlBriefOutput.textContent = buildWaitlistBrief(payload);
        }
        if (wlMailtoLink) {
          wlMailtoLink.setAttribute("href", buildWaitlistMailto(payload));
        }
        if (wlResult) {
          wlResult.hidden = false;
        }
      });
    }

    // 13. FAQ Accordion
    const faqTriggers = doc.querySelectorAll(".faq-trigger");
    faqTriggers.forEach(function (trigger) {
      trigger.addEventListener("click", function () {
        const expanded = trigger.getAttribute("aria-expanded") === "true";
        const body = trigger.nextElementSibling;
        trigger.setAttribute("aria-expanded", String(!expanded));
        if (body) {
          body.hidden = expanded;
        }
      });
    });
  }

  return {
    SCENARIOS: SCENARIOS,
    PERSONA_TRACKS: PERSONA_TRACKS,
    ROI_MODEL_ASSUMPTIONS: ROI_MODEL_ASSUMPTIONS,
    WORKBENCH_SNIPPETS: WORKBENCH_SNIPPETS,
    escapeHtml: escapeHtml,
    renderDiffHtml: renderDiffHtml,
    evaluateScenarioVerdict: evaluateScenarioVerdict,
    calculateRoiModel: calculateRoiModel,
    buildTailoredPilotPlan: buildTailoredPilotPlan,
    sanitizeRef: sanitizeRef,
    normalizeExcludes: normalizeExcludes,
    generateCordisToml: generateCordisToml,
    generateGithubWorkflowYaml: generateGithubWorkflowYaml,
    getPricingDisplay: getPricingDisplay,
    validateEmail: validateEmail,
    buildWaitlistBrief: buildWaitlistBrief,
    buildWaitlistMailto: buildWaitlistMailto,
    initApp: initApp
  };
});
