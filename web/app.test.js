"use strict";

const test = require("node:test");
const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");

const web = require("./app.js");

const WEB_DIR = __dirname;
const INDEX_HTML = fs.readFileSync(path.join(WEB_DIR, "index.html"), "utf8");
const STYLES_CSS = fs.readFileSync(path.join(WEB_DIR, "styles.css"), "utf8");

test("escapeHtml neutralizes HTML special characters and handles nullish values", () => {
  assert.equal(
    web.escapeHtml(`<script>alert("x" & 'y')</script>`),
    "&lt;script&gt;alert(&quot;x&quot; &amp; &#39;y&#39;)&lt;/script&gt;"
  );
  assert.equal(web.escapeHtml(null), "");
  assert.equal(web.escapeHtml(undefined), "");
});

test("renderDiffHtml classifies additions, deletions, hunks, and escapes HTML", () => {
  const rendered = web.renderDiffHtml([
    "@@ -1,2 +1,2 @@",
    "-    if x < 0:",
    "+    if x <= 0:",
    "     return x"
  ].join("\n"));

  assert.match(rendered, /<span class="diff-line diff-meta">@@ -1,2 \+1,2 @@<\/span>/);
  assert.match(rendered, /<span class="diff-line diff-del">-    if x &lt; 0:<\/span>/);
  assert.match(rendered, /<span class="diff-line diff-add">\+    if x &lt;= 0:<\/span>/);
  assert.match(rendered, /<span class="diff-line">     return x<\/span>/);
});

test("SCENARIOS align verdicts, exit codes, and valid SARIF 2.1.0 payloads", () => {
  const ids = Object.keys(web.SCENARIOS);
  assert.deepEqual(ids, [
    "counterfeit-red",
    "mock-abuse",
    "boundary-mutant",
    "verified-clean"
  ]);

  for (const id of ids) {
    const scenario = web.SCENARIOS[id];
    const verdict = web.evaluateScenarioVerdict(scenario);
    assert.equal(verdict.totalGates, 4, `${id} should report 4 gates`);

    if (id === "verified-clean") {
      assert.equal(verdict.passed, true);
      assert.equal(verdict.failedCount, 0);
      assert.equal(scenario.exitCode, 0);
    } else {
      assert.equal(verdict.passed, false);
      assert.ok(verdict.failedCount >= 1, `${id} must fail at least one gate`);
      assert.equal(scenario.exitCode, 1);
    }

    const sarif = JSON.parse(scenario.sarif);
    assert.equal(sarif.version, "2.1.0");
    assert.equal(sarif.runs[0].tool.driver.name, "Cordis");
    if (id === "verified-clean") {
      assert.equal(sarif.runs[0].results.length, 0);
    } else {
      assert.ok(sarif.runs[0].results.length >= 1);
    }
  }
});

test("generateCordisToml produces valid TOML with clamped MAR and sanitized excludes", () => {
  const toml = web.generateCordisToml({
    marThreshold: 1.5,
    excludePaths: 'migrations/, "evil\npath", docs/ ',
    enabledGates: ["gate0", "gate1", "gate2", "bogus_gate"]
  });

  assert.match(toml, /exclude_paths = \["migrations\/", "evilpath", "docs\/"\]/);
  assert.match(toml, /mar_threshold = 1\.00/);
  assert.match(toml, /enabled_gates = \["gate0", "gate1", "gate2"\]/);
  assert.doesNotMatch(toml, /bogus_gate/);

  const fallback = web.generateCordisToml({
    marThreshold: 0.01,
    enabledGates: []
  });
  assert.match(fallback, /mar_threshold = 0\.05/);
  assert.match(fallback, /enabled_gates = \["gate1"\]/);
});

test("generateGithubWorkflowYaml sanitizes baseRef and toggles SARIF step cleanly", () => {
  const withSarif = web.generateGithubWorkflowYaml({
    baseRef: "origin/main\n; rm -rf /",
    sarif: true,
    suggestTest: true,
    failOnBlocked: true
  });
  assert.match(withSarif, /base-ref: "origin\/main rm -rf \/"/);
  assert.match(withSarif, /security-events: write/);
  assert.match(withSarif, /sarif-output: "cordis\.sarif"/);
  assert.match(withSarif, /upload-sarif@v3/);

  const withoutSarif = web.generateGithubWorkflowYaml({
    baseRef: "   ",
    sarif: false,
    suggestTest: false,
    failOnBlocked: false
  });
  assert.match(withoutSarif, /base-ref: "origin\/main"/);
  assert.doesNotMatch(withoutSarif, /security-events: write/);
  assert.doesNotMatch(withoutSarif, /sarif-output:/);
  assert.match(withoutSarif, /suggest-test: "false"/);
  assert.match(withoutSarif, /fail-on-blocked: "false"/);
});

test("getPricingDisplay returns consistent annual and monthly pricing", () => {
  assert.deepEqual(web.getPricingDisplay("annual"), {
    amount: "$24",
    unit: "/ active committer / mo (billed annually)"
  });
  assert.deepEqual(web.getPricingDisplay("monthly"), {
    amount: "$29",
    unit: "/ active committer / mo (billed monthly)"
  });
});

test("waitlist helpers validate email and build sanitized pilot briefs & mailto links", () => {
  assert.equal(web.validateEmail("cto@acme.dev"), true);
  assert.equal(web.validateEmail("  vp@ai-team.io "), true);
  assert.equal(web.validateEmail("invalid-email"), false);
  assert.equal(web.validateEmail("bad@domain"), false);
  assert.equal(web.validateEmail(""), false);

  const brief = web.buildWaitlistBrief({
    email: "cto@acme.dev",
    role: "CTO / VP Engineering",
    teamSize: "51-200 engineers",
    deployment: "Air-Gapped Enterprise",
    aiTools: "Claude Code\n;Cursor"
  });
  assert.match(brief, /Work Email:\s+cto@acme\.dev/);
  assert.match(brief, /Engineering Size:\s+51-200 engineers/);
  assert.match(brief, /Deployment:\s+Air-Gapped Enterprise/);
  assert.match(brief, /AI Coding Tools:\s+Claude CodeCursor/);

  const mailto = web.buildWaitlistMailto({ email: "cto@acme.dev" });
  assert.match(mailto, /^mailto:janmejai2002@gmail\.com\?subject=/);
  assert.match(mailto, /cto%40acme\.dev/);
});

test("static website has zero external CDN dependencies, required sections, and responsive rules", () => {
  // No external CSS, JS, or font CDN imports
  assert.doesNotMatch(INDEX_HTML, /<link[^>]+href=["']https?:\/\//i);
  assert.doesNotMatch(INDEX_HTML, /<script[^>]+src=["']https?:\/\//i);
  assert.doesNotMatch(STYLES_CSS, /@import\s+url\(/i);
  assert.doesNotMatch(STYLES_CSS, /https?:\/\//i);

  // Local stylesheet and script wired properly
  assert.match(INDEX_HTML, /<link rel="stylesheet" href="styles\.css">/);
  assert.match(INDEX_HTML, /<script src="app\.js" defer><\/script>/);

  // Verified technical claims & required B2B sections present
  assert.match(INDEX_HTML, /anthropic-sdk-python#2053/);
  assert.match(INDEX_HTML, /instructor#2878/);
  assert.match(INDEX_HTML, /372 tests/);
  assert.match(INDEX_HTML, /id="simulator"/);
  assert.match(INDEX_HTML, /id="security"/);
  assert.match(INDEX_HTML, /id="pricing"/);
  assert.match(INDEX_HTML, /id="waitlist"/);
  assert.match(INDEX_HTML, /id="waitlist-form"/);
  assert.match(INDEX_HTML, /id="faq"/);

  // Reduced motion and wide/4K responsive breakpoints present
  assert.match(STYLES_CSS, /@media\s*\(prefers-reduced-motion:\s*reduce\)/);
  assert.match(STYLES_CSS, /@media\s*\(min-width:\s*2300px\)/);
  assert.match(STYLES_CSS, /@media\s*\(min-width:\s*3200px\)/);

  // Every data-copy-target points to an existing element ID in index.html
  const copyTargets = [...INDEX_HTML.matchAll(/data-copy-target="([^"]+)"/g)].map(
    (m) => m[1]
  );
  assert.ok(copyTargets.length >= 5);
  for (const id of copyTargets) {
    assert.ok(
      INDEX_HTML.includes(`id="${id}"`),
      `Missing element with id="${id}" for copy button`
    );
  }

  // Every data-scenario in index.html exists in SCENARIOS
  const scenarioButtons = [...INDEX_HTML.matchAll(/data-scenario="([^"]+)"/g)].map(
    (m) => m[1]
  );
  assert.equal(scenarioButtons.length, 4);
  for (const id of scenarioButtons) {
    assert.ok(web.SCENARIOS[id], `Unknown scenario "${id}" referenced in index.html`);
  }

  // Every data-wb in index.html exists in WORKBENCH_SNIPPETS
  const wbButtons = [...INDEX_HTML.matchAll(/data-wb="([^"]+)"/g)].map((m) => m[1]);
  assert.equal(wbButtons.length, 4);
  for (const key of wbButtons) {
    assert.ok(
      web.WORKBENCH_SNIPPETS[key],
      `Unknown workbench snippet "${key}" referenced in index.html`
    );
  }
});
