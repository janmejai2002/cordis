# PHASE 2 — Baked 3D: Blender renders the Six-Gate Optical Bench as a scroll-scrubbed frame sequence

You are the Blender technical director for the Cordis site rebuild. The bench scene already exists as
code: `web/scripts/build_bench_glb.py` (+ `web/scripts/scene_builders.py`) with these objects:
`Emitter_GitDiff, Gate_0_Forge, Gate_1_AST, Probe_Coverage, Gate_2_Mutation, Gate_3A_Fuzz,
Gate_3B_Stat, Quarantine_Trap, Receipt_Seal, Beam_Rail`.

Read: `docs/DESIGN_BRIEF.md` §2 D3/D4 + §5.2, and `docs/audits/EXPERIENCE_AUDIT.md` §3.

## What you build

### 1. `web/scripts/render_bench_sequence.py`
A headless Blender script that:
- Imports the bench scene from `build_bench_glb.py` (refactor it into a
  `build_bench_scene()` function you can import — do not duplicate geometry).
- Places a camera that travels a **single continuous path** along the rail from
  `Emitter_GitDiff` to `Receipt_Seal`: a slow dolly with a gentle 15° orbit, framing each station as it
  becomes the focus. Lighting: dark obsidian room, one key, one rim, emissive station accents
  (cyan=executing, emerald=verified, rose=blocked, amber=incoming PR).
- Renders exactly **48 frames at 880×550**, `--frame-start 0 --frame-end 47`, naming
  `web/assets/3d/bench/frame-000.webp` … `frame-047.webp`, WebP quality 80, **no alpha**.
- Also renders one **poster** at 1440×960 → `web/assets/3d/bench/poster.webp` (q85) and
  `web/assets/3d/bench/poster.jpg` (q82, universal fallback).
- Exports `web/assets/3d/bench/gates.json`: for each of the 4 interactive gates map
  `{"g0":"Gate_0_Forge","g1":"Gate_1_AST","g2":"Gate_2_Mutation","g3a":"Gate_3A_Fuzz"}` to the
  normalized screen position `{x,y}` (0..1) of that station **at frame 24**, computed by projecting the
  object's world-space origin through the camera. This is what the DOM gate pins align to.
- Prints a JSON summary: frame count, total bytes, per-frame average, poster bytes.

**Rendering backend:** try EEVEE first (`-E BLENDER_EEVEE_NEXT`). Headless Windows sessions sometimes
cannot create a GPU context — if that happens, fall back to **Cycles CPU** (`-E CYCLES`,
`scene.cycles.samples = 48`, `use_denoising = True`) and continue. Record in the script output which
backend actually ran. Never ship half a sequence: if a frame fails, the run must fail.

### 2. `web/scripts/verify_frames.py`
Deterministic verifier, no third-party deps:
- exactly 48 files matching `frame-###.webp`, indices 0..47 contiguous
- every frame ≤ 40 KB; total frames ≤ 1,400 KB
- `poster.webp` exists ≤ 130 KB, `poster.jpg` exists ≤ 160 KB
- each frame starts with the RIFF/WEBP magic (`RIFF....WEBP`)
- `gates.json` parses, has exactly the 4 keys, each `x,y` in [0,1]
Print a table; exit 1 on any failure.

### 3. `web/assets/js/hero-scrub.js` (~≤ 5 KB, zero dependencies)
A framework-free scrub controller, exported as a UMD-ish global `CordisHeroScrub` **and** ESM-safe:
- `initScrollScrub({ canvas, stage, frames: 48, path: "assets/3d/bench/frame-{i}.webp", poster })`
- Draws frame `i = round(progress * 47)` where `progress` is the stage element's scroll progress
  through the viewport (`0` when the stage top hits the bottom of the viewport, `1` when it leaves).
- Loads frames progressively: first frame on init, then decode-ahead in idle time (max 6 ahead of the
  current index), never blocking scroll. Cache decoded `Image` objects.
- **Pauses entirely** when the stage is offscreen (`IntersectionObserver`) or the tab is hidden.
- `prefers-reduced-motion: reduce` or no `<canvas>` 2d context → draw the poster once, never load frames.
- Skipped on `matchMedia("(max-width: 900px)")` → poster only.
- Requests go through `fetchpriority="low"`-equivalent (plain `new Image()` is fine); no `await` in the
  scroll handler; `requestAnimationFrame` coalescing; never more than one draw per frame.
- Exposes `setMode("tampered"|"verified")` which only changes a CSS class on the stage (the baked
  sequence is mode-neutral; the DOM overlay carries the verdict).

### 4. `web/prototype/hero-scrub.html`
A standalone, self-contained prototype page that mounts a `16/10` aspect box, the poster, the canvas,
the scrub controller, and 4 absolutely-positioned gate pins fed from `gates.json`. It must:
- work by opening the file over the local static server,
- show a visible `frame 12 / 48` debug readout,
- prove scroll-scrubbing, progressive loading, reduced-motion and mobile fallbacks.
Do NOT modify `web/index.html`, `web/app.js`, or `web/styles.css` — B1/B2/B3 own those.

## Hard rules
- Zero new Python dependencies. Blender only + Pillow (already installed) if you must re-encode.
- No external requests anywhere.
- Deterministic: same camera path, same frames, no random seeds.
- Commit only: the two scripts, `verify_frames.py`, `assets/3d/bench/*`, `assets/js/hero-scrub.js`,
  `prototype/hero-scrub.html`.

## Verify (the harness runs it)
`python web/scripts/verify_frames.py` must exit 0, and `node --check web/assets/js/hero-scrub.js`
must pass.
