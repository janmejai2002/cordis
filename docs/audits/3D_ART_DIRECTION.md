# Cordis 3D Art Direction Audit & Mood Study

**Scope:** Six-Gate Optical Bench (`web/scripts/build_bench_glb.py` + `web/scripts/render_bench_sequence.py`)  
**Engine & Color Pipeline:** Blender 5.2.0 LTS (`BLENDER_EEVEE` raytraced, AgX tone mapping, high-quality glare bloom)  
**Rendered Artifacts:** `web/assets/3d/moods/*.webp` (`1440x960`, RGB WebP q85, frame `24` hero framing) + `web/assets/3d/moods/manifest.json`  
**Verifier:** `python web/scripts/verify_moods.py`

---

## 1. Visual Evaluation Goals

Per `web/DESIGN_SWARM_BRIEF.md` and `web/3D_EXPERIENCE_SPEC.md`, the Six-Gate Optical Bench hero render must accomplish four things simultaneously without "AI slop" neon-purple soup:

1. **Instant pipeline legibility (left-to-right causality):** Incoming Amber PR rings (`Emitter_GitDiff`) -> Gate 0 (`Gate_0_Forge`) -> Gate 1 (`Gate_1_AST`) + deflection beam into `Quarantine_Trap` -> Pre-Mutation Probe (`Probe_Coverage`) -> Gate 2 (`Gate_2_Mutation` crystal gimbal) -> Gate 3A (`Gate_3A_Fuzz`) -> Gate 3B (`Gate_3B_Stat`).
2. **Dark hardware silhouette separation:** Dark titanium housings (`M_Cordis_TitaniumDark`, `#1e293b`) and obsidian bases (`#090e1a`) must separate cleanly from the `#05080f` page background (`web/styles.css`), rather than melting into pure black.
3. **Strict semantic color discipline:** Amber (`#f59e0b`) = incoming PR / probe warning, Cyan (`#22d3ee`) = active gate execution, Rose (`#f43f5e`) = counterfeit deflection & quarantine trap, Emerald (`#10b981`) = verified pass & output seal.
4. **Hero DOM gate-pin alignment:** All 4 interactive gate pins (`g0`, `g1`, `g2`, `g3a`) must stay cleanly framed inside `[0.10, 0.90]` horizontally so `.gate-pin` buttons never collide with viewport edges.

---

## 2. Six-Mood Matrix (Measured Output & Visual Critique)

All 6 hero stills were rendered deterministically at `1440x960` (frame `24`) via `blender -b -P web/scripts/render_bench_sequence.py -- --mood all --frames 24 --out web/assets/3d/moods`, totaling **376,938 B** across 6 stills:

| Mood Slug | Bytes | Lens / Look | Lighting & Grading Summary | Gate Pin Span (`g0.x` .. `g3a.x`) | Visual Critique |
|---|---:|---|---|---|---|
| `obsidian-studio` | 63,528 B | 30 mm · AgX Medium High Contrast (`+0.14`) | `#05080f` void, `#e2e8f0` key (820 W), `#7dd3fc` rim (1150 W), bloom `0.24 @ 1.25` | `0.1538 .. 0.8031` | Clean baseline matching current `web/assets/3d/bench/poster.webp`. Balanced floor speculars (`cyan` + `rose` trap bounce). Upper dark titanium rings blend slightly into the black backdrop. |
| `cleanroom-titanium` | 65,706 B | 32 mm · AgX High Contrast (`+0.20`) | `#0b1120` slate backdrop, `#f8fafc` key (1180 W), `#bae6fd` rim (1380 W), `#cbd5e1` fill (240 W), tight bloom `0.15 @ 1.35` | `0.1307 .. 0.8233` | Highest mechanical clarity on bevels, collars, and titanium rims. Lifted `#0b1120` navy-slate backdrop separates dark housings cleanly while staying dark-mode native. |
| `quarantine-crimson` | 55,216 B | 30 mm · AgX High Contrast (`+0.10`) | `#03050a` void, `0.008` volume, `#cbd5e1` key (480 W), `#fda4af` trap fill (95 W), `EM_Rose_Blocked` `8.4` + `Accent_Rose_Blocked` `150 W` | `0.1538 .. 0.8031` | Strongest threat-prosecution drama: rose reflection beneath `Quarantine_Trap` dominates the foreground while downstream emerald/cyan recede. Slightly too dark on upper structural rings for a primary hero poster, ideal as a "tampered" still. |
| `verified-emerald` | 62,528 B | 30 mm · AgX Medium High Contrast (`+0.16`) | `#040a0e` teal-obsidian, `#dbeafe` key (760 W), `#6ee7b7` rim (1220 W), `#a7f3d0` right fill (140 W), `EM_Emerald_Verified` `8.0` | `0.1538 .. 0.8031` | Calm, authoritative emerald sweep on the right half of the bench (`Gate_3A_Fuzz`, `Gate_3B_Stat`) while keeping the amber/rose deflection readable. Strong candidate for a "verified" state variant. |
| `volumetric-chamber` | 65,962 B | 28 mm · AgX Medium High Contrast (`+0.14`) | `#020408` void, `0.014` volume (`anisotropy 0.62`), `#e2e8f0` key (640 W), `#38bdf8` rim (1480 W), bloom `0.32 @ 1.08` | `0.1769 .. 0.7829` | **Best overall framing & depth:** 28 mm captures the full `Emitter_GitDiff` collimator ring on the left and `Gate_3B_Stat` + `Receipt_Seal` entry on the right, while subtle forward-scatter haze lifts the upper cavity so dark titanium silhouettes pop cleanly. |
| `editorial-monolith` | 63,998 B | 35 mm · AgX High Contrast (`+0.12`) | `#06080f` void, `#f5efe6` warm-neutral key (860 W), `#60a5fa` cool rim (1280 W), matte floor (`roughness 0.38`), bloom `0.16 @ 1.32` | `0.0961 .. 0.8536` | High-craft warm-vs-cool architectural contrast and soft matte floor, but 35 mm crops `Emitter_GitDiff` off the left edge and clips `Gate_3B_Stat` on the right (`g0.x = 0.0961` sits near the left DOM margin). |

---

## 3. CLI & Reproducibility Commands

`web/scripts/render_bench_sequence.py` now supports `--mood` and `--frames` while keeping the default 48-frame `obsidian-studio` sequence unchanged:

- Render all 6 hero stills at frame 24:
  ```powershell
  & "C:\Program Files\Blender Foundation\Blender 5.2\blender.exe" -b -P web/scripts/render_bench_sequence.py -- --mood all --frames 24 --out web/assets/3d/moods
  ```
- Render specific scroll frames for a single mood:
  ```powershell
  & "C:\Program Files\Blender Foundation\Blender 5.2\blender.exe" -b -P web/scripts/render_bench_sequence.py -- --mood volumetric-chamber --frames 0,12,24,36,47 --no-posters --out web/assets/3d/moods
  ```
- Verify all mood stills, bitstream dimensions (`1440x960`), byte budgets, SHA-256 distinctness, manifest parity, and documentation coverage:
  ```powershell
  python web/scripts/verify_moods.py
  ```

---

## 4. Art-Direction Recommendation

1. **Primary Hero / Sequence Direction — `volumetric-chamber` lighting & 28–30 mm framing (runner-up: `cleanroom-titanium`):**
   - Adopting `volumetric-chamber`'s `0.014` volumetric scatter + `1480 W` `#38bdf8` rim (optionally paired with `cleanroom-titanium`'s `#0b1120` lifted slate backdrop and tighter `0.22` bloom) solves the #1 visual weakness of `obsidian-studio`: dark titanium upper rings merging into pure black.
   - Its `28 mm` FOV keeps `Emitter_GitDiff` and `Gate_3B_Stat` comfortably uncropped while keeping interactive pins well inside `[0.17, 0.79]`.
2. **Mode-Specific Stills — `quarantine-crimson` & `verified-emerald`:**
   - Use `quarantine-crimson` lighting ratios for tampered/counterfeit callout stills and `verified-emerald` for verified-receipt states, without altering the mode-neutral 48-frame scroll sequence in `web/assets/3d/bench/`.
3. **Reject `editorial-monolith` `35 mm` focal length for the hero stage:**
   - Keep `editorial-monolith`'s warm-key / cool-rim contrast as a studio reference, but do not ship `35 mm` on the hero bench because it clips `Emitter_GitDiff` and pushes `g0` / `g3a` to the outer 10% edges.
