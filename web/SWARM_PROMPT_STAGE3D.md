# JOB: `stage3d` — the native three.js runtime that makes the Six-Gate Optical Bench clickable

The Blender GLB exists (`web/assets/3d/cordis-bench-lod0.glb`, `-lod1.glb`) and `web/index.html` now
has the 6-section layout with a hero stage shell. You are wiring the real 3D.

Read first:
- `web/3D_EXPERIENCE_SPEC.md` §4 (runtime architecture), §5 (performance), §6 (fallbacks), §7
  (interaction vocabulary)
- `web/INTERACTION_SPEC.md` §5 (progressive disclosure) and §4 (the fix-it moment)
- `web/assets/js/` (does not exist yet — you create it), `web/index.html` hero markup,
  `web/app.js` (`initHero3DStage` is the old canvas implementation you are superseding)

## Files you own (create these; do not create others)
1. `web/assets/js/stage3d-rig.js` — **pure ESM, zero imports**, unit-testable in Node:
   `clamp01`, `lerp`, `damp(current, target, lambda, dt)`, `smoothstep`, `easeInOutCubic`,
   `progressInViewport(rectTop, rectHeight, viewportH)`, `lodFor(width, emaMs)`,
   `stationIndexForProgress(p, count)`, `dprClamp(dpr, max)`.
   Export them by name **and** as a default object.
2. `web/assets/js/stage3d.js` — the runtime module:
   `import { THREE, GLTFLoader, RoomEnvironment } from "../vendor/three/three-bundle.min.js";`
   `import * as rig from "./stage3d-rig.js";`
3. `web/stage3d.test.js` — `node:test` covering every rig helper (monotonicity, clamping, easing
   endpoints, LOD thresholds, station mapping at 0/0.5/1).
4. A single, minimal edit to `web/index.html`: add
   `<script type="module" src="assets/js/stage3d.js"></script>` immediately before `</body>`,
   plus `<link rel="preload" as="font" type="font/woff2" crossorigin href="assets/fonts/inter-tight-latin.woff2">`
   in `<head>`. Nothing else in the HTML.

## Runtime requirements
- **Mount**: find `#hero-tilt-card` (or `.stage-viewport`). Append a `<canvas>` with `position:absolute;
  inset:0`. Hide the existing `<img.stage-render-img>` only after the first successful frame
  (`transition: opacity 300ms`), so LCP is never blocked and the poster is the fallback.
- **Load**: `GLTFLoader.load("assets/3d/cordis-bench-lod0.glb")` (use `-lod1` when `window.innerWidth < 900`).
  Auto-fit the camera to the model bounding box; centre the rail horizontally, no hardcoded units.
- **Lighting**: `RoomEnvironment` + `PMREMGenerator` for IBL, plus one directional key + one rim.
  `renderer.toneMapping = THREE.ACESFilmicToneMapping`, `outputColorSpace = SRGBColorSpace`.
  No bloom pass, no post-processing (budget).
- **Camera rig**: keyframes derived from the node world positions in this order —
  `Emitter_GitDiff → Gate_0_Forge → Gate_1_AST → Probe_Coverage → Gate_2_Mutation → Gate_3A_Fuzz →
  Gate_3B_Stat → Receipt_Seal`. Map scroll progress (element-relative, via
  `rig.progressInViewport`) to a continuous path; damp at `lambda = 4.0`. Camera always looks at the
  active station +0.35 in Y. **Never hijack scroll; never block input.**
- **Gate focus**: raycast against invisible cylinder proxies sized ≥1.5× the visual station.
  - Hover: station emissive `intensity` 0.6→1.4, cursor `pointer`, and dispatch
    `new CustomEvent("cordis:gate-hover", {detail:{gate}})`.
  - Click: `easeInOutCubic` fly-to over 700 ms, then dispatch
    `cordis:gate-focus` with `{detail:{gate}}` (same event the DOM `.hud-pill` buttons emit; gates
    are `g0|g1|g2|g3a`).
- **Mode**: listen for `cordis:mode-change` (`{detail:{mode:"tampered"|"verified"}}`).
  - `verified`: stations light emerald sequentially along the rail (400 ms stagger), crystal passes
    to `Receipt_Seal`, seal emissive emerald.
  - `tampered`: crystal fractures at the first failing station — spawn 6-10 low-poly shard clones
    (reuse the crystal geometry, no new assets), animate them on a short ballistic arc into
    `Quarantine_Trap` with rose emissive, 900 ms, then settle. Reversible on toggle (reset positions).
- **Perf guards**: `renderer.setPixelRatio(rig.dprClamp(devicePixelRatio, 1.75))`;
  one rAF loop; pause via `IntersectionObserver` (threshold 0) + `visibilitychange`;
  EMA frame time > 22 ms for 60 frames → swap to LOD1 once; `dispose()` geometry/material/textures
  on `pagehide`.
- **Fallbacks** (each must leave the page fully usable):
  - `prefers-reduced-motion: reduce` → render one static frame at progress 0.15, no rAF, no shatter
    animation (instant emissive swap instead).
  - no WebGL2 / import failure / GLB 404 → leave the poster `<img>` visible, add
    `stage-shell--fallback` on the shell, log one warning, exit silently.
- **Accessibility**: the canvas is `aria-hidden="true"`; every gate is still reachable via the DOM
  buttons. Keyboard `Enter`/`Space` on a pill flies the camera.

## Hard rules
- Zero new third-party code beyond the already-vendored bundle. No CDN, no import map needed.
- No new external requests at runtime besides the two GLB files (already local).
- `web/app.test.js` must stay green: no `<script src="http…">`, no external `<link href>`, etc.
- Do not touch `styles.css`, `app.js`, `app.test.js`, or the markdown docs.

## Verify
`node --test web/stage3d.test.js web/app.test.js` must pass, and both GLB files must still be
referenced by exact relative path.
