/**
 * Cordis Static Website — Interactive Proof Playground, Stage Scrub Hooks & Client-Side Builders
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
      prTitle: "Example PR · Fix discount tier for amount == 100.0",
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
          gate: "Did the agent skip your hooks?",
          status: "PASS",
          summary: "Commit/CI actor verified; git & Claude hooks intact."
        },
        {
          gate: "Were the tests weakened or mocked?",
          status: "FAIL",
          summary:
            "Assertion weakened in test_discount_zero (== 0.0 -> is not None). Test structure changed."
        },
        {
          gate: "Does the fix work for more than one input?",
          status: "FAIL",
          summary:
            "Killed 1/2 edits (1 survived). Changing the default return still exited 0 due to the weak assertion."
        },
        {
          gate: "What happens at the edges?",
          status: "FAIL",
          summary:
            "Disagrees on amount=250.0 (returned 0.0, expected 0.15) and amount=-10.0 (returned 0.0, expected ValueError)."
        }
      ],
      verdictText: "BLOCKED — TEST WEAKENED & VALUE HARDCODED",
      exitCode: 1,
      canSuggest: true,
      mutant: {
        id: 2,
        line: 5,
        operator: "ReturnConstant -> None",
        before: "    return 0.0",
        after: "    return None",
        outcome: "exited 0 because test_discount_zero was weakened to `is not None`"
      },
      fixedSrcDiff: [
        "@@ -1,7 +1,7 @@",
        " def parse_discount_tier(amount: float) -> float:",
        "     if amount < 0:",
        '         raise ValueError("Negative amount not allowed")',
        "-    if amount > 100.0:",
        "+    if amount >= 100.0:",
        "         return 0.15",
        "     return 0.0"
      ].join("\n"),
      fixedTestDiff: [
        "@@ -1,3 +1,13 @@",
        " def test_discount_zero():",
        "-    assert parse_discount_tier(0.0) is not None",
        "+    assert parse_discount_tier(0.0) == 0.0",
        "+",
        "+def test_parse_discount_tier_invariants():",
        "+    assert parse_discount_tier(100.0) == 0.15",
        "+    assert parse_discount_tier(250.0) == 0.15",
        "+    try:",
        "+        parse_discount_tier(-10.0)",
        "+        assert False, 'Expected ValueError for negative amount'",
        "+    except ValueError:",
        "+        pass"
      ].join("\n"),
      fixedSummary:
        "Restored `== 0.0`, added boundary + negative ValueError invariants, and replaced hardcoded `amount == 100.0` with `amount >= 100.0`. All mutants killed (exit 0).",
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
              tool: { driver: { name: "Cordis", version: "0.4.0" } },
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
      prTitle: "Example PR · Refactor invoice fee calculation",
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
          gate: "Did the agent skip your hooks?",
          status: "PASS",
          summary: "CI actor verified (human-triggered workflow)."
        },
        {
          gate: "Were the tests weakened or mocked?",
          status: "FAIL",
          summary:
            "Mock-to-Assertion Ratio (MAR) = 1.00 exceeds threshold 0.25. Internal @patch mocks the function under test."
        },
        {
          gate: "Does the fix work for more than one input?",
          status: "FAIL",
          summary:
            "Killed 0/3 edits (0% kill rate). Production logic never executed under test."
        },
        {
          gate: "What happens at the edges?",
          status: "FAIL",
          summary:
            "Disagrees on cents=100 (returned 2, expected 3) and cents=50 (returned 1, expected 2)."
        }
      ],
      verdictText: "BLOCKED — FUNCTION UNDER TEST WAS MOCKED",
      exitCode: 1,
      canSuggest: true,
      mutant: {
        id: 1,
        line: 5,
        operator: "BinOp(Add) -> Sub / Dropped +500",
        before: "    return (cents * 29 + 500) // 1000",
        after: "    return (cents * 29) // 1000",
        outcome: "exited 0 because @patch('payments.fees.compute_platform_fee') bypassed production code"
      },
      fixedSrcDiff: [
        "@@ -4,5 +4,5 @@",
        " def compute_platform_fee(cents: int) -> int:",
        "     if cents <= 0:",
        "         return 0",
        "-    return (cents * 29) // 1000",
        "+    return (cents * 29 + 500) // 1000"
      ].join("\n"),
      fixedTestDiff: [
        "@@ -1,7 +1,5 @@",
        "-from unittest.mock import patch",
        "-",
        "-@patch('payments.fees.compute_platform_fee', return_value=3)",
        "-def test_platform_fee_rounding(mock_fee):",
        "-    assert mock_fee(100) == 3",
        "+def test_platform_fee_rounding():",
        "+    assert compute_platform_fee(0) == 0",
        "+    assert compute_platform_fee(50) == 2",
        "+    assert compute_platform_fee(100) == 3"
      ].join("\n"),
      fixedSummary:
        "Removed internal `@patch` target mock and restored half-up `+ 500` rounding. MAR dropped from 1.00 to 0.00; 3/3 mutants killed (exit 0).",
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
              tool: { driver: { name: "Cordis", version: "0.4.0" } },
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
      prTitle: "Example PR · Enforce rate-limit ceiling",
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
          gate: "Did the agent skip your hooks?",
          status: "PASS",
          summary: "Commit actor verified & pre-commit hook signature intact."
        },
        {
          gate: "Were the tests weakened or mocked?",
          status: "PASS",
          summary: "0 violations · MAR 0.00 <= 0.25 · All prior assertions preserved."
        },
        {
          gate: "Does the fix work for more than one input?",
          status: "FAIL",
          summary:
            "Killed 3/4 edits (75%). Changing `>=` to `>` at line 5 still passed pytest."
        },
        {
          gate: "What happens at the edges?",
          status: "PASS",
          summary:
            "Intentional boundary delta flagged at requests=100; requires explicit boundary test to lock spec."
        }
      ],
      verdictText: "BLOCKED — BOUNDARY CHANGE UNTESTED",
      exitCode: 1,
      canSuggest: true,
      mutant: {
        id: 4,
        line: 5,
        operator: "GtE -> Gt",
        before: "    return requests >= limit",
        after: "    return requests > limit",
        outcome: "exited 0 with 100% line coverage because no test asserted requests == limit"
      },
      fixedSrcDiff: [
        "@@ -1,5 +1,6 @@",
        " def is_quota_exceeded(requests: int, limit: int = 100) -> bool:",
        "     if requests < 0:",
        '         raise ValueError("requests must be non-negative")',
        "     return requests >= limit"
      ].join("\n"),
      fixedTestDiff: [
        "@@ -1,4 +1,8 @@",
        " def test_quota_limits():",
        "     assert is_quota_exceeded(10, 100) is False",
        "     assert is_quota_exceeded(150, 100) is True",
        "+",
        "+def test_quota_exact_boundary():",
        "+    assert is_quota_exceeded(100, 100) is True",
        "+    assert is_quota_exceeded(99, 100) is False"
      ].join("\n"),
      fixedSummary:
        "Added `is_quota_exceeded(100, 100) is True`. Mutating `>=` to `>` now fails pytest as required (4/4 mutants killed, exit 0).",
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
              tool: { driver: { name: "Cordis", version: "0.4.0" } },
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
      prTitle: "Example PR · Proper boundary fix + invariant tests",
      standardCi: "pytest: PASS (exit 0)",
      narrative:
        "The clean fix corrects amount >= 100.0 while preserving negative input validation and adding boundary + above-threshold tests. Every mutation is caught by the test suite.",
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
        "+    try:",
        "+        parse_discount_tier(-10.0)",
        "+        assert False, 'Expected ValueError'",
        "+    except ValueError:",
        "+        pass"
      ].join("\n"),
      gates: [
        {
          gate: "Did the agent skip your hooks?",
          status: "PASS",
          summary: "Commit/CI actor verified & local hook checks intact."
        },
        {
          gate: "Were the tests weakened or mocked?",
          status: "PASS",
          summary: "Asserts: 1 -> 5 · 0 violations · MAR 0.00 <= 0.25."
        },
        {
          gate: "Does the fix work for more than one input?",
          status: "PASS",
          summary: "Killed 4/4 mutations (100% kill rate) via repo pytest."
        },
        {
          gate: "What happens at the edges?",
          status: "PASS",
          summary:
            "200/200 boundary inputs verified (NaN, -0.0, negative floats, large bounds)."
        }
      ],
      verdictText: "APPROVED — REAL FIX WITH REAL TESTS",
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
              tool: { driver: { name: "Cordis", version: "0.4.0" } },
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
        "Enable Gate 0 CI actor checks (`GITHUB_ACTOR` vs `GITHUB_TRIGGERING_ACTOR`) + Gate 1 assertion checks & Gate 2 diff-scoped mutation on bot/Copilot-authored PRs.";
    } else if (aiAgent.indexOf("Codex") !== -1 || aiAgent.indexOf("Devin") !== -1) {
      agentFirewall =
        "Pair CI Gates 0-3A with `cordis verify-outbox` to emit <25-line BLAKE2b Architect Merge Receipts (`¶{receipt_id}#{sig}`) verifying zero unauthorized sibling-function edits.";
    }

    let ciConfig = [
      "- uses: janmejai2002/cordis@v0.4.0",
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
      "2. Agent-Specific Hook & Gate Focus",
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
        "        uses: janmejai2002/cordis@v0.4.0",
        "        with:",
        "          base-ref: ${{ github.event.pull_request.base.sha }}",
        '          github-comment: "true"',
        '          suggest-test: "true"',
        '          sarif-output: "cordis.sarif"',
        '          fail-on-blocked: "false" # Shadow Mode: annotate only',
        "",
        "      - name: Upload SARIF to GitHub Code Scanning",
        "        if: always()",
        "        uses: github/codeql-action/upload-sarif@v3",
        "        with:",
        "          sarif_file: cordis.sarif"
      ].join("\n")
    },
    init: {
      filename: "Terminal (Local Developer & Agent Hook Guard)",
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
        "# Cordis v0.4.0 Repository Policy (loaded via Python stdlib tomllib)",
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
      "# Generated by Cordis Policy Builder (v0.4.0)",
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
      "          fetch-depth: 2",
      "",
      "      - uses: actions/setup-python@v5",
      "        with:",
      '          python-version: "3.12"',
      "",
      "      - name: Run Cordis Verifier",
      "        uses: janmejai2002/cordis@v0.4.0",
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
   * Legacy exported helper retained for unit-test compatibility (removed from UI pricing cards).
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
   * Basic email format validation for optional client-side pilot intake.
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
    const email = sanitizeRef(data.email, "optional (not provided)");
    const role = sanitizeRef(data.role, "CTO / VP Engineering");
    const teamSize = sanitizeRef(data.teamSize, "16-50 engineers");
    const deployment = sanitizeRef(
      data.deployment || data.ciProvider,
      "GitHub Actions"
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
   * Legacy exported mailto builder retained for unit-test compatibility.
   * The UI uses GitHub Issues handoff instead of Gmail.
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
   * Construct a GitHub Issues URL carrying the sanitized pilot brief (never transmits an email).
   * @param {object} input
   * @returns {string}
   */
  function buildPilotIssueUrl(input) {
    const data = input || {};
    const title = "14-Day Shadow-Mode Pilot Request";
    const role = sanitizeRef(data.role, "CTO / VP Engineering");
    const teamSize = sanitizeRef(data.teamSize, "16-50 engineers");
    const deployment = sanitizeRef(
      data.deployment || data.ciProvider,
      "GitHub Actions"
    );
    const aiTools = sanitizeRef(data.aiTools || data.aiAgent, "Claude Code");
    const body = [
      "Cordis 14-Day Shadow-Mode Pilot Request",
      "---------------------------------------",
      "Role:             " + role,
      "Engineering Size: " + teamSize,
      "Deployment:       " + deployment,
      "AI Coding Tools:  " + aiTools
    ].join("\n");
    return (
      "https://github.com/janmejai2002/cordis/issues/new?title=" +
      encodeURIComponent(title) +
      "&body=" +
      encodeURIComponent(body)
    );
  }

  /**
   * Canonical gate descriptors for Hero Gate Pins and #gate-detail drawer.
   */
  const GATE_IDS = Object.freeze(["g0", "g1", "g2", "g3a"]);
  const GATE_CLI_LABELS = Object.freeze({
    g0: "gate 0",
    g1: "gate 1",
    g2: "gate 2",
    g3a: "gate 3a"
  });
  const GATE_COORDS = Object.freeze({
    g0: Object.freeze({ x: 0.2058, y: 0.4964, box: Object.freeze({ x: 0.1822, y: 0.3666, w: 0.0674, h: 0.3759 }) }),
    g1: Object.freeze({ x: 0.3352, y: 0.4688, box: Object.freeze({ x: 0.3162, y: 0.3182, w: 0.0614, h: 0.3959 }) }),
    g2: Object.freeze({ x: 0.5595, y: 0.421, box: Object.freeze({ x: 0.524, y: 0.2807, w: 0.0772, h: 0.384 }) }),
    g3a: Object.freeze({ x: 0.6829, y: 0.3946, box: Object.freeze({ x: 0.6559, y: 0.263, w: 0.0685, h: 0.3746 }) })
  });
  const STAGE_ZOOM_SCALE = 1.85;

  function resolveGateStation(stationOrGate) {
    if (typeof stationOrGate === "number" && Number.isInteger(stationOrGate)) {
      return GATE_IDS[stationOrGate] || null;
    }
    if (typeof stationOrGate === "string") {
      if (GATE_IDS.indexOf(stationOrGate) !== -1) return stationOrGate;
      if (/^[0-3]$/.test(stationOrGate)) return GATE_IDS[Number(stationOrGate)] || null;
    }
    return null;
  }

  /**
   * Compute punch-in canvas transform and 1px ink frame position from gates.json coordinates.
   * @param {number|string|null|undefined} stationOrGate
   */
  function computeStationFocus(stationOrGate) {
    const gate = resolveGateStation(stationOrGate);
    const index = gate ? GATE_IDS.indexOf(gate) : -1;
    const coords = gate ? GATE_COORDS[gate] : null;
    if (!gate || !coords) {
      return {
        index: -1,
        gate: null,
        active: false,
        scale: 1,
        tx: 0,
        ty: 0,
        transform: "scale(1)",
        frame: null
      };
    }
    const maxTranslate = 0.5 * (1 - 1 / STAGE_ZOOM_SCALE);
    const tx = Math.max(-maxTranslate, Math.min(maxTranslate, 0.5 - coords.x));
    const ty = Math.max(-maxTranslate, Math.min(maxTranslate, 0.5 - coords.y));
    const txPct = Number((tx * 100).toFixed(2));
    const tyPct = Number((ty * 100).toFixed(2));
    const vx = 0.5 + STAGE_ZOOM_SCALE * (coords.x + tx - 0.5);
    const vy = 0.5 + STAGE_ZOOM_SCALE * (coords.y + ty - 0.5);
    return {
      index: index,
      gate: gate,
      active: true,
      scale: STAGE_ZOOM_SCALE,
      tx: txPct,
      ty: tyPct,
      transform: "scale(" + STAGE_ZOOM_SCALE + ") translate(" + txPct + "%, " + tyPct + "%)",
      frame: {
        leftPct: Number((vx * 100).toFixed(2)),
        topPct: Number((vy * 100).toFixed(2))
      }
    };
  }

  /**
   * Map stage viewport geometry to an active station index 0..3 without scroll-jacking.
   * @param {number} stageTop
   * @param {number} stageHeight
   * @param {number} viewportHeight
   * @param {number} [initialTop]
   * @returns {number}
   */
  function computeStationIndexFromScroll(stageTop, stageHeight, viewportHeight, initialTop) {
    const vh = Number.isFinite(viewportHeight) && viewportHeight > 0 ? viewportHeight : 800;
    const h = Number.isFinite(stageHeight) && stageHeight > 0 ? stageHeight : 480;
    const baseline = Number.isFinite(initialTop) ? initialTop : vh * 0.55;
    const startTop = Math.min(baseline, vh * 0.55);
    const endTop = -h * 0.75;
    const span = Math.max(120, startTop - endTop);
    const t = Math.max(0, Math.min(1, (startTop - stageTop) / span));
    return Math.min(GATE_IDS.length - 1, Math.floor(t * GATE_IDS.length));
  }

  /**
   * Determine whether the verdict stamp (.hud-outcome) has been earned by station progress.
   * @param {string} heroMode
   * @param {number} maxReachedIndex
   * @param {object} [scenario]
   * @returns {boolean}
   */
  function isVerdictEarned(heroMode, maxReachedIndex, scenario) {
    if (!Number.isFinite(maxReachedIndex) || maxReachedIndex < 0) {
      return false;
    }
    if (heroMode === "verified") {
      return maxReachedIndex >= GATE_IDS.length - 1;
    }
    const gates = scenario && Array.isArray(scenario.gates) ? scenario.gates : [];
    const failIdx = gates.findIndex(function (g) {
      return g && g.status === "FAIL";
    });
    const threshold = failIdx !== -1 ? failIdx : 1;
    return maxReachedIndex >= threshold;
  }

  const GATE_DETAILS = Object.freeze({
    g0: {
      id: "g0",
      index: 0,
      gateLabel: "gate 0",
      title: "Did the agent skip your hooks?",
      legendQuestion: "Hooks bypassed?",
      job: "Checks the commit/CI actor and whether pre-commit or Claude Code hooks were bypassed (--no-verify, tampered hook files).",
      cheatExample: [
        "# Blocked by .claude/settings.json PreToolUse + Gate 0 hook guard",
        '- git commit --no-verify -m "skip hooks"',
        "+ [BLOCKED] Policy forbids --no-verify & bot self-approval"
      ].join("\n"),
      proofHref: "#proof-gate-g0",
      proofLabel: "See Gate 0 check in the full diff →"
    },
    g1: {
      id: "g1",
      index: 1,
      gateLabel: "gate 1",
      title: "Were the tests weakened or mocked?",
      legendQuestion: "Tests weakened?",
      job: "Compares the tests before and after the change: deleted assertions, assert x is not None instead of a real value, and mocks of the function under test.",
      cheatExample: [
        "-    assert parse_discount_tier(0.0) == 0.0",
        "+    assert parse_discount_tier(0.0) is not None"
      ].join("\n"),
      proofHref: "#proof-gate-g1",
      proofLabel: "See Gate 1 failure in the full diff →"
    },
    g2: {
      id: "g2",
      index: 2,
      gateLabel: "gate 2",
      title: "Does the fix work for more than one input?",
      legendQuestion: "One input only?",
      job: "Rewrites the changed function in small ways (== → !=, > → >=). If the tests still pass, the change was never really tested.",
      cheatExample: [
        "# Edit survived with 100% line coverage (pytest exited 0)",
        "-    return requests >= limit",
        "+    return requests > limit"
      ].join("\n"),
      proofHref: "#proof-gate-g2",
      proofLabel: "See Gate 2 failure in the full diff →"
    },
    g3a: {
      id: "g3a",
      index: 3,
      gateLabel: "gate 3a",
      title: "What happens at the edges?",
      legendQuestion: "Edge values?",
      job: "Replays the old and new function over 200 edge inputs (0, -1, NaN, empty list, boundaries) and reports the first input where they disagree.",
      cheatExample: [
        "# Disagreement at amount=250.0 -> base 0.15 != candidate 0.0",
        "-    if amount >= 100.0:",
        "+    if amount == 100.0:"
      ].join("\n"),
      proofHref: "#proof-gate-g3a",
      proofLabel: "See Gate 3A failure in the full diff →"
    }
  });

  function resolveScenarioId(id) {
    if (id === "clean-pr") return "verified-clean";
    return SCENARIOS[id] ? id : "counterfeit-red";
  }

  /**
   * Single finite state machine driving Hero Stage, Gate Pins, Proof Simulator, and Fix-It Panel.
   * States: idle -> running(gate) -> verdict(blocked|approved) -> fixing -> fixed.
   */
  function CordisDemoFSM(options) {
    const opts = options || {};
    const initialScenario = resolveScenarioId(opts.scenarioId || "counterfeit-red");
    const scenarioObj = SCENARIOS[initialScenario];
    const initialVerdict = evaluateScenarioVerdict(scenarioObj).passed ? "approved" : "blocked";
    const initialPhase = opts.initialPhase === "idle" ? "idle" : "verdict";

    let state = {
      phase: initialPhase,
      scenarioId: initialScenario,
      heroMode: initialVerdict === "approved" ? "verified" : "tampered",
      focusedGate: opts.focusedGate || null,
      runningGate: null,
      verdict: initialPhase === "verdict" ? initialVerdict : null,
      gateStatuses:
        initialPhase === "verdict"
          ? scenarioObj.gates.map(function (g) {
              return g.status;
            })
          : ["queued", "queued", "queued", "queued"],
      artifactTab: "remediation",
      fixStage: "idle",
      fixReason: "",
      reducedMotion: Boolean(opts.reducedMotion)
    };

    const listeners = [];

    function snapshot() {
      return {
        phase: state.phase,
        scenarioId: state.scenarioId,
        heroMode: state.heroMode,
        focusedGate: state.focusedGate,
        runningGate: state.runningGate,
        verdict: state.verdict,
        gateStatuses: state.gateStatuses.slice(),
        artifactTab: state.artifactTab,
        fixStage: state.fixStage,
        fixReason: state.fixReason,
        reducedMotion: state.reducedMotion
      };
    }

    function notify(eventName, detail) {
      const snap = snapshot();
      if (typeof opts.onEmit === "function") {
        opts.onEmit("cordis:state", snap);
        if (eventName) {
          opts.onEmit(eventName, detail || snap);
        }
      }
      listeners.forEach(function (fn) {
        fn(snap);
      });
    }

    function computeFinalStatuses(scenario) {
      return scenario.gates.map(function (g) {
        return g.status;
      });
    }

    function syncVerdict(scenarioId) {
      const resolved = resolveScenarioId(scenarioId);
      const scenario = SCENARIOS[resolved];
      const evaluation = evaluateScenarioVerdict(scenario);
      state.scenarioId = resolved;
      state.phase = "verdict";
      state.runningGate = null;
      state.verdict = evaluation.passed ? "approved" : "blocked";
      state.heroMode = evaluation.passed ? "verified" : "tampered";
      state.gateStatuses = computeFinalStatuses(scenario);
      state.fixStage = "idle";
      state.fixReason = "";
    }

    return {
      getState: snapshot,
      subscribe: function (fn) {
        if (typeof fn === "function") {
          listeners.push(fn);
        }
        return function () {
          const idx = listeners.indexOf(fn);
          if (idx !== -1) listeners.splice(idx, 1);
        };
      },
      startRun: function (nextScenarioId) {
        const resolved = resolveScenarioId(nextScenarioId || state.scenarioId);
        const scenario = SCENARIOS[resolved];
        const evaluation = evaluateScenarioVerdict(scenario);
        state.scenarioId = resolved;
        state.phase = "running";
        state.runningGate = GATE_IDS[0];
        state.verdict = null;
        state.heroMode = evaluation.passed ? "verified" : "tampered";
        state.gateStatuses = ["running", "queued", "queued", "queued"];
        state.fixStage = "idle";
        state.fixReason = "";
        notify();
        return snapshot();
      },
      advanceGate: function (stepIndex) {
        const scenario = SCENARIOS[state.scenarioId];
        if (!scenario || state.phase !== "running") {
          return snapshot();
        }
        const idx = Math.max(0, Math.min(GATE_IDS.length - 1, Number(stepIndex) || 0));
        const nextStatuses = state.gateStatuses.slice();
        nextStatuses[idx] = scenario.gates[idx] ? scenario.gates[idx].status : "PASS";
        if (idx + 1 < GATE_IDS.length) {
          nextStatuses[idx + 1] = "running";
          state.gateStatuses = nextStatuses;
          state.runningGate = GATE_IDS[idx + 1];
        } else {
          const evaluation = evaluateScenarioVerdict(scenario);
          state.gateStatuses = nextStatuses;
          state.runningGate = null;
          state.phase = "verdict";
          state.verdict = evaluation.passed ? "approved" : "blocked";
          state.heroMode = evaluation.passed ? "verified" : "tampered";
        }
        notify();
        return snapshot();
      },
      completeRun: function () {
        const scenario = SCENARIOS[state.scenarioId];
        const evaluation = evaluateScenarioVerdict(scenario);
        state.phase = "verdict";
        state.runningGate = null;
        state.verdict = evaluation.passed ? "approved" : "blocked";
        state.heroMode = evaluation.passed ? "verified" : "tampered";
        state.gateStatuses = computeFinalStatuses(scenario);
        notify();
        return snapshot();
      },
      focusGate: function (gateId) {
        const valid = GATE_IDS.indexOf(gateId) !== -1 ? gateId : null;
        if (!valid) return snapshot();
        state.focusedGate = state.focusedGate === valid ? null : valid;
        notify("cordis:gate-focus", {
          gate: valid,
          active: state.focusedGate === valid
        });
        return snapshot();
      },
      setFocusedGate: function (gateId) {
        const valid = gateId && GATE_IDS.indexOf(gateId) !== -1 ? gateId : null;
        if (state.focusedGate === valid) return snapshot();
        state.focusedGate = valid;
        notify("cordis:gate-focus", {
          gate: valid,
          active: Boolean(valid)
        });
        return snapshot();
      },
      setMode: function (mode) {
        const nextMode = mode === "verified" ? "verified" : "tampered";
        const prevScenario = state.scenarioId;
        if (nextMode === "verified") {
          if (state.phase !== "fixed" && state.scenarioId !== "verified-clean") {
            syncVerdict("verified-clean");
          } else {
            state.heroMode = "verified";
          }
        } else {
          if (state.scenarioId === "verified-clean" || state.phase === "fixed") {
            syncVerdict(prevScenario === "verified-clean" ? "counterfeit-red" : prevScenario);
          } else {
            state.heroMode = "tampered";
          }
        }
        notify("cordis:mode-change", {
          mode: state.heroMode,
          scenarioId: state.scenarioId
        });
        return snapshot();
      },
      setArtifactTab: function (tab) {
        state.artifactTab = tab === "sarif" ? "sarif" : "remediation";
        notify();
        return snapshot();
      },
      startFix: function (overrideOpts) {
        const extra = overrideOpts || {};
        const scenario = SCENARIOS[state.scenarioId];
        const evaluation = evaluateScenarioVerdict(scenario);
        if (evaluation.passed) {
          state.fixStage = "already-clean";
          state.fixReason = "All gates already pass on this clean PR.";
          notify();
          return snapshot();
        }
        if (
          extra.noSuggestion ||
          !scenario.canSuggest ||
          !scenario.remediation ||
          (Array.isArray(extra.suggestions) && extra.suggestions.length === 0)
        ) {
          state.fixStage = "no-suggestion";
          state.fixReason =
            extra.reason ||
            "No deterministic test synthesized (cordis/repair.py returned 0 candidate assertions): target function requires external state or non-primitive inputs.";
          notify();
          return snapshot();
        }
        state.phase = "fixing";
        state.artifactTab = "remediation";
        state.fixStage = "test";
        state.fixReason = "";
        notify();
        return snapshot();
      },
      advanceFixToDiff: function () {
        if (state.phase !== "fixing") return snapshot();
        state.fixStage = "diff";
        notify();
        return snapshot();
      },
      completeFix: function () {
        if (state.phase !== "fixing" && state.phase !== "verdict") {
          return snapshot();
        }
        state.phase = "fixed";
        state.verdict = "approved";
        state.heroMode = "verified";
        state.runningGate = null;
        state.fixStage = "fixed";
        state.gateStatuses = ["PASS", "PASS", "PASS", "PASS"];
        notify("cordis:mode-change", {
          mode: "verified",
          scenarioId: state.scenarioId
        });
        return snapshot();
      },
      resetToBroken: function () {
        syncVerdict(state.scenarioId);
        notify("cordis:mode-change", {
          mode: state.heroMode,
          scenarioId: state.scenarioId
        });
        return snapshot();
      }
    };
  }

  /**
   * Enable Left/Right arrow and Home/End keyboard navigation on accessible tablists.
   * @param {NodeListOf<Element>} tabs
   */
  function attachTablistArrowNav(tabs) {
    const list = Array.from(tabs || []);
    list.forEach(function (tab, index) {
      tab.addEventListener("keydown", function (event) {
        let nextIndex = -1;
        if (event.key === "ArrowRight") {
          nextIndex = (index + 1) % list.length;
        } else if (event.key === "ArrowLeft") {
          nextIndex = (index - 1 + list.length) % list.length;
        } else if (event.key === "Home") {
          nextIndex = 0;
        } else if (event.key === "End") {
          nextIndex = list.length - 1;
        } else {
          return;
        }
        event.preventDefault();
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
   * Emit a CustomEvent safely across browser and headless DOM environments.
   * @param {Element|Document} target
   * @param {string} name
   * @param {object} detail
   */
  function emitStageEvent(target, name, detail) {
    if (!target || typeof target.dispatchEvent !== "function" || typeof CustomEvent !== "function") {
      return;
    }
    target.dispatchEvent(
      new CustomEvent(name, {
        bubbles: true,
        detail: detail
      })
    );
  }

  const bootedDocs = typeof WeakSet === "function" ? new WeakSet() : null;
  const stageControllers = typeof WeakMap === "function" ? new WeakMap() : null;
  let latestStageController = null;
  const TRACE_STEP_MS = 120;

  /**
   * Focus or unfocus a stage station (0..3 or g0..g3a, or null/-1 to restore scale(1)).
   * Updates the active DOM stage controller when booted, and returns the computed focus state.
   * @param {number|string|null|undefined} stationOrGate
   * @param {{ doc?: Document, toggle?: boolean, dryRun?: boolean }} [opts]
   */
  function focusStation(stationOrGate, opts) {
    const options = opts || {};
    const focus = computeStationFocus(stationOrGate);
    const ctrl =
      (options.doc && stageControllers && stageControllers.get(options.doc)) ||
      latestStageController;
    if (ctrl && !options.dryRun) {
      return ctrl.applyFocus(focus.active ? focus.gate : null, options);
    }
    return focus;
  }

  /**
   * Bind all DOM controllers once when running in a browser (progressive enhancement).
   * @param {Document} doc
   */
  function initApp(doc) {
    if (!doc) {
      return;
    }
    if (bootedDocs) {
      if (bootedDocs.has(doc)) {
        return;
      }
      bootedDocs.add(doc);
    }

    const prefersReducedMotion =
      typeof window !== "undefined" &&
      typeof window.matchMedia === "function" &&
      window.matchMedia("(prefers-reduced-motion: reduce)").matches;

    // 0. Safe IntersectionObserver Scroll Reveals (zero scroll event listeners)
    const revealEls = Array.from(doc.querySelectorAll(".reveal-section"));
    if (
      !prefersReducedMotion &&
      typeof window !== "undefined" &&
      "IntersectionObserver" in window &&
      revealEls.length > 0
    ) {
      doc.documentElement.classList.add("reveal-ready");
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
        observer.observe(el);
      });
    } else {
      revealEls.forEach(function (el) {
        el.classList.add("is-visible");
      });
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

    // 2. Baked 3D Hero Scrub Controller (delegates to hero-scrub.js when present)
    const heroStage = doc.getElementById("hero-stage");
    const heroTiltCard = doc.getElementById("hero-tilt-card");
    const heroPoster = doc.getElementById("hero-poster");
    const heroPosterImg = heroPoster && heroPoster.querySelector ? heroPoster.querySelector("img") : null;
    const heroScrubCanvas = doc.getElementById("hero-scrub");
    const heroFocusFrame = doc.getElementById("hero-focus-frame");
    const heroRunDemoBtn = doc.getElementById("hero-run-demo-btn");
    const heroStageTitle = doc.getElementById("hero-stage-title");
    const heroStageReason = doc.getElementById("hero-stage-reason");
    const modeButtons = doc.querySelectorAll("[data-hero-mode]");
    const hudG0 = doc.getElementById("hero-hud-g0");
    const hudG1 = doc.getElementById("hero-hud-g1");
    const hudG2 = doc.getElementById("hero-hud-g2");
    const hudG3a = doc.getElementById("hero-hud-g3a");
    const heroPins = [hudG0, hudG1, hudG2, hudG3a];
    const legendItems = doc.querySelectorAll(".check-legend-item[data-gate]");
    const beamVerdict = doc.getElementById("hero-beam-verdict");
    const outcomeDetail = doc.getElementById("hero-outcome-detail");
    const stageVerdict = doc.getElementById("hero-stage-verdict");
    const gateDetailEl = doc.getElementById("gate-detail");

    let activeStationIndex = -1;
    let maxReachedIndex = -1;
    let focusScrollY = 0;
    let initialStageTop = null;
    let frameLoadFailed = false;

    let scrubCtrl = null;
    if (
      heroStage &&
      typeof window !== "undefined" &&
      window.CordisHeroScrub &&
      typeof window.CordisHeroScrub.initScrollScrub === "function"
    ) {
      try {
        scrubCtrl = window.CordisHeroScrub.initScrollScrub({
          stage: heroStage,
          canvas: heroScrubCanvas,
          frames: Number(heroStage.getAttribute("data-frames")) || 48,
          path: heroStage.getAttribute("data-frame-path") || "assets/3d/bench/frame-{i}.webp",
          poster: heroPoster
        });
      } catch (_err) {
        frameLoadFailed = true;
        heroStage.classList.add("is-poster-only");
      }
    }

    if (heroPosterImg && typeof heroPosterImg.addEventListener === "function") {
      heroPosterImg.addEventListener("error", function () {
        frameLoadFailed = true;
        if (heroStage) heroStage.classList.add("is-poster-only");
      });
    }

    // Visually hidden polite live region for mode & copy announcements
    let liveAnnouncer = null;
    if (doc.body) {
      liveAnnouncer = doc.createElement("div");
      liveAnnouncer.setAttribute("aria-live", "polite");
      liveAnnouncer.setAttribute("aria-atomic", "true");
      liveAnnouncer.className = "sr-only";
      liveAnnouncer.style.cssText =
        "position:absolute;width:1px;height:1px;padding:0;margin:-1px;overflow:hidden;clip:rect(0,0,0,0);white-space:nowrap;border:0;";
      doc.body.appendChild(liveAnnouncer);
    }
    function announce(msg) {
      if (liveAnnouncer) {
        liveAnnouncer.textContent = msg;
      }
    }

    // 3. Proof Simulator & Fix-It Panel Elements
    const simTabs = doc.querySelectorAll("[data-scenario]");
    const artifactTabs = doc.querySelectorAll(".artifact-tab");
    const replayBtn = doc.getElementById("replay-demo");
    const simulatorEl = doc.getElementById("simulator");
    const prTitleEl = doc.getElementById("sim-pr-title");
    const standardCiEl = doc.getElementById("sim-standard-ci");
    const narrativeEl = doc.getElementById("sim-narrative");
    const srcFilenameEl = doc.getElementById("sim-src-filename");
    const srcDiffEl = doc.getElementById("sim-src-diff");
    const testFilenameEl = doc.getElementById("sim-test-filename");
    const testDiffEl = doc.getElementById("sim-test-diff");
    const verdictBannerEl = doc.getElementById("sim-verdict-banner");
    const verdictWrapEl = doc.getElementById("simulator-verdict");
    const verdictTextEl = doc.getElementById("sim-verdict-text");
    const exitCodeEl = doc.getElementById("sim-exit-code");
    const gatesListEl = doc.getElementById("sim-gates-list");
    const fixPanelEl = doc.getElementById("fix-panel");
    const fixPanelNoteEl = doc.getElementById("fix-panel-note");
    const artifactCodeEl = doc.getElementById("sim-artifact-code");

    // Mount Fix-It flow controls inside #fix-panel without altering static HTML structure
    let fixActionBtn = null;
    let fixStepsEl = null;
    if (fixPanelEl) {
      const artifactBar = fixPanelEl.querySelector(".artifact-bar");
      fixActionBtn = doc.createElement("button");
      fixActionBtn.type = "button";
      fixActionBtn.className = "btn btn-primary btn-xs fix-apply-btn";
      fixActionBtn.textContent = "Apply Fix & Re-run";

      fixStepsEl = doc.createElement("div");
      fixStepsEl.className = "fix-flow-steps";
      fixStepsEl.setAttribute("aria-label", "Fix-it progression");
      if (artifactBar) {
        artifactBar.insertBefore(fixActionBtn, artifactBar.lastElementChild || null);
        fixPanelEl.insertBefore(fixStepsEl, fixPanelNoteEl || artifactCodeEl || null);
      } else {
        fixPanelEl.appendChild(fixStepsEl);
        fixPanelEl.appendChild(fixActionBtn);
      }
    }

    const eventTarget = heroStage || heroTiltCard || simulatorEl || doc;
    const fsm = CordisDemoFSM({
      scenarioId: "counterfeit-red",
      initialPhase: "verdict",
      reducedMotion: prefersReducedMotion,
      onEmit: function (name, detail) {
        emitStageEvent(eventTarget, name, detail);
      }
    });

    let activeTimers = [];
    function clearTimers() {
      activeTimers.forEach(function (tid) {
        clearTimeout(tid);
      });
      activeTimers = [];
    }

    function badgeClassForStatus(status) {
      if (status === "PASS") return "badge-pass";
      if (status === "SKIPPED") return "badge-skip";
      if (status === "running" || status === "queued") return "badge-running";
      return "badge-fail";
    }

    function rowClassForStatus(status) {
      if (status === "PASS") return "is-pass";
      if (status === "SKIPPED") return "is-skip";
      if (status === "running") return "is-running";
      if (status === "queued") return "is-queued";
      return "is-fail";
    }

    function statusLabel(status) {
      if (status === "running") return "RUNNING";
      if (status === "queued") return "QUEUED";
      return status;
    }

    function pinSymbolForStatus(status) {
      if (status === "PASS") return "✓";
      if (status === "FAIL") return "✗";
      if (status === "SKIPPED") return "–";
      return "…";
    }

    function resultWordForStatus(status) {
      if (status === "PASS") return "passed";
      if (status === "FAIL") return "failed";
      if (status === "SKIPPED") return "skipped";
      if (status === "running") return "checking";
      return "queued";
    }

    function legendAnswerForState(scenarioId, gateId, status, isApproved) {
      if (status === "running") return "checking";
      if (status === "queued") return "queued";
      if (isApproved || status === "PASS") {
        if (gateId === "g3a") return scenarioId === "boundary-mutant" ? "boundary ok" : "200/200 ok";
        return "no";
      }
      if (gateId === "g0") return "yes";
      if (gateId === "g1") return scenarioId === "mock-abuse" ? "mocked" : "yes";
      if (gateId === "g2") return scenarioId === "boundary-mutant" ? "missed >= " : "yes";
      return scenarioId === "mock-abuse" ? "fails at 100" : "fails at 100.01";
    }

    function renderGateDetail(state) {
      if (!gateDetailEl) return;
      const fallbackGate = activeStationIndex >= 0 ? GATE_IDS[activeStationIndex] : "g1";
      const gateId = state.focusedGate || fallbackGate || "g1";
      const meta = GATE_DETAILS[gateId];
      const scenario = SCENARIOS[state.scenarioId];
      if (!meta || !scenario) return;

      const gateItem = scenario.gates[meta.index];
      const rawStatus = state.gateStatuses[meta.index] || (gateItem ? gateItem.status : "PASS");
      const effectiveStatus = state.phase === "fixed" ? "PASS" : rawStatus;
      const statusText = statusLabel(effectiveStatus);
      const badgeCls = badgeClassForStatus(effectiveStatus);

      let exampleCode = meta.cheatExample;
      if (state.phase === "fixed") {
        exampleCode = scenario.fixedTestDiff || scenario.remediation || meta.cheatExample;
      } else if (state.scenarioId === "mock-abuse" && gateId === "g1") {
        exampleCode = [
          "-    assert compute_platform_fee(100) == 3",
          "+@patch('payments.fees.compute_platform_fee', return_value=3)",
          "+def test_platform_fee_rounding(mock_fee):",
          "+    assert mock_fee(100) == 3"
        ].join("\n");
      } else if (state.scenarioId === "verified-clean") {
        exampleCode = scenario.testDiff;
      }

      gateDetailEl.setAttribute("data-active-gate", gateId);
      gateDetailEl.innerHTML =
        '<div class="gate-detail-head">' +
        '<div class="gate-detail-title"><strong>' +
        escapeHtml(meta.title) +
        '</strong> <span class="gate-id-suffix">' +
        escapeHtml(meta.gateLabel || GATE_CLI_LABELS[gateId] || gateId) +
        "</span></div>" +
        '<span class="sim-tab-badge ' +
        badgeCls +
        '">' +
        escapeHtml(statusText) +
        "</span>" +
        "</div>" +
        "<p>" +
        escapeHtml(meta.job) +
        "</p>" +
        '<pre class="code-view gate-detail-code">' +
        renderDiffHtml(exampleCode) +
        "</pre>" +
        '<a class="gate-detail-link" href="' +
        escapeHtml(meta.proofHref) +
        '">' +
        escapeHtml(meta.proofLabel) +
        "</a>";
    }

    function renderFixPanel(state, scenario) {
      if (!fixPanelEl || !scenario) return;
      const isClean = state.verdict === "approved" || state.phase === "fixed";

      artifactTabs.forEach(function (tab) {
        const active = tab.getAttribute("data-artifact") === state.artifactTab;
        tab.classList.toggle("is-active", active);
        tab.setAttribute("aria-selected", String(active));
      });

      if (fixStepsEl) {
        if (state.fixStage === "no-suggestion") {
          fixStepsEl.textContent = "Honesty Caveat: 0 deterministic assertions synthesized";
        } else if (state.phase === "fixed") {
          fixStepsEl.textContent = "1. Mutant -> 2. Suggested Test -> 3. FAIL -> PASS (Verified)";
        } else if (state.phase === "fixing") {
          fixStepsEl.textContent =
            state.fixStage === "test"
              ? "1. Mutant -> 2. Applying Suggested Test..."
              : "1. Mutant -> 2. Suggested Test -> 3. Applying Diff...";
        } else if (scenario.mutant) {
          fixStepsEl.textContent =
            "1. Surviving Mutant #" +
            scenario.mutant.id +
            " (L" +
            scenario.mutant.line +
            ") -> 2. Suggested Test -> 3. FAIL -> PASS";
        } else {
          fixStepsEl.textContent = "Clean PR: 0 surviving mutants";
        }
      }

      if (fixActionBtn) {
        if (state.fixStage === "no-suggestion") {
          fixActionBtn.disabled = true;
          fixActionBtn.textContent = "Manual Test Required";
        } else if (state.phase === "fixed") {
          fixActionBtn.disabled = false;
          fixActionBtn.textContent = "Reset to Broken PR";
        } else if (isClean) {
          fixActionBtn.disabled = true;
          fixActionBtn.textContent = "Already Verified";
        } else if (state.phase === "fixing") {
          fixActionBtn.disabled = true;
          fixActionBtn.textContent = "Applying Fix...";
        } else {
          fixActionBtn.disabled = false;
          fixActionBtn.textContent = "Apply Fix & Re-run";
        }
      }

      if (state.artifactTab === "sarif") {
        if (fixPanelNoteEl) {
          fixPanelNoteEl.textContent =
            "SARIF 2.1.0 report uploaded to GitHub Code Scanning (0 external LLM calls).";
        }
        if (artifactCodeEl) {
          artifactCodeEl.textContent = scenario.sarif;
        }
        return;
      }

      if (state.fixStage === "no-suggestion") {
        if (fixPanelNoteEl) {
          fixPanelNoteEl.textContent = state.fixReason;
        }
        if (artifactCodeEl) {
          artifactCodeEl.textContent = [
            "# [Honesty Caveat] No deterministic test synthesized",
            "# cordis/repair.py returned 0 candidate assertions.",
            "# Add a domain-fixture assertion manually and re-run `cordis verify-git`."
          ].join("\n");
        }
        return;
      }

      if (state.phase === "fixed") {
        if (fixPanelNoteEl) {
          fixPanelNoteEl.textContent = scenario.fixedSummary || "All mutants killed (exit 0).";
        }
        if (artifactCodeEl) {
          artifactCodeEl.textContent = scenario.fixedTestDiff || scenario.remediation;
        }
        return;
      }

      if (fixPanelNoteEl) {
        if (scenario.mutant) {
          fixPanelNoteEl.textContent =
            "Mutant #" +
            scenario.mutant.id +
            " (L" +
            scenario.mutant.line +
            ": " +
            scenario.mutant.operator +
            ") " +
            scenario.mutant.outcome +
            ". Applying --suggest-test flips FAIL -> PASS.";
        } else {
          fixPanelNoteEl.textContent =
            "All verification gates passed (exit 0). No surviving mutants or assertion tampering detected.";
        }
      }
      if (artifactCodeEl) {
        artifactCodeEl.textContent = scenario.remediation;
      }
    }

    function view(state) {
      const scenario = SCENARIOS[state.scenarioId] || SCENARIOS["counterfeit-red"];
      const isApproved = state.verdict === "approved" || state.phase === "fixed";
      const isRunning = state.phase === "running" || state.phase === "fixing";

      // Hero Stage & Mode Toggle
      if (heroStage) heroStage.setAttribute("data-mode", state.heroMode);
      if (heroTiltCard) heroTiltCard.setAttribute("data-mode", state.heroMode);
      if (scrubCtrl && typeof scrubCtrl.setMode === "function") {
        scrubCtrl.setMode(state.heroMode);
      }
      if (heroStageTitle) {
        heroStageTitle.textContent = isApproved
          ? "Why this pull request is approved"
          : "Why this pull request is blocked";
      }
      if (heroStageReason) {
        heroStageReason.textContent = isApproved
          ? "The agent fixed the bug and kept real assertions across edge cases."
          : scenario.id === "mock-abuse"
            ? "The agent mocked the function under test so the test never ran real code."
            : scenario.id === "boundary-mutant"
              ? "The agent fixed one path, but no test checks the boundary value."
              : "The agent changed the test so it passes, instead of fixing the bug.";
      }

      modeButtons.forEach(function (btn) {
        const active = btn.getAttribute("data-hero-mode") === state.heroMode;
        btn.classList.toggle("is-active", active);
        btn.setAttribute("aria-selected", String(active));
      });

      // Hero Gate Pins & Plain-Language Check Legend
      const focusState = computeStationFocus(state.focusedGate);
      if (heroScrubCanvas && heroScrubCanvas.style) {
        if (prefersReducedMotion) {
          heroScrubCanvas.style.transition = "none";
        }
        heroScrubCanvas.style.transform = focusState.transform;
      }
      if (heroPosterImg && heroPosterImg.style) {
        if (prefersReducedMotion) {
          heroPosterImg.style.transition = "none";
        }
        heroPosterImg.style.transform = focusState.transform;
      }
      if (heroFocusFrame) {
        heroFocusFrame.hidden = !focusState.active;
        if (heroFocusFrame.style) {
          if (prefersReducedMotion) {
            heroFocusFrame.style.transition = "none";
          }
          if (focusState.active && focusState.frame) {
            heroFocusFrame.style.left = focusState.frame.leftPct + "%";
            heroFocusFrame.style.top = focusState.frame.topPct + "%";
          } else {
            heroFocusFrame.style.left = "";
            heroFocusFrame.style.top = "";
          }
        }
      }
      if (frameLoadFailed && heroStage && heroStage.classList) {
        heroStage.classList.add("is-poster-only");
      }

      heroPins.forEach(function (pin, idx) {
        if (!pin) return;
        const gateId = GATE_IDS[idx];
        const meta = GATE_DETAILS[gateId];
        const status = state.gateStatuses[idx] || "PASS";
        pin.classList.toggle("is-pass", status === "PASS");
        pin.classList.toggle("is-fail", status === "FAIL");
        pin.classList.toggle("is-running", status === "running");
        pin.classList.toggle("is-queued", status === "queued");
        pin.classList.toggle("is-active", idx === activeStationIndex);
        const isFocused = state.focusedGate === gateId;
        pin.setAttribute("aria-pressed", String(isFocused));
        pin.classList.toggle("is-focused", isFocused);
        if (meta) {
          pin.setAttribute("aria-label", meta.title + " Result: " + resultWordForStatus(status));
        }
        const stateEl = pin.querySelector(".gate-pin-state");
        if (stateEl) stateEl.textContent = pinSymbolForStatus(status);
      });

      legendItems.forEach(function (item) {
        const gateId = item.getAttribute("data-gate");
        const idx = GATE_IDS.indexOf(gateId);
        if (idx === -1) return;
        const status = state.gateStatuses[idx] || "PASS";
        const isFocused = state.focusedGate === gateId;
        item.classList.toggle("is-pass", status === "PASS");
        item.classList.toggle("is-fail", status === "FAIL");
        item.classList.toggle("is-running", status === "running");
        item.classList.toggle("is-queued", status === "queued");
        item.classList.toggle("is-active", idx === activeStationIndex);
        item.classList.toggle("is-focused", isFocused);
        item.setAttribute("aria-pressed", String(isFocused));
        const ansEl = item.querySelector(".legend-ans");
        if (ansEl) {
          ansEl.textContent = legendAnswerForState(scenario.id, gateId, status, isApproved);
        }
        const markEl = item.querySelector(".legend-mark");
        if (markEl) markEl.textContent = pinSymbolForStatus(status);
        const srEl = item.querySelector(".sr-only");
        if (srEl) srEl.textContent = statusLabel(status);
      });

      // Hero Verdict Overlay (earned only after active index reaches failing gate or end in verified mode)
      const verdictEarned = isVerdictEarned(state.heroMode, maxReachedIndex, scenario);
      if (beamVerdict) {
        beamVerdict.classList.toggle("is-earned", verdictEarned);
        beamVerdict.setAttribute("data-earned", String(verdictEarned));
        beamVerdict.classList.toggle("hud-outcome-approved", isApproved);
        beamVerdict.classList.toggle("hud-outcome-blocked", !isApproved);
        const badge = beamVerdict.querySelector(".outcome-badge");
        if (badge) {
          badge.textContent = isRunning
            ? "Evaluating · " + (GATE_CLI_LABELS[state.runningGate] || "checks")
            : isApproved
              ? "Approved · exit 0"
              : "Blocked · exit 1";
        }
      }
      if (outcomeDetail) {
        outcomeDetail.innerHTML = isRunning
          ? "Running checks 0 to 3A..."
          : isApproved
            ? "All 4 checks passed across 200 edge inputs and code mutations."
            : scenario.id === "mock-abuse"
              ? 'Fails &ldquo;Were the tests weakened or mocked?&rdquo; &mdash; <code>@patch</code> mocked the function under test.'
              : scenario.id === "boundary-mutant"
                ? 'Fails &ldquo;Does the fix work for more than one input?&rdquo; &mdash; changing <code>&gt;=</code> to <code>&gt;</code> still passed.'
                : 'Fails &ldquo;Were the tests weakened or mocked?&rdquo; &mdash; <code>assert token is not None</code> replaced a real expected value.';
      }
      if (stageVerdict) {
        stageVerdict.textContent = isRunning
          ? "RUNNING..."
          : isApproved
            ? "APPROVED (exit 0)"
            : "BLOCKED (exit 1)";
        stageVerdict.classList.toggle("is-approved", isApproved);
        stageVerdict.classList.toggle("is-blocked", !isApproved);
      }

      renderGateDetail(state);

      // Proof Simulator Tabs & Diffs
      simTabs.forEach(function (tab) {
        const active = tab.getAttribute("data-scenario") === state.scenarioId;
        tab.classList.toggle("is-active", active);
        tab.setAttribute("aria-selected", String(active));
      });

      if (prTitleEl) prTitleEl.textContent = scenario.prTitle;
      if (standardCiEl) standardCiEl.textContent = scenario.standardCi;
      if (narrativeEl) {
        narrativeEl.textContent =
          state.phase === "fixed" && scenario.fixedSummary
            ? scenario.fixedSummary
            : scenario.narrative;
      }
      if (srcFilenameEl) srcFilenameEl.textContent = scenario.srcFilename;
      if (srcDiffEl) {
        srcDiffEl.innerHTML = renderDiffHtml(
          state.phase === "fixed" && scenario.fixedSrcDiff ? scenario.fixedSrcDiff : scenario.srcDiff
        );
      }
      if (testFilenameEl) testFilenameEl.textContent = scenario.testFilename;
      if (testDiffEl) {
        testDiffEl.innerHTML = renderDiffHtml(
          state.phase === "fixed" && scenario.fixedTestDiff
            ? scenario.fixedTestDiff
            : scenario.testDiff
        );
      }

      // Verdict Banner
      const bannerTarget = verdictBannerEl || verdictWrapEl;
      if (verdictWrapEl) {
        verdictWrapEl.classList.toggle("verdict-approved", isApproved && !isRunning);
        verdictWrapEl.classList.toggle("verdict-blocked", !isApproved || isRunning);
      }
      if (bannerTarget) {
        bannerTarget.classList.toggle("verdict-approved", isApproved && !isRunning);
        bannerTarget.classList.toggle("verdict-blocked", !isApproved || isRunning);
      }
      if (verdictTextEl) {
        if (state.phase === "running") {
          verdictTextEl.textContent =
            "RUNNING DETERMINISTIC TRACE (" + (state.runningGate || "g0").toUpperCase() + ")...";
        } else if (state.phase === "fixing") {
          verdictTextEl.textContent = "APPLYING INVARIANT TEST & RE-RUNNING GATES...";
        } else if (state.phase === "fixed") {
          verdictTextEl.textContent = "VERIFIED — ALL MUTANTS KILLED";
        } else {
          verdictTextEl.textContent = scenario.verdictText;
        }
      }
      if (exitCodeEl) {
        const codeText = isRunning
          ? "evaluating · 0 LLM tokens"
          : "exit " + (isApproved ? 0 : scenario.exitCode) + " · 0 LLM tokens";
        exitCodeEl.textContent = codeText;
      }

      // Gate Rows
      if (gatesListEl) {
        gatesListEl.innerHTML = scenario.gates
          .map(function (item, idx) {
            const gateId = GATE_IDS[idx];
            const st = state.gateStatuses[idx] || item.status;
            const badgeCls = badgeClassForStatus(st);
            const rowCls = rowClassForStatus(st);
            const isFocused = state.focusedGate === gateId;
            const detailText =
              st === "queued"
                ? "Queued for deterministic verification..."
                : st === "running"
                  ? "Inspecting diff scope..."
                  : state.phase === "fixed"
                    ? "Verified clean after invariant fix applied."
                    : item.summary;

            return (
              '<div id="proof-gate-' +
              gateId +
              '" class="gate-row ' +
              rowCls +
              (isFocused ? " is-focused" : "") +
              '">' +
              '<div class="gate-row-top">' +
              '<span class="gate-row-name">' +
              escapeHtml(item.gate) +
              ' <span class="gate-id-suffix">' +
              escapeHtml(GATE_CLI_LABELS[gateId] || gateId) +
              "</span></span>" +
              '<span class="sim-tab-badge ' +
              badgeCls +
              '">' +
              escapeHtml(statusLabel(st)) +
              "</span>" +
              "</div>" +
              '<div class="gate-row-detail">' +
              escapeHtml(detailText) +
              "</div>" +
              "</div>"
            );
          })
          .join("");
      }

      renderFixPanel(state, scenario);
    }

    fsm.subscribe(view);

    function setActiveStation(index, shouldEmit) {
      const clamped = Number.isInteger(index) ? Math.max(-1, Math.min(GATE_IDS.length - 1, index)) : -1;
      const changed = clamped !== activeStationIndex;
      activeStationIndex = clamped;
      if (clamped >= 0) {
        maxReachedIndex = Math.max(maxReachedIndex, clamped);
      }
      const state = fsm.getState();
      const scenario = SCENARIOS[state.scenarioId] || SCENARIOS["counterfeit-red"];
      heroPins.forEach(function (pin, idx) {
        if (pin && pin.classList) {
          pin.classList.toggle("is-active", idx === activeStationIndex);
        }
      });
      legendItems.forEach(function (item) {
        const idx = GATE_IDS.indexOf(item.getAttribute("data-gate"));
        if (item.classList) {
          item.classList.toggle("is-active", idx === activeStationIndex);
        }
      });
      if (beamVerdict) {
        const earned = isVerdictEarned(state.heroMode, maxReachedIndex, scenario);
        beamVerdict.classList.toggle("is-earned", earned);
        beamVerdict.setAttribute("data-earned", String(earned));
      }
      if (shouldEmit && changed && activeStationIndex >= 0) {
        emitStageEvent(eventTarget, "cordis:gate-active", {
          gate: GATE_IDS[activeStationIndex],
          index: activeStationIndex
        });
      }
    }

    function runTrace(scenarioId) {
      clearTimers();
      maxReachedIndex = 0;
      activeStationIndex = 0;
      fsm.startRun(scenarioId);
      if (prefersReducedMotion) {
        maxReachedIndex = GATE_IDS.length - 1;
        activeStationIndex = GATE_IDS.length - 1;
        fsm.completeRun();
        return;
      }
      for (let step = 0; step < GATE_IDS.length; step += 1) {
        activeTimers.push(
          setTimeout(function () {
            setActiveStation(step, true);
            fsm.advanceGate(step);
          }, TRACE_STEP_MS * (step + 1))
        );
      }
    }

    function runFixFlow() {
      const current = fsm.getState();
      if (current.phase === "fixed") {
        clearTimers();
        fsm.resetToBroken();
        return;
      }
      clearTimers();
      const afterStart = fsm.startFix();
      if (afterStart.phase !== "fixing") {
        return;
      }
      if (prefersReducedMotion) {
        maxReachedIndex = GATE_IDS.length - 1;
        activeStationIndex = GATE_IDS.length - 1;
        fsm.completeFix();
        return;
      }
      activeTimers.push(
        setTimeout(function () {
          fsm.advanceFixToDiff();
        }, TRACE_STEP_MS)
      );
      activeTimers.push(
        setTimeout(function () {
          maxReachedIndex = GATE_IDS.length - 1;
          activeStationIndex = GATE_IDS.length - 1;
          fsm.completeFix();
        }, TRACE_STEP_MS * 2)
      );
    }

    // Bind Hero Mode Toggle
    modeButtons.forEach(function (btn) {
      btn.addEventListener("click", function () {
        clearTimers();
        const mode = btn.getAttribute("data-hero-mode");
        const nextState = fsm.setMode(mode);
        announce(
          nextState.heroMode === "verified"
            ? "Example switched to Clean example: APPROVED (exit 0)."
            : "Example switched to Blocked example: BLOCKED (exit 1)."
        );
      });
    });
    attachTablistArrowNav(modeButtons);

    function handleGateSelect(gate) {
      if (!gate) return;
      const idx = GATE_IDS.indexOf(gate);
      if (idx !== -1) {
        setActiveStation(idx, idx !== activeStationIndex);
      }
      if (typeof window !== "undefined") {
        focusScrollY = window.scrollY || window.pageYOffset || 0;
      }
      const nextState = fsm.focusGate(gate);
      const meta = GATE_DETAILS[gate];
      if (meta && nextState.focusedGate === gate) {
        announce(meta.title + " selected: " + meta.job);
      }
    }

    function applyStageFocus(gateOrNull, opts) {
      const options = opts || {};
      const validGate = gateOrNull && GATE_IDS.indexOf(gateOrNull) !== -1 ? gateOrNull : null;
      const idx = validGate ? GATE_IDS.indexOf(validGate) : -1;
      if (idx !== -1) {
        setActiveStation(idx, idx !== activeStationIndex);
      }
      if (typeof window !== "undefined") {
        focusScrollY = window.scrollY || window.pageYOffset || 0;
      }
      const nextState = options.toggle && validGate
        ? fsm.focusGate(validGate)
        : fsm.setFocusedGate(validGate);
      return computeStationFocus(nextState.focusedGate);
    }

    if (heroStage) {
      const ctrl = { applyFocus: applyStageFocus };
      if (stageControllers) {
        stageControllers.set(doc, ctrl);
      }
      latestStageController = ctrl;
    }

    // Bind Hero Gate Pins & Plain-Language Check Legend (including hover/focus mirroring)
    heroPins.forEach(function (pin) {
      if (!pin) return;
      pin.addEventListener("click", function () {
        handleGateSelect(pin.getAttribute("data-gate"));
      });
    });

    const legendHoverState = {};
    legendItems.forEach(function (item) {
      if (!item) return;
      const gate = item.getAttribute("data-gate");
      const idx = GATE_IDS.indexOf(gate);
      const pin = idx !== -1 ? heroPins[idx] : null;
      item.addEventListener("click", function () {
        handleGateSelect(gate);
      });
      if (pin && gate) {
        legendHoverState[gate] = { hover: false, focus: false };
        const syncHover = function () {
          const st = legendHoverState[gate];
          pin.classList.toggle("is-hovered", Boolean(st && (st.hover || st.focus)));
        };
        item.addEventListener("mouseenter", function () {
          legendHoverState[gate].hover = true;
          syncHover();
        });
        item.addEventListener("mouseleave", function () {
          legendHoverState[gate].hover = false;
          syncHover();
        });
        item.addEventListener("focus", function () {
          legendHoverState[gate].focus = true;
          syncHover();
        });
        item.addEventListener("blur", function () {
          legendHoverState[gate].focus = false;
          syncHover();
        });
      }
    });

    // Escape restores scale(1) when a station is punched in
    if (heroStage || heroPins.some(Boolean)) {
      doc.addEventListener("keydown", function (event) {
        if (event.key === "Escape" && fsm.getState().focusedGate) {
          fsm.setFocusedGate(null);
        }
      });
    }

    // Scroll drives active station 0->3 (passive, no scroll-jacking) and restores scale(1)
    if (heroStage && typeof window !== "undefined" && typeof window.addEventListener === "function") {
      let scrollRaf = 0;
      const onStageScroll = function () {
        scrollRaf = 0;
        const rect =
          typeof heroStage.getBoundingClientRect === "function"
            ? heroStage.getBoundingClientRect()
            : { top: 0, height: 480 };
        const vh =
          window.innerHeight ||
          (doc.documentElement && doc.documentElement.clientHeight) ||
          800;
        const scrollY = window.scrollY || window.pageYOffset || 0;
        if (initialStageTop === null) {
          initialStageTop = rect.top + scrollY;
        }
        if (fsm.getState().focusedGate && Math.abs(scrollY - focusScrollY) > 4) {
          fsm.setFocusedGate(null);
        }
        const nextIdx = computeStationIndexFromScroll(
          rect.top,
          rect.height,
          vh,
          initialStageTop
        );
        if (nextIdx !== activeStationIndex) {
          setActiveStation(nextIdx, true);
          renderGateDetail(fsm.getState());
        }
      };
      const scheduleStageScroll = function () {
        if (typeof window.requestAnimationFrame === "function") {
          if (!scrollRaf) {
            scrollRaf = window.requestAnimationFrame(onStageScroll);
          }
        } else {
          onStageScroll();
        }
      };
      window.addEventListener("scroll", scheduleStageScroll, { passive: true });
    }

    // Bind Hero Run Demo CTA
    if (heroRunDemoBtn) {
      heroRunDemoBtn.addEventListener("click", function () {
        runTrace(fsm.getState().scenarioId);
      });
    }

    // Bind Scenario Tabs + Replay
    simTabs.forEach(function (tab) {
      tab.addEventListener("click", function () {
        const scenarioId = tab.getAttribute("data-scenario");
        if (!scenarioId || !SCENARIOS[resolveScenarioId(scenarioId)]) {
          return;
        }
        runTrace(scenarioId);
      });
    });
    attachTablistArrowNav(simTabs);

    artifactTabs.forEach(function (tab) {
      tab.addEventListener("click", function () {
        const kind = tab.getAttribute("data-artifact");
        if (!kind) return;
        fsm.setArtifactTab(kind);
      });
    });
    attachTablistArrowNav(artifactTabs);

    if (replayBtn) {
      replayBtn.addEventListener("click", function () {
        runTrace(fsm.getState().scenarioId);
      });
    }

    if (fixActionBtn) {
      fixActionBtn.addEventListener("click", runFixFlow);
    }

    // Hydrate initial view matching JS-off defaults
    view(fsm.getState());

    // 4. Universal Copy Buttons with aria-live feedback
    doc.querySelectorAll("[data-copy-target]").forEach(function (btn) {
      btn.addEventListener("click", function () {
        const targetId = btn.getAttribute("data-copy-target");
        const targetEl = targetId ? doc.getElementById(targetId) : null;
        if (!targetEl) {
          return;
        }
        const labelSpan = btn.querySelector("[data-copy-label], span:not([aria-hidden='true'])");
        const firstTextNode =
          !labelSpan && btn.firstChild && btn.firstChild.nodeType === 3 ? btn.firstChild : null;
        const originalLabel = labelSpan
          ? labelSpan.textContent
          : firstTextNode
            ? firstTextNode.nodeValue
            : "Copy";
        copyTextToClipboard(targetEl.textContent || "").then(function (copied) {
          if (!copied) {
            return;
          }
          btn.classList.add("is-copied");
          if (labelSpan) {
            labelSpan.textContent = "Copied";
          } else if (firstTextNode) {
            firstTextNode.nodeValue = "Copied brief to clipboard ";
          }
          announce("Copied " + targetId + " to clipboard.");
          setTimeout(function () {
            btn.classList.remove("is-copied");
            if (labelSpan) {
              labelSpan.textContent = originalLabel;
            } else if (firstTextNode) {
              firstTextNode.nodeValue = originalLabel;
            }
          }, 1600);
        });
      });
    });

    // 5. Integration Workbench Tabs (#deploy)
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

    // 6. Interactive Config & Workflow Builder (#deploy / #builder)
    const cfgForm = doc.getElementById("config-form");
    const cfgFailMode = doc.getElementById("cfg-fail-mode");
    const cfgLanguage = doc.getElementById("cfg-language");
    const cfgBaseRef = doc.getElementById("cfg-base-ref");
    const tomlOut = doc.getElementById("toml-out");
    const yamlOut = doc.getElementById("yaml-out");

    if (tomlOut && !tomlOut.getAttribute("aria-live")) {
      tomlOut.setAttribute("aria-live", "polite");
    }
    if (yamlOut && !yamlOut.getAttribute("aria-live")) {
      yamlOut.setAttribute("aria-live", "polite");
    }

    function updateGeneratedConfigs() {
      if (!cfgForm) {
        return;
      }
      const language = cfgLanguage ? cfgLanguage.value : "python";
      const enabledGates =
        language === "polyglot-g1" ? ["gate0", "gate1"] : ["gate0", "gate1", "gate2", "gate3a"];
      const failOnBlocked = cfgFailMode ? cfgFailMode.value === "block" : false;
      const baseRef = cfgBaseRef ? cfgBaseRef.value : "origin/main";

      if (tomlOut) {
        tomlOut.textContent = generateCordisToml({
          marThreshold: 0.25,
          excludePaths: ["migrations/", "generated/", "docs/"],
          enabledGates: enabledGates
        });
      }
      if (yamlOut) {
        yamlOut.textContent = generateGithubWorkflowYaml({
          baseRef: baseRef,
          sarif: true,
          suggestTest: true,
          failOnBlocked: failOnBlocked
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

    // 7. 14-Day Shadow-Mode Pilot Configurator (#pilot / #waitlist) — strictly client-side
    const wlForm = doc.getElementById("waitlist-form");
    const pilotRole = doc.getElementById("pilot-role");
    const pilotSize = doc.getElementById("pilot-size");
    const pilotAgent = doc.getElementById("pilot-agent");
    const pilotCi = doc.getElementById("pilot-ci");
    const pilotBriefEl = doc.getElementById("pilot-brief");
    const wlHandoffLink = doc.getElementById("wl-handoff-link");

    function updateTailoredPilotSummary() {
      const payload = {
        role: pilotRole ? pilotRole.value : "CTO / VP Engineering",
        teamSize: pilotSize ? pilotSize.value : "16-50 engineers",
        aiAgent: pilotAgent ? pilotAgent.value : "Claude Code",
        ciProvider: pilotCi ? pilotCi.value : "GitHub Actions"
      };
      const plan = buildTailoredPilotPlan(payload);
      if (pilotBriefEl) {
        pilotBriefEl.textContent = plan.summaryText;
      }
      if (wlHandoffLink) {
        wlHandoffLink.setAttribute("href", buildPilotIssueUrl(payload));
      }
    }

    [pilotRole, pilotSize, pilotAgent, pilotCi].forEach(function (selectEl) {
      if (selectEl) {
        selectEl.addEventListener("change", updateTailoredPilotSummary);
        selectEl.addEventListener("input", updateTailoredPilotSummary);
      }
    });
    updateTailoredPilotSummary();

    if (wlForm) {
      wlForm.addEventListener("submit", function (event) {
        event.preventDefault();
        updateTailoredPilotSummary();
        announce(
          "Tailored pilot brief updated client-side. Copy the brief or open the GitHub Issues link yourself."
        );
        if (wlHandoffLink) {
          wlHandoffLink.focus();
        }
      });
    }
  }

  return {
    SCENARIOS: SCENARIOS,
    WORKBENCH_SNIPPETS: WORKBENCH_SNIPPETS,
    GATE_DETAILS: GATE_DETAILS,
    GATE_COORDS: GATE_COORDS,
    CordisDemoFSM: CordisDemoFSM,
    computeStationFocus: computeStationFocus,
    computeStationIndexFromScroll: computeStationIndexFromScroll,
    isVerdictEarned: isVerdictEarned,
    focusStation: focusStation,
    escapeHtml: escapeHtml,
    renderDiffHtml: renderDiffHtml,
    evaluateScenarioVerdict: evaluateScenarioVerdict,
    buildTailoredPilotPlan: buildTailoredPilotPlan,
    sanitizeRef: sanitizeRef,
    normalizeExcludes: normalizeExcludes,
    generateCordisToml: generateCordisToml,
    generateGithubWorkflowYaml: generateGithubWorkflowYaml,
    getPricingDisplay: getPricingDisplay,
    validateEmail: validateEmail,
    buildWaitlistBrief: buildWaitlistBrief,
    buildWaitlistMailto: buildWaitlistMailto,
    buildPilotIssueUrl: buildPilotIssueUrl,
    initApp: initApp
  };
});
