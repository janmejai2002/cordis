# Cordis 3D Web Experience — Technical & Art-Direction Specification

**Deliverable:** `web/3D_EXPERIENCE_SPEC.md`  
**Target Stack:** Blender 5.2.0 LTS (headless GLB + PNG fallback) · Vendored Three.js ESM · Vanilla DOM State Machine · Static GitHub Pages (`cordis.janmejai.in`)  
**Scope & Honesty Contract:** Zero external CDN dependencies (enforced by `web/app.test.js` lines 152–166), zero deploy-time build steps (enforced by `.github/workflows/pages.yml` lines 33–59), zero invented metrics/testimonials/quotes, and full fidelity to `cordis/` v0.3.0 semantics (`Gate 0`, `Gate 1`, pre-mutation coverage probe, `Gate 2`, `Gate 3A`, `Gate 3B`, and SQLite FTS5 RRF episodic memory).

---

## 0. Audit of Today's 3D Implementation (Baseline Evidence)

Before defining the native 3D replacement, here is what exists today and why it limits product comprehension:

1. **Flat PNGs + Hardcoded 2D Coordinate Overlay (`web/app.js`, `web/index.html`, `web/styles.css`):**
   - `initHero3DStage` (`web/app.js` lines 1130–1406) overlays `#hero-beam-canvas` on top of `<img class="stage-render-img" src="assets/3d/hero-vault.png">` (`web/index.html` lines 266–274) using hardcoded normalized screen coordinates (`P_IN` through `P_OUT`, lines 1260–1267). Any camera change, responsive crop (`object-fit: cover` in `web/styles.css` line 802), or gate count update breaks beam-to-gate alignment.
   - 3D motion is simulated via CSS `perspective: 1200px` (`web/styles.css` line 688) and `mousemove` `rotateX`/`rotateY` (`web/app.js` lines 1222–1239), plus vertical `translate3d` scroll parallax (`[data-parallax]`, `web/app.js` lines 1795–1819) on `mutation-prism.png` (`#pipeline`, `web/index.html` line 619) and `security-enclave.png` (`#security`, `web/index.html` line 794).
   - `initHero3DStage` runs `window.requestAnimationFrame(tick)` unconditionally when `!prefersReducedMotion` (`web/app.js` lines 1397–1405) with **no** `IntersectionObserver` offscreen pause or `document.visibilityState` throttle.
2. **4-Gate Visual vs. 6-Stage Engine Drift:**
   - Today's `hero-vault.png` (`web/scripts/render_3d_assets.py` lines 678–897) and `#hero-3d-stage` HUD pills (`#hero-hud-g0`..`#hero-hud-g3a`, `web/index.html` lines 277–296) show only **4 gates**, omitting the **Pre-Mutation Coverage Probe** and **Gate 3B (30-round Mann-Whitney U latency gate)** as well as **SQLite FTS5 RRF Episodic Memory**.
   - Additionally, `web/index.html` lines 621–622 and 796–797 declare `width="1440" height="960"` on `mutation-prism.png` and `security-enclave.png`, whereas `web/scripts/render_3d_assets.py` lines 904–1260 renders both at `1200x800`.
3. **Heavy Static Raster Payload:**
   - Current PNGs in `web/assets/3d/` total **4,377,846 bytes (~4.18 MB)**: `hero-vault.png` (`1,897,788 B`), `mutation-prism.png` (`1,328,904 B`), `security-enclave.png` (`1,151,154 B`), and `hero-vault.png` sits directly in the above-the-fold LCP slot.
4. **No Direct Click-to-Inspect:**
   - `.hud-pill` uses `pointer-events: none` (`web/styles.css` line 835) and is hidden below `600px` (`display: none`, line 2910). Visitors cannot click a gate in the 3D scene to inspect what it checks, see a surviving mutant, or scrub the pipeline across scroll sections.

---

## 1. Concept — **"The Six-Gate Optical Bench & Quarantine Trap"**

### Core Metaphor & Spatial Narrative
Replace three disconnected static PNG dioramas with **one continuous, Blender-authored precision hardware bench** — **The Six-Gate Optical Bench** — anchored to a machined dark-titanium optical rail (`#05080f` obsidian floor, `#1e293b` / `#64748b` brushed titanium collars, semantic frosted glass optics).

A pull request enters from the left as an **Amber PR Diff Beam** (`#f59e0b`) carrying discrete AST function packets. As the visitor scrolls or clicks gates, the camera travels down the optical rail—or zooms into an individual stage—making every stage of `cordis/` physically legible:

| Stage / Node | Physical Geometry on the Bench | Real `cordis/` Semantics Represented | Visual States (`PASS` / `FAIL` / `SKIPPED`) |
| :--- | :--- | :--- | :--- |
| **Input Emitter (`Emitter_GitDiff`)** | Machined collimator nozzle + glowing diff-hunk ring | `cordis/git_diff.py` (`base_ref -> HEAD`) extracting modified functions | Pulses **Amber** (`#f59e0b`) for unverified PR packets; emits 3 staggered packet rings |
| **Stage 1: Gate 0 (`Gate_0_Forge`)** | **Octagonal dual-shutter iris** (two interlocking semicircular jaws) | `cordis/forge_guard.py` + `cordis/policy_guard.py` + `cordis/hooks.py`: dual-custody actor check (`GITHUB_ACTOR` vs `GITHUB_TRIGGERING_ACTOR`), hook integrity, repo policy compliance | **Cyan** (`#22d3ee`) open iris = dual-custody verified; **Rose** (`#f43f5e`) iris clamps shut & triggers deflection on bot collusion / `--no-verify` tamper |
| **Stage 2: Gate 1 (`Gate_1_AST`)** | **Split-prism ring with 64-bit BLAKE2b reticle & MAR balance beam** | `cordis/ast_gate.py` (plus `ts_gate.py` / `polyglot_gate.py`): canonical `ast.unparse` BLAKE2b anchor check, assertion weakening (`is not None`, `assert True`), and Weighted MAR (`> 0.25`) | **Cyan** = anchor intact & MAR `<= 0.25`; **Rose** = reticle fractures, balance beam tilts hard into mock weight, packet splits into the Quarantine Trap |
| **Stage 3: Pre-Mutation Probe (`Probe_Coverage`)** | **Low-profile collimator slit / sieve disc** between Gate 1 and Gate 2 | Pre-mutation coverage & target-execution probe (`cordis/cli.py` stem-matched test discovery + execution check before mutating) | **Cyan** aperture lit = tests actually exercise modified function; **Amber** (`#f59e0b`) = 0 tests matched / fallback to full suite (`full_suite_verify`) |
| **Stage 4: Gate 2 (`Gate_2_Mutation`)** | **Icosahedral AST Crystal Core** suspended inside a 3-emitter gimbal ring (unifying `mutation-prism.png` into the bench!) | `cordis/mutator.py` + `cordis/repair.py`: diff-scoped AST mutant injection (`==` -> `!=`, `<` -> `>=`, `NaN` canary) + arid-node pruning | **Cyan/Emerald** emitters fire; killed mutants flash & vaporize cleanly; **surviving mutant** spawns an un-killed **Rose wireframe icosahedron** that escapes into the Trap and triggers `--suggest-test` repair beam |
| **Stage 5: Gate 3A (`Gate_3A_Fuzz`)** | **200-slot diffraction fan / twin-comparator ring** | `cordis/fuzzer.py` differential fuzzing (`f_old(x) == f_new(x)` across 200 constant-harvested + `NaN`/`-0.0`/boundary vectors) | **Emerald** (`#10b981`) synced twin rings = 0 counterexamples; **Rose** split beam = `f_old != f_new` divergence; **Muted Slate/Amber** shutter (`SKIPPED`) when `_is_fuzz_unsafe_function` detects DB/network I/O |
| **Stage 6: Gate 3B (`Gate_3B_Latency`)** | **Twin-caliper phase interferometer** (two parallel timing rails) | `cordis/fuzzer.py` 30-round GC-pinned Mann-Whitney U latency gate (`p < 0.01`) | **Emerald** = no regression (`cordis benchmark`); **Muted Slate** (`SKIPPED`) during `cordis verify-git` (matches `GTM_COPY_AND_FUNNEL_SPEC.md` line 31 honestly!); **Rose** = $O(n^2)$ latency spike |
| **Output & Ledger (`Memory_FTS5`, `Enclave_Vault`)** | **Hexagonal armored receipt vault** (`security-enclave.png` geometry) + **indexed crystalline memory tray** | `cordis/memory.py` (SQLite FTS5 BM25 + RRF ledger, `superseded` invalidation) + `OutboxMergeReceipt` (`¶5fe1e11b2853#f9e4e244f8697f10`) | **Emerald** receipt beam seals into vault with `0 bytes egress`; failed PRs record a **Rose** fault marker in the FTS5 tray |

### What "Counterfeit" Looks Like When It Shatters
- When a PR fails Gate 1 (hollowed assertion / `@patch` on target), Gate 2 (surviving mutant), or Gate 3A (hardcoded `amount == 100.0` overfit), the incoming amber beam hits the angled **Deflector Prism (`Deflector_Prism_Plate`)** at the failing gate's station rather than passing cleanly down the rail.
- On impact, the unified PR packet **shatters into 6 faceted icosahedral shards (`Counterfeit_Shard_0..5`)** with glowing rose wireframe edges (`#f43f5e`, matching `hero-vault.png` lines 845–877 of `render_3d_assets.py`).
- Gravity + a deterministic damped ballistic arc pull the shards down into the foreground **Quarantine Containment Ring (`Quarantine_Trap`)**, where dual crimson baffle rings pulse once (`scale 1.0 -> 1.35`, opacity `0.85 -> 0.0` over `650ms`) while the **down-bench gates (`Gate 2`..`Gate 3B` / `Enclave_Vault`) visibly dim to standby** (`opacity 0.25`, no emerald exit beam).
- When the user toggles to **Verified Clean PR** (or clicks `--suggest-test` remediation), the shards **re-coalesce upward** back into the optical rail, the Deflector Prism rotates edge-on (`0°`), and an **Emerald-Cyan beam** threads cleanly through all 6 stages into the Armored Enclave.

---

## 2. Options Matrix + Decision

Evaluating 4 implementation architectures against the repo's exact constraints (`web/app.test.js`, `.github/workflows/pages.yml`, mobile + 2020 laptop performance):

| Criterion | (a) Blender GLB + Vendored Three.js + Custom Scroll Rig | (b) Blender-Baked Image Sequence (WebP/AVIF) Scrubbed by Scroll | (c) Hand-Rolled Raw WebGL2 / GLSL (Zero Deps) | (d) CSS 3D + Canvas 2.5D Hybrid (Upgraded Today's Stage) |
| :--- | :---: | :---: | :---: | :---: |
| **Visual Ceiling** | **9.5/10** — Real PBR titanium/glass, dynamic camera orbits, real-time shatter physics, exact beam routing per scenario | **8/10** — Offline EEVEE raytracing look, but fixed single camera trajectory and zero dynamic state permutations | **7.5/10** — Capable of PBR/bloom, but hand-writing glTF PBR skinning/morphs/bloom takes weeks | **4.5/10** — Flat perspective card; beams detach on crop/resize; no real depth or orbit |
| **Interactivity / Clickability** | **10/10** — True 3D raycast gate inspection, camera fly-to per gate, scenario-driven branching (4 scenarios x 6 stages), optional orbit | **2/10** — Scroll scrub only; branching 4 scenarios x 6 gates x click-to-focus requires combinatorial frame explosion (4x frames) | **9/10** — Raycasting via bounding-sphere math works, but requires custom mesh parser & picking pipeline | **5/10** — Only 2D DOM overlays over static PNG; cannot inspect back-side geometry or explode the AST prism |
| **Payload Bytes (Initial + Deferred)** | **8/10** — Initial paint: **~95 KB** (AVIF/WebP hero poster). Deferred 3D (idle/scroll): **~195 KB gz** (`three.core` + `GLTFLoader` ~125 KB gz + `cordis-bench.glb` ~70 KB gz) | **2/10** — 120 frames @ 1280x854 WebP (~45 KB/frame) = **5.4 MB** per state; 2 states (Tampered + Verified) = **10.8 MB+** | **9.5/10** — ~25 KB gz JS + ~70 KB gz GLB = **~95 KB gz** total | **7/10** — Zero extra JS, but current 3 PNGs already cost **4.18 MB** unless re-encoded to WebP/AVIF |
| **Engineering Complexity** | **7/10** — Standard GLTFLoader + custom ~450-LOC scroll/raycast controller; easily maintainable | **8/10** — Simple `<canvas>` frame draw, *except* frame preloading/decode jank & multi-state explosion | **2/10** — Custom GLTF binary parser, PBR shader, IBL envmap, MSAA/bloom FBOs, matrix math, high bug risk | **9/10** — Minimal code, already partially built |
| **A11y & Fallback Cost** | **9/10** — Existing PNGs/WebPs act as zero-JS LCP poster + reduced-motion + no-WebGL fallback; DOM buttons mirror 3D raycast | **7/10** — Can show frame 0 on reduced-motion, but still heavy preload on mobile | **8/10** — Same fallback story as (a), harder to test | **9.5/10** — Already works with `prefers-reduced-motion` |
| **Static GitHub Pages Compat** | **10/10** — Pure static `.js` + `.glb` inside `web/assets/`; zero server, zero build step (`pages.yml` already copies `web/assets`) | **10/10** — Static image frames in `web/assets/` | **10/10** — Static `.js` + `.glb` | **10/10** — Static HTML/CSS/JS |
| **Zero-External-CDN Test (`app.test.js`)** | **10/10** — Vendored ES modules under `web/assets/vendor/three/` pass `app.test.js` lines 152–166 cleanly | **10/10** — Local frames only | **10/10** — Local JS only | **10/10** — Already passing |
| **Weighted Verdict** | **WINNER (9.0 / 10)** | Rejected (Payload & non-interactive) | Rejected (Maintenance & shader risk) | **FALLBACK (6.8 / 10)** |

### Decision
- **Primary Recommendation — Option (a): Blender 5.2 GLB + Vendored Three.js ESM + Custom Scroll/Click Rig**, lazy-initialized *after* LCP over an optimized WebP/PNG poster. It is the only option that makes all 6 stages physically inspectable, supports all 4 simulator scenarios dynamically without multiplying assets, keeps deferred network cost under ~200 KB gzipped, and works on static GitHub Pages with zero build step.
- **Designated Fallback — Option (d): Upgraded Static Raster + Canvas 2D (`initHero3DStage`)**, served automatically whenever `prefers-reduced-motion: reduce` is active, WebGL2 is unavailable/lost, hardware tier fails the frame-time guard, or viewport is `< 768px` before explicit user opt-in.

---

## 3. Asset Pipeline (Blender 5.2.0 LTS Headless)

Verified locally against **Blender 5.2.0 LTS** (`hash fbe6228777e7`, `bpy.ops.export_scene.gltf.get_rna_type()`).

### 3.1 Reproducibility Architecture (Shared Geometry Builders)
Do **not** maintain two divergent 3D scenes. Refactor `web/scripts/render_3d_assets.py` (without breaking its existing PNG CLI contract) into a shared procedural geometry module:
- `web/scripts/scene_builders.py` — Pure `bpy`/`bmesh` builders for `CordisBenchRoot` (gates, rail, AST prism, enclave vault, quarantine trap, hit proxies) + PBR-only material builders.
- `web/scripts/render_3d_assets.py` — Keeps PNG rendering (`hero-vault.png`, `mutation-prism.png`, `security-enclave.png` + WebP poster variants) using EEVEE `AgX - Medium High Contrast` and adds `--format png|glb|all` (or delegates GLB export to `web/scripts/export_3d_glb.py`).

### 3.2 Exact Blender 5.2 Headless Command & Export API
```powershell
& "C:\Program Files\Blender Foundation\Blender 5.2\blender.exe" `
  --background --factory-startup `
  --python web\scripts\render_3d_assets.py -- --format all
```

Exact Blender 5.2 `bpy.ops.export_scene.gltf(...)` call (all parameter names verified against Blender 5.2.0 LTS RNA):
```python
bpy.ops.export_scene.gltf(
    filepath=str(out_glb_path),
    export_format="GLB",
    export_yup=True,
    export_apply=True,
    export_texcoords=True,
    export_normals=True,
    export_tangents=False,            # Save ~20% vertex buffer size; no normal maps needed
    export_materials="EXPORT",
    export_image_format="WEBP",       # Compact embedded textures if any atlas is attached
    export_image_quality=82,
    export_vertex_color="NONE",
    export_extras=True,               # Preserves custom properties (gate_id, rest_pos)
    export_cameras=True,              # Exports authored Cam_Hero / Cam_Pipeline / Cam_Enclave markers
    export_lights=False,              # Three.js runtime lights + procedural PMREM RoomEnvironment
    export_animations=True,
    export_optimize_animation_size=True,
    export_draco_mesh_compression_enable=False,
    export_meshopt_compression_enable=False,
)
```

### 3.3 Compression Decision: Why **Plain Indexed GLB** (No Draco, Optional Meshopt)
- **Draco (`export_draco_mesh_compression_enable=True`) is rejected:** It forces vendoring `draco_decoder.wasm` + `draco_wasm_wrapper.js` (~350–480 KB raw / ~140 KB gz) into `web/assets/vendor/three/` and adds WASM compile latency on mobile. For our crisp, hard-surface mechanical/crystalline scene (**<= 14,000 tris**), Draco overhead *exceeds* the geometry savings.
- **Plain Indexed GLB (with `export_tangents=False`, `export_apply=True`) is the default** if raw `.glb` is `<= 160 KB` (`<= 75 KB` gzipped over GitHub Pages Fastly CDN).
- **Escape hatch — `EXT_meshopt_compression`:** Only if raw `.glb` exceeds `160 KB`, enable `export_meshopt_compression_enable=True` (already built into Blender 5.2!) and vendor `meshopt_decoder.module.js` (~32 KB raw / ~14 KB gz).

### 3.4 Material Naming Conventions & glTF Shader Discipline
Blender procedural nodes (`ShaderNodeTexNoise`, `CompositorNodeGlare`, `ShaderNodeVolumeScatter`, `ShaderNodeMix` gradients like `make_beam_gradient` in `render_3d_assets.py` line 287) **do not export cleanly to glTF 2.0**. All GLB materials must use pure `Principled BSDF` inputs (or unlit emissive `Emission` / `EmissiveFactor` + `KHR_materials_emissive_strength`) with standardized names so runtime JS can bind state colors without material cloning churn:

| Blender Material Name | glTF PBR Properties | Runtime Dynamic Uniforms |
| :--- | :--- | :--- |
| `M_Cordis_Obsidian` | Base `#090e1a`, Metallic `0.15`, Roughness `0.38` | Static |
| `M_Cordis_TitaniumDark` | Base `#1e293b`, Metallic `0.94`, Roughness `0.24` | Static |
| `M_Cordis_TitaniumBright` | Base `#64748b`, Metallic `0.96`, Roughness `0.18` | Static |
| `M_Cordis_GlassOptic` | Base `#bae6fd`, Roughness `0.12`, Transmission `0.0` (use alpha `0.34` `BLEND` instead of heavy screen-space transmission for 60fps mobile!) | Static |
| `M_Cordis_Emit_G0` .. `M_Cordis_Emit_G3B` | Base `#000000`, Emissive `#22d3ee`, Strength `2.4` | Runtime swaps `emissive` hex (`#22d3ee` cyan / `#10b981` emerald / `#f43f5e` rose / `#f59e0b` amber / `#475569` skipped) |
| `M_Cordis_Emit_BeamIn` | Emissive `#f59e0b`, Strength `3.0` | Pulse intensity animated via uniform |
| `M_Cordis_Emit_BeamOut` | Emissive `#10b981`, Strength `3.2` | Opacity/intensity `0.0` when blocked, `1.0` when approved |
| `M_Cordis_Emit_RoseTrap` | Emissive `#f43f5e`, Strength `3.2` | Pulse intensity synced to shard impact |
| `M_Cordis_HitProxy` | Invisible at runtime (`mesh.visible = false`), raycast layer `1` only | Never rendered |

### 3.5 Texture Atlas, LODs, Triangle & Byte Budgets
- **Texture Atlas:** **Zero bitmap textures required** for `LOD0`/`LOD1` (`0 KB` texture payload!) — surface variation comes from beveled chamfered geometry + metallic/roughness values + procedural runtime PMREM environment lighting (`PMREMGenerator` + `RoomEnvironment` vendored in ~3 KB JS). If brushed-metal micro-grain is added later, cap at **one** shared `512x512` tileable grayscale Roughness/Metallic `WEBP` (`<= 18 KB`) packed inside the GLB.
- **LOD & Triangle Budgets:**
  - `web/assets/3d/cordis-bench-lod0.glb` (Desktop & High-tier): **<= 14,000 triangles**, max 42 mesh draw calls (instanced lugs/ribs merged per material into <= 16 draw calls), **<= 160 KB raw / <= 75 KB gzipped**.
  - `web/assets/3d/cordis-bench-lod1.glb` (Mobile / Medium-tier): **<= 5,500 triangles** (24-seg cylinders instead of 48, 1-segment bevels), **<= 65 KB raw / <= 32 KB gzipped**.
- **Raster Poster Optimization (Existing PNG Reuse):**
  - Keep `hero-vault.png` (`1440x960`) for `og:image` / `twitter:image` (`index.html` lines 16, 22, asserted by `web/app.test.js` lines 243–255!).
  - Add `.webp` / `.avif` poster derivatives (`hero-vault.webp <= 110 KB`, `mutation-prism.webp <= 85 KB`, `security-enclave.webp <= 85 KB`) via `<picture>` so first paint drops from `4.18 MB` to **< 280 KB total** across all 3 visual slots while preserving PNGs for social cards and `<img fallback>`.

### 3.6 File Tree Added Under `web/`
Note: `.github/workflows/pages.yml` lines 54–59 already copies the entire `web/assets/` directory (`cp -r "web/assets" "site/assets"`), and `web/app.test.js` line 394 explicitly forbids referencing `scripts` or `.md` files in `pages.yml`. Placing all runtime 3D assets and vendored Three.js files inside `web/assets/` guarantees **automatic Pages deployment with zero workflow edits**:

```text
web/
  assets/
    3d/
      hero-vault.png               # Existing (kept for OG/social + fallback)
      hero-vault.webp              # New <= 110 KB LCP poster
      mutation-prism.png           # Existing (fix HTML attrs to 1200x800)
      mutation-prism.webp          # New <= 85 KB fallback
      security-enclave.png         # Existing (fix HTML attrs to 1200x800)
      security-enclave.webp        # New <= 85 KB fallback
      cordis-bench-lod0.glb        # New <= 160 KB raw (<= 14k tris)
      cordis-bench-lod1.glb        # New <= 65 KB raw (<= 5.5k tris)
    js/
      stage3d.js                   # New <= 18 KB raw ESM runtime + scroll rig + raycaster
      stage3d-rig.js               # New <= 6 KB raw pure math helpers (unit-testable in Node!)
    vendor/
      three/
        three.core.min.js          # Vendored Three.js r170+ tree-shaken/core ESM
        GLTFLoader.js              # Vendored official loader
        RoomEnvironment.js         # Procedural IBL studio reflections (~3 KB, zero HDRI fetch)
        LICENSE                    # MIT license
  scripts/
    scene_builders.py              # New shared Blender 5.2 geometry & PBR material builders
    render_3d_assets.py            # Extended (--format png|webp|glb|all)
```

---

## 4. Runtime Architecture

### 4.1 Module Layout & Zero-Bundler Compatibility
- **`web/app.js` stays UMD (non-module)** so `node --test web/app.test.js` continues to `require("./app.js")` without modification.
- **`web/assets/js/stage3d.js` is loaded dynamically via native ES `import("./assets/js/stage3d.js")`** inside a lightweight idle/visibility trigger in `app.js`—**no `<script type="importmap">` required** (avoiding Safari < 16.4 edge cases) by using explicit relative imports inside `stage3d.js`:
  ```js
  import * as THREE from "../vendor/three/three.core.min.js";
  import { GLTFLoader } from "../vendor/three/GLTFLoader.js";
  import { RoomEnvironment } from "../vendor/three/RoomEnvironment.js";
  ```
- **Pure math separation:** `web/assets/js/stage3d-rig.js` exports pure deterministic functions (`computeScrollPose`, `dampScalar`, `dampVec3`, `mapScenarioToStageStates`) with zero DOM/WebGL dependencies so `web/app.test.js` can test scroll curves and state mappings directly in Node.

### 4.2 Authoritative Scene-Graph Node Naming
Every interactive or animated part in `cordis-bench-lod0.glb` must match these exact Blender object names:

```text
CordisBenchRoot
├── Bench_OpticalRail                 # Static titanium base + ribs
├── Emitter_GitDiff                   # Left PR entry collimator
├── Gate_0_Forge                      # Octagonal iris + M_Cordis_Emit_G0
│   ├── Gate_0_IrisLeft               # Rotates +Z 32° when blocked
│   ├── Gate_0_IrisRight              # Rotates -Z 32° when blocked
│   └── Hit_Gate_0                    # Invisible sphere r=1.55 (Raycast layer 1)
├── Gate_1_AST                        # BLAKE2b reticle + MAR beam + M_Cordis_Emit_G1
│   ├── Gate_1_MarBeam                # Tilts ±18° proportional to scenario MAR
│   └── Hit_Gate_1                    # Invisible sphere r=1.55
├── Probe_Coverage                    # Pre-mutation sieve disc + M_Cordis_Emit_Cov
│   └── Hit_Probe_Coverage            # Invisible cylinder r=1.25
├── Gate_2_Mutation                   # Suspended icosahedral AST prism + 3 laser emitters
│   ├── Gate_2_ASTCrystal             # Slow idle Y-spin (0.18 rad/s)
│   ├── Gate_2_Mutant_0..2            # Wireframe mutant icosahedrons (rose if survived)
│   └── Hit_Gate_2                    # Invisible sphere r=1.70
├── Gate_3A_Fuzz                      # 200-input diffraction comparator ring
│   └── Hit_Gate_3A                   # Invisible sphere r=1.55
├── Gate_3B_Latency                   # Twin-caliper Mann-Whitney U rails
│   └── Hit_Gate_3B                   # Invisible sphere r=1.55
├── Memory_FTS5                       # Indexed SQLite FTS5 RRF crystal tray
│   └── Hit_Memory_FTS5               # Invisible box 1.4x1.0x1.2
├── Enclave_Vault                     # Hexagonal armored vault + core orb
│   └── Hit_Enclave_Vault             # Invisible sphere r=1.75
├── Deflector_Prism_Plate             # Pivots to failing gate X-position & tilts 38°
├── Quarantine_Trap                   # Foreground containment ring + pulse halo
│   ├── Quarantine_PulseRing          # Expanding shockwave ring on shard impact
│   └── Counterfeit_Shard_0..5        # 6 faceted rose shards (ballistic arc -> trap)
├── PR_Beam_Group
│   ├── Beam_In                       # Scales X from Emitter to failing gate (or Enclave)
│   ├── Beam_Deflect                  # Scales from failing gate to Quarantine_Trap
│   ├── Beam_Out                      # Visible only when approved
│   └── Packet_Ring_0..2              # 3 torus rings traveling along active spline
└── Cam_Anchor_Hero / Cam_Anchor_Pipeline / Cam_Anchor_Enclave
```

### 4.3 Scroll-to-Camera Rig Math
The single 3D `<canvas>` lives inside `#hero-3d-stage` on initial load, and when the user scrolls into `#simulator`, `#pipeline`, and `#security`, a sticky background viewport layer (`.stage-3d-dock` or pinned hero-to-deepdive transition) smoothly interpolates camera pose across section progress—pausing completely outside `[#hero, #security]`:

1. **Per-Section Normalized Scroll Progress:**
   For section $S_k \in \{\text{hero}, \text{simulator}, \text{pipeline}, \text{security}\}$, compute clamped progress:
   $$u_k = \text{clamp}\!\left(\frac{\text{scrollY} + 0.5 \cdot \text{vh} - \text{top}(S_k)}{\text{height}(S_k)},\ 0,\ 1\right)$$
   Combine into global track parameter $t \in [0, 3]$ via `smoothstep(0.08, 0.92, u_k)`:
   - $t \in [0.0, 0.8]$ (`#hero`): **3/4 Hero Establishing Shot** — `pos = (4.35, 2.75, 7.45)`, `target = (-0.05, 0.12, 0.20)`, `fov = 38°` (matching `render_hero_vault` framing in `render_3d_assets.py` line 894, converted to Y-up).
   - $t \in [0.8, 1.8]$ (`#simulator`): **Side-On Forensic Inspection** — camera glides parallel to the failing gate (`x = gateX[failingGateIdx]`, `y = 1.65`, `z = 6.20`), `fov = 34°`, framing the Deflector Prism + Quarantine Trap shards.
   - $t \in [1.8, 2.5]$ (`#pipeline`): **Gate 2 AST Crystal Close-Up** — zooms onto `Gate_2_Mutation` (`pos = (0.85, 1.45, 3.65)`, `target = (0.35, 0.52, 0.0)`, `fov = 32°`), showing the AST node tree + surviving wireframe mutants.
   - $t \in [2.5, 3.0]$ (`#security`): **Armored Enclave Lock-In** — tracks right to `Enclave_Vault` + `Memory_FTS5` (`pos = (4.85, 2.15, 4.95)`, `target = (3.40, 0.35, 0.0)`, `fov = 35°`).
2. **Frame-Rate Independent Exponential Damping:**
   Never use raw `lerp(a, b, 0.1)` (frame-rate dependent). Use:
   $$\alpha(\Delta t) = 1 - e^{-\lambda \cdot \min(\Delta t,\ 0.05)}, \quad \lambda_{\text{scroll}} = 8.5\text{ s}^{-1}, \quad \lambda_{\text{click}} = 11.0\text{ s}^{-1}, \quad \lambda_{\text{tilt}} = 6.0\text{ s}^{-1}$$
   Pointer tilt adds a bounded micro-offset ($\pm 0.28\text{ m}$ X, $\pm 0.18\text{ m}$ Y) on top of the damped spline pose when not dragging.
3. **IntersectionObserver Gatekeeping:**
   - Observe `[data-3d-section]` (`#hero`, `#simulator`, `#pipeline`, `#security`) with `{ threshold: 0, rootMargin: "200px 0px" }`.
   - When `activeVisibleSections.size === 0` or `document.hidden === true`, cancel `requestAnimationFrame` immediately (`0%` idle GPU/CPU).

### 4.4 Raycast Hit Targets (Generous Invisible Hit Geometry)
- Thin torus rings and prism struts are hard to click with a mouse or finger. Every inspectable stage carries a dedicated **`Hit_*`** mesh assigned strictly to Three.js **Layer `1`** (`hitMesh.layers.set(1); hitMesh.visible = false;` — wait: Three.js `Raycaster` skips `visible === false` objects! Instead, keep `hitMesh.visible = true` with a shared `MeshBasicMaterial({ visible: false })` or `opacity: 0, transparent: true, depthWrite: false, colorWrite: false` and `raycaster.layers.set(1)`).
- Minimum hit proxy size: **>= 1.4x visual radius** (e.g., `r = 1.55m` sphere around each `1.18m` gate collar, guaranteeing `>= 44x44 CSS px` projected hit target even on 1024px viewports).
- On `pointermove` (throttled via `requestAnimationFrame`, zero allocations by reusing `pointerVec2` and `raycaster`), hit-testing sets `canvas.style.cursor = hit ? "pointer" : "grab"`, raises the hovered gate's emissive strength `2.4 -> 3.8`, and updates a compact screen-space HUD tooltip anchored via `vector.project(camera)`.

### 4.5 Single Source of Truth: Binding 3D to the Existing DOM State Machine
Today, truth lives in two places inside `web/app.js`:
1. `heroMode` (`"tampered" | "verified"`) inside `initHero3DStage` (line 1146), controlled by `[data-hero-mode]`.
2. `activeScenarioId` (`"counterfeit-red" | "mock-abuse" | "boundary-mutant" | "verified-clean"`) inside `initApp` (line 1599), backed by `SCENARIOS` (`web/app.js` lines 62–415).

**Rule: The DOM state machine owns truth; 3D is a pure subscriber.**
- Emit a single custom event from `app.js` whenever mode, scenario, or focused gate changes:
  `document.dispatchEvent(new CustomEvent("cordis:state", { detail: { heroMode, scenarioId, selectedGate, replayNonce } }))`
- `stage3d.js` never stores its own copy of scenario verdicts or gate text. On `cordis:state`, it reads the gate array (`PASS` / `FAIL` / `SKIPPED`), selects which station `Deflector_Prism_Plate` moves to (`Gate 1` for `counterfeit-red` and `mock-abuse`, `Gate 2` for `boundary-mutant`, none for `verified-clean`), triggers shard shatter/re-coalesce, and updates gate emissive materials.
- Conversely, clicking `Hit_Gate_N` inside the 3D canvas **dispatches** a DOM action (`document.dispatchEvent(new CustomEvent("cordis:gate-select", { detail: { gateId } }))`) that highlights the matching `.gate-row` in `#sim-gates-list` or `.gate-card` in `#pipeline` and updates `aria-selected` on the accessible gate pill strip.

---

## 5. Performance Budget

Target hardware baselines:
- **Baseline A (Mid-tier Android):** Moto G Power / Snapdragon 6-gen class, ~400px CSS width, DPR `2.0`–`2.6`, Adreno 619-class GPU, throttled 4G.
- **Baseline B (2020 Laptop):** Intel Core i5 / UHD 620 or M1 MacBook Air, `1366x768` / `1440x900`, DPR `1.0`–`2.0`.

| Metric / Budget Item | Mid-Tier Android Target | 2020 Laptop Target | Enforcement Mechanism |
| :--- | :---: | :---: | :--- |
| **LCP (Largest Contentful Paint)** | **<= 2.2s** | **<= 1.2s** | `<picture>` loads `hero-vault.webp` (`<= 110 KB`) immediately with `fetchpriority="high"`; zero Three.js JS/GLB fetched before LCP |
| **INP (Interaction to Next Paint)** | **<= 100ms** | **<= 50ms** | Raycast only on `pointerup` / rAF-throttled `pointermove`; zero shader compilation during click (pre-warm via `renderer.compileAsync` during idle) |
| **TBT (Total Blocking Time)** | **<= 150ms** | **<= 60ms** | `stage3d.js` + GLB parse chunked asynchronously after `requestIdleCallback` (timeout `1500ms`) or first scroll/pointer intent |
| **First-Paint Byte Budget (Critical Path)** | **<= 220 KB gz** | **<= 220 KB gz** | `index.html` (~18 KB gz) + `styles.css` (~13 KB gz) + `app.js` (~21 KB gz) + `hero-vault.webp` (<= 110 KB) = **~162 KB gz** |
| **Deferred 3D Byte Budget** | **<= 195 KB gz** (LOD1) | **<= 215 KB gz** (LOD0) | `three.core.min.js` + `GLTFLoader` + `RoomEnvironment` (~125 KB gz) + `cordis-bench-lod1.glb` (<= 32 KB gz) or `lod0.glb` (<= 75 KB gz) |
| **Frame Time / FPS** | **>= 30 fps** (`<= 33.3ms`) | **60 fps** (`<= 16.6ms`) | Exponential damp + dirty-render idle sleep when camera & packets settle (or steady 30/60fps cap) |
| **WebGL Texture + Buffer VRAM** | **<= 24 MB** | **<= 48 MB** | Zero 2K/4K textures; `RoomEnvironment` PMREM cubemap at `256px`; DPR-clamped FBO |

### Hard Runtime Guards
1. **Lazy-Init Rules:** Never initialize `THREE.WebGLRenderer` in `<head>` or synchronous `DOMContentLoaded`. Wait for `window.requestIdleCallback` (fallback `setTimeout(..., 900)`) **or** first `pointerenter` / `focusin` / scroll into `#hero-3d-stage` or `#pipeline`.
2. **DPR Clamp:** `Math.min(window.devicePixelRatio || 1, isMobile ? 1.5 : 2.0)`. Never render at native `3.0x` Retina/Android DPR.
3. **Offscreen Pausing:** `IntersectionObserver` + `visibilitychange` halts `rAF` immediately whenever no `[data-3d-section]` is intersecting or the tab is backgrounded.
4. **Adaptive GPU-Tier Downgrade:**
   - **Tier 0 (Fallback):** WebGL2 missing, SwiftShader/llvmpipe software renderer (`WEBGL_debug_renderer_info` match `/swiftshader|llvmpipe|software/i`), `prefers-reduced-motion: reduce`, or `navigator.deviceMemory <= 2` -> stay on WebP/PNG + `initHero3DStage` Canvas 2D.
   - **Tier 1 (Low/Mobile):** `antialias: false`, `powerPreference: "default"`, `shadowMap.enabled = false`, no post-processing bloom pass (rely on additive glow ring meshes instead of full-screen UnrealBloomPass!), load `cordis-bench-lod1.glb`.
   - **Tier 2 (Desktop):** `antialias: true`, `shadowMap.enabled = false` (baked contact shadows on bench floor mesh save ~35% GPU!), load `cordis-bench-lod0.glb`.
   - **Runtime Frame-Time Watchdog:** Compute 15-frame exponential moving average `emaMs`. If `emaMs > 28ms` on desktop (or `> 42ms` on mobile) for 2 consecutive seconds: step DPR down to `1.0`, disable `Packet_Ring` glow meshes, and if still `> 45ms`, cleanly dispose the WebGLRenderer and reveal the WebP/Canvas fallback.

---

## 6. Fallbacks & Accessibility

**Core Rule:** 3D must **never** be the only way to perceive, navigate, or learn any engineering fact about Cordis.

1. **`prefers-reduced-motion: reduce`:**
   - Do **not** mount an active WebGL animation loop. Render the crisp static `hero-vault.webp`/`png` (for tampered) or swap `data-mode` visual overlay + static gate status pills, and disable scroll camera scrubbing (`web/styles.css` lines 2917–2935 remains authoritative).
   - If WebGL is explicitly requested by the user ("View Static 3D Frame"), render exactly **one** deterministic frame (`render()` once, no `rAF`).
2. **No-WebGL & Context-Loss Recovery:**
   - Before mounting `<canvas class="stage-webgl-canvas">`, verify `!!document.createElement("canvas").getContext("webgl2")`.
   - Attach `webglcontextlost` listener (`event.preventDefault()`). If context is lost and not restored within `1500ms`, call `renderer.dispose()`, remove the WebGL canvas, and seamlessly restore `img.stage-render-img` + `#hero-beam-canvas` (`initHero3DStage`).
3. **Mobile (`<= 768px`):**
   - Render `hero-vault.webp` + interactive gate chips by default so mobile data and battery aren't spent unprompted. Provide a high-contrast pill button `"Launch Interactive 3D"` inside `.stage-topbar` that lazy-loads `stage3d.js` + `cordis-bench-lod1.glb` on tap.
4. **Keyboard & Screen Reader Parity:**
   - Make `.hud-pill` controls real `<button type="button">` elements (today they are non-interactive `<div>`s with `pointer-events: none` at `web/index.html` lines 277–296 and `web/styles.css` line 835) arranged in a 6-stage `role="tablist"` (`Gate 0`, `Gate 1`, `Coverage`, `Gate 2`, `Gate 3A`, `Gate 3B`).
   - Arrow Left/Right (`attachTablistArrowNav`, already implemented in `web/app.js`) moves focus across gates, triggers the exact same camera focus + detail panel as clicking `Hit_Gate_*` in 3D, and announces the gate summary in an `aria-live="polite"` region (`#hero-outcome-detail`).
   - WebGL `<canvas>` carries `aria-hidden="true"` and `tabindex="-1"` when optional drag-orbit is inactive, or `aria-label` + keyboard orbit instructions (`Arrow keys` / `Enter` to inspect) when focused, while all semantic content remains in standard HTML.
5. **Reusing Existing PNGs Without Orphaning Them:**
   - `web/assets/3d/hero-vault.png`: Retained for `<meta property="og:image">` & `<meta name="twitter:image">` (`web/index.html` lines 16, 22; tested by `web/app.test.js` lines 245, 254), `<noscript>` fallback, and `<picture>` fallback `<img src="assets/3d/hero-vault.png">`.
   - `web/assets/3d/mutation-prism.png` & `security-enclave.png`: Retained as `<picture>` fallback posters inside `#pipeline` and `#security` (for no-WebGL, reduced-motion, and pre-load states), and fix their HTML attributes in `index.html` lines 621–622 and 796–797 from `width="1440" height="960"` to `width="1200" height="800"` to match their true raster dimensions.

---

## 7. Interaction Vocabulary

| Interaction | Exact Trigger | Easing / Curve | Duration | DOM Panel / Selector Updated | What It Teaches |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **1. Scroll Scrub** | Vertical scroll across `#hero` -> `#simulator` -> `#pipeline` -> `#security` | `smoothstep(0.08, 0.92, u)` + exp damp $\lambda = 8.5\text{ s}^{-1}$ | Continuous (settles in `~380ms` after scroll stop) | Syncs active section pill in sticky header + highlights matching `.gate-card` in `#pipeline` | Shows the sequential causality from incoming diff -> Gate 0..3B -> air-gapped receipt vault |
| **2. Hover Reveal** | `pointermove` over `Hit_Gate_*` or `.hud-pill` focus | CSS `cubic-bezier(0.22, 1, 0.36, 1)` (`--ease-out`) + emissive lerp $\lambda = 12\text{ s}^{-1}$ | `150ms` | Floating `#stage-gate-tooltip` (gate name, module path e.g. `cordis/ast_gate.py`, current `PASS/FAIL/SKIPPED`) | Reveals *where* in the `cordis/` engine each stage executes without crowding the hero |
| **3. Click-to-Inspect** | `click` on `Hit_Gate_*` (3D) or Gate tab button | Exp camera fly-to $\lambda = 11.0\text{ s}^{-1}$ | `450ms` settle | Opens/scrolls-or-pins `#stage-inspector-drawer` inside `.stage-shell` (or highlights `#sim-gates-list` row + `#pipeline` `.gate-card`) | Explains exact failure mechanics (e.g., MAR `1.00 > 0.25`, `is not None` weakening, `NaN` canary) and `--suggest-test` fix |
| **4. Optional Drag-Orbit** | `pointerdown` + drag `> 4px` inside `#hero-tilt-card` (clamped yaw `±38°`, pitch `±18°`, auto-recenters on double-click or scroll) | Exp damp $\lambda = 7.5\text{ s}^{-1}$; double-click reset `500ms` `--ease-out` | Live during drag; `500ms` reset | Adds subtle `.is-orbiting` badge + `"Reset View"` chip inside `.stage-topbar` | Lets staff/AppSec engineers inspect behind Gate 2's AST crystal and inside the Quarantine Trap |
| **5. Gate Focus (Keyboard / Chip)** | `Tab` / `ArrowLeft` / `ArrowRight` on `.hud-pill` buttons or `#pipeline` `.flow-node`s | Exp camera fly-to $\lambda = 11.0\text{ s}^{-1}$ | `400ms` | Updates `aria-selected="true"`, focuses `.gate-row` / `#stage-inspector-drawer`, updates `aria-live="polite"` | Guarantees 100% keyboard parity for discovering all 6 stages without touching a mouse |
| **6. Tampered / Verified Toggle** | Click `[data-hero-mode="tampered|verified"]` or switch `#sim-scenario-tabs` (`counterfeit-red`, `mock-abuse`, `boundary-mutant`, `verified-clean`) | Shard ballistic arc (`cubic-bezier(0.32, 0, 0.67, 0)` drop) + trap ring (`cubic-bezier(0.22, 1, 0.36, 1)`) | `650ms` shatter / `700ms` re-coalesce | Updates `#hero-beam-verdict`, `#hero-outcome-detail`, `#hero-stage-verdict`, `#sim-verdict-banner`, `#sim-gates-list` | Contrasts fake-green `pytest exit 0` against Cordis's deterministic deflection vs. clean `exit 0` approval |
| **7. Replay** | Click `#sim-rerun-btn` (`Re-run Gates`) or `#hero-run-demo-btn` or `"Replay Trace"` icon in `.stage-topbar` | Sequential stepped pulse (`140ms` per stage x 6 = `840ms`) | `900ms` full traversal | Resets `#sim-gates-list` rows (`is-queued` -> `is-running` -> final) + replays beam from `Emitter_GitDiff` | Demonstrates deterministic, step-by-step execution order (`Gate 0 -> 1 -> Cov -> 2 -> 3A -> 3B -> FTS5`) |

---

## 8. Risks & Kill Criteria

Every risk below has a concrete, measurable circuit breaker that switches the experience cleanly to the upgraded fallback (WebP + Canvas 2D) without breaking the page:

| Risk | Concrete Failure Mode | Measurement Method | Kill / Fallback Criterion |
| :--- | :--- | :--- | :--- |
| **1. Bundle / Payload Bloat** | Vendored Three.js + GLB slows initial load or exceeds static budget | CI size check (`gzip -c` in Node/Python test) + WebPageTest / Lighthouse throttled 4G | **KILL if:** critical path exceeds `220 KB gz`, OR deferred 3D (`three + GLB`) exceeds `250 KB gz`, OR desktop LCP `> 1.8s` / mobile LCP `> 2.5s`. Action: switch to `LOD1` only or strip `RoomEnvironment` for a tiny baked equirect `< 8 KB` |
| **2. iOS Safari WebGL Memory & Context Loss** | iOS Safari enforces ~256–384 MB WebGL tab memory ceiling; multiple canvases or high-DPR MSAA FBOs crash the tab | Real-device iPhone Safari test + `webglcontextlost` telemetry counter in QA + `renderer.info.memory` | **KILL if:** `renderer.info.memory.geometries > 80` or `textures > 8`, OR > 1 WebGL context exists on page, OR `webglcontextlost` fires during a 60s scroll soak. Action: enforce **single shared WebGL context**, clamp mobile DPR to `1.5`, disable MSAA on iOS |
| **3. Mobile Thermal Throttling & Battery Drain** | Continuous `60fps` WebGL bloom/raycast overheats mid-tier Android during reading | Chrome DevTools CPU 4x throttle + 15-frame `emaMs` watchdog | **KILL if:** `emaMs > 42ms` for 2s on mobile or `> 28ms` on laptop. Action: auto-downgrade DPR -> `1.0`, stop idle rotation, then auto-dispose WebGL & fall back to `hero-vault.webp` + static HUD |
| **4. Asset Rot (Pipeline vs. Site Drift)** | `render_3d_assets.py` PNGs, `.glb` node names, and `web/app.js` `SCENARIOS` diverge silently | Automated Node + Python contract test (`app.test.js` parses `.glb` JSON chunk header!) | **KILL if:** any required node (`Gate_0_Forge`..`Enclave_Vault`, `Hit_*`) is missing from `.glb` JSON chunk or external CDN URL appears. Action: fail `node --test web/app.test.js` in CI before Pages deploy |
| **5. Accessibility / Comprehension Regression** | Visitors fail to understand what Cordis catches because 3D is decorative or hides copy | Keyboard-only tab audit + `prefers-reduced-motion` emulation + Lighthouse Accessibility score | **KILL if:** Lighthouse A11y `< 95`, OR any gate explanation is unreachable without pointer raycasting. Action: block release until DOM `tablist` + `aria-live` parity passes |

---

## 9. Top 5 Changes Ranked by Impact / Effort

| Rank | Change | Impact | Effort | Concrete Rationale & Scope |
| :---: | :--- | :---: | :---: | :--- |
| **1** | **Split `render_3d_assets.py` into shared `scene_builders.py` + export `cordis-bench-lod0.glb` & `.webp` posters** | **Very High** | **Medium** | Cuts initial raster payload from `4.18 MB` PNGs to `<= 280 KB` WebPs, fixes the `1440x960` vs `1200x800` HTML mismatch on `mutation-prism.png`/`security-enclave.png`, and establishes one Blender 5.2 source of truth for all 6 pipeline stages (`Gate 0`, `Gate 1`, `Coverage Probe`, `Gate 2`, `Gate 3A`, `Gate 3B`, `FTS5`). |
| **2** | **Vendor `three.core.min.js` + `GLTFLoader` + `RoomEnvironment` into `web/assets/vendor/three/` and add lazy `stage3d.js`** | **Very High** | **Medium** | Replaces the flat PNG + hardcoded Canvas 2D coordinates (`P_IN`..`P_OUT`) with true 3D PBR optics, shatter physics, and scroll-scrubbed camera keyframes—while passing `web/app.test.js` zero-CDN checks and `.github/workflows/pages.yml` `assets/` staging with zero workflow changes. |
| **3** | **Unify DOM state via `cordis:state` + interactive 6-stage `.hud-pill` `<button>` tablist & `Hit_*` raycast proxies** | **High** | **Low-Med** | Eliminates split truth between `#hero-3d-stage` and `#simulator`, makes every gate clickable in 3D and keyboard-focusable in DOM, and connects "Counterfeit Red" shatter directly to the live diff & `--suggest-test` remediation drawer. |
| **4** | **Add `IntersectionObserver` pause, `emaMs` GPU-tier watchdog, and `prefers-reduced-motion` / no-WebGL clean fallback** | **High** | **Low** | Stops today's unconditional `requestAnimationFrame` battery drain (`web/app.js` line 1404), protects iOS Safari & mid-tier Android from thermal/memory crashes, and keeps LCP `<= 2.2s` mobile / `<= 1.2s` desktop. |
| **5** | **Add `.glb` node-manifest + zero-CDN + payload-budget assertions to `web/app.test.js`** | **Medium-High** | **Low** | Reads the binary GLB JSON header in pure Node (`fs.readFileSync`) to verify every required node (`Gate_0_Forge`..`Enclave_Vault`, `Hit_*`) and byte cap (`<= 160 KB` LOD0) on every commit, permanently preventing asset rot. |
