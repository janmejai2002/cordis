# JOB: visual identity research — what actually stops a site reading as "AI slop"

The founder's verdict on the current page: *"Even the font, design language, colouring all look AI
slop."* He is right, and the reason is measurable: the page currently uses **Inter Tight + JetBrains
Mono**, a **dark navy canvas (#05080f) with cyan (#22d3ee) accents**, **pill-shaped chips**,
**glowing dots**, a **4-stat proof strip**, **rounded cards in rows**, and a **dark 3D render with
neon rim light**. Every one of those is in the training-data average.

Your job is evidence, not taste. Produce a research report that pins down *what specifically* reads as
slop and *what specifically* escapes it, with recent sources.

## Read
- `web/index.html`, `web/styles.css` (tokens + type), `web/assets/3d/bench/poster.webp`
- `docs/DESIGN_BRIEF.md` (the current direction, which is being replaced)
- `docs/audits/EXPERIENCE_AUDIT.md` §6 ("AI-generated template tells")

## Research (use the browser/web tools; 2025-2026 sources only)
Find and cite **specific, recent** writing and examples on:
1. The "AI slop" / vibe-coded monoculture critique — what critics name as the fingerprints, and the
   counter-examples they cite as escaping it.
2. Typography that is *not* the Inter/Geist default: which typefaces are being used in 2025-2026 to
   signal authorship in technical products, and why they work (optical size, contrast, width, voice).
   Give at least 6 concrete faces, their licence (OFL/commercial), and the role each plays
   (display / text / data).
3. Colour systems that avoid the indigo/cyan-on-navy default: monochrome + one signal colour, paper/
   ink palettes, warm neutrals, and how to keep a *technical* product credible without neon.
4. Layout grammar beyond the three-card grid: numbered exhibits, margin notes, footnotes, rules,
   asymmetric grids, dense tables, editorial headers — with real products that do it.
5. Motion that reads as authored rather than decorative.

For every claim: **link + date + the exact technique**, not "looks nice".

## Deliverable `docs/audits/VISUAL_DIRECTION_RESEARCH.md`
1. **The slop fingerprint** — 12 specific tells, each with the current file:line where our site does it.
2. **What escapes it** — 8 named products/studios with the exact technique they use (type, colour,
   grid, motion) and a link.
3. **Type pairing shortlist** — 5 candidate pairings (display + text + data), each with licence,
   weights, file size at latin subset, and the identity it projects. No Inter, no Geist, no Roboto.
4. **Palette shortlist** — 4 palettes (hex + role) that are *not* navy/cyan, with contrast notes.
5. **Layout grammar** — 6 patterns with ASCII sketches.
6. **Three candidate art directions** — each a one-paragraph identity with a name, type, palette,
   layout rule, motion rule, and how the Blender bench should be lit to match.
7. **Recommendation** with reasoning, plus what you would explicitly reject.
8. Sources list with dates.

No code changes. Markdown only. This report feeds a founder decision, so be opinionated and concrete.
