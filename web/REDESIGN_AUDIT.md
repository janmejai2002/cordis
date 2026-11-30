# Cordis Website — 2026 Design & Product Critique (`web/REDESIGN_AUDIT.md`)

---

## 1. Verdict in 5 Lines

Cordis’s current site is a 15-section, 3,145-word B2B SaaS brochure masquerading as a developer tool, gluing three static Blender PNGs (`4.38 MB` total) onto a 2022 Tailwind-dark-slate template (`system-ui`, glowing ambient orbs, alternating slate stripes).
It convinces founders who mistake UI volume for authority, and loses a Series-A CTO in under 20 seconds: the hero demands reading 71 words plus a 4-tab terminal, 4 corner HUD pills, and a 4-card proof strip before explaining what breaks when you run it.
Worst, the site trips over its own honesty claims: `#pricing` sells a `$24/seat/mo` **Hosted GitHub App** that `#scope` two screens higher admits is **Roadmap** vaporware, `#evidence` claims unmerged OSS PRs as "Real Upstream Catch" proof, and the "Enterprise" pilot form ends in `mailto:janmejai2002@gmail.com`.
The real product—a zero-dep, stdlib-only deterministic prosecutor (`cordis-verify` v0.3.0) with a `5/5` vs `0/5` synthetic benchmark and sub-15ms AST checks—is buried under 53 stacked cards and 28 buttons.
It does **not** survive a Series-A CTO’s 20-second scan; it needs a ruthless cut from 15 sections to 6, real interactive 3D/DOM product proof, and complete alignment between pricing, scope, and repo reality.

| Dimension | Score | Evidence-Grounded Rationale |
| :--- | :---: | :--- |
| **Hierarchy** | **4 / 10** | 15 `<section>`s, 53 card/panel containers, 28 `.btn` elements, and 3 competing focal points in the first viewport; `#personas` interrupts between the hero and `#simulator`. |
| **Craft** | **4.5 / 10** | Zero self-hosted webfont (raw OS `system-ui`), generic `rgba` glassmorphism, 4.38 MB of unoptimized PNGs (`1200x800` mislabeled as `1440x960` at `index.html` L621/L796), and repeated GitHub Actions YAML 5 times. |
| **Credibility** | **3.5 / 10** | Fatal `#pricing` vs `#scope` contradiction on Hosted GitHub App; unmerged PRs presented as unqualified catches; `372 tests` conflated visually with `anthropic #2053`; Gmail `mailto:` in Enterprise funnel. |
| **Differentiation** | **5 / 10** | The interactive `#simulator` diff+SARIF trace is genuinely strong, but it sits inside a generic dark-cyan SaaS shell (`ambient-orb`, 3-col cards, pricing ribbon) indistinguishable from any 2022 AI wrapper. |
| **Motion Discipline** | **5 / 10** | Good `prefers-reduced-motion: reduce` guard (`styles.css` L2917), but undermined by two passive `scroll` listeners (`app.js` L1458, L1810) querying DOM geometry every frame, CSS `filter: blur(110px)` animated orbs, and fake `setTimeout` gate progress bars (`app.js` L1711). |
| **Accessibility** | **6.5 / 10** | Good skip link, `aria-live`, and `attachTablistArrowNav`, but `.hud-pill` disappears completely on mobile (`styles.css` L2910), `--rose` (`#f43f5e`) fails WCAG AA (`4.28:1`) on `--bg-overlay`, `.form-input:focus` strips `outline` (`styles.css` L2247), and micro-labels drop to `0.62rem` (`9.9px`). |

---

## 2. Page-by-Page Teardown

### 1. `#top` Header (`index.html` L130–184) & Hero (`index.html` L188–343, no section `id`)
- **What it promises:** Instant executive clarity on the problem ("AI coding agents pass CI by faking tests"), a zero-install CLI wedge, and a live 3D 4-Gate Verification Chamber.
- **What actually lands:** Visual and cognitive gridlock. The hero section has no `id` (`#top` sits on `<header>` at L130), and the desktop `<nav>` (L143–150) links to `#simulator` *before* `#personas`, inverting the actual DOM order (`#personas` L346 precedes `#simulator` L411) while omitting 8 of the 15 sections. Inside the viewport: a 10-word mono pill (`L193–196`), a 19-word H1 (`L198–200`), a 52-word dense paragraph (`L202–204`), 2 CTAs + micro-copy (`L206–217`), a 4-tab terminal widget (`L220–241`), a 4-card `.proof-strip` (`L324–341`), and on the right a 2-mode toggle + `1.9 MB` static PNG + canvas overlay + 4 corner `.hud-pill`s + `.hud-outcome` banner + 2-chip footer (`L245–320`).
- **Single biggest flaw:** Every widget competes for attention simultaneously ("14 interactive/status elements above the fold"), while the 4-Gate 3D Chamber is actually a static PNG (`hero-vault.png`) with 2D `<canvas>` dots lerping over hardcoded `(x, y)` percentages (`app.js` L1260–1267) that desync from the 3D render's perspective on narrow screens and vanish entirely at `<=600px` (`styles.css` L2909–2911).
- **Exact fix:** Add `id="hero"` to the hero `<section>`, cut the subtitle to <=22 words, delete the hero 4-tab terminal (keep one copyable command pill `uvx cordis-verify demo`), replace the static PNG+canvas trick with a real interactive WebGL/glTF or isometric SVG+DOM pipeline tied to Gate click inspection, and fix the proof strip so `372 tests` is not paired under `anthropic #2053 · instructor #2878` (L334–335).

### 2. `#personas` — Buyer Persona Switcher (`index.html` L346–408)
- **What it promises:** Tailored executive, platform, and security value propositions with a role-specific artifact.
- **What actually lands:** A premature sales pitch inserted *before* the visitor has even seen Cordis run. On initial load, it repeats the hero copy verbatim ("weakened assertions, over-mocked diffs, and single-input overfits", L375 vs L203), repeats the `$130+/hr` rate later modeled in `#roi` (L379 vs L858), and repeats the exact `anthropic #2053` / `instructor #2878` proof (`L383`) shown in `#hero` (`L335`) and `#evidence` (`L532–556`). Its right-hand "Executive Impact Snapshot" (`app.js` L465–478) is ASCII art pretending to be an artifact, while the Platform tab duplicates `.github/workflows/cordis.yml` (`app.js` L509) and the CISO tab duplicates `#security`'s `OutboxMergeReceipt` (`app.js` L549–562 vs `index.html` L774–786).
- **Single biggest flaw:** Placement and redundancy—forcing a cold visitor to self-segment into B2B buyer personas before proving the engine works makes the page feel like enterprise marketing fluff, and all three artifacts duplicate content rendered later on the page.
- **Exact fix:** **Delete `#personas` as a standalone section.** Fold its three real operational artifacts (CLI/GitHub Action YAML, `OutboxMergeReceipt`, and Shadow-Mode flag) directly into the single Integration/Deployment section and let the CTO/Platform/CISO distinction live as a quick filter on the Shadow Pilot brief.

### 3. `#simulator` — Interactive Prosecutor Demo (`index.html` L411–513)
- **What it promises:** Live deterministic prosecution showing standard `pytest` passing and Cordis blocking 3 real failure modes + 1 clean PR, complete with `--suggest-test` and `SARIF 2.1.0`.
- **What actually lands:** The strongest section on the page—clean split diff vs. gate trace, valid JSON SARIF 2.1.0, and real `cordis` failure archetypes (`app.js` L62–431). However, it sits buried as Section 3 (~1,700px down), uses synthetic toy snippets (`billing/discounts.py`, `payments/fees.py`) rather than tying directly to the repo's real `cordis benchmark` (`0/5` vs `5/5`) or upstream catches, and fakes execution timing with `setTimeout` (`120 * idx` and `+ 170` ms in `app.js` L1711–1712) so every gate appears to take identical artificial milliseconds.
- **Single biggest flaw:** No connection between the simulator and the 3D verification model, and the gate trace animates fake progress bars on a fixed timer without letting the user click a mutant or fuzz counterexample to see *why* it survived `pytest`.
- **Exact fix:** Promote `#simulator` immediately below the Hero as the **Interactive Proof Workbench**, link scenario tabs to real `cordis benchmark` + `instructor#2878` cases, replace fake progress bars with instant deterministic state + clickable surviving-mutant diff inspection (showing the exact mutated AST line `>` -> `>=` and the synthesized test killing it).

### 4. `#evidence` — Verified Engineering Evidence (`index.html` L516–600)
- **What it promises:** "Real catches on production AI SDKs—zero fabricated metrics."
- **What actually lands:** Three uniform flat cards (`L527–597`) with no outbound links to the actual PRs/patches, mixing two unmerged test-gap PRs (`anthropic-sdk-python#2053`, `instructor#2878`) with Cordis's own internal test count (`372 tests`, `L580`).
- **Single biggest flaw:** Credibility overreach: `PROGRESS.md` L7 documents `0 directly merged (1 consolidated into 567-labs/instructor#2912)` and bot auto-closures, yet the page presents `anthropic-sdk-python#2053` and `instructor#2878` as unqualified "Real Upstream Catch" trophies with zero link, zero commit SHA, and zero disclosure of merge status. Meanwhile, the real headline benchmark (`pytest 0/5`, `SWE-bench Fail-to-Pass 1/5`, `LLM reviewers 0/5`, `Cordis 5/5`) is completely absent from `#evidence`.
- **Exact fix:** Merge `#evidence` with `#simulator` or replace the 3 cards with: (1) the interactive `cordis benchmark` 5-archetype comparison matrix (`pytest 0/5`, `Fail-to-Pass 1/5`, `LLM 0/5`, `Cordis 5/5` with methodology disclaimer), and (2) linked, patch-level audit case studies for `instructor#2878` (noting consolidation into `#2912`) and `anthropic-sdk-python#2053` (linking `upstream_prs/` patch) with the exact mutant diff.

### 5. `#pipeline` — 3D Engine Deep-Dive (`index.html` L603–717)
- **What it promises:** An interactive "3D Engine Deep-Dive" decomposing Gates 0–3A.
- **What actually lands:** One static Blender PNG (`mutation-prism.png`, `1.33 MB`, `1200x800` declared as `width="1440" height="960"` at L621–622) paired with 3 unclickable `.hud-chip` badges (including off-palette violet `.hud-chip-violet` at L629) on the left, and a 5-box flowchart (`L634–659`) stacked above 4 static `.gate-card`s (`L662–713`, ironically inside a class named `.gate-accordion-list` even though none of them expand or collapse).
- **Single biggest flaw:** Total disconnect between the visual and the architecture—the 3D prism image is non-interactive wallpaper, its scroll parallax (`data-parallax="0.08"`) causes mild vertical drift without explaining anything, and the 4 cards repeat Gate 0–3A descriptions already shown in `#simulator` and repeated again in `#scope`.
- **Exact fix:** Replace the static PNG + 4 stacked cards with a single interactive **Exploded 3D Gate Inspector** (or 4-step clickable scene/diagram) where selecting Gate 0, 1, 2, or 3A focuses the spatial layer and reveals the exact AST/fuzzing internals and Python stdlib module (`cordis/ast_gate.py`, `cordis/mutator.py`, `cordis/fuzzer.py`).

### 6. `#security` — Zero-Retention Air-Gapped Security (`index.html` L720–809)
- **What it promises:** Proof of zero code egress, zero runtime deps, and tamper-evident BLAKE2b merge receipts.
- **What actually lands:** A 2x2 grid of 4 `.security-card`s (`L733–763`), a static sample `OutboxMergeReceipt` (`L767–787`) copied verbatim from `GTM_COPY_AND_FUNNEL_SPEC.md` (already seen if the visitor clicked the CISO tab in `#personas`), and a third `1.15 MB` static PNG (`security-enclave.png`, also mis-sized as `1440x960` at L796–797) with 3 static HUD chips (`L801–805`).
- **Single biggest flaw:** Redundancy and "show, don't tell" failure: "0 bytes egress / 0 LLM tokens / 0 PyPI deps" has already been stated 5 times before `#security` (`L195`, `L203`, `L326–331`, `L380`, `L582`), and the receipt (`Receipt ID: 5fe1e11b2853`) is an unverified hardcoded `<pre>` block rather than an inspectable link to `pyproject.toml` (`dependencies = []`) and `cordis/hashline_guard.py`.
- **Exact fix:** Condense the 4 security cards + receipt + image into one compact **Air-Gap Architecture & Supply-Chain Strip** with verifiable file links (`pyproject.toml`, `cordis/hashline_guard.py`, `cordis/forge_guard.py`) and one interactive/copyable `cordis verify-outbox` output.

### 7. `#roi` — Interactive ROI & Risk Model (`index.html` L812–922)
- **What it promises:** Quantitative justification for CTOs on review hours reclaimed and escapes caught.
- **What actually lands:** Three range/number inputs (`engineers=25`, `aiPrsPerWeek=75`, `hourlyRate=135`) feeding a hardcoded formula (`18 min * 35% = 6.3 min saved/PR`, `4.0%` escape rate, `$0.12/PR` LLM cost in `app.js` L569–630) inside 4 KPI cards (`L890–912`) plus a defensive `.honesty-banner` (`L822–827`) and a 7th CTA box (`L915–918`).
- **Single biggest flaw:** The inputs have zero coupling to real Cordis product behavior—because Cordis's MIT core costs `$0`, calculating `$55,282 / yr` capacity reclaimed from invented constants (`18 min`, `35%`, `4.0%`) feels like generic B2B ROI calculator filler, and `calculateRoiModel` never even factors in the `$24/committer/mo` Team tier price listed below!
- **Exact fix:** Either **delete `#roi`** completely (a developer tool with a `$0` MIT CLI and `uvx cordis-verify demo` does not need a fictional `$55,282/yr` savings calculator) or demote it into a 2-line cost-per-10k-PR comparison (`$0` CPU vs per-token LLM API review) inside `#compare`.

### 8. `#compare` — Competitive Matrix & Objection Cards (`index.html` L925–1007)
- **What it promises:** Crisp differentiation against LLM reviewers, coverage tools, and raw CI.
- **What actually lands:** A 5-row, 5-column dense table (`441 words` in this section alone, the wordiest section on the page) followed by 3 `.card` objection boxes (`L986–1005`), two of which repeat the exact same Q&As word-for-word from `#faq` (`"Isn't mutation testing too slow for PRs?"` L994 vs L1449; `"What about TypeScript, Go, or Rust repos?"` L1000 vs `"Which languages are production-ready right now?"` L1473).
- **Single biggest flaw:** Word-wall density and verbatim FAQ duplication—each table cell packs a badge plus a 15-word prose sentence, and the 3 cards below repeat `#faq` and `#scope`.
- **Exact fix:** Cut the prose in table cells to crisp 2–4 word verdicts (`Deterministic AST` / `Probabilistic text` / `Line exec only`), **delete the 3 `.objection-grid` cards** (keep their answers once in `#faq`), and place the real `cordis benchmark` (`0/5` vs `1/5` vs `0/5` vs `5/5`) right beside the matrix.

### 9. `#integrate` — 60-Second Integration Workbench (`index.html` L1010–1038)
- **What it promises:** Fast copy-paste drop-in setup across GitHub Actions, CLI, `cordis.toml`, and `probe`.
- **What actually lands:** A clean 4-tab code viewer (`L1020–1036`), immediately undermined by `#config-builder` directly below it (`L1041–1112`) which generates the *exact same* `cordis.toml` and `.github/workflows/cordis.yml` files!
- **Single biggest flaw:** Redundant back-to-back sections—having a static GitHub Actions + `cordis.toml` viewer at `#integrate` followed 10 lines later by an interactive GitHub Actions + `cordis.toml` generator at `#config-builder` forces the user to read and copy the same config twice.
- **Exact fix:** **Merge `#integrate` and `#config-builder`** into one unified **Configure & Deploy Workbench**: interactive toggles (`base-ref`, `MAR`, `SARIF`, `Shadow Mode`) on the left, live tabbed output (`GitHub Actions`, `cordis.toml`, `Local Hooks`, `Single-Func Probe`) on the right.

### 10. `#config-builder` — Config & CI Starter Generator (`index.html` L1041–1112)
- **What it promises:** Interactive `cordis.toml` and `.github/workflows/cordis.yml` generator.
- **What actually lands:** Functional client-side generation (`app.js` L892–991), but notice a subtle consistency bug against the rest of the page: `cfg-fail` ("Block merge on failure", `L1088`) defaults to `checked` (`fail-on-blocked: "true"`), whereas every CTA on the site pitches **non-blocking Shadow Mode** (`fail-on-blocked: "false"`). Also `fetch-depth: 0` in `#config-builder` (`app.js` L963) contradicts `fetch-depth: 2` in `#integrate` (`app.js` L775) and `README.md` (`L181`).
- **Single biggest flaw:** Duplicates `#integrate` directly above it and emits conflicting `fetch-depth` / `fail-on-blocked` defaults compared to the rest of the page.
- **Exact fix:** Merge into `#integrate`, unify `fetch-depth` (`2` or documented shallow-clone note) and add a one-click **"Shadow Mode (Recommended)"** preset that sets `fail-on-blocked: "false"`.

### 11. `#scope` — Honest Scope & Compatibility Matrix (`index.html` L1115–1179)
- **What it promises:** Radical technical honesty on v0.3.0 production vs experimental vs roadmap status.
- **What actually lands:** An 8-row table (`L1126–1176`) that cleanly documents Gate 0–3A, experimental TS/Go/Rust regex scanners, `SKIPPED` Gate 3B, and **Roadmap: Hosted GitHub App & Tree-sitter AST** (`L1171–1174`).
- **Single biggest flaw:** It directly exposes the pricing table 3 lines below it (`#pricing` L1224) as selling a Roadmap product (`Team · Hosted GitHub App`) for `$24 / active committer / mo`, and it repeats Gate 0–3A descriptions for the third time after `#simulator` and `#pipeline`.
- **Exact fix:** Keep this table—it is a genuine trust asset for CTOs—but move it into a collapsible/tabbed **"v0.3.0 Capabilities & Known Limits"** block inside Architecture or Deployment, and align `#pricing` so nothing marked `Roadmap` is billed as an active SaaS SKU.

### 12. `#pricing` — Deployment & Pricing Tiers (`index.html` L1182–1261)
- **What it promises:** Clear OSS vs Team vs Enterprise deployment pricing.
- **What actually lands:** A classic 3-column SaaS pricing grid (`L1201–1259`) with a Monthly/Annual toggle (`L1191–1198`) and a featured `$24 / active committer / mo` card (`Team · Hosted GitHub App`, `L1221–1239`) promising "Isolated ephemeral sandbox execution per PR", "Inline GitHub Check Run annotations", and "Cross-repo mutant kill-rate & MAR telemetry"—none of which exist in v0.3.0 (`README.md` L243 & `#scope` L1171). Meanwhile, clicking "Start 14-Day Shadow Pilot" on the `$24` card scrolls to `#pilot-funnel`, which tells you to install the free MIT Action (`fail-on-blocked: "false"`).
- **Single biggest flaw:** Selling an unbuilt `Roadmap` Hosted GitHub App as an active featured pricing tier with Annual/Monthly billing toggle while `#scope` explicitly states it doesn't exist yet.
- **Exact fix:** Replace the premature 3-tier SaaS pricing table with **Deployment Options**: (1) **MIT Open Source CLI & GitHub Action (`$0 Forever`)**, and (2) **Hosted GitHub App / Air-Gapped Design Partner Pilot (`Early Access / Custom`)**—no fake `$24/$29` checkout illusion until the hosted app ships.

### 13. `#pilot-funnel` / `#waitlist` — Dual Enterprise Funnel (`index.html` L1264–1424)
- **What it promises:** Self-serve 10-second developer wedge + Guided 14-Day Shadow-Mode Pilot intake.
- **What actually lands:** Two giant side-by-side cards (`L1276–1421`, 161 lines of HTML) where Track A (`L1276–1327`) repeats `uvx cordis-verify demo`, `cordis init`, and the Shadow-Mode YAML for the 4th/5th time, and Track B (`L1330–1421`) wraps 4 `<select>` dropdowns around a live `<pre>` brief, an optional work-email input, and a submit button (`Request Guided 14-Day Shadow Pilot`) that reveals a static `mailto:janmejai2002@gmail.com` link (`L1416`).
- **Single biggest flaw:** Trust collapse at the point of conversion: asking an enterprise CTO (`cto@company.com`) to click a `mailto:janmejai2002@gmail.com` personal Gmail link undermines every enterprise/AppSec claim made above it, and duplicating the 3-step CLI setup inside the funnel bloats the section unnecessarily.
- **Exact fix:** Keep the 4-selector client-side **Shadow Pilot Configurator** (it gives instant value without an email gate), replace the personal Gmail `mailto:` with a domain-backed contact (`hello@cordis.janmejai.in` or GitHub Issue / Discussions template link alongside copyable brief), and fold Track A's commands into the unified `#integrate` workbench.

### 14. `#faq` — Technical FAQ (`index.html` L1427–1496)
- **What it promises:** Answers for skeptical CTOs, Platform Leads, and CISOs.
- **What actually lands:** 5 clean accordion items (`L1435–1493`) matching the `FAQPage` JSON-LD (`L67–110`). However, Q1 ("zero LLM/network"), Q2 ("mutation testing too slow"), Q3 ("coverage vs AI reviewers"), Q4 ("which languages"), and Q5 ("what happens when a gate cannot run") simply restate points already covered in `#security`, `#compare`, and `#scope`.
- **Single biggest flaw:** Redundancy—items 2, 3, and 4 are near-verbatim clones of the 3 objection cards in `#compare` (`L986–1005`) and rows in `#scope` (`L1161–1169`).
- **Exact fix:** Delete `#compare`'s `.objection-grid`, keep the 5 FAQs (for SEO `FAQPage` schema + scannable objection resolution), and tighten each answer to <=40 words with a direct link to the proving section/file.

### 15. Final CTA Band (`index.html` L1499–1514) & Footer (`index.html` L1517–1540)
- **What it promises:** One final frictionless push to run `uvx cordis-verify demo` or start the pilot.
- **What actually lands:** The 4th appearance of `uvx cordis-verify demo` (`L1508`) and 7th appearance of `Start 14-Day Shadow Pilot` (`L1511`), plus a minimalist 5-link footer (`L1532–1538`) ending on `mailto:janmejai2002@gmail.com` (`L1537`).
- **Single biggest flaw:** By line 1500 (~20,000px down), the user has already seen both CTAs six times, and the footer exposes the same consumer Gmail address without links to `PyPI` v0.3.0 release notes or `CHANGELOG` / `LICENSE`.
- **Exact fix:** Make the final CTA concise and distinct (single terminal verification check + link to GitHub/PyPI + Pilot section), and swap the footer email to a domain alias or GitHub Discussions/Security advisory link.

---

## 3. Typography & Type-Scale Audit

### Real Stacks & `clamp()` Scale in `styles.css`
- **Sans Stack (`styles.css` L46):**
  ```css
  --font-sans: -apple-system, BlinkMacSystemFont, "Segoe UI", Inter, Roboto, Helvetica, Arial, sans-serif;
  ```
- **Mono Stack (`styles.css` L47):**
  ```css
  --font-mono: ui-monospace, "SF Mono", "Cascadia Code", "JetBrains Mono", Menlo, Consolas, monospace;
  ```
- **Observed `clamp()` Declarations & Display Sizes:**
  1. `.hero-title` (`styles.css` L534–537): `font-size: clamp(2rem, 3.65vw, 3.15rem);` (`32px` -> `50.4px`), `line-height: 1.08; letter-spacing: -0.032em; font-weight: 800;`
  2. `.section-title` (`styles.css` L285–288): `font-size: clamp(1.65rem, 2.7vw, 2.38rem);` (`26.4px` -> `38.08px`), `line-height: 1.15; letter-spacing: -0.025em; font-weight: 760;`
  3. `.roi-kpi-value` (`styles.css` L1999–2001): `font-size: clamp(1.45rem, 2.2vw, 1.95rem);` (`23.2px` -> `31.2px`), `letter-spacing: -0.025em; font-weight: 800;`
  4. `.cta-title` (`styles.css` L2739–2740): `font-size: clamp(1.4rem, 2.3vw, 1.95rem);` (`22.4px` -> `31.2px`), `letter-spacing: -0.02em;`
  5. `.persona-headline` (`styles.css` L1210–1212): `font-size: clamp(1.28rem, 2vw, 1.68rem);` (`20.48px` -> `26.88px`), `letter-spacing: -0.02em;`
  6. Unclamped outlier `.price-num` (`styles.css` L2403–2405): fixed `2.25rem` (`36px`), `font-weight: 800; letter-spacing: -0.03em;`.

### Critique
1. **2022 System-UI Template Feel (Zero Webfont Identity):** Because `web/` contains **zero `@font-face` rules** and no self-hosted WOFF2 files, Windows users see `Segoe UI` + `Cascadia Code`/`Consolas`, Linux users see `DejaVu`/`Liberation`/`Roboto`, and macOS users see `SF Pro`. `font-weight: 760` on `.section-title` (`L288`) is a fake variable-font weight that snaps inconsistently to `700` or `800` on static system fonts like `Segoe UI` (which has no 760 or 800 weight on many setups, forcing synthetic bolding or fallback). For a 2026 dev-tool aiming at Linear/Raycast/Stripe polish, `Segoe UI` with `-0.032em` tracking looks visibly dated and crunched.
2. **Micro-Typography Fragmentation:** Instead of a clean 6-step type scale, `styles.css` hardcodes **22+ distinct `rem` sizes** between `0.62rem` and `1.08rem` (`0.62`, `0.65`, `0.67`, `0.68`, `0.69`, `0.7`, `0.72`, `0.73`, `0.74`, `0.75`, `0.76`, `0.77`, `0.78`, `0.79`, `0.8`, `0.81`, `0.82`, `0.84`, `0.85`, `0.86`, `0.87`, `0.88`, `0.9`, `0.92`, `0.94`, `0.95`, `0.96`, `0.98`, `1.02`, `1.03`, `1.04`, `1.08`). Labels like `.hud-state` (`0.62rem` = `9.9px`), `.flow-tag` (`0.65rem` = `10.4px`), `.sim-tab-badge` (`0.67rem` = `10.7px`), and `.hud-pill` (`0.68rem` = `10.9px`) drop below `11px`, making uppercase mono badges fuzzy on non-Retina displays.
3. **Measure & Tracking:** `.prose-measure` (`styles.css` L143) caps paragraphs at `68ch` (`~680px`), which is fine for long-form prose, while `.section-header` (`L266`) caps at `780px`—causing section leads to stretch slightly wide on 1440p+ (`16.5px`–`20px` root overrides at `L2805–2827`). Meanwhile, `.hero-title` maxes out at `3.15rem` (`50.4px`), which lacks 2026 editorial scale contrast against `1.03rem` body (`16.5px`, only a `3.05x` ratio) and fails to anchor a clean left-aligned grid when paired with an oversized 20-word headline.
4. **Zero-CDN Self-Hosted Fix:** Respecting `web/app.test.js` L153–162 (zero external CDNs), vendor subsetted **WOFF2** variable fonts locally in `web/assets/fonts/` (e.g., `Inter` or `Geist Sans` + `JetBrains Mono` / `Geist Mono`, ~70–110 KB total) via `@font-face` with `font-display: swap`.

---

## 4. Color & Surface Audit

### Complete Token Inventory (`styles.css` L6–60, L2802–2828)

| Category | Token | Value | Role / Usage |
| :--- | :--- | :--- | :--- |
| **Surfaces** | `--bg-canvas` | `#04070e` | Page canvas, footer, `.hero-mode-toggle` |
| | `--bg-surface` | `#0a101c` | Primary section cards, `.sim-pane`, `.price-card`, `.faq-item` |
| | `--bg-elevated` | `#11192a` | Active tabs (`.sim-tab`, `.billing-btn`), `.copy-btn`, `.roi-cta-box` |
| | `--bg-overlay` | `#182338` | Hover states on `.btn-secondary` and `.copy-btn` |
| | `--bg-code` | `#060911` | `<pre>` blocks, `.gate-row`, `.form-input`, `.check-item`, `.flow-node` |
| **Text** | `--text-primary` | `#f8fafc` | Headings, active tab labels, inputs |
| | `--text-secondary` | `#cbd5e1` | Body leads, nav links, table cells, descriptions |
| | `--text-muted` | `#94a3b8` | Hints, captions, micro-labels, `thead th`, range scales |
| **Borders** | `--border-subtle` | `rgba(148, 163, 184, 0.14)` | Card frames, section dividers, table rows |
| | `--border-strong` | `rgba(148, 163, 184, 0.24)` | Interactive containers, inputs, buttons |
| | `--border-focus` | `#22d3ee` | Global `:focus-visible` ring |
| **Accents** | `--cyan` / `-dim` / `-border` | `#22d3ee` / `rgba(..., 0.12)` / `rgba(..., 0.36)` | Overloaded: CTAs, eyebrows, numbers, tabs, execution |
| | `--emerald` / `-dim` / `-border` | `#10b981` / `rgba(..., 0.13)` / `rgba(..., 0.4)` | Verified / PASS / 0 egress |
| | `--rose` / `-dim` / `-border` | `#f43f5e` / `rgba(..., 0.14)` / `rgba(..., 0.42)` | Counterfeit / BLOCKED / FAIL |
| | `--amber` / `-dim` / `-border` | `#f59e0b` / `rgba(..., 0.13)` / `rgba(..., 0.38)` | Experimental / Warning / Queued |
| | `--violet` / `-dim` / `-border` | `#a78bfa` / `rgba(..., 0.13)` / `rgba(..., 0.38)` | **Off-spec decorative 5th accent** |
| **Layout / Motion** | `--radius-sm/md/lg/pill` | `6px` / `10px` / `16px` / `9999px` | Component radii |
| | `--container-max` | `1260px` (`1420` / `1720` / `2080` >=1680/2300/3200px) | Responsive max width |
| | `--ease-out` / `--transition-fast/med` | `cubic-bezier(0.22, 1, 0.36, 1)` / `150ms` / `260ms` | Transitions |

*(Plus ~17 un-tokenized inline hex colors scattered across `styles.css`, including `#031117`, `#041016`, `#bae6fd`, `#67e8f9`, `#6ee7b7`, `#a7f3d0`, `#fda4af`, `#fecdd3`, `#fcd34d`, `#c4b5fd`, `#ddd6fe`, `#e2e8f0`, `#34d399`, `#38bdf8`, `#fb7185`, `#06b6d4`.)*

### Semantic vs. Decorative Accent Violations
`DESIGN_SWARM_BRIEF.md` L41–42 specifies: **semantic color only (cyan=execution, emerald=verified, rose=counterfeit/blocked, amber=warning)**. The current CSS breaks that rule in four ways:
1. **Violet (`--violet: #a78bfa`) is 100% decorative:** Appears on `.orb-violet` (`styles.css` L198), `.glow-violet` (`L1692`), `.hud-chip-violet` (`"200 Edge Inputs"`, `index.html` L629), and `.status-roadmap` (`L1102`). None of these represent a gate state; violet exists purely for "AI neon" ambiance.
2. **Gradient H1 (`L541–546`):** `.text-gradient-danger` applies `linear-gradient(100deg, #fb7185, #f59e0b)` to `"faking tests"` in the hero H1—mixing rose (blocked) and amber (warning) as a 2022 gradient-text gimmick.
3. **Cyan Overload:** `--cyan` (`#22d3ee`) is no longer reserved for "execution"; it is used simultaneously as primary CTA fill (`.btn-primary` L339), all 14 `.section-eyebrow`s (L279), `.persona-tab.is-active` (L1180), `.plg-num` step numbers (L2494), `.tier-name` (L2392), `.featured-ribbon` (L2384), `.assumptions-list dt` (L1954), `.pilot-mini-card h4` (L2608), and `.roi-kpi-highlight` border/wash (L1988). When everything is cyan, "execution" loses all visual contrast.
4. **Ambient Orbs (`L164–214`):** Three `520px–620px` `blur(110px)` radial orbs (cyan, emerald, violet) float behind the entire document with a dot grid (`.ambient-grid`), creating muddy gradients behind cards that have `rgba(10, 16, 28, 0.84)` translucency.

### Measured WCAG 2.1 Contrast Ratios (Computed Against Actual Hex/Blended Surfaces)
- `--text-muted` (`#94a3b8`) on `--bg-canvas` (`#04070e`): **7.86:1** (Passes AAA)
- `--text-muted` (`#94a3b8`) on `--bg-surface` (`#0a101c`): **7.42:1** (Passes AAA)
- `--text-muted` (`#94a3b8`) on `--bg-code` (`#060911`): **7.76:1** (Passes AAA)
- `--text-muted` (`#94a3b8`) on `--bg-elevated` (`#11192a`): **6.85:1** (Passes AA)
- `--text-muted` (`#94a3b8`) on `--bg-overlay` (`#182338`): **6.13:1** (Passes AA)
- `--text-muted` (`#94a3b8`) on `.section-muted` (`rgba(11,17,30,0.72)` over `#04070e`): **7.52:1** (Passes AAA)
- `--text-muted` (`#94a3b8`) on `.proof-strip` (`rgba(10,16,28,0.85)` over `#04070e`): **7.48:1** (Passes AAA)
- **Failure / Near-Miss Spots:**
  - `--rose` (`#f43f5e`) on `--bg-overlay` (`#182338`): **4.28:1** (**FAILS WCAG AA `4.5:1`** for normal text) and **4.78:1** on `--bg-elevated` (`#11192a`).
  - `.hud-pill` (`rgba(6, 11, 22, 0.78)` + `backdrop-filter: blur(10px)` at `L826`) sits directly on top of glowing cyan/rose/emerald Blender renders (`hero-vault.png`), so underlying specular highlights drop effective contrast unpredictably while rendering `0.68rem` (`10.9px`) text.
  - `.text-gradient-danger` (`#fb7185` -> `#f59e0b` on `#04070e`) and `p code` (`#e2e8f0` on `rgba(148,163,184,0.1)` over translucent cards) rely on un-tokenized values; `#031117` on `#22d3ee` (`.btn-primary`) is `10.60:1`, dropping to `7.89:1` on the `#06b6d4` gradient stop.

---

## 5. Density & Rhythm

### Exact Structural Inventory (`web/index.html`)
- **Sections:** **15 `<section>` elements** (Hero + 13 `id`-anchored sections + Final CTA band), bounded by `<header>` and `<footer>`.
- **Word Count:** **3,145 static visible words** across HTML (excluding JS-swapped tabs like Platform/CISO personas, 3 additional Simulator diffs, and 3 additional Workbench snippets).
- **Cards & Panel Containers:** **53 major boxed containers** (`4` `.proof-item`, `1` `.stage-shell`, `1` `.hero-terminal`, `1` `.persona-panel`, `1` `.persona-artifact-card`, `2` `.sim-pane`, `3` `.evidence-card`, `4` `.gate-card`, `1` `.pipeline-flow`, `2` `.visual-3d-frame`, `4` `.security-card`, `1` `.receipt-card`, `1` `.honesty-banner`, `1` `.roi-inputs-card`, `4` `.roi-kpi-card`, `1` `.roi-cta-box`, `2` `.table-wrap`, `3` `.card`, `1` `.workbench`, `1` `.builder-form`, `2` `.output-card`, `3` `.price-card`, `1` `.plg-wedge-card`, `1` `.pilot-qualifier-card`, `1` `.pilot-summary-box`, `5` `.faq-item`, `1` `.cta-band-inner`), plus **21 `<article>`s**.
- **Interactive Controls & CTAs:** **28 `.btn` elements** (`13` copy buttons + `15` action/pilot/billing/rerun buttons), **6 `role="tablist"` groups** (`19` tabs total), **11 `<pre>` code/receipt blocks**, **2 `<table>`s**, **2 `<form>`s**.

### Diagnosing the ~20,860px Scroll Fatigue (30 Viewports at 700px Height)
1. **Conveyor-Belt Section Rhythm:** Every single section alternates `.section` (`padding: 78px 0`) and `.section-muted` (`background: linear-gradient(...)`, `border-top` / `border-bottom`). At a 700px laptop viewport, ~20,860px equals **~30 consecutive full-screen scrolls** of identical dark-navy padding, identical `.section-eyebrow` + `.section-title` + `.section-lead` left-aligned headers, and identical 1px-bordered rounded boxes (`border-radius: 16px`).
2. **Tablet/Mobile Collapse Explosion:** At `<=1120px` (`styles.css` L2835–2853), all 8 two-column grids and both 3-column grids collapse to `1fr`, turning a 30-viewport desktop scroll into a ~35,000px mobile tunnel where `margin-bottom` and `padding: 52px 0` stack endlessly.
3. **Where to Cut, Merge, or Split:**
   - **CUT:** `#personas` (redundant executive pitch), `#roi` (ungrounded savings math), `#compare`'s `.objection-grid` (duplicates `#faq`), `#pricing`'s premature `$24/mo` Hosted GitHub App tier, and 4 of the 5 redundant GitHub Actions YAML blocks.
   - **MERGE:** Merge `#evidence` + `#simulator` into one **Live Proof & Benchmark Lab**; merge `#pipeline` + `#security` into a two-act **Interactive 3D Architecture & Air-Gap** section (with `#scope` honest limits tabbed inside); merge `#integrate` + `#config-builder` + `#pilot-funnel`'s Track A into one **Configure & Run in 60s** workbench.
   - **RESULT:** 15 bloated sections collapse into **6 purposeful acts** (~6,000–7,500px total height, <=10 viewports).

---

## 6. Credibility Craft

A Series-A CTO or Staff Engineer evaluates developer tools with adversarial skepticism. Here is where Cordis's self-proclaimed "Radical Technical Honesty" backfires:

1. **Selling Roadmap Vaporware in `#pricing`:** `#pricing` (`index.html` L1221–1239) features `Team · Hosted GitHub App` at `$24 / active committer / mo` (and `$29` monthly, plus JSON-LD `Offer` at L58–63) advertising *"Isolated ephemeral sandbox execution per PR"* and *"Cross-repo mutant kill-rate & MAR telemetry"*. Two inches higher, `#scope` (`L1171–1174`) literally lists `Hosted GitHub App & Tree-sitter AST` as **`Roadmap`** (`README.md` L243 confirms it does not exist). That single contradiction destroys trust in every claim on the site.
2. **Unqualified "Real Upstream Catch" Claims:** `#evidence` (`L529`, `L553`) crowns `anthropics/anthropic-sdk-python#2053` and `567-labs/instructor#2878` as "Real Upstream Catch" trophies without external links to the PRs, without showing the actual `pytest` diff, and without disclosing what `PROGRESS.md` L7 records (`0 directly merged (1 consolidated into 567-labs/instructor#2912)`). Worse, the hero proof strip (`L334–335`) pairs `372 tests` directly above `anthropic #2053 · instructor #2878`, inviting a reader to assume those 372 tests ran on Anthropic/Instructor rather than being Cordis's own unit suite.
3. **Consumer Gmail Address on Enterprise Funnel:** Asking a CTO (`cto@company.com`, `L1400`) to submit an "Enterprise & Air-Gapped" 14-day pilot request and then handing them `mailto:janmejai2002@gmail.com` (`L1416` and footer `L1537`) signals weekend side-project, not Series-A infrastructure.
4. **Defensive Honesty Posture & Buried Real Proof:** Repeating *"zero fabricated metrics"* (`L522`), *"not fabricated customer telemetry"* (`L825`), and *"Radical Technical Honesty"* (`L1118`) reads like over-protesting. Meanwhile, Cordis's most compelling, verifiable proof—the deterministic 5-archetype benchmark (`pytest 0/5`, `SWE-bench Fail-to-Pass 1/5`, `LLM reviewers 0/5`, `Cordis 5/5`, `DESIGN_SWARM_BRIEF.md` L20) and `cordis/ast_gate.py` / `cordis/mutator.py` / `cordis/fuzzer.py` source links—is nowhere to be seen as raw output!
5. **Simulated 3D & Fake Gate Timing:** `initHero3DStage` overlays glowing dots on a static `hero-vault.png`, and `#simulator` animates gates with arbitrary `setTimeout` delays (`120 * idx` and `+ 170` ms, `app.js` L1711–1712). An engineer noticing that Gate 2 "AST Mutation" finishes in the exact same `170ms` as Gate 0 "ForgeGuard" realizes the trace is theater, not real captured execution telemetry (e.g., actual ms timings from `cordis demo` / `cordis benchmark`).

---

## 7. What to Delete

Delete the following literal elements, selectors, and copy blocks:
1. **`#personas` (`index.html` L346–408) + `PERSONA_TRACKS` (`app.js` L436–564):** Entire section and duplicate ASCII/YAML/receipt artifacts.
2. **`#roi` (`index.html` L812–922) + `calculateRoiModel` (`app.js` L569–630, L1821–1904):** Fictional `$55,282 / yr` savings calculator, `18 min`/`35%`/`4.0%` constants, and `.honesty-banner`.
3. **`.objection-grid` in `#compare` (`index.html` L986–1005):** All 3 cards (duplicates `#faq` L1447–1480).
4. **Standalone `#integrate` (`index.html` L1010–1038) OR redundant `#config-builder` duplication:** Keep one unified interactive workbench; delete the 4 extra copies of `uses: janmejai2002/cordis@v0.3.0` (`app.js` L509, L664, L782; `index.html` L1315).
5. **Fake `Team · Hosted GitHub App ($24/$29)` tier & `.billing-toggle` (`index.html` L1191–1239; `index.html` L58–63 JSON-LD; `app.js` L998–1009, L1991–2006):** Remove billed SaaS pricing for a Roadmap feature.
6. **PLG Wedge Track A inside `#pilot-funnel` (`index.html` L1276–1327):** Already covered in Hero CLI and `#integrate`.
7. **Consumer Gmail links (`mailto:janmejai2002@gmail.com` at `index.html` L1416 & L1537; `app.js` L1057).**
8. **All decorative violet CSS & HTML (`styles.css` L41–43 `--violet*`, L198–205 `.orb-violet`, L1692–1694 `.glow-violet`, L1734–1737 `.hud-chip-violet`, L1102–1106 `.status-roadmap`; `index.html` L125, L616, L629).**
9. **`.ambient-orb` + `.ambient-grid` (`index.html` L122–127; `styles.css` L164–232) and `.text-gradient-danger` (`index.html` L199; `styles.css` L541–546).**
10. **Fake scroll-parallax & scroll-reveal listener (`app.js` L1458, L1794–1819; `data-parallax` attrs at `index.html` L615, L790), plus mobile HUD hiding (`styles.css` L2909–2911).**
11. **Self-congratulatory "honesty" copy:** `"zero fabricated metrics"` (`L520`), `"Radical Technical Honesty"` (`L1118`), `"Zero vanity numbers, fake customer logos..."` (`L522`), and unlinked `"Real Upstream Catch"` badges (`L529`, `L553`).

---

## 8. The 2026 Redesign Thesis

**Organizing Idea:** Rebuild the site around **Live Spatial Inspection of Real Code Truth**: a tight 6-section dark obsidian workspace (`#05080f`, high-contrast hairline geometry, self-hosted `Inter`/`Geist` + `JetBrains Mono` typography, and strict 4-color semantics where cyan=execution, emerald=verified, rose=blocked, amber=warning) anchored by a single continuous, interactive WebGL/Blender-exported 3D **Verification Chamber**—not three multi-megabyte flat PNGs—where scrolling and clicking directly dissect an AI PR through Gates 0–3A alongside real `cordis benchmark` (`5/5` vs `0/5`) and linked `instructor#2878` / `anthropic#2053` patch diffs.

### Section-by-Section Map (`Old -> New`)

| Old Sections (15 total) | New 2026 Architecture (6 sections) | Purpose & Key Interaction |
| :--- | :--- | :--- |
| `#top` + Hero (`no id`) + `#personas` | **1. `#hero` — Spatial Hero + Single CLI Wedge** | Left: sharp <=12-word H1, <=20-word lead, 1 primary CTA (`Run Live Diff`), 1 copyable `uvx cordis-verify demo` pill, and separated 4-stat bar (`$0/PR`, `0 PyPI Deps`, `372 Repo Tests`, `5/5 Benchmark`). Right: real interactive 3D Chamber (Three.js/glTF or layered WebGL) with clickable Gates 0–3A. |
| `#simulator` + `#evidence` | **2. `#proof` — Interactive Prosecutor & Upstream Diff Lab** | Split diff + real captured `cordis` trace (with real ms/exit telemetry, clickable surviving mutant lines, `--suggest-test` + `SARIF 2.1.0`), paired with the `cordis benchmark` (`0/5` vs `1/5` vs `0/5` vs `5/5`) matrix and linked upstream PR audit diffs (`instructor#2878` -> `#2912`, `anthropic#2053`). |
| `#pipeline` + `#security` + `#scope` | **3. `#architecture` — Interactive 3D Pipeline & Air-Gap Spec** | Scroll/click-driven 3D Gate 0–3A exploded inspection + verifiable local-execution proof (`dependencies = []`, BLAKE2b `ast.unparse`, live `cordis verify-outbox` receipt) + collapsible **v0.3.0 Honest Scope** table. |
| `#compare` + `#faq` | **4. `#compare` — Deterministic Moat & Skeptical CTO FAQ** | Scannable 5-row comparison matrix (2–4 word cells) + 5 crisp technical FAQs (no duplicate objection cards). |
| `#integrate` + `#config-builder` | **5. `#deploy` — Unified Config & Action Workbench** | Single interactive builder generating live `cordis.toml`, `.github/workflows/cordis.yml` (Shadow Mode default, consistent `fetch-depth`), `cordis init`, and `cordis probe`. |
| `#pricing` + `#pilot-funnel` + Final CTA | **6. `#pilot` — Honest Deployment & Shadow-Mode Pilot** | Two honest tracks: MIT Self-Hosted (`$0 Forever`) vs. Guided 14-Day Shadow Pilot / Early Access Hosted App, with live 4-select rollout brief and clean domain contact/GitHub handoff (zero Gmail, zero fake `$24` checkout). |

### 6 Real Reference Products / Studios to Match (Craft Benchmark)
1. **Linear (`linear.app`)** — Hairline border hierarchy, restrained monochrome surfaces with surgical semantic color, zero card bloat, and crisp keyboard-first product demos.
2. **Vercel (`vercel.com`)** — Interactive architectural diagrams where code, terminal output, and infrastructure state sit side-by-side without marketing fluff.
3. **Raycast (`raycast.com`)** — High-contrast dark surfaces, purposeful micro-typography, and tight, confident product copy aimed directly at skeptical engineers.
4. **Resend (`resend.com`)** — Real interactive developer sandbox paired directly with copyable SDK/CLI tabs and dark obsidian 3D product lighting without neon slop.
5. **Basement Studio (`basement.studio`)** — Disciplined WebGL/3D asset integration where 3D geometry responds cleanly to scroll/pointer input, respects `prefers-reduced-motion`, and serves spatial comprehension rather than decoration.
6. **Stripe (`stripe.com/docs` & product pages)** — Split-pane code-to-output choreography where changing an input on the left immediately mutates live structured output on the right.

---

## 9. Top 5 Changes Ranked by Impact / Effort

| Rank | Change | Impact | Effort | Why It Wins |
| :---: | :--- | :---: | :---: | :--- |
| **1** | **Eliminate the `#pricing` vs `#scope` contradiction & Gmail handoff** (`index.html` L1182–1261, L1416, L1537) | **Critical** | **Low** | Immediately stops CTO trust loss: remove the unbuilt `$24/mo` Hosted App checkout/JSON-LD offer, label Hosted App as Design-Partner Early Access, disclose upstream PR merge status with links, and replace `janmejai2002@gmail.com`. |
| **2** | **Cut 15 sections down to 6 (`DELETE #personas, #roi, .objection-grid`, merge `#integrate`+`#config-builder`)** | **High** | **Medium** | Slashes ~20,860px scroll fatigue by >60%, removes 4 duplicate YAML snippets and 10+ redundant cards, and puts the live `#simulator` + `5/5` benchmark directly behind the hero. |
| **3** | **Self-host subsetted WOFF2 typography + tighten type & color tokens** (`styles.css` L6–60, L534, L285) | **High** | **Low** | Eliminates the 2022 `Segoe UI` template look with zero CDN calls (`web/app.test.js` compliant), deletes decorative `--violet` and `.ambient-orb` blur slop, fixes `--rose` `4.28:1` contrast, and removes `<11px` badges. |
| **4** | **Replace 4.38 MB of static Blender PNGs with an interactive 3D/glTF stage (or compressed WebP + SVG vector rig)** | **High** | **High** | Fulfills the founder's core 3D product vision: lets visitors click/rotate/inspect Gates 0–3A in space, fixes the `1200x800` vs `1440x960` dimension mismatch (`L621`/`L796`), and restores mobile gate visibility. |
| **5** | **Upgrade `#simulator` + `#evidence` with real captured `cordis` telemetry & clickable mutant lines** (`app.js` L62–431, L1711) | **Med-High** | **Medium** | Replaces `120ms`/`170ms` `setTimeout` theater with real `cordis benchmark` (`0/5` vs `5/5`) and `instructor#2878` mutant diffs so skeptical engineers can verify every claim in 20 seconds. |
