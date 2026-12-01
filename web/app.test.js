"use strict";

const test = require("node:test");
const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");

const web = require("./app.js");

const WEB_DIR = __dirname;
const INDEX_HTML = fs.readFileSync(path.join(WEB_DIR, "index.html"), "utf8");
const STYLES_CSS = fs.readFileSync(path.join(WEB_DIR, "styles.css"), "utf8");
const APP_JS = fs.readFileSync(path.join(WEB_DIR, "app.js"), "utf8");

// Single source of truth for measured core test count (`python -m unittest discover -s tests -q`)
const MEASURED_TEST_COUNT = 440;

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
  assert.match(INDEX_HTML, new RegExp(`${MEASURED_TEST_COUNT} tests`));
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
  const HERO_IMG_URL = `${BASE_URL}assets/3d/bench/poster.jpg`;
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
    /<meta\s+property="og:image"\s+content="https:\/\/cordis\.janmejai\.in\/assets\/3d\/bench\/poster\.jpg">/i
  );
  assert.match(headHtml, /<meta\s+property="og:image:alt"\s+content="[^"]+">/i);
  assert.match(headHtml, /<meta\s+property="og:image:type"\s+content="image\/jpeg">/i);
  assert.match(headHtml, /<meta\s+name="twitter:card"\s+content="summary_large_image">/i);
  assert.match(headHtml, /<meta\s+name="twitter:title"\s+content="[^"]+">/i);
  assert.match(headHtml, /<meta\s+name="twitter:description"\s+content="[^"]+">/i);
  assert.match(
    headHtml,
    /<meta\s+name="twitter:image"\s+content="https:\/\/cordis\.janmejai\.in\/assets\/3d\/bench\/poster\.jpg">/i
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

test("DOM reference integrity: every getElementById literal in app.js exists in index.html", () => {
  const idMatches = [...APP_JS.matchAll(/getElementById\(\s*["']([^"']+)["']\s*\)/g)].map(
    (m) => m[1]
  );
  assert.ok(idMatches.length >= 20, "Expected at least 20 getElementById references in app.js");
  const missing = [...new Set(idMatches)].filter(
    (id) => !new RegExp(`\\bid="${id.replace(/[.*+?^${}()|[\]\\]/g, "\\$&")}"`).test(INDEX_HTML)
  );
  assert.deepEqual(
    missing,
    [],
    `Missing element id(s) in index.html referenced by app.js: ${missing.join(", ")}`
  );
});

test("JS-off defaults: simulator diff, TOML/YAML outputs, pilot brief, and FAQ bodies are populated", () => {
  const extractElementInner = (id, tag) => {
    const re = new RegExp(`<${tag}[^>]*\\bid="${id}"[^>]*>([\\s\\S]*?)<\\/${tag}>`, "i");
    const m = INDEX_HTML.match(re);
    assert.ok(m, `Expected <${tag} id="${id}"> in index.html`);
    return m[1].replace(/<[^>]+>/g, " ").trim();
  };

  assert.ok(extractElementInner("simulator-diff", "div").length > 40, "#simulator-diff must be non-empty");
  assert.ok(extractElementInner("toml-out", "pre").length > 20, "#toml-out must be non-empty");
  assert.ok(extractElementInner("yaml-out", "pre").length > 40, "#yaml-out must be non-empty");
  assert.ok(extractElementInner("pilot-brief", "pre").length > 40, "#pilot-brief must be non-empty");

  const faqDetails = [...INDEX_HTML.matchAll(/<details\b[^>]*class="faq-item"[^>]*>([\s\S]*?)<\/details>/gi)];
  assert.equal(faqDetails.length, 5, "Expected 5 FAQ <details> items");
  for (const [, inner] of faqDetails) {
    const bodyMatch = inner.match(/<div\b([^>]*)class="[^"]*faq-body[^"]*"([^>]*)>([\s\S]*?)<\/div>/i);
    assert.ok(bodyMatch, "Each FAQ <details> must contain a .faq-body");
    assert.doesNotMatch(bodyMatch[1] + bodyMatch[2], /\bhidden\b/i, "FAQ bodies must not have hidden attribute");
    assert.ok(bodyMatch[3].replace(/<[^>]+>/g, "").trim().length > 20);
  }
});

test("No dead interaction CSS: .gate-pin is never pointer-events:none or display:none", () => {
  const ruleBlocks = [...STYLES_CSS.matchAll(/([^{}@]+)\{([^{}]*)\}/g)];
  for (const [, selector, body] of ruleBlocks) {
    const targetsGatePin = selector
      .split(",")
      .some((part) => /(?:^|\s)\.gate-pin(?:\b|[:.\s\[])/.test(part.trim()));
    if (!targetsGatePin) continue;
    assert.doesNotMatch(
      body,
      /pointer-events\s*:\s*none/i,
      `Selector "${selector.trim()}" must not disable pointer-events on .gate-pin`
    );
    assert.doesNotMatch(
      body,
      /display\s*:\s*none/i,
      `Selector "${selector.trim()}" must not hide .gate-pin with display:none`
    );
  }
});

test("Honesty guards: index.html has no $24 hosted price and no mailto:janmejai2002@gmail.com", () => {
  assert.equal(INDEX_HTML.includes("$24"), false, "index.html must not contain $24 hosted price");
  assert.equal(
    INDEX_HTML.includes("mailto:janmejai2002@gmail.com"),
    false,
    "index.html must not contain mailto:janmejai2002@gmail.com"
  );
  assert.doesNotMatch(APP_JS, /\bfetch\s*\(/, "app.js must never call fetch()");

  const issueUrl = web.buildPilotIssueUrl({
    role: "CISO / AppSec Lead",
    teamSize: "51-200 engineers",
    ciProvider: "Air-Gapped / On-Prem",
    aiAgent: "Claude Code"
  });
  assert.match(issueUrl, /^https:\/\/github\.com\/janmejai2002\/cordis\/issues\/new\?/);
  assert.equal(decodeURIComponent(issueUrl).includes("@"), false, "Pilot issue URL must not include email");
});

test("Budget guards: app.js <= 120 KB and above-the-fold hero images <= 200 KB", () => {
  const appBytes = fs.statSync(path.join(WEB_DIR, "app.js")).size;
  assert.ok(appBytes <= 120 * 1024, `app.js (${appBytes} bytes) exceeds 120 KB limit`);

  const heroMatch = INDEX_HTML.match(/<section\b[^>]*id="hero"[\s\S]*?<\/section>/i);
  assert.ok(heroMatch, "Missing #hero section in index.html");
  const heroHtml = heroMatch[0];

  const heroImgs = [...heroHtml.matchAll(/<img\b[^>]*\bsrc="([^"]+)"[^>]*>/gi)].map((m) => m[1]);
  assert.ok(heroImgs.length >= 1, "Expected at least one <img> in #hero");
  for (const src of heroImgs) {
    const filePath = path.join(WEB_DIR, src);
    assert.ok(fs.existsSync(filePath), `Missing above-the-fold image: ${src}`);
    const bytes = fs.statSync(filePath).size;
    assert.ok(bytes <= 200 * 1024, `Above-the-fold image ${src} (${bytes} B) exceeds 200 KB`);
  }

  const heroSources = [...heroHtml.matchAll(/<source\b[^>]*\bsrcset="([^"]+)"[^>]*>/gi)].map((m) => m[1]);
  for (const srcset of heroSources) {
    const filePath = path.join(WEB_DIR, srcset);
    if (fs.existsSync(filePath)) {
      const bytes = fs.statSync(filePath).size;
      assert.ok(bytes <= 200 * 1024, `Above-the-fold source ${srcset} (${bytes} B) exceeds 200 KB`);
    }
  }
});

test("Baked-3D contract: hero stage declares 48 frames with existing files and AVIF+WebP poster picture", () => {
  const stageMatch = INDEX_HTML.match(/<figure\b[^>]*id="hero-stage"[^>]*>/i);
  assert.ok(stageMatch, "Missing <figure id=\"hero-stage\">");
  const stageTag = stageMatch[0];

  assert.match(stageTag, /data-frames="48"/);
  assert.match(stageTag, /data-frame-ext="webp"/);
  const pathMatch = stageTag.match(/data-frame-path="([^"]+)"/);
  assert.ok(pathMatch && pathMatch[1].includes("{i}"), "Stage must declare data-frame-path template with {i}");

  for (let i = 0; i < 48; i += 1) {
    const rel = pathMatch[1].replace("{i}", String(i).padStart(3, "0"));
    assert.ok(fs.existsSync(path.join(WEB_DIR, rel)), `Missing baked 3D frame: ${rel}`);
  }

  const pictureMatch = INDEX_HTML.match(/<picture\b[^>]*id="hero-poster"[^>]*>([\s\S]*?)<\/picture>/i);
  assert.ok(pictureMatch, "Missing <picture id=\"hero-poster\">");
  assert.match(pictureMatch[1], /<source\b[^>]*type="image\/avif"[^>]*>/i);
  assert.match(pictureMatch[1], /<source\b[^>]*type="image\/webp"[^>]*>/i);
  assert.match(pictureMatch[1], /<img\b[^>]*>/i);
});

test("CordisDemoFSM manages idle -> running -> verdict -> fixing -> fixed, events, and honesty caveat", () => {
  const emitted = [];
  const fsm = web.CordisDemoFSM({
    scenarioId: "boundary-mutant",
    initialPhase: "idle",
    onEmit: (name, detail) => emitted.push({ name, detail })
  });

  assert.equal(fsm.getState().phase, "idle");
  assert.deepEqual(fsm.getState().gateStatuses, ["queued", "queued", "queued", "queued"]);

  // Running trace Gate 0 -> Gate 3A
  let s = fsm.startRun("boundary-mutant");
  assert.equal(s.phase, "running");
  assert.equal(s.runningGate, "g0");
  assert.equal(s.gateStatuses[0], "running");

  s = fsm.advanceGate(0);
  assert.equal(s.gateStatuses[0], "PASS");
  assert.equal(s.runningGate, "g1");
  fsm.advanceGate(1);
  fsm.advanceGate(2);
  s = fsm.advanceGate(3);
  assert.equal(s.phase, "verdict");
  assert.equal(s.verdict, "blocked");
  assert.deepEqual(s.gateStatuses, ["PASS", "PASS", "FAIL", "PASS"]);

  // Gate focus & mode change events
  s = fsm.focusGate("g2");
  assert.equal(s.focusedGate, "g2");
  assert.ok(emitted.some((e) => e.name === "cordis:gate-focus" && e.detail.gate === "g2"));

  // Fix-it flow -> fixed
  s = fsm.startFix();
  assert.equal(s.phase, "fixing");
  s = fsm.completeFix();
  assert.equal(s.phase, "fixed");
  assert.equal(s.verdict, "approved");
  assert.equal(s.heroMode, "verified");
  assert.deepEqual(s.gateStatuses, ["PASS", "PASS", "PASS", "PASS"]);
  assert.ok(emitted.some((e) => e.name === "cordis:mode-change" && e.detail.mode === "verified"));
  assert.ok(emitted.some((e) => e.name === "cordis:state"));

  // Honesty caveat when no deterministic suggestion exists
  fsm.resetToBroken();
  s = fsm.startFix({ suggestions: [] });
  assert.equal(s.fixStage, "no-suggestion");
  assert.match(s.fixReason, /0 candidate assertions/);
});

test("initApp safely no-ops on partial DOM and boots only once per Document", () => {
  let listenerCount = 0;
  const fakeDoc = {
    documentElement: { classList: { add() {} } },
    body: null,
    getElementById() {
      return null;
    },
    querySelectorAll() {
      return [];
    },
    addEventListener() {
      listenerCount += 1;
    }
  };
  assert.doesNotThrow(() => web.initApp(fakeDoc));
  assert.doesNotThrow(() => web.initApp(fakeDoc));
  assert.equal(listenerCount, 0);
});

test("Anti-slop regression guard: index.html has no banned jargon and uses plain-language check labels", () => {
  const sanitizedHtml = INDEX_HTML
    .replace(/<a\b[^>]*href=["'][^"']*docs\/[^"']*["'][^>]*>[\s\S]*?<\/a>/gi, "")
    .replace(/\bdocs\/[^\s"'<>`]+/gi, "")
    .replace(/\bassets\/3d\/bench\/[^\s"'<>]+/gi, "");

  const bannedPatterns = [
    { label: "Optical", re: /\boptical\b/i },
    { label: "Bench", re: /(?<!SWE-)\bbench\b/i },
    { label: "Chamber", re: /\bchamber\b/i },
    { label: "ForgeGuard", re: /\bforgeguard\b/i },
    { label: "AST Integrity", re: /\bast\s+integrity\b/i },
    { label: "Diff Mutation", re: /\bdiff\s+mutation\b/i },
    { label: "Edge Fuzz", re: /\bedge\s+fuzz\b/i },
    { label: "Tampered AI PR", re: /\btampered\s+ai\s+pr\b/i },
    { label: "Verified Clean PR", re: /\bverified\s+clean\s+pr\b/i },
    { label: "quarantine", re: /\bquarantin(?:e|ed|es|ing)?\b/i },
    { label: "provenance", re: /\bprovenance\b/i },
    { label: "deterministic prison", re: /\bdeterministic\s+prison\b/i },
    { label: "counterfeit red", re: /\bcounterfeit\s+red\b/i },
    { label: "harness", re: /\bharness\b/i },
    { label: "Gate N · codename", re: /\bgate\s+(?:0|1|2|3a)\s*(?:·|&middot;)/i }
  ];

  for (const { label, re } of bannedPatterns) {
    assert.doesNotMatch(
      sanitizedHtml,
      re,
      `Banned word/label "${label}" must not appear in index.html`
    );
  }

  for (const requiredText of [
    "Why this pull request is blocked",
    "example PR",
    "The agent changed the test so it passes, instead of fixing the bug.",
    "Blocked example",
    "Clean example",
    '<ol class="check-legend"',
    "Written for anyone shipping code an AI agent touched: Python today, with TypeScript, Go and Rust checks labelled experimental.",
    "Did the agent skip your hooks?",
    "Were the tests weakened or mocked?",
    "Does the fix work for more than one input?",
    "What happens at the edges?"
  ]) {
    assert.ok(
      INDEX_HTML.includes(requiredText),
      `Expected plain-language copy "${requiredText}" in index.html`
    );
  }
});

test("Agent handoff card embeds exact brief inside <pre id=\"agent-brief\"> targeted by copy button", () => {
  const btnMatch = INDEX_HTML.match(
    /<button\b[^>]*class="[^"]*\bagent-handoff-btn\b[^"]*"[^>]*data-copy-target="agent-brief"[^>]*aria-describedby="agent-brief-hint"[^>]*>/i
  );
  assert.ok(btnMatch, "Missing .agent-handoff-btn targeting agent-brief");
  assert.ok(
    INDEX_HTML.includes("Have your agent check this repo"),
    "Missing handoff button label"
  );
  assert.ok(
    INDEX_HTML.includes('id="agent-brief-hint"'),
    "Missing #agent-brief-hint paragraph"
  );

  const detailsMatch = INDEX_HTML.match(
    /<details\b[^>]*class="[^"]*\bagent-brief-source\b[^"]*"[^>]*>\s*<summary>Read the brief first<\/summary>\s*<pre\b[^>]*id="agent-brief"[^>]*>([\s\S]*?)<\/pre>\s*<\/details>/i
  );
  assert.ok(detailsMatch, "Brief must live inside <details class=\"agent-brief-source\"><summary>Read the brief first</summary><pre id=\"agent-brief\">");

  const decodeEntities = (s) =>
    s
      .replace(/&lt;/g, "<")
      .replace(/&gt;/g, ">")
      .replace(/&amp;/g, "&")
      .replace(/&quot;/g, '"')
      .replace(/&#39;/g, "'");
  const briefText = decodeEntities(detailsMatch[1]).replace(/\r\n/g, "\n");

  assert.ok(briefText.includes("uvx cordis-verify verify-git --base-ref HEAD~1"));
  for (const verdictValue of ["adopt", "trial-in-shadow-mode", "skip"]) {
    assert.ok(briefText.includes(verdictValue), `Brief must include verdict option "${verdictValue}"`);
  }
  for (const field of ["VERDICT:", "WHY:", "FIRST COMMAND:", "RISK:", "CAVEATS:"]) {
    assert.ok(briefText.includes(field), `Brief must include field "${field}"`);
  }
  assert.ok(
    briefText.includes("Gate 2 mutation is Python-only; TypeScript/Go/Rust checks are lexical and experimental.")
  );
  assert.ok(briefText.includes("No repository code leaves the machine."));
  assert.ok(briefText.includes("uvx cordis-verify probe --repo . --target <module.py> --test <test_file.py> --function <name>"));
});

test("focusStation computes gates.json punch-in transforms and updates pins aria-pressed", () => {
  assert.equal(typeof web.focusStation, "function");
  assert.equal(typeof web.computeStationFocus, "function");

  const gatesJson = JSON.parse(
    fs.readFileSync(path.join(WEB_DIR, "assets", "3d", "bench", "gates.json"), "utf8")
  );
  assert.deepEqual(web.GATE_COORDS, gatesJson);

  const g1Focus = web.focusStation(1, { dryRun: true });
  assert.equal(g1Focus.gate, "g1");
  assert.equal(g1Focus.index, 1);
  assert.equal(g1Focus.active, true);
  assert.match(g1Focus.transform, /^scale\(1\.85\) translate\(/);

  const resetFocus = web.focusStation(null, { dryRun: true });
  assert.equal(resetFocus.active, false);
  assert.equal(resetFocus.transform, "scale(1)");

  function makeClassList() {
    const set = new Set();
    return {
      add: (...cls) => cls.forEach((c) => set.add(c)),
      remove: (...cls) => cls.forEach((c) => set.delete(c)),
      toggle: (c, force) => {
        if (force === undefined) {
          if (set.has(c)) { set.delete(c); return false; }
          set.add(c); return true;
        }
        if (force) set.add(c); else set.delete(c);
        return Boolean(force);
      },
      contains: (c) => set.has(c)
    };
  }
  function makeEl(tag, attrs = {}) {
    const listeners = {};
    const attrMap = { ...attrs };
    const el = {
      tagName: tag.toUpperCase(),
      style: {},
      hidden: false,
      textContent: "",
      innerHTML: "",
      classList: makeClassList(),
      children: [],
      setAttribute(k, v) { attrMap[k] = String(v); },
      getAttribute(k) { return Object.prototype.hasOwnProperty.call(attrMap, k) ? attrMap[k] : null; },
      addEventListener(type, fn) { (listeners[type] = listeners[type] || []).push(fn); },
      dispatchEvent(ev) {
        (listeners[ev.type] || []).forEach((fn) => fn(ev));
        return true;
      },
      querySelector() { return null; },
      appendChild(child) { this.children.push(child); return child; },
      getBoundingClientRect() { return { top: this._top ?? 120, height: 480 }; }
    };
    return el;
  }

  const stageEl = makeEl("figure", { id: "hero-stage", "data-mode": "tampered" });
  const canvasEl = makeEl("canvas", { id: "hero-scrub" });
  const frameEl = makeEl("div", { id: "hero-focus-frame" });
  const verdictEl = makeEl("div", { id: "hero-beam-verdict" });
  const pins = ["g0", "g1", "g2", "g3a"].map((g, i) =>
    makeEl("button", { id: `hero-hud-${g}`, "data-gate": g, "aria-pressed": "false", "data-idx": String(i) })
  );
  const legend = ["g0", "g1", "g2", "g3a"].map((g) =>
    makeEl("button", { "data-gate": g, "aria-pressed": "false" })
  );
  const byId = {
    "hero-stage": stageEl,
    "hero-scrub": canvasEl,
    "hero-focus-frame": frameEl,
    "hero-beam-verdict": verdictEl,
    "hero-hud-g0": pins[0],
    "hero-hud-g1": pins[1],
    "hero-hud-g2": pins[2],
    "hero-hud-g3a": pins[3]
  };
  const docListeners = {};
  const mockDoc = {
    documentElement: makeEl("html"),
    body: makeEl("body"),
    getElementById: (id) => byId[id] || null,
    querySelectorAll: (sel) => (sel === ".check-legend-item[data-gate]" ? legend : []),
    createElement: (tag) => makeEl(tag),
    addEventListener: (t, fn) => { (docListeners[t] = docListeners[t] || []).push(fn); }
  };

  web.initApp(mockDoc);

  // No stamp on load
  assert.equal(verdictEl.classList.contains("is-earned"), false);
  assert.equal(frameEl.hidden, true);
  assert.equal(canvasEl.style.transform, "scale(1)");

  // Focus station 1 via focusStation -> aria-pressed true only on g1, canvas punched in, ink frame shown
  web.focusStation(1, { doc: mockDoc });
  assert.deepEqual(
    pins.map((p) => p.getAttribute("aria-pressed")),
    ["false", "true", "false", "false"]
  );
  assert.match(canvasEl.style.transform, /^scale\(1\.85\) translate\(/);
  assert.equal(frameEl.hidden, false);
  assert.equal(verdictEl.classList.contains("is-earned"), true);

  // Clicking same pin restores scale(1) and aria-pressed="false"
  pins[1].dispatchEvent({ type: "click" });
  assert.deepEqual(
    pins.map((p) => p.getAttribute("aria-pressed")),
    ["false", "false", "false", "false"]
  );
  assert.equal(canvasEl.style.transform, "scale(1)");
  assert.equal(frameEl.hidden, true);

  // Focusing then pressing Escape restores scale(1)
  web.focusStation("g2", { doc: mockDoc });
  assert.equal(pins[2].getAttribute("aria-pressed"), "true");
  (docListeners.keydown || []).forEach((fn) => fn({ key: "Escape" }));
  assert.equal(pins[2].getAttribute("aria-pressed"), "false");
  assert.equal(canvasEl.style.transform, "scale(1)");

  // Legend hover/focus mirrors .is-hovered onto matching pin
  legend[0].dispatchEvent({ type: "mouseenter" });
  assert.equal(pins[0].classList.contains("is-hovered"), true);
  legend[0].dispatchEvent({ type: "mouseleave" });
  assert.equal(pins[0].classList.contains("is-hovered"), false);
  legend[3].dispatchEvent({ type: "focus" });
  assert.equal(pins[3].classList.contains("is-hovered"), true);
  legend[3].dispatchEvent({ type: "blur" });
  assert.equal(pins[3].classList.contains("is-hovered"), false);
});

test("Earned verdict stamp triggers at Gate 1 in tampered mode and at end in verified mode, and scroll maps 0..3", () => {
  const tampered = web.SCENARIOS["counterfeit-red"];
  const verified = web.SCENARIOS["verified-clean"];

  assert.equal(web.isVerdictEarned("tampered", -1, tampered), false);
  assert.equal(web.isVerdictEarned("tampered", 0, tampered), false);
  assert.equal(web.isVerdictEarned("tampered", 1, tampered), true);
  assert.equal(web.isVerdictEarned("verified", 0, verified), false);
  assert.equal(web.isVerdictEarned("verified", 1, verified), false);
  assert.equal(web.isVerdictEarned("verified", 2, verified), false);
  assert.equal(web.isVerdictEarned("verified", 3, verified), true);

  assert.equal(web.computeStationIndexFromScroll(140, 500, 800, 140), 0);
  assert.equal(web.computeStationIndexFromScroll(0, 500, 800, 140), 1);
  assert.equal(web.computeStationIndexFromScroll(-140, 500, 800, 140), 2);
  assert.equal(web.computeStationIndexFromScroll(-300, 500, 800, 140), 3);
});

test("Scroll drives active station 0->3, emits cordis:gate-active, earns verdict, and restores scale(1)", () => {
  const prevWindow = global.window;
  const prevCustomEvent = global.CustomEvent;
  const winListeners = {};
  const mockWindow = {
    innerHeight: 800,
    scrollY: 0,
    matchMedia: () => ({ matches: false }),
    addEventListener: (t, fn) => { (winListeners[t] = winListeners[t] || []).push(fn); }
  };
  global.window = mockWindow;
  global.CustomEvent = class MockCustomEvent {
    constructor(type, init = {}) {
      this.type = type;
      this.bubbles = Boolean(init.bubbles);
      this.detail = init.detail;
    }
  };

  try {
    const makeClassList = () => {
      const set = new Set();
      return {
        add: (...cls) => cls.forEach((c) => set.add(c)),
        remove: (...cls) => cls.forEach((c) => set.delete(c)),
        toggle: (c, force) => {
          if (force) set.add(c); else set.delete(c);
          return Boolean(force);
        },
        contains: (c) => set.has(c)
      };
    };
    const makeEl = (tag, attrs = {}) => {
      const listeners = {};
      const attrMap = { ...attrs };
      return {
        tagName: tag.toUpperCase(),
        style: {},
        hidden: false,
        classList: makeClassList(),
        setAttribute: (k, v) => { attrMap[k] = String(v); },
        getAttribute: (k) => (Object.prototype.hasOwnProperty.call(attrMap, k) ? attrMap[k] : null),
        addEventListener: (t, fn) => { (listeners[t] = listeners[t] || []).push(fn); },
        dispatchEvent: (ev) => { (listeners[ev.type] || []).forEach((fn) => fn(ev)); return true; },
        querySelector: () => null,
        appendChild: (c) => c,
        getBoundingClientRect: () => ({ top: 140 - mockWindow.scrollY, height: 500 })
      };
    };

    const activeEvents = [];
    const stageEl = makeEl("figure", { id: "hero-stage" });
    stageEl.addEventListener("cordis:gate-active", (ev) => activeEvents.push(ev.detail));
    const canvasEl = makeEl("canvas", { id: "hero-scrub" });
    const verdictEl = makeEl("div", { id: "hero-beam-verdict" });
    const pins = ["g0", "g1", "g2", "g3a"].map((g) => makeEl("button", { id: `hero-hud-${g}`, "data-gate": g }));
    const legend = ["g0", "g1", "g2", "g3a"].map((g) => makeEl("button", { "data-gate": g }));
    const byId = {
      "hero-stage": stageEl,
      "hero-scrub": canvasEl,
      "hero-beam-verdict": verdictEl,
      "hero-hud-g0": pins[0],
      "hero-hud-g1": pins[1],
      "hero-hud-g2": pins[2],
      "hero-hud-g3a": pins[3]
    };
    const mockDoc = {
      documentElement: makeEl("html"),
      body: makeEl("body"),
      getElementById: (id) => byId[id] || null,
      querySelectorAll: (sel) => (sel === ".check-legend-item[data-gate]" ? legend : []),
      createElement: (tag) => makeEl(tag),
      addEventListener: () => {}
    };

    web.initApp(mockDoc);
    assert.equal(verdictEl.classList.contains("is-earned"), false);

    // Scroll through station 0 -> 1 -> 2 -> 3
    for (const [y, expectedIdx, expectedGate, expectedEarned] of [
      [10, 0, "g0", false],
      [140, 1, "g1", true],
      [280, 2, "g2", true],
      [440, 3, "g3a", true]
    ]) {
      mockWindow.scrollY = y;
      (winListeners.scroll || []).forEach((fn) => fn());
      assert.equal(pins[expectedIdx].classList.contains("is-active"), true);
      assert.equal(legend[expectedIdx].classList.contains("is-active"), true);
      assert.equal(verdictEl.classList.contains("is-earned"), expectedEarned);
      assert.deepEqual(activeEvents[activeEvents.length - 1], { gate: expectedGate, index: expectedIdx });
    }

    // Punch in on g2, then scroll -> restores scale(1)
    web.focusStation("g2", { doc: mockDoc });
    assert.match(canvasEl.style.transform, /^scale\(1\.85\)/);
    mockWindow.scrollY = 460;
    (winListeners.scroll || []).forEach((fn) => fn());
    assert.equal(canvasEl.style.transform, "scale(1)");
  } finally {
    global.window = prevWindow;
    global.CustomEvent = prevCustomEvent;
  }
});

test("AEO/GEO deliverables: JSON-LD WebSite + v0.4.0, llms.txt, sitemap.xml, robots.txt, and canonical one-liner", () => {
  const BASE_URL = "https://cordis.janmejai.in/";

  // (i) Parse JSON-LD block as JSON and assert softwareVersion === "0.4.0" + WebSite node exists
  const ldJsonMatch = INDEX_HTML.match(/<script\s+type="application\/ld\+json">([\s\S]*?)<\/script>/i);
  assert.ok(ldJsonMatch, "Missing application/ld+json script in web/index.html");
  const jsonLd = JSON.parse(ldJsonMatch[1]);
  assert.ok(Array.isArray(jsonLd["@graph"]), "JSON-LD must contain @graph");

  const software = jsonLd["@graph"].find((node) => node["@type"] === "SoftwareApplication");
  assert.ok(software, "JSON-LD must include SoftwareApplication");
  assert.equal(software.softwareVersion, "0.4.0");

  const website = jsonLd["@graph"].find((node) => node["@type"] === "WebSite");
  assert.ok(website, "JSON-LD must include WebSite node");
  assert.equal(website.name, "Cordis");
  assert.equal(website.url, BASE_URL);
  assert.equal(website.inLanguage, "en");
  assert.deepEqual(website.publisher, { "@id": `${BASE_URL}#organization` });

  // (ii) Assert llms.txt exists, starts with "# Cordis", contains "440 tests", and shares canonical one-liner
  const llmsPath = path.join(WEB_DIR, "llms.txt");
  assert.equal(fs.existsSync(llmsPath), true, "web/llms.txt must exist");
  const llmsTxt = fs.readFileSync(llmsPath, "utf8").replace(/\r\n/g, "\n");
  assert.ok(llmsTxt.startsWith("# Cordis"), "web/llms.txt must start with '# Cordis'");
  assert.ok(llmsTxt.includes("440 tests"), "web/llms.txt must contain '440 tests'");

  const metaDescMatch = INDEX_HTML.match(/<meta\s+name="description"\s+content="([^"]+)"/i);
  assert.ok(metaDescMatch, "Missing <meta name=\"description\"> in web/index.html");
  const canonicalOneLiner = metaDescMatch[1];
  assert.equal(software.description, canonicalOneLiner, "JSON-LD description must match meta description");
  assert.ok(llmsTxt.includes(`> ${canonicalOneLiner}`), "web/llms.txt blockquote must match canonical one-liner");

  const readmePath = path.resolve(WEB_DIR, "..", "README.md");
  const readmeMd = fs.readFileSync(readmePath, "utf8").replace(/\r\n/g, "\n");
  const readmeParagraph = readmeMd.split("\n\n")[1].trim();
  assert.equal(readmeParagraph, canonicalOneLiner, "README.md opening paragraph must match canonical one-liner");

  // (iii) Parse sitemap.xml and assert it contains https://cordis.janmejai.in/
  const sitemapXml = fs.readFileSync(path.join(WEB_DIR, "sitemap.xml"), "utf8").trim();
  assert.match(sitemapXml, /^<\?xml\s+version="1\.0"\s+encoding="UTF-8"\?>/);
  const urlsetMatch = sitemapXml.match(/<urlset\b[^>]*>([\s\S]*)<\/urlset>$/);
  assert.ok(urlsetMatch, "sitemap.xml must have a valid <urlset> root element");
  const urlEntries = [...urlsetMatch[1].matchAll(/<url>([\s\S]*?)<\/url>/g)];
  assert.equal(urlEntries.length, 1, "sitemap.xml should contain exactly one <url> entry");
  const locs = urlEntries.map((m) => {
    const locMatch = m[1].match(/<loc>([^<]+)<\/loc>/);
    assert.ok(locMatch, "Each <url> in sitemap.xml must contain <loc>");
    return locMatch[1].trim();
  });
  assert.ok(locs.includes(BASE_URL), `sitemap.xml must contain ${BASE_URL}`);

  // (iv) Assert robots.txt contains Sitemap and GPTBot (and disallows nothing)
  const robotsTxt = fs.readFileSync(path.join(WEB_DIR, "robots.txt"), "utf8");
  assert.ok(robotsTxt.includes("Sitemap:"), "robots.txt must contain Sitemap");
  for (const bot of ["GPTBot", "OAI-SearchBot", "ClaudeBot", "PerplexityBot", "Google-Extended", "CCBot", "Bingbot"]) {
    assert.ok(robotsTxt.includes(bot), `robots.txt must include ${bot}`);
  }
  assert.doesNotMatch(robotsTxt, /^Disallow:/im, "robots.txt must disallow nothing");

  // (v) Assert no "373 tests" remains in web/index.html or README.md
  assert.equal(INDEX_HTML.includes("373 tests"), false, 'web/index.html must not contain "373 tests"');
  assert.equal(readmeMd.includes("373 tests"), false, 'README.md must not contain "373 tests"');
});

test("CTA regression guard: zero-install demo command replaced with verify-git and source-checkout caveat", () => {
  const repoRoot = path.resolve(WEB_DIR, "..");
  const readme = fs.readFileSync(path.join(repoRoot, "README.md"), "utf8");
  const quickstart = fs.readFileSync(path.join(repoRoot, "docs", "QUICKSTART.md"), "utf8");
  const llmsTxt = fs.readFileSync(path.join(WEB_DIR, "llms.txt"), "utf8");

  // (a) "uvx cordis-verify demo" appears in none of README.md, web/index.html, web/llms.txt, docs/QUICKSTART.md
  for (const [label, content] of [
    ["README.md", readme],
    ["web/index.html", INDEX_HTML],
    ["web/llms.txt", llmsTxt],
    ["docs/QUICKSTART.md", quickstart]
  ]) {
    assert.equal(
      content.includes("uvx cordis-verify demo"),
      false,
      `${label} must not contain "uvx cordis-verify demo"`
    );
  }

  // (b) Hero command contains "verify-git"
  const heroCmdMatch = INDEX_HTML.match(/<code\b[^>]*id="hero-cmd-text"[^>]*>([\s\S]*?)<\/code>/i);
  assert.ok(heroCmdMatch, 'Missing <code id="hero-cmd-text"> in web/index.html');
  assert.ok(
    heroCmdMatch[1].includes("verify-git"),
    `Hero command must contain "verify-git", got: ${heroCmdMatch[1]}`
  );

  // (c) README.md and web/llms.txt contain the source-checkout caveat for demo
  assert.match(readme, /source checkout/i, "README.md must state the source-checkout caveat for demo");
  assert.match(readme, /python -m cordis\.cli demo/, "README.md must document python -m cordis.cli demo");
  assert.match(llmsTxt, /source checkout/i, "web/llms.txt must state the source-checkout caveat for demo");
  assert.match(llmsTxt, /python -m cordis\.cli demo/, "web/llms.txt must document python -m cordis.cli demo");
});

test("Mobile table affordance: exactly 2 .table-scroll-hint elements immediately precede .table-wrap", () => {
  const html = fs.readFileSync(path.join(WEB_DIR, "index.html"), "utf8");
  const hintMatches = [
    ...html.matchAll(/<p\b[^>]*class="[^"]*\btable-scroll-hint\b[^"]*"[^>]*>[\s\S]*?<\/p>/gi)
  ];
  assert.equal(hintMatches.length, 2, "Expected exactly 2 .table-scroll-hint elements in web/index.html");

  const tableWrapMatches = [
    ...html.matchAll(/<div\b[^>]*class="[^"]*\btable-wrap\b[^"]*"[^>]*>/gi)
  ];
  assert.equal(tableWrapMatches.length, 2, "Expected exactly 2 .table-wrap elements in web/index.html");

  const pairedMatches = [
    ...html.matchAll(
      /<p\b[^>]*class="[^"]*\btable-scroll-hint\b[^"]*"[^>]*>[\s\S]*?<\/p>\s*<div\b[^>]*class="[^"]*\btable-wrap\b[^"]*"[^>]*>/gi
    )
  ];
  assert.equal(
    pairedMatches.length,
    2,
    "Each .table-scroll-hint element must immediately precede a .table-wrap"
  );
});

test("Mobile hero & table CSS: hides .stage-beam-canvas in poster-only mode and <=900px, enables table scroll hints", () => {
  const css = fs.readFileSync(path.join(WEB_DIR, "styles.css"), "utf8");

  assert.match(
    css,
    /\.stage-shell\.is-poster-only\s+\.stage-beam-canvas\s*\{[^}]*display\s*:\s*none\s*;?[^}]*\}/,
    "Poster-only mode must hide .stage-beam-canvas with display: none"
  );

  const extractMediaBlock = (queryPattern) => {
    const m = css.match(queryPattern);
    assert.ok(m, `Missing media query matching ${queryPattern}`);
    let depth = 1;
    let i = m.index + m[0].length;
    while (i < css.length && depth > 0) {
      if (css[i] === "{") depth += 1;
      else if (css[i] === "}") depth -= 1;
      i += 1;
    }
    return css.slice(m.index + m[0].length, i - 1);
  };

  const media900 = extractMediaBlock(/@media\s*\(\s*max-width\s*:\s*900px\s*\)\s*\{/);
  assert.match(
    media900,
    /\.stage-beam-canvas\s*\{[^}]*display\s*:\s*none\s*;?[^}]*\}/,
    "@media (max-width: 900px) must hide .stage-beam-canvas with display: none"
  );

  const media600 = extractMediaBlock(/@media\s*\(\s*max-width\s*:\s*600px\s*\)\s*\{/);
  assert.match(
    media600,
    /\.table-scroll-hint\s*\{[^}]*display\s*:\s*block\s*;?[^}]*\}/,
    "@media (max-width: 600px) must display .table-scroll-hint as block"
  );

  assert.match(
    css,
    /\.table-scroll-hint\s*\{[^}]*display\s*:\s*none\s*;?[^}]*\}/,
    ".table-scroll-hint must default to display: none"
  );
  assert.match(
    css,
    /\.table-wrap\s*\{[^}]*max-width\s*:\s*100%\s*;[^}]*-webkit-overflow-scrolling\s*:\s*touch\s*;?[^}]*\}/,
    ".table-wrap must set max-width: 100% and -webkit-overflow-scrolling: touch"
  );
});

test("mobile hero keeps .gate-pin as containing block so ::before never obscures #hero-poster", () => {
  const css = fs.readFileSync(path.join(WEB_DIR, "styles.css"), "utf8");
  const extractBlock = (re) => {
    const m = css.match(re);
    assert.ok(m, `Missing media query matching ${re}`);
    let depth = 1;
    let i = m.index + m[0].length;
    while (i < css.length && depth > 0) {
      if (css[i] === "{") depth += 1;
      else if (css[i] === "}") depth -= 1;
      i += 1;
    }
    return css.slice(m.index + m[0].length, i - 1);
  };
  const media900 = extractBlock(/@media\s*\(\s*max-width\s*:\s*900px\s*\)\s*\{/);
  const media600 = extractBlock(/@media\s*\(\s*max-width\s*:\s*600px\s*\)\s*\{/);

  assert.match(
    media600,
    /\.gate-pin\s*\{[^}]*position\s*:\s*relative\s*;[^}]*\}/,
    "Mobile .gate-pin must use position: relative so .gate-pin::before stays scoped to the pin"
  );
  assert.doesNotMatch(
    media600,
    /\.gate-pin\s*\{[^}]*position\s*:\s*static\s*;[^}]*\}/,
    "Mobile .gate-pin must not use position: static (causes ::before to cover .stage-viewport)"
  );
  assert.match(
    media600,
    /\.gate-pin\s*\{[^}]*left\s*:\s*auto\s*;[^}]*top\s*:\s*auto\s*;[^}]*\}/,
    "Mobile .gate-pin must reset left: auto and top: auto"
  );
  assert.doesNotMatch(
    media900 + "\n" + media600,
    /#hero-poster\s*\{[^}]*display\s*:\s*none\s*;?[^}]*\}/,
    "Mobile media queries must not hide #hero-poster"
  );
});
