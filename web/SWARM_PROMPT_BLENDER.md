# JOB: Blender 5.2 asset pipeline — GLB export for the Six-Gate Optical Bench

You are a Blender technical director. Turn the existing single-file render script into a reusable
scene library that can emit **both** the raster posters and a **glTF (.glb)** mesh for the web runtime.

Read: `web/3D_EXPERIENCE_SPEC.md` (especially §1 concept, §3 asset pipeline, §3.4 material naming,
§3.5 budgets, §3.6 file tree) and `web/scripts/render_3d_assets.py` (the existing EEVEE renderer).

## Deliverable 1 — `web/scripts/scene_builders.py`
Factor the reusable geometry + material builders out of `render_3d_assets.py` into this module
(create_box, create_cylinder, create_torus_ring, create_icosphere, add_bevel, set_smooth,
make_brushed_titanium, make_matte_obsidian_armor, make_emission, make_frosted_glass, etc.) so both
scripts import it. Keep behaviour byte-identical for the existing PNG output.

## Deliverable 2 — `web/scripts/build_bench_glb.py`
A headless Blender script that constructs the **Six-Gate Optical Bench** and exports glTF:

- Run as: `blender -b -P web/scripts/build_bench_glb.py -- --out web/assets/3d --lod 0`
- Scene: an obsidian floor plane, a machined rail along +X, and one station per gate in this exact
  order and with these exact object names (the web runtime raycasts these names):
  `Emitter_GitDiff`, `Gate_0_Forge`, `Gate_1_AST`, `Probe_Coverage`, `Gate_2_Mutation`,
  `Gate_3A_Fuzz`, `Gate_3B_Stat`, `Quarantine_Trap`, `Receipt_Seal`, `Beam_Rail`.
- Each station: simple but *designed* geometry (octagonal iris, split prism, sieve disc, icosahedral
  crystal in a gimbal, 200-port ring, stabiliser) using the shared material builders. Emission
  materials named `EM_Cyan_Exec`, `EM_Emerald_Verified`, `EM_Rose_Blocked`, `EM_Amber_Warn`.
- **No textures, no HDRI.** Vertex-colour or pure PBR factors only, so the GLB stays tiny.
- Ambient occlusion/bake not required. No animation tracks required (the web runtime animates).
- LOD 0: <= 14,000 triangles. LOD 1: <= 5,500 triangles (fewer segments, no bevels on small parts).
- Export: `bpy.ops.export_scene.gltf(filepath=..., export_format="GLB", export_apply=True,
  export_yup=True, export_cameras=False, export_lights=False)`. No Draco (keeps the loader simple).
- Print a JSON summary to stdout: triangle count, object count, output bytes.

## Deliverable 3 — `render_3d_assets.py --format` flag
Add `--format png|webp|glb|all` (default `png`, backwards compatible) and `--no-render` so the GLB
path can run on a machine with no GPU. `--format all` renders the 3 PNGs as today **and** emits both
LOD GLBs. Do not change existing PNG output paths or filenames.

## Deliverable 4 — run it and commit the artefacts
Execute the GLB export for LOD0 and LOD1 into `web/assets/3d/`:
`cordis-bench-lod0.glb` (<= 160 KB) and `cordis-bench-lod1.glb` (<= 65 KB).
If Blender cannot run in your environment, still write the scripts and print the exact command that
must be run, then make the verify step fail loudly rather than silently shipping nothing.

## Hard rules
- Zero new Python dependencies. `render_3d_assets.py` must keep working for the PNG path.
- Do not modify `web/index.html`, `web/app.js`, `web/styles.css`, or any test.
- Do not delete the three existing PNGs.
- Deterministic output: same seed / no random geometry.

## Verify (the harness runs this)
1. `cordis-bench-lod0.glb` and `cordis-bench-lod1.glb` exist in `web/assets/3d/`
2. each starts with the glTF magic bytes `glTF`
3. each is within the byte budget above
4. the JSON header inside each GLB parses and reports the object names listed above
