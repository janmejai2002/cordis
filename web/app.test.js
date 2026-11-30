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
  // No external CSS, JS, or font CDN imports (allow only canonical/alternate SEO links to our Pages URL)
  const externalLinkTags = [...INDEX_HTML.matchAll(/<link\b[^>]*href=["'](https?:\/\/[^"']+)["'][^>]*>/gi)];
  for (const match of externalLinkTags) {
    assert.match(match[0], /\brel=["'](?:canonical|alternate)["']/i, `Unexpected external <link>: ${match[0]}`);
    assert.equal(match[1], "https://cordis.janmejai.in/", `Unexpected external <link> href: ${match[1]}`);
  }
  assert.doesNotMatch(INDEX_HTML, /<script[^>]+src=["']https?:\/\//i);
  assert.doesNotMatch(STYLES_CSS, /@import\s+url\(/i);
  assert.doesNotMatch(STYLES_CSS, /https?:\/\//i);

  // Local stylesheet and script wired properly
  assert.match(INDEX_HTML, /<link rel="stylesheet" href="styles\.css">/);
  assert.match(INDEX_HTML, /<script src="app\.js" defer><\/script>/);

  // Verified technical claims & required B2B sections present
  assert.match(INDEX_HTML, /anthropic-sdk-python#2053/);
  assert.match(INDEX_HTML, /instructor#2878/);
  assert.match(INDEX_HTML, /373 tests/);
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

test("SEO metadata, JSON-LD, CNAME, robots.txt, and sitemap.xml are configured for custom domain", () => {
  const BASE_URL = "https://cordis.janmejai.in/";
  const HERO_IMG_URL = `${BASE_URL}assets/3d/hero-vault.png`;
  const SITEMAP_URL = `${BASE_URL}sitemap.xml`;

  const headMatch = INDEX_HTML.match(/<head>([\s\S]*?)<\/head>/i);
  assert.ok(headMatch, "Missing <head> block in index.html");
  const headHtml = headMatch[1];

  // Canonical and alternate hreflang
  assert.match(
    headHtml,
    /<link\s+rel="canonical"\s+href="https:\/\/cordis\.janmejai\.in\/">/i
  );
  assert.match(
    headHtml,
    /<link\s+rel="alternate"\s+hreflang="en"\s+href="https:\/\/cordis\.janmejai\.in\/">/i
  );

  // Open Graph & Twitter cards
  assert.match(headHtml, /<meta\s+property="og:type"\s+content="website">/i);
  assert.match(headHtml, /<meta\s+property="og:site_name"\s+content="Cordis">/i);
  assert.match(headHtml, /<meta\s+property="og:title"\s+content="[^"]+">/i);
  assert.match(headHtml, /<meta\s+property="og:description"\s+content="[^"]+">/i);
  assert.match(
    headHtml,
    /<meta\s+property="og:url"\s+content="https:\/\/cordis\.janmejai\.in\/">/i
  );
  assert.match(
    headHtml,
    /<meta\s+property="og:image"\s+content="https:\/\/cordis\.janmejai\.in\/assets\/3d\/hero-vault\.png">/i
  );
  assert.match(headHtml, /<meta\s+property="og:image:alt"\s+content="[^"]+">/i);
  assert.match(headHtml, /<meta\s+property="og:image:type"\s+content="image\/png">/i);
  assert.match(headHtml, /<meta\s+name="twitter:card"\s+content="summary_large_image">/i);
  assert.match(headHtml, /<meta\s+name="twitter:title"\s+content="[^"]+">/i);
  assert.match(headHtml, /<meta\s+name="twitter:description"\s+content="[^"]+">/i);
  assert.match(
    headHtml,
    /<meta\s+name="twitter:image"\s+content="https:\/\/cordis\.janmejai\.in\/assets\/3d\/hero-vault\.png">/i
  );

  // Every absolute https URL in <head> metadata tags (<link> and <meta>) starts with the custom domain base URL
  const headMetaAndLinkTags = [...headHtml.matchAll(/<(?:link|meta)\b[^>]*>/gi)].map((m) => m[0]);
  for (const tag of headMetaAndLinkTags) {
    const urls = [...tag.matchAll(/https:\/\/[^\s"'<>]+/gi)].map((m) => m[0]);
    for (const url of urls) {
      assert.ok(
        url.startsWith(BASE_URL),
        `Expected head metadata URL "${url}" to start with "${BASE_URL}"`
      );
      assert.ok(
        !url.slice("https://".length).includes("//"),
        `Unexpected double slash in head metadata URL "${url}"`
      );
    }
  }

  // Single JSON-LD block in <head> with valid JSON, SoftwareApplication, Organization, and FAQPage
  const ldJsonBlocks = [
    ...headHtml.matchAll(/<script\s+type="application\/ld\+json">([\s\S]*?)<\/script>/gi)
  ];
  assert.equal(ldJsonBlocks.length, 1, "Expected exactly one application/ld+json block in <head>");
  const jsonLd = JSON.parse(ldJsonBlocks[0][1]);
  assert.equal(jsonLd["@context"], "https://schema.org");
  assert.ok(Array.isArray(jsonLd["@graph"]), "JSON-LD should use @graph array");

  const software = jsonLd["@graph"].find((node) => node["@type"] === "SoftwareApplication");
  assert.ok(software, "JSON-LD must include SoftwareApplication");
  assert.equal(software.name, "Cordis");
  assert.equal(software.alternateName, "cordis-verify");
  assert.equal(software.applicationCategory, "DeveloperApplication");
  assert.equal(software.url, BASE_URL);
  assert.equal(software.sameAs, "https://github.com/janmejai2002/cordis");
  assert.equal(software.isAccessibleForFree, true);
  assert.ok(Array.isArray(software.offers) && software.offers.length >= 1);
  assert.equal(software.offers[0].price, 0);

  const org = jsonLd["@graph"].find((node) => node["@type"] === "Organization");
  assert.ok(org, "JSON-LD must include Organization");
  assert.equal(org.name, "Cordis");
  assert.equal(org.url, BASE_URL);
  assert.equal(org.sameAs, "https://github.com/janmejai2002/cordis");

  const faqPage = jsonLd["@graph"].find((node) => node["@type"] === "FAQPage");
  assert.ok(faqPage, "JSON-LD must include FAQPage");
  const decodeBasicEntities = (s) =>
    s
      .replace(/&rsquo;/g, "’")
      .replace(/&ldquo;/g, "“")
      .replace(/&rdquo;/g, "”")
      .replace(/&mdash;/g, "—")
      .replace(/&ndash;/g, "–")
      .replace(/&amp;/g, "&");
  const onPageFaqQuestions = [
    ...INDEX_HTML.matchAll(/<(?:button|summary) class="faq-trigger"[^>]*>\s*<span>([\s\S]*?)<\/span>/g)
  ].map((m) => decodeBasicEntities(m[1].trim()));
  assert.equal(onPageFaqQuestions.length, 5);
  assert.equal(faqPage.mainEntity.length, onPageFaqQuestions.length);
  for (let i = 0; i < onPageFaqQuestions.length; i += 1) {
    assert.equal(faqPage.mainEntity[i]["@type"], "Question");
    assert.equal(faqPage.mainEntity[i].name, onPageFaqQuestions[i]);
    assert.ok(faqPage.mainEntity[i].acceptedAnswer.text.length > 20);
  }

  // CNAME, robots.txt, and sitemap.xml
  const cnameBuf = fs.readFileSync(path.join(WEB_DIR, "CNAME"));
  assert.notEqual(
    cnameBuf.subarray(0, 3).toString("hex"),
    "efbbbf",
    "web/CNAME must not have a UTF-8 BOM"
  );
  assert.equal(
    cnameBuf.toString("utf8").replace(/\r\n$/, "\n"),
    "cordis.janmejai.in\n"
  );

  const robotsTxt = fs.readFileSync(path.join(WEB_DIR, "robots.txt"), "utf8");
  assert.match(robotsTxt, /User-agent:\s*\*/i);
  assert.match(robotsTxt, /Allow:\s*\//i);
  assert.ok(robotsTxt.includes(`Sitemap: ${SITEMAP_URL}`));

  const sitemapXml = fs.readFileSync(path.join(WEB_DIR, "sitemap.xml"), "utf8");
  assert.ok(sitemapXml.includes(`<loc>${BASE_URL}</loc>`));
  assert.match(sitemapXml, /<lastmod>\d{4}-\d{2}-\d{2}<\/lastmod>/);

  // No file under web/ may reference the old github.io host
  const oldPagesHost = "janmejai2002" + ".github.io";
  const walkFiles = (dir) => {
    const out = [];
    for (const entry of fs.readdirSync(dir, { withFileTypes: true })) {
      const fullPath = path.join(dir, entry.name);
      if (entry.isDirectory()) {
        out.push(...walkFiles(fullPath));
      } else if (/\.(?:html|js|css|txt|xml|json|md)$/i.test(entry.name) || entry.name === "CNAME") {
        out.push(fullPath);
      }
    }
    return out;
  };
  for (const filePath of walkFiles(WEB_DIR)) {
    const content = fs.readFileSync(filePath, "utf8");
    assert.ok(
      !content.includes(oldPagesHost),
      `Stale GitHub Pages host found in ${path.relative(WEB_DIR, filePath)}`
    );
  }

  // Zero external script hosts
  assert.doesNotMatch(INDEX_HTML, /<script[^>]+src=["']https?:\/\//i);
  assert.ok(HERO_IMG_URL.startsWith(BASE_URL));
});

test("GitHub Pages workflow stages an explicit allowlist into site/ and excludes internal files", () => {
  const workflowPath = path.resolve(WEB_DIR, "..", ".github", "workflows", "pages.yml");
  const workflowYml = fs.readFileSync(workflowPath, "utf8").replace(/\r\n/g, "\n");

  // (a) Uploads path: site and never path: web
  assert.match(workflowYml, /uses:\s*actions\/upload-pages-artifact@v3[\s\S]*?^\s*path:\s*site\s*$/m);
  assert.doesNotMatch(workflowYml, /^\s*path:\s*web(?:\/.*)?\s*$/m);

  // (b) Staging step exists between checkout and upload-pages-artifact and lists every allowlisted entry
  const checkoutIdx = workflowYml.indexOf("actions/checkout@");
  const stageIdx = workflowYml.indexOf("- name: Stage public site files");
  const uploadIdx = workflowYml.indexOf("actions/upload-pages-artifact@");
  assert.ok(checkoutIdx !== -1 && stageIdx !== -1 && uploadIdx !== -1);
  assert.ok(checkoutIdx < stageIdx && stageIdx < uploadIdx, "Staging step must run after checkout and before upload-pages-artifact");

  const stageStepMatch = workflowYml.match(/- name: Stage public site files[\s\S]*?(?=\n\s*- name:|\n\s*deploy:|$)/);
  assert.ok(stageStepMatch, "Missing Stage public site files step");
  const stageStepText = stageStepMatch[0];

  for (const entry of ["index.html", "app.js", "styles.css", "robots.txt", "sitemap.xml", "CNAME", "assets"]) {
    assert.ok(stageStepText.includes(entry), `Staging step must mention allowlisted entry: ${entry}`);
  }

  // (c) Internal markdown/spec/test/python artefacts are not referenced by any upload path or staging step
  const uploadPaths = [...workflowYml.matchAll(/^\s*path:\s*(.+?)\s*$/gm)].map((m) => m[1]);
  assert.deepEqual(uploadPaths, ["site"]);
  for (const internalArtifact of ["DESIGN_NOTES.md", "GTM_COPY_AND_FUNNEL_SPEC.md", "app.test.js", "scripts"]) {
    for (const uploadPath of uploadPaths) {
      assert.ok(!uploadPath.includes(internalArtifact), `Upload path must not reference ${internalArtifact}`);
    }
    assert.ok(!stageStepText.includes(internalArtifact), `Staging step must not reference ${internalArtifact}`);
  }
});
