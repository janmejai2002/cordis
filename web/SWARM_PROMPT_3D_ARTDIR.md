# JOB: art direction for the Blender bench — make the renders look photographed, not generated

The current baked sequence (`web/assets/3d/bench/frame-*.webp`, `poster.*`) is lit like a generic neon
3D product shot: cyan/emerald rim light, glowing rings, dark void. The founder calls it AI slop.

We are moving the site identity to a **forensic dossier** direction (paper page, ink type, one signal
colour, numbered exhibits). Your job: define and prototype the render language that matches it.

## Read
- `web/scripts/render_bench_sequence.py`, `web/scripts/build_bench_glb.py`,
  `web/scripts/scene_builders.py` (current scene + camera + materials)
- `docs/DESIGN_BRIEF.md` §7 (creative bets), `docs/audits/EXPERIENCE_AUDIT.md` §3

## Deliverable 1 — `docs/audits/3D_ART_DIRECTION.md`
A recipe, in numbers, not adjectives:
1. **Three lighting recipes** (studio product, evidence-room hard key, paper-flat exhibition) — each
   with: key/fill/rim placement in degrees and distance ratios, colour temperature (K), intensity (W),
   contrast ratio between lit and shadow side, background value, and the shadow contact behaviour.
2. **Material spec** — what the bench is made of so it reads as real hardware: anodised aluminium
   (roughness/metallic), machined brass (for the "verified" path), matte ceramic, single emissive
   element used only where the state lives (not as decoration). Give Principled BSDF values.
3. **Palette per direction** — 5 colours max, with hex + where each is allowed to appear. The obsolete
   cyan/emerald glow palette must be explicitly retired.
4. **Camera language** — focal length, height, roll, and how the 4 gate stations stay legible at
   880×550; what changes when the frame is meant to read as an *exhibit photograph* (grain, vignette,
   slight perspective skew).
5. **Six interchangeable "mood" variants** the Swarm can render for A/B judgement: e.g. paper-white
   studio, ink-on-graphite, blueprint cyanotype, archival sepia, monochrome silver, high-contrast
   duotone (ink + one signal red).
6. **Failure modes** — what makes a Blender product shot look like AI art (perfect symmetry, no
   contact shadow, rim light on everything, bloom, floating objects, no scale reference).

## Deliverable 2 — render the variants
Extend `render_bench_sequence.py` with `--mood <name>` and `--frames <n>` (default 48) without breaking
the existing default output. Then render **6 single hero stills** (one per mood) at 1440×960 into
`web/assets/3d/moods/<mood>.webp`. Do not overwrite `web/assets/3d/bench/*` — the current sequence
stays until a decision is made.

Add `web/scripts/verify_moods.py` that checks all six exist, are ≤ 140 KB each, and are valid WebP.

## Constraints
- Blender only + Pillow. No new Python deps. Deterministic. No external assets/HDRI downloads.
- Do not modify `web/index.html`, `web/app.js`, `web/styles.css`, or the bench sequence.

## Verify
`python web/scripts/verify_moods.py` exits 0.
