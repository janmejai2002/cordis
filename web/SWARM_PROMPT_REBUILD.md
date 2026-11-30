# JOB: Rebuild `web/index.html` + `web/app.js` — 15 sections -> 6 sections, honesty fixes, dead-code removal

You are a senior front-end engineer + conversion copywriter. This is a **destructive, decisive
restructure** that has already been approved by the founder. Read these first, in this order:

1. `web/2026_REDESIGN_PLAN.md` — the binding decision record (IA, design law, P0 honesty list)
2. `web/NARRATIVE_AND_COPY_REWRITE.md` — the approved copy (§2 spine, §3 IA, §4 hero, §5 sections)
3. `web/REDESIGN_AUDIT.md` — §7 "What to delete", §8 section map
4. `web/index.html` and `web/app.js` — the current code you are rewriting

## Target: exactly 6 `<section>` elements

| id | Job | Absorbs |
|---|---|---|
| `#hero` | pain + one command + live 3D stage mount | old header/hero/proof strip |
| `#proof` | watch CI pass / Cordis block / fix it | `#simulator` + `#evidence` |
| `#architecture` | the gates, exploded | `#pipeline` + `#security` + `#scope` (collapsed `<details>`) |
| `#compare` | deterministic vs probabilistic + skeptical FAQ | `#compare` + `#faq` |
| `#deploy` | one workbench -> cordis.toml + Action YAML | `#integrate` + `#config-builder` |
| `#pilot` | MIT $0 vs 14-day shadow pilot | `#pricing` + `#pilot-funnel` + final CTA |

**Delete entirely:** `#personas` (and its 3 persona tabs + `PERSONA_TRACKS` logic), `#roi` (and the
ROI calculator + sliders), the `.objection-grid` cards, the duplicate GitHub-Actions YAML snippets
(keep exactly one), the billing annual/monthly toggle, and the `#waitlist` duplicate of the pilot form.

## HARD TEST CONTRACT (verified by `node --test web/app.test.js` — do not break)

These literal strings/ids MUST still exist in `index.html`:
- `id="simulator"` (put it on the diff/proof pane inside `#proof`)
- `id="security"` (put it on the zero-egress block inside `#architecture`)
- `id="pricing"` (put it on the pricing block inside `#pilot`)
- `id="waitlist"` and `id="waitlist-form"` (the pilot form inside `#pilot`)
- `id="faq"` (the FAQ block inside `#compare`)
- the literal strings `anthropic-sdk-python#2053`, `instructor#2878`, `372 tests`
- at least 5 `data-copy-target="…"` attributes, each pointing to an element id that exists
- zero `<script src="http...">`, zero external `<link href>` except the canonical
  `https://cordis.janmejai.in/` links already in `<head>`

**JSON-LD:** in the `SoftwareApplication` node, DELETE the second offer ("Team · Hosted GitHub App",
price 24). Keep `offers[0].price === 0` exactly. Keep `@graph` node types (SoftwareApplication,
Organization, FAQPage) and their required fields. Update the FAQPage Q/A text if you rewrite the FAQ.

**Do not touch** `web/styles.css` (a separate job rebuilds it next; the page will look unstyled
until then — that is expected and fine). Do not touch `web/app.test.js`.

## P0 honesty fixes (non-negotiable)
1. Remove the `$24 / active committer / mo` hosted tier price and its checkout framing. The
   "Hosted GitHub App" card becomes **Design-Partner Early Access** with no price, explicitly
   labelled as not yet generally available (matching `#scope`'s Roadmap pill).
2. Upstream catches: state the PR status plainly ("opened by us against X; upstream status: …") and
   link each PR. Never imply an unmerged PR shipped.
3. Replace every `janmejai2002@gmail.com` `mailto:` with the GitHub issues/handoff link
   (`https://github.com/janmejai2002/cordis/issues`) or a domain address. Zero Gmail in a B2B funnel.
4. Fix the image dimension attributes on `mutation-prism` / `security-enclave` to the real
   `1200x800` and keep `width`/`height` on every `<img>`.

## app.js rules
- Keep the UMD wrapper, `module.exports`, and every function that `web/app.test.js` imports
  (`escapeHtml`, `renderDiffHtml`, `SCENARIOS`, `generateCordisToml`, `generateGithubWorkflowYaml`,
  `getPricingDisplay`, waitlist helpers — check the test file for the exact list).
- Delete the code paths for deleted sections (`PERSONA_TRACKS`, `calculateRoiModel`, billing toggle,
  `buildTailoredPilotPlan` only if the pilot form goes away — it does NOT, keep the pilot form).
- Every `getElementById`/`querySelector` must be null-guarded (`if (!el) return;`) so removed markup
  can never throw.
- Keep the 3D stage mount point: keep `#hero-3d-stage`, `#hero-tilt-card`, `#hero-beam-canvas`,
  the four `#hero-hud-g0..g3a` pills (convert them from `<div>` to `<button type="button">` with
  `aria-pressed`), and the `data-hero-mode` tampered/verified toggle. A later job replaces the
  PNG+canvas internals with three.js; do not remove those hooks.
- Add `data-gate="g0|g1|g2|g3a"` attributes to the HUD buttons and emit a DOM `CustomEvent`
  `cordis:gate-focus` with `{detail:{gate}}` when one is clicked, plus `cordis:mode-change` for the
  toggle. This is the contract the 3D runtime will subscribe to.

## Copy rules
Use the approved copy from `NARRATIVE_AND_COPY_REWRITE.md` verbatim where it exists. H1:
`Stop merging AI pull requests that pass CI by faking tests.` No banned words (see §7.1 of that doc).
Every number must already exist in the repo.

## Deliverable
- Rewritten `web/index.html` (~700-900 lines is the target, down from 1540) and `web/app.js`.
- `web/REBUILD_NOTES.md` listing: every id you removed, every new class name you introduced, and a
  table mapping each of the 6 sections to the class names its CSS must style. The next job builds
  `styles.css` from that table, so be exact and complete.
