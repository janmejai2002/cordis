# Cordis Web Rebuild Notes (`index.html` + `app.js`)

This document records the approved restructure of `web/index.html` (1,542 lines / 15 `<section>` elements -> 633 lines / 6 `<section>` elements) and `web/app.js` per `web/SWARM_PROMPT_REBUILD.md`, `web/2026_REDESIGN_PLAN.md`, `web/NARRATIVE_AND_COPY_REWRITE.md`, and `web/REDESIGN_AUDIT.md`.

`web/styles.css` and `web/app.test.js` were intentionally left untouched.

---

## 1. Key Changes Implemented

### 1.1 Structural Cut (15 Sections -> 6 `<section>` Elements)
1. `#hero` — Pain-first H1, 1-line deck, single `uvx cordis-verify demo` command bar, interactive 3D Optical Verification Bench mount (`#hero-3d-stage`), and 4-item repo-verified proof strip (`5/5 vs 1/5`, `0 Tokens`, `0 Deps`, `372 tests`).
2. `#proof` — Absorbs `#simulator` (the diff/trace workbench) and `#evidence` (`cordis benchmark` 5/5 head-to-head + linked upstream SDK audits + separated `372 tests` note).
3. `#architecture` — Absorbs `#pipeline` (Gates 0–3A), `#security` (zero-egress & `OutboxMergeReceipt`), and `#scope` (collapsed `<details id="scope">`).
4. `#compare` — Absorbs `#compare` (5-row matrix without `.objection-grid`) and `#faq` (5-item accordion matching `FAQPage` JSON-LD).
5. `#deploy` — Absorbs `#integrate` (4-tab workbench) and `#config-builder` (collapsed `<details id="config-builder">` generating `cordis.toml` and Shadow-Mode `.github/workflows/cordis.yml`).
6. `#pilot` — Absorbs `#pricing` (honest tracks), `#pilot-funnel` / `#waitlist` (client-side 14-day pilot configurator), and the bottom command CTA strip (`.pilot-final-cta`).

### 1.2 P0 Honesty Fixes
- **Removed `$24 / active committer / mo` Hosted Tier & Billing Toggle:** Deleted the second `Offer` (`$24`) from `SoftwareApplication` JSON-LD in `<head>`, deleted `.billing-toggle`, and replaced the featured SaaS pricing card with **Hosted GitHub App — Design-Partner Early Access** (no price, `<span class="status-pill status-roadmap">Roadmap</span>`, explicitly marked *"Not yet generally available"*).
- **Upstream PR Status Disclosure:** Linked `anthropics/anthropic-sdk-python#2053` (status: unmerged) and `567-labs/instructor#2878` (status: consolidated into `#2912`) with links to their PRs and `upstream_prs/` audit briefs. Kept `372 tests` clearly separated as Cordis's own test suite.
- **Removed Consumer Gmail from UI/Funnel:** Replaced `mailto:janmejai2002@gmail.com` in `#waitlist` and `<footer>` with GitHub Issues handoff (`https://github.com/janmejai2002/cordis/issues`).
- **Fixed Image Dimensions:** Corrected `mutation-prism.png` and `security-enclave.png` `width`/`height` attributes from `1440x960` to their actual `1200x800` dimensions (`hero-vault.png` remains `1440x960`).
- **Unified Shadow-Mode CI Defaults:** `#cfg-fail` now defaults to unchecked (`fail-on-blocked: "false"`) and `generateGithubWorkflowYaml` uses `fetch-depth: 2` to match `WORKBENCH_SNIPPETS.actions`.

### 1.3 `app.js` Pruning, Null Guards & 3D Stage Contract
- **Deleted Dead Code:** Removed `PERSONA_TRACKS` + persona DOM binding, `ROI_MODEL_ASSUMPTIONS` + `calculateRoiModel` + ROI DOM binding, billing toggle handler, hero 4-tab CLI handler, fake `setTimeout` simulator timers, and unconditional `scroll` layout listeners (`revealInView` on `scroll` and `data-parallax`).
- **Retained Test Contract:** Kept the UMD wrapper, `module.exports`, `SCENARIOS`, `WORKBENCH_SNIPPETS`, `escapeHtml`, `renderDiffHtml`, `evaluateScenarioVerdict`, `buildTailoredPilotPlan`, `sanitizeRef`, `normalizeExcludes`, `generateCordisToml`, `generateGithubWorkflowYaml`, `validateEmail`, `buildWaitlistBrief`, plus legacy `getPricingDisplay` and `buildWaitlistMailto` exports required by `web/app.test.js`.
- **Null-Guarded DOM Access:** Every `getElementById` / `querySelector` lookup is guarded so removed or deferred markup cannot throw.
- **3D Stage Hooks & Events:**
  - Preserved `#hero-3d-stage`, `#hero-tilt-card`, `#hero-beam-canvas`, `#hero-hud-g0..g3a`, and `[data-hero-mode]`.
  - Converted `#hero-hud-g0..g3a` from `<div>` to `<button type="button" data-gate="g0|g1|g2|g3a" aria-pressed="false">`.
  - Clicking a HUD gate button updates `aria-pressed` / `.is-focused` and emits `CustomEvent("cordis:gate-focus", { bubbles: true, detail: { gate } })`.
  - Clicking `[data-hero-mode]` emits `CustomEvent("cordis:mode-change", { bubbles: true, detail: { mode } })`.
  - Pauses the canvas `requestAnimationFrame` loop when offscreen (`IntersectionObserver`) or when `document.hidden` (`visibilitychange`).

---

## 2. Removed & Relocated `id`s

### 2.1 Removed `id`s (38 total)
| Removed `id` | Former Location | Reason |
|---|---|---|
| `personas` | Standalone Section 2 | Deleted per IA cut (`#personas` removed) |
| `persona-panel`, `persona-eyebrow`, `persona-headline`, `persona-body`, `persona-bullets`, `persona-proof`, `persona-cta-btn`, `persona-artifact-title`, `persona-artifact-badge`, `persona-copy-btn`, `persona-artifact-code` | `#personas` | Deleted with `#personas` |
| `roi`, `roi-engineers`, `roi-engineers-num`, `roi-prs`, `roi-prs-num`, `roi-prs-per-eng`, `roi-rate`, `roi-rate-num`, `roi-weekly-hours`, `roi-annual-hours`, `roi-annual-dollars`, `roi-monthly-escapes`, `roi-cordis-cost`, `roi-llm-cost` | Standalone Section 7 (`#roi`) | Deleted per IA cut (heuristic ROI model removed) |
| `hero-cmd-caption` | Hero 4-tab terminal | Replaced by non-tabbed `.hero-cmd-caption` div |
| `evidence` | Standalone Section 4 | Absorbed into `.evidence-block` inside `#proof` |
| `pipeline` | Standalone Section 5 | Absorbed into `#architecture` |
| `integrate` | Standalone Section 9 | Absorbed into `#deploy` |
| `pilot-funnel` | Standalone Section 13 | Absorbed into `#pilot` |
| `plg-cmd-1`, `plg-cmd-2`, `plg-cmd-3` | `#pilot-funnel` Track A | Deleted duplicate CLI/Action wedge |
| `team-price-num`, `team-price-unit` | `#pricing` `$24/$29` card | Deleted `$24/mo` hosted pricing tier |
| `wl-mailto-link` | `#waitlist-form` result | Replaced by `#wl-handoff-link` (GitHub Issues handoff) |

### 2.2 New & Preserved Section/Hook `id`s
- **6 `<section>` `id`s:** `hero`, `proof`, `architecture`, `compare`, `deploy`, `pilot`
- **Preserved Contract `id`s inside the 6 sections:** `simulator` (in `#proof`), `security` and `scope` (in `#architecture`), `faq` and `faq-list` (in `#compare`), `config-builder`, `config-form`, `out-toml`, `out-workflow` (in `#deploy`), `pricing`, `waitlist`, `waitlist-form`, `wl-handoff-link` (in `#pilot`), plus `hero-3d-stage`, `hero-tilt-card`, `hero-beam-canvas`, `hero-hud-g0`, `hero-hud-g1`, `hero-hud-g2`, `hero-hud-g3a`.

---

## 3. CSS Class Inventory

### 3.1 New Class Names Introduced (19)
| Class | Used In | Purpose |
|---|---|---|
| `.hero-cmd-bar` | `#hero` | Single-command copyable CLI container replacing `.hero-terminal` |
| `.hero-cmd-row` | `#hero` | Flex row holding `$ uvx cordis-verify demo` and copy button |
| `.hero-cmd-caption` | `#hero` | Sub-caption beneath the hero command bar |
| `.proof-simulator` | `#proof` (`#simulator`) | Wrapper around the interactive scenario tabs and `.sim-shell` |
| `.evidence-block` | `#proof` | Container for the 3-card benchmark/upstream-audit evidence grid |
| `.evidence-subhead` | `#proof` | Sub-heading & provenance note above `.evidence-grid` |
| `.evidence-core-note` | `#proof` | Single-line disclosure separating `372 tests` from upstream catches |
| `.gate-list` | `#architecture` | Stack of 4 `.gate-card` items (replaces `.gate-accordion-list`) |
| `.gate-note` | `#architecture` | Footnote explaining `SKIPPED` status for Gate 3B in `verify-git` |
| `.security-copy-block` | `#architecture` (`#security`) | Heading + bullet list for zero-egress / zero-dep guarantees |
| `.security-points` | `#architecture` (`#security`) | Compact 3-bullet security specification list |
| `.scope-details` | `#architecture` (`#scope`) | Collapsible `<details>` container for the v0.3.0 scope matrix |
| `.faq-block` | `#compare` (`#faq`) | FAQ subsection container inside `#compare` |
| `.faq-header` | `#compare` (`#faq`) | Eyebrow + `<h3>` header for the FAQ block |
| `.builder-details` | `#deploy` (`#config-builder`) | Collapsible `<details>` container for `#config-form` + outputs |
| `.price-card-pilot` | `#pilot` (`#pricing`) | Highlight styling for the self-hosted 14-Day Guided Shadow Pilot card |
| `.tier-head-row` | `#pilot` (`#pricing`) | Flex header pairing `.tier-name` with `.status-roadmap` pill |
| `.pilot-qualifier-head` | `#pilot` (`#waitlist`) | Header block for the pilot configurator card |
| `.pilot-final-cta` | `#pilot` | Compact bottom CTA band inside `#pilot` (replaces `.cta-band`) |

### 3.2 Runtime State Classes Added by `app.js`
- `#hero`: `.is-focused` (on active `[data-gate]` HUD button), `.is-pulsing`, `.is-approved`, `.hud-outcome-approved`
- `#proof`: `.diff-line`, `.diff-add`, `.diff-del`, `.diff-meta`, `.verdict-approved`, `.gate-row`, `.gate-row-top`, `.gate-row-name`, `.gate-row-detail`, `.is-pass`, `.is-fail`, `.is-skip`, `.badge-skip`
- `#pilot`: `.pilot-mini-card`
- Global: `.reveal-ready`, `.is-visible`, `.is-copied`

### 3.3 Removed Class Names (Dead / Decorative / Deleted Sections)
`ambient-grid`, `ambient-orb`, `ambient-universe`, `artifact-meta-right`, `assumptions-list`, `billing-btn`, `billing-toggle`, `card`, `cta-band`, `cta-band-inner`, `faq-container`, `featured-ribbon`, `flow-arrow`, `flow-node`, `flow-node-out`, `flow-tag`, `funnel-grid`, `gate-accordion-list`, `glow-cyan`, `glow-violet`, `grid-2`, `hero-terminal`, `hero-terminal-body`, `hero-terminal-caption`, `hero-terminal-tabs`, `honesty-banner`, `hud-chip-violet`, `objection-grid`, `orb-cyan`, `orb-emerald`, `orb-violet`, `parallax-frame`, `persona-*`, `pipeline-flow`, `plg-*`, `price-card-featured`, `range-scale`, `roi-*`, `save-badge`, `security-card`, `security-grid`, `security-kicker`, `stage-ambient-glow`, `status-cyan`, `term-tab`, `text-cyan`, `text-gradient-danger`, `visual-3d-glow`, `waitlist-bullets`.

---

## 4. Section-to-Class Mapping Table (For `styles.css` Rebuild)

| Section / Region | Required Class Names to Style |
|---|---|
| **Global / Chrome (`header`, `footer`, shared primitives)** | `.skip-link`, `.container`, `.prose-measure`, `.tabular`, `.site-header`, `.nav-inner`, `.brand`, `.brand-mark`, `.brand-name`, `.version-pill`, `.nav-links`, `.nav-actions`, `.mobile-toggle`, `.mobile-drawer`, `.mobile-drawer-nav`, `.btn`, `.btn-primary`, `.btn-secondary`, `.btn-ghost`, `.btn-sm`, `.btn-lg`, `.btn-xs`, `.btn-block`, `.copy-btn`, `.copy-btn-sm`, `.is-copied`, `.code-view`, `.status-pill`, `.status-prod`, `.status-exp`, `.status-muted`, `.status-roadmap`, `.section`, `.section-muted`, `.reveal-section`, `.reveal-ready`, `.is-visible`, `.section-header`, `.section-eyebrow`, `.section-title`, `.section-lead`, `.site-footer`, `.footer-inner`, `.footer-brand`, `.footer-note`, `.footer-links` |
| **1. `#hero`** | `.hero`, `.hero-container`, `.hero-grid`, `.hero-copy`, `.eyebrow-pill`, `.status-dot`, `.status-dot-cyan`, `.hero-title`, `.hero-subtitle`, `.hero-cta-row`, `.cta-secondary-wrap`, `.cta-micro`, `.hero-cmd-bar`, `.hero-cmd-row`, `.cmd-line`, `.cmd-prompt`, `.hero-cmd-caption`, `.hero-stage-col`, `.stage-shell`, `.stage-topbar`, `.stage-title-group`, `.pane-dot`, `.stage-title`, `.hero-mode-toggle`, `.mode-pill`, `.mode-pill-tampered`, `.mode-pill-verified`, `.is-active`, `.stage-viewport`, `.stage-render-img`, `.stage-beam-canvas`, `.hud-pill`, `.hud-g0`, `.hud-g1`, `.hud-g2`, `.hud-g3a`, `.hud-dot`, `.hud-label`, `.hud-state`, `.is-pass`, `.is-fail`, `.is-pulsing`, `.is-focused`, `.hud-outcome`, `.hud-outcome-blocked`, `.hud-outcome-approved`, `.outcome-badge`, `.outcome-detail`, `.stage-footer`, `.stage-signals`, `.signal-chip`, `.signal-k`, `.signal-ci-pass`, `.signal-cordis`, `.is-blocked`, `.is-approved`, `.showcase-jump`, `.proof-strip`, `.proof-item` |
| **2. `#proof`** *(contains `#simulator`)* | `.proof-simulator`, `.sim-controls`, `.sim-tab`, `.sim-tab-badge`, `.sim-tab-label`, `.badge-fail`, `.badge-pass`, `.badge-skip`, `.is-active`, `.sim-shell`, `.sim-pane`, `.sim-diff-pane`, `.sim-verdict-pane`, `.pane-header`, `.pane-title-group`, `.pane-dot`, `.pane-title`, `.ci-pill`, `.ci-pill-green`, `.sim-narrative`, `.diff-block`, `.diff-file-bar`, `.diff-tag`, `.diff-line`, `.diff-add`, `.diff-del`, `.diff-meta`, `.verdict-banner`, `.verdict-blocked`, `.verdict-approved`, `.verdict-main`, `.verdict-indicator`, `.verdict-meta`, `.gates-stack`, `.gate-row`, `.gate-row-top`, `.gate-row-name`, `.gate-row-detail`, `.is-pass`, `.is-fail`, `.is-skip`, `.artifact-box`, `.artifact-bar`, `.artifact-tabs`, `.artifact-tab`, `.artifact-code`, `.evidence-block`, `.evidence-subhead`, `.grid-3`, `.evidence-grid`, `.evidence-card`, `.evidence-top`, `.evidence-tag`, `.evidence-target`, `.evidence-metrics`, `.text-emerald`, `.evidence-core-note` |
| **3. `#architecture`** *(contains `#security`, `#scope`)* | `.deepdive-grid`, `.visual-3d-frame`, `.visual-3d-img`, `.visual-hud-bar`, `.hud-chip`, `.hud-chip-cyan`, `.hud-chip-emerald`, `.deepdive-stack`, `.gate-list`, `.gate-card`, `.gate-card-head`, `.gate-number`, `.gate-note`, `.security-showcase-grid`, `.security-left-col`, `.security-copy-block`, `.security-points`, `.receipt-card`, `.workbench-meta`, `.workbench-filename`, `.receipt-code`, `.scope-details`, `.table-wrap`, `.scope-table` |
| **4. `#compare`** *(contains `#faq`)* | `.table-wrap`, `.compare-table`, `.col-cordis`, `.th-sub`, `.td-sub`, `.cmp-badge`, `.cmp-yes`, `.cmp-partial`, `.cmp-no`, `.faq-block`, `.faq-header`, `.faq-list`, `.faq-item`, `.faq-trigger`, `.faq-plus`, `.faq-body` |
| **5. `#deploy`** *(contains `#config-builder`)* | `.workbench`, `.workbench-tabs`, `.wb-tab`, `.is-active`, `.workbench-panel`, `.workbench-meta`, `.workbench-filename`, `.workbench-code`, `.builder-details`, `.builder-grid`, `.builder-form`, `.form-group`, `.form-label`, `.form-label-row`, `.form-value`, `.form-input`, `.form-hint`, `.form-range`, `.fieldset-clean`, `.check-grid`, `.check-item`, `.builder-outputs`, `.output-card`, `.output-code` |
| **6. `#pilot`** *(contains `#pricing`, `#waitlist`)* | `.pricing-grid`, `.price-card`, `.price-card-pilot`, `.price-head`, `.tier-head-row`, `.tier-name`, `.price-amount`, `.price-num`, `.price-unit`, `.tier-desc`, `.tier-features`, `.pilot-qualifier-card`, `.pilot-qualifier-head`, `.funnel-card-title`, `.waitlist-form`, `.waitlist-row-2`, `.form-group`, `.form-label`, `.form-input`, `.label-opt`, `.pilot-summary-box`, `.pilot-summary-head`, `.pilot-summary-sub`, `.pilot-summary-cards`, `.pilot-mini-card`, `.pilot-summary-pre`, `.waitlist-error`, `.waitlist-result`, `.waitlist-result-head`, `.waitlist-brief-code`, `.waitlist-result-actions`, `.pilot-final-cta`, `.cta-title`, `.cta-desc`, `.cta-actions`, `.inline-copy-pill` |
