/**
 * Cordis B2B SaaS Static Website — Client-Side Interactivity & Pure Generators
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
      verdictText: "BLOCKED — COUNTERFEIT RED DETECTED",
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
        "# All prosecution gates passed (exit 0).",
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
        "name: Cordis PR Prosecutor",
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
        "  prosecute:",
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
        "      - name: Run Cordis Adversarial Prosecutor",
        "        uses: janmejai2002/cordis@v0.3.0",
        "        with:",
        "          base-ref: ${{ github.event.pull_request.base.sha }}",
        '          github-comment: "true"',
        '          suggest-test: "true"',
        '          sarif-output: "cordis.sarif"',
        '          fail-on-blocked: "true"',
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
        "# 4. Prosecute your working tree diff before opening a PR",
        "cordis verify-git --base-ref HEAD~1 \\",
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
   * Strips newlines, carriage returns, and quotes that could break syntax.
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
      "name: Cordis PR Prosecutor",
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
      "  prosecute:",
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
      "      - name: Run Cordis Prosecutor",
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
   * Build a clean, plain-text pilot request brief from waitlist inputs.
   * @param {{ email?: string, role?: string, teamSize?: string, deployment?: string, aiTools?: string }} input
   * @returns {string}
   */
  function buildWaitlistBrief(input) {
    const data = input || {};
    const email = sanitizeRef(data.email, "unknown@company.com");
    const role = sanitizeRef(data.role, "CTO / VP Engineering");
    const teamSize = sanitizeRef(data.teamSize, "16-50 engineers");
    const deployment = sanitizeRef(data.deployment, "Hosted GitHub App Pilot");
    const aiTools = sanitizeRef(data.aiTools, "Claude Code, Cursor");

    return [
      "Cordis Design Partner Pilot Request",
      "-----------------------------------",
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
    const subject = "Cordis Design Partner Pilot Request";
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

    // 2. Hero Command Tabs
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

    // 4. Interactive Prosecutor Simulator
    let activeScenarioId = "counterfeit-red";
    let activeArtifact = "remediation";
    let animTimers = [];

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
        exitCodeEl.textContent =
          "exit " + scenario.exitCode + " · 0 LLM tokens";
      }

      if (gatesListEl) {
        const shouldAnimate = Boolean(animate) && !prefersReducedMotion;
        gatesListEl.innerHTML = scenario.gates
          .map(function (item) {
            const badgeClass =
              item.status === "PASS"
                ? "badge-pass"
                : item.status === "SKIPPED"
                  ? "badge-skip"
                  : "badge-fail";
            return (
              '<div class="gate-row' +
              (shouldAnimate ? " is-running" : "") +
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

        if (shouldAnimate) {
          const rows = gatesListEl.querySelectorAll(".gate-row");
          rows.forEach(function (row, idx) {
            const tId = setTimeout(function () {
              row.classList.remove("is-running");
            }, 90 * (idx + 1));
            animTimers.push(tId);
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

    renderScenario(activeScenarioId, false);

    // 5. Integration Workbench Tabs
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

    // 6. Interactive Config & Workflow Builder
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

    // 7. Pricing Billing Toggle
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

    // 8. Design Partner Waitlist / Pilot Intake Form
    const wlForm = doc.getElementById("waitlist-form");
    const wlEmail = doc.getElementById("wl-email");
    const wlRole = doc.getElementById("wl-role");
    const wlSize = doc.getElementById("wl-size");
    const wlDeploy = doc.getElementById("wl-deploy");
    const wlTools = doc.getElementById("wl-tools");
    const wlError = doc.getElementById("wl-error");
    const wlResult = doc.getElementById("wl-result");
    const wlBriefOutput = doc.getElementById("wl-brief-output");
    const wlMailtoLink = doc.getElementById("wl-mailto-link");

    if (wlForm) {
      wlForm.addEventListener("submit", function (event) {
        event.preventDefault();
        const emailVal = wlEmail ? wlEmail.value.trim() : "";
        if (!validateEmail(emailVal)) {
          if (wlError) {
            wlError.textContent = "Please enter a valid work email address (e.g. name@company.com).";
            wlError.hidden = false;
          }
          if (wlResult) wlResult.hidden = true;
          if (wlEmail) wlEmail.focus();
          return;
        }
        if (wlError) wlError.hidden = true;
        const payload = {
          email: emailVal,
          role: wlRole ? wlRole.value : "CTO / VP Engineering",
          teamSize: wlSize ? wlSize.value : "16-50 engineers",
          deployment: wlDeploy ? wlDeploy.value : "Hosted GitHub App Pilot",
          aiTools: wlTools ? wlTools.value : "Claude Code, Cursor"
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

    // 9. FAQ Accordion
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
