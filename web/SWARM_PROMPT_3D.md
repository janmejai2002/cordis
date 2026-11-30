# YOUR JOB (expert: real-time 3D / WebGL architect + Blender technical director, shipped WebGL product sites)

Write `web/3D_EXPERIENCE_SPEC.md` — the authoritative technical + art-direction spec for replacing
today's flat PNG hero/parallax with a native, Blender-authored, scroll- and click-driven 3D product
experience. Read `web/DESIGN_SWARM_BRIEF.md` first.

Context you must inspect: `web/scripts/render_3d_assets.py` (EEVEE, PNG only), `initHero3DStage`
canvas beam in `web/app.js`, the CSS `perspective(1200px)` tilt in `web/styles.css`, and the three PNGs.

Required sections:
1. **Concept** — one named scene concept that makes the 6-gate pipeline physically legible (objects,
   path, states, what "counterfeit" looks like when it shatters). Honest: geometry must represent real
   gate semantics, not decoration.
2. **Options matrix + decision** — compare at least 4 paths: (a) Blender glTF/GLB + vendored three.js +
   custom scroll rig; (b) Blender-baked image sequence (WebP/AVIF) scrubbed by scroll, zero JS 3D;
   (c) hand-rolled raw WebGL2/GLSL, zero deps; (d) CSS 3D + canvas 2.5D hybrid. Score each on visual
   ceiling, interactivity/clickability, payload bytes, complexity, a11y fallback cost, static-Pages
   compatibility, and the repo's zero-external-CDN test. Make ONE recommendation + a fallback.
3. **Asset pipeline** — exact Blender 5.2 headless commands/API for the GLB (Draco/quantization or not),
   material naming conventions, LODs, texture atlas, tri-count and byte budgets, reproducibility (extend
   `render_3d_assets.py` or add a build script), and the file tree added under `web/`.
4. **Runtime architecture** — module layout (vendored `three.module.js` + import map vs one bundled
   file), scene-graph node naming, scroll-to-camera rig math (damping, per-section progress mapping,
   IntersectionObserver triggers), raycast hit targets with generous invisible hit geometry, and how 3D
   state binds to the existing DOM state machine without duplicating truth.
5. **Performance budget** — LCP/INP/TBT targets on a mid-tier Android and a 2020 laptop; lazy-init rules,
   offscreen pausing, DPR clamp, GPU-tier downgrade, hard first-paint byte budget.
6. **Fallbacks & accessibility** — reduced-motion, no-WebGL, mobile, keyboard paths (3D must never be the
   only way to learn something), and how existing PNGs get reused rather than orphaned.
7. **Interaction vocabulary** — scroll scrub, hover reveal, click-to-inspect, optional drag-orbit, gate
   focus, tampered/verified toggle, replay. For each: trigger, easing curve, duration, which DOM panel
   opens, and what it teaches.
8. **Risks & kill criteria** — bundle size, iOS Safari memory, thermal, asset rot — and the measurement
   that decides.
9. **Top 5 changes ranked by impact/effort.**

Be prescriptive: numbers, node names, easing curves, byte caps.
