/**
 * Cordis Static Website — Interactive Proof Workbench, 3D Bench Hooks & Client-Side Builders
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
          gate: "Gate 0 · Hook & Actor Guard",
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
          gate: "Gate 0 · Hook & Actor Guard",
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
          gate: "Gate 0 · Hook & Actor Guard",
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
          gate: "Gate 0 · Hook & Actor Guard",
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
        "        uses: janmejai2002/cordis@v0.3.0",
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
      "          fetch-depth: 2",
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
   * Construct a GitHub Issues URL carrying the sanitized pilot brief.
   * @param {object} input
   * @returns {string}
   */
  function buildPilotIssueUrl(input) {
    const title = "14-Day Shadow-Mode Pilot Request";
    const body = buildWaitlistBrief(input);
    return (
      "https://github.com/janmejai2002/cordis/issues/new?title=" +
      encodeURIComponent(title) +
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

  /**
   * Initialize the Hero 3D Stage mount hooks, gate focus controls, and beam simulation.
   */
  function initHero3DStage(doc, prefersReducedMotion) {
    const stageEl = doc.getElementById("hero-3d-stage");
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
    let focusedGate = null;
    const hudPills = [hudG0, hudG1, hudG2, hudG3a].filter(Boolean);
    const eventTarget = stageEl || tiltCard;

    function setPillState(pill, status) {
      if (!pill) return;
      pill.classList.toggle("is-pass", status === "PASS");
      pill.classList.toggle("is-fail", status === "FAIL");
      const stateEl = pill.querySelector(".hud-state");
      if (stateEl) stateEl.textContent = status;
    }

    function applyHeroMode(nextMode, emitEvent) {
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

      if (emitEvent) {
        emitStageEvent(eventTarget, "cordis:mode-change", { mode: heroMode });
      }
    }

    modeButtons.forEach(function (btn) {
      btn.addEventListener("click", function () {
        applyHeroMode(btn.getAttribute("data-hero-mode"), true);
        if (prefersReducedMotion) {
          drawBeamFrame(0.62);
        }
      });
    });
    attachTablistArrowNav(modeButtons);

    hudPills.forEach(function (pill) {
      pill.addEventListener("click", function () {
        const gate = pill.getAttribute("data-gate");
        if (!gate) return;
        focusedGate = focusedGate === gate ? null : gate;
        hudPills.forEach(function (p) {
          const isFocused = p.getAttribute("data-gate") === focusedGate;
          p.setAttribute("aria-pressed", String(isFocused));
          p.classList.toggle("is-focused", isFocused);
        });
        emitStageEvent(eventTarget, "cordis:gate-focus", { gate: gate });
      });
    });

    // HTML5 Canvas Kinetic Beam & PR Packet Simulation (fallback until Three.js runtime attaches)
    const ctx = canvas && canvas.getContext ? canvas.getContext("2d") : null;
    let cw = 0;
    let ch = 0;

    function syncCanvasSize() {
      if (!canvas || !ctx) return;
      const rect = tiltCard.getBoundingClientRect();
      if (!rect.width || !rect.height) return;
      const dpr = Math.min(window.devicePixelRatio || 1, 1.75);
      cw = rect.width;
      ch = rect.height;
      canvas.width = Math.round(cw * dpr);
      canvas.height = Math.round(ch * dpr);
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    }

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

      ctx.save();
      ctx.lineWidth = 2;
      ctx.beginPath();
      ctx.moveTo(P_IN.x * cw, P_IN.y * ch);
      ctx.lineTo(P_SPLIT.x * cw, P_SPLIT.y * ch);
      if (isTampered) {
        ctx.lineTo(P_QUAR.x * cw, P_QUAR.y * ch);
        ctx.strokeStyle = "rgba(251, 113, 133, 0.45)";
      } else {
        ctx.lineTo(P_OUT.x * cw, P_OUT.y * ch);
        ctx.strokeStyle = "rgba(16, 185, 129, 0.45)";
      }
      ctx.stroke();
      ctx.restore();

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
            col = "rgba(251, 113, 133, 1)";
            rad = 6.0;
            if (i === 0 && qt > 0.72) {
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
                "rgba(251, 113, 133, " + ((1 - qt) * 0.75).toFixed(2) + ")";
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

      hudPills.forEach(function (pill, idx) {
        if (!pill) return;
        pill.classList.toggle("is-pulsing", idx === activeGateIdx);
      });
    }

    syncCanvasSize();
    if (typeof window !== "undefined") {
      window.addEventListener("resize", syncCanvasSize);
    }

    applyHeroMode("tampered", false);

    if (prefersReducedMotion || !ctx) {
      drawBeamFrame(0.62);
      return;
    }

    let isVisible = true;
    let rafId = null;
    let startTs = null;

    function tick(ts) {
      rafId = null;
      if (!isVisible || doc.hidden) {
        return;
      }
      if (startTs === null) startTs = ts;
      const phase = ((ts - startTs) / 3400) % 1;
      drawBeamFrame(phase);
      rafId = window.requestAnimationFrame(tick);
    }

    function scheduleTick() {
      if (
        rafId === null &&
        isVisible &&
        !doc.hidden &&
        typeof window !== "undefined" &&
        typeof window.requestAnimationFrame === "function"
      ) {
        rafId = window.requestAnimationFrame(tick);
      }
    }

    if (typeof window !== "undefined" && "IntersectionObserver" in window) {
      const visObserver = new window.IntersectionObserver(
        function (entries) {
          entries.forEach(function (entry) {
            isVisible = entry.isIntersecting;
            if (isVisible) {
              scheduleTick();
            } else if (rafId !== null && typeof window.cancelAnimationFrame === "function") {
              window.cancelAnimationFrame(rafId);
              rafId = null;
            }
          });
        },
        { threshold: 0.05 }
      );
      visObserver.observe(tiltCard);
    }

    doc.addEventListener("visibilitychange", function () {
      if (doc.hidden) {
        if (rafId !== null && typeof window !== "undefined" && typeof window.cancelAnimationFrame === "function") {
          window.cancelAnimationFrame(rafId);
          rafId = null;
        }
      } else {
        scheduleTick();
      }
    });

    scheduleTick();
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

    // 2. Hero 3D Stage Mount + HUD Gate Events
    initHero3DStage(doc, prefersReducedMotion);

    // 3. Universal Copy Buttons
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

    // 4. Interactive Verification Proof Simulator (#proof / #simulator)
    let activeScenarioId = "counterfeit-red";
    let activeArtifact = "remediation";

    const simTabs = doc.querySelectorAll(".sim-tab");
    const artifactTabs = doc.querySelectorAll(".artifact-tab");
    const rerunBtn = doc.getElementById("sim-rerun-btn");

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

    function renderArtifact() {
      const scenario = SCENARIOS[activeScenarioId];
      if (!scenario || !artifactCodeEl) {
        return;
      }
      artifactCodeEl.textContent =
        activeArtifact === "sarif" ? scenario.sarif : scenario.remediation;
    }

    function renderScenario(scenarioId) {
      const scenario = SCENARIOS[scenarioId];
      if (!scenario) {
        return;
      }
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
        gatesListEl.innerHTML = scenario.gates
          .map(function (item) {
            const badgeClass =
              item.status === "PASS"
                ? "badge-pass"
                : item.status === "SKIPPED"
                  ? "badge-skip"
                  : "badge-fail";
            const rowStateClass =
              item.status === "FAIL"
                ? "is-fail"
                : item.status === "SKIPPED"
                  ? "is-skip"
                  : "is-pass";

            return (
              '<div class="gate-row ' +
              rowStateClass +
              '">' +
              '<div class="gate-row-top">' +
              '<span class="gate-row-name">' +
              escapeHtml(item.gate) +
              "</span>" +
              '<span class="sim-tab-badge ' +
              badgeClass +
              '">' +
              escapeHtml(item.status) +
              "</span>" +
              "</div>" +
              '<div class="gate-row-detail">' +
              escapeHtml(item.summary) +
              "</div>" +
              "</div>"
            );
          })
          .join("");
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
        renderScenario(scenarioId);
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
        renderScenario(activeScenarioId);
      });
    }

    renderScenario(activeScenarioId);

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
    renderWorkbench("actions");

    // 6. Interactive Config & Workflow Builder (#deploy / #config-builder)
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
          failOnBlocked: cfgFail ? cfgFail.checked : false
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

    // 7. 14-Day Shadow-Mode Pilot Configurator (#pilot / #waitlist)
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
    const wlHandoffLink = doc.getElementById("wl-handoff-link");

    function updateTailoredPilotSummary() {
      if (!pilotSummaryCards && !pilotSummaryText) return;
      const plan = buildTailoredPilotPlan({
        role: pilotRole ? pilotRole.value : "CTO / VP Engineering",
        teamSize: pilotSize ? pilotSize.value : "16-50 engineers",
        aiAgent: pilotAgent ? pilotAgent.value : "Claude Code",
        ciProvider: pilotCi ? pilotCi.value : "GitHub Actions"
      });
      if (pilotSummaryCards) {
        pilotSummaryCards.innerHTML = [
          { title: "1. Rollout Scope", text: plan.rolloutScope },
          { title: "2. Hook & Gate Focus", text: plan.agentFirewall },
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

    if (wlForm) {
      wlForm.addEventListener("submit", function (event) {
        event.preventDefault();
        const emailVal = wlEmail ? wlEmail.value.trim() : "";
        if (emailVal && !validateEmail(emailVal)) {
          if (wlError) {
            wlError.textContent =
              "Enter a valid work email address (e.g. cto@company.com) or leave blank to generate the brief without email.";
            wlError.hidden = false;
          }
          if (wlResult) wlResult.hidden = true;
          if (wlEmail) wlEmail.focus();
          return;
        }
        if (wlError) wlError.hidden = true;
        const payload = {
          email: emailVal || "optional (not provided)",
          role: pilotRole ? pilotRole.value : "CTO / VP Engineering",
          teamSize: pilotSize ? pilotSize.value : "16-50 engineers",
          deployment: pilotCi ? pilotCi.value : "GitHub Actions",
          aiTools: pilotAgent ? pilotAgent.value : "Claude Code"
        };
        if (wlBriefOutput) {
          wlBriefOutput.textContent = buildWaitlistBrief(payload);
        }
        if (wlHandoffLink) {
          wlHandoffLink.setAttribute("href", buildPilotIssueUrl(payload));
        }
        if (wlResult) {
          wlResult.hidden = false;
        }
      });
    }

    // 8. FAQ Accordion (#compare / #faq)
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
    WORKBENCH_SNIPPETS: WORKBENCH_SNIPPETS,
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
