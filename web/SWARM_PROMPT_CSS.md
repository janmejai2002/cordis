# JOB: rebuild `web/styles.css` as the 2026 design system v2

You are a senior design engineer. The markup was just restructured from 15 sections to 6 and the old
stylesheet is now obsolete. Rewrite it completely — do not patch it.

Read, in order:
1. `web/REBUILD_NOTES.md` — the exact class contract the new markup uses. **This is your API.**
2. `web/index.html` — the new markup (your source of truth for what exists).
3. `web/2026_REDESIGN_PLAN.md` §3 "Design system v2" — the binding rules.
4. `web/REDESIGN_AUDIT.md` §3-§4 — the typography and contrast findings you must fix.

## Deliverable
A complete new `web/styles.css` (~1,100-1,500 lines). Structure it as:
1. `@font-face` × 2 — Inter Tight (400..800) and JetBrains Mono (400..700), `font-display: swap`,
   `unicode-range: U+0000-00FF,...` latin range, `src: url("assets/fonts/…woff2") format("woff2")`.
   NOTE the CSS lives at `web/styles.css`, so the path is `assets/fonts/…` (no `../`).
2. `:root` tokens — one source of truth: surfaces (`--bg-canvas #05080f`, `--bg-surface`,
   `--bg-elevated`), hairlines, the four semantic accents (`--cyan`, `--emerald`, `--rose`, `--amber`),
   type scale, radii, easing, and container widths.
3. Reset + base typography.
4. Layout primitives (container, section, grid, stack, split).
5. Section styles for the 6 sections.
6. Components (buttons, pills, status stamps, diff, gate HUD, ledger rows, tables, `<details>` FAQ,
   forms, cursor/poster stage shell).
7. Responsive blocks.
8. Reduced-motion block.

## Non-negotiable rules
- **Semantic colour only.** Cyan = executing, emerald = verified, rose = blocked/counterfeit,
  amber = warning. Delete `--violet` entirely. No accent used purely for decoration.
- **Contrast:** `--rose` must be `#fb7185` (or another value that reaches >= 4.5:1 on `--bg-overlay`).
  Muted text (`#94a3b8`) is only allowed on `--bg-canvas`/`--bg-surface`, never on `--bg-elevated`.
  No text smaller than 12px; no badge smaller than 12px.
- **No slop:** delete every blurred ambient orb, every glass/backdrop-filter card, every drop-shadow
  glow used as decoration. Depth comes from 1px hairlines and elevation, not blur.
- **Density law:** max 3 cards in a row at >= 1280px; a section must not exceed ~1.5 viewports.
- **Focus visible everywhere:** `:focus-visible` outline `2px solid var(--cyan)` with 2px offset.
  Never `outline: none`.
- **Typography:** display `clamp(2.6rem, 5.2vw, 4.4rem)` with `letter-spacing: -0.035em`;
  body 17-18px, `max-width: 62ch`; mono for hashes, exit codes, telemetry only.
- **Motion:** reveal-on-scroll may only animate `opacity` + `translateY(10px)` once, and must be
  disabled under `prefers-reduced-motion: reduce`. No parallax, no infinite floating animations.

## Test contract (asserted by `node --test web/app.test.js`)
These exact media queries MUST remain present in the file:
- `@media (prefers-reduced-motion: reduce)`
- `@media (min-width: 2300px)`
- `@media (min-width: 3200px)`
And `styles.css` must contain **zero** `http://` or `https://` strings.

## Also
- Keep the 3D stage shell (`.stage-shell`, `.stage-viewport`, `.stage-topbar`, `.hud-pill`,
  `.hero-mode-toggle`) present and styled: a later job swaps the PNG inside it for a WebGL canvas,
  so the container must have a stable aspect ratio (16/10 desktop, 4/3 mobile), `position: relative`,
  and reserve space so the swap causes zero layout shift. Give `.hud-pill` a visible, focusable state
  (they are now `<button>`), and keep `pointer-events` enabled on them.
- Use `aspect-ratio` + `min-height` rather than fixed pixel heights where possible.

Deliver only `web/styles.css`. Do not touch `index.html`, `app.js`, tests, or markdown.
