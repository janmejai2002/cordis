# PHASE 3 — B3: rewrite `web/styles.css` as the 2026 design system v2

You own **only** `web/styles.css`. Do not touch `index.html`, `app.js`, tests, scripts or assets.

Read: the final `web/index.html` (your class inventory — B1 lands first), `docs/DESIGN_BRIEF.md` §2-§4,
`docs/audits/EXPERIENCE_AUDIT.md` §1-§7 (the P0/P1 findings you are fixing).

## Deliverable
A complete replacement `web/styles.css` (~1,000-1,400 lines), organised as:
1. `@font-face` × 2 — Inter Tight 400..800 and JetBrains Mono 400..700 from
   `assets/fonts/inter-tight-latin.woff2` / `assets/fonts/jetbrains-mono-latin.woff2`
   (`font-display: swap`, latin `unicode-range`, `font-weight: 400 800` / `400 700`, variable).
2. Tokens (`:root`): canvas `#05080f`, surface, elevated, hairlines, and exactly four accents —
   cyan `#22d3ee` (executing), emerald `#10b981` (verified), rose `#fb7185` (blocked), amber `#f59e0b`
   (warning). Plus type scale, spacing scale (4/8/12/16/24/32/48/64/96), radii, easing, container.
3. Reset + base typography (body 17-18px, `max-width: 62ch`, `text-wrap: pretty`).
4. Layout primitives + the six sections.
5. Components: buttons, pills, status stamps, scenario tabs, diff panes, gate trace, gate pins,
   gate detail drawer, fix panel, comparison table, FAQ `<details>`, form controls, pricing cards,
   footer, and the baked stage shell.
6. Responsive: 1120px, 900px, 600px, plus the existing wide breakpoints 1680/2300/3200px.
7. `@media (prefers-reduced-motion: reduce)` last, neutralising every transform/transition.

## Hard requirements
- **Zero `http://` or `https://` anywhere** in the file.
- These media queries must exist verbatim: `@media (prefers-reduced-motion: reduce)`,
  `@media (min-width: 2300px)`, `@media (min-width: 3200px)`.
- `.gate-pin` must be a visible, focusable, ≥44×44 px target at every breakpoint; **never**
  `pointer-events: none`, **never** `display: none`. At ≤600px the four pins become a horizontal
  wrapping row below the stage, not an overlay.
- `#hero-stage` (figure) reserves its aspect ratio (`aspect-ratio: 16/10`, `min-height`), so the
  poster→canvas swap causes zero layout shift. `#hero-scrub` canvas is `position:absolute; inset:0;
  width:100%; height:100%; pointer-events:none`.
- `:focus-visible` → `outline: 2px solid var(--cyan); outline-offset: 2px` on every interactive
  element; no `outline: none` anywhere.
- Contrast: rose text on elevated surfaces must reach ≥4.5:1 (`#fb7185`); muted text only on
  canvas/surface; nothing below 12px.
- Density: max 3 cards per row at ≥1280px; no section taller than ~1.5 viewports at 1440×900.
- Kill: `--violet`, blurred ambient orbs, `backdrop-filter` cards, glow box-shadows, `transition: all`,
  hover-lift on non-interactive cards, `will-change` without motion.
- Motion: reveal-on-scroll may animate only `opacity` + `translateY(10px)`, once, and must be disabled
  under reduced motion. No infinite floating animations.
- Print stylesheet: optional, 10 lines max, hide the stage and nav.

## Verify
`node --test web/app.test.js` green (it asserts the media queries, the absence of `http`, and the
no-dead-interaction rules). Report the final byte size of `styles.css`.
