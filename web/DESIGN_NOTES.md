# Cordis Website Design Notes (`web/DESIGN_NOTES.md`)

Design research synthesized from the 7 founder-shared reference videos and verified against the Cordis (`cordis-verify` v0.3.0) codebase. Every principle below is grounded strictly in retrieved video metadata, descriptions, chapters, and English captions (`yt-dlp --write-info-json --write-auto-subs --write-subs`).

---

## Per-Video Design Research

### 1. `nhibi9TRgNc` — *AntiGravity + Spline = INSANE 3D Websites (NEW Skill)*
- **Channel:** Jack Roberts (`@Itssssss_Jack`) · Duration: `40:46`
- **Source of Info:** Retrieved via `yt-dlp` (`nhibi9TRgNc.info.json` + `nhibi9TRgNc.en.vtt` full transcript, chapters at `00:00`, `00:42`, `18:09`, `38:21`, `40:32`).
- **Key Principles Extracted:**
  - **Single Hero Focal Point ("One Main Character" rule, ~03:00):** *"If everything's trying to be the main character, nobody's the main character."* Anchor the top viewport around one clear focal narrative and centerpiece rather than competing banners.
  - **Typography Intentionality (~01:44, 21:00–24:50):** Avoid generic "conveyor-belt" font pairings; use crisp display weights with tight tracking paired against technical/monospace cues for hierarchy.
  - **Contrast & Copy Discipline (~29:38–30:05):** Cut verbose marketing fluff down to direct phrases and verify form/label contrast on dark backgrounds (catching unreadable muted labels and enforcing crisp high-contrast whites).
  - **UI Component "Sniping" (~30:15–32:55):** Replace flat static blocks with high-signal interactive components (tabbed stack/dashboard selectors, glassmorphic trust/proof bars, interactive state switchers).
  - **Conversion Engine (~17:45, 33:25–38:20):** *"A website that doesn't actually serve a purpose is like having a Ferrari with no engine."* Pair product clarity with an explicit conversion path (waitlist / pilot intake form capturing name, work email, team context).
- **How Applied in `web/`:**
  - Restructured the hero into a cohesive split focal viewport (clear H1 + CTA + live interactive CLI/verdict preview card) with no competing clutter.
  - Upgraded muted/label contrast (`#94a3b8` / `#cbd5e1` on `#05080f`–`#101726`) and tightened copy across every card.
  - Added an interactive **Design Partner Waitlist & Pilot Intake** section (`#waitlist`) with client-side validation, structured brief generation, and one-click `mailto:` / copy handoff (honest zero-backend behavior).

### 2. `fkSx_6kovlQ` — *Is Gemini 4 Neon the New King of Blender?*
- **Channel:** Can It Code? (`@CanItCode`) · Duration: `6:15`
- **Source of Info:** Retrieved via `yt-dlp` (`fkSx_6kovlQ.info.json` + `fkSx_6kovlQ.en-US.vtt` full transcript + timestamped chapters).
- **Key Principles Extracted:**
  - **Methodology Transparency Over Vendor Tables (~00:54–01:45, 05:39):** *"The benchmark table says one thing, but in Blender it's a different story."* Show exact test conditions, constraints, and real-world evidence side-by-side instead of inflated summary tables.
  - **Surface Refinement & Interior Visibility (~01:49–04:45):** Differentiate quality through restrained palettes, crisp surface lighting, and exposing internal mechanical fidelity rather than opaque shells.
- **How Applied in `web/`:**
  - Built a dedicated **Verified Evidence & Upstream Catches** section highlighting exact real-world catches (`anthropics/anthropic-sdk-python#2053` and `567-labs/instructor#2878`) with before/after mutant kill counts (`5/6 -> 6/6` and `9/14 -> 14/14`), alongside the verified `372` repo test suite, `0` runtime dependencies, and explicit `SKIPPED` boundaries in the Honest Scope matrix.

### 3. `YLzsXvJsN2M` — *I Built a Playable 3D Website with Gemini 4 Neon in Google Antigravity*
- **Channel:** MiladiCode (`@miladi-code`) · Duration: `9:10`
- **Source of Info:** Retrieved via `yt-dlp` (`YLzsXvJsN2M.info.json` + `YLzsXvJsN2M.en-orig.vtt` full transcript + 6 chapters).
- **Key Principles Extracted:**
  - **Progressive Reveal & Directed Spotlight (~00:25–00:50, 04:53–05:10):** Open on a dark, calm canvas with a focused beam/spotlight that draws the eye to the core interactive subject before expanding outward.
  - **Exterior vs. Cockpit View Switching (~02:35–04:35, 05:38–05:45):** Let visitors switch between high-level overview and internal telemetry view.
  - **Atmospheric Depth & Luminous Edge Separators (~07:24–08:35):** Keep secondary elements subtly recessed until hovered/focused, and mark transitions with crisp hairline luminous borders and subtle card hover elevation.
- **How Applied in `web/`:**
  - Refined the hero radial spotlight + fine architectural grid mask so the centerpiece interactive preview sits in focused illumination.
  - Enhanced the Interactive Adversarial Prosecutor Simulator (`#simulator`) with a crisp dual-pane inspection layout (Left: PR Diff & standard green `pytest` illusion; Right: Gate 0–3A prosecution scorecard + `--suggest-test` / `SARIF 2.1.0` toggle) and smooth hairline border accents (`prefers-reduced-motion` compliant).

### 4. `WN-JK-hMAyg` — *Google Antigravity and Gemini 4: Creating an interactive MIDI mapped 3D world*
- **Channel:** Google for Developers (`@GoogleDevelopers`, speaker Tiago Aragona) · Duration: `1:08`
- **Source of Info:** Retrieved via `yt-dlp` (`WN-JK-hMAyg.info.json` + `WN-JK-hMAyg.en.vtt` full transcript).
- **Key Principles Extracted:**
  - **Modular Micro-Detail Assembly (~00:23–00:48):** *"Instead of generating the whole scene at once, I iterated on individual modular assets... with micro details to add realism."* Craft reusable, finely detailed UI primitives (status pills, diff hunks, gate telemetry bars, spec callouts) rather than monolithic blocks.
  - **Live Reactive Input Mapping (~00:16–00:55):** Map user controls directly to real-time visual state changes.
- **How Applied in `web/`:**
  - Re-engineered the interactive **Prosecutor Simulator**, **Integration Workbench**, **CI & `cordis.toml` Policy Builder**, **Pricing Billing Toggle**, and **Waitlist Brief Generator** so every slider, checkbox, and tab maps immediately and deterministically to live DOM output.

### 5. `DJMsXSr1jec` — *Build $10,000 AI 3D Websites in 10 Minutes (Google Anti-Gravity Full Tutorial)*
- **Channel:** Shreyas Raj (`@AIwithShreyasRaj`) · Duration: `10:17` (reviewed including `07:03` setup segment)
- **Source of Info:** Retrieved via `yt-dlp` (`DJMsXSr1jec.info.json` + `DJMsXSr1jec.en.vtt` full transcript + timestamped chapters).
- **Key Principles Extracted:**
  - **Horizontal Hero Framing & Exploded-View Layer Breakdown (~02:04–03:45):** Frame wide desktop heroes horizontally and present technical architecture like an Apple-style "exploded view"—decomposing internal layers cleanly with short, high-contrast callouts.
  - **Zero-Friction Command Sequence (`07:03–10:17`):** Keep onboarding concrete with an exact, copyable 3-step terminal workflow.
- **How Applied in `web/`:**
  - Designed a horizontal 2-column desktop hero (value prop + verified proof pills on left; interactive live verdict/CLI console on right) that scales cleanly across `1366px`, `1920px`, `2560px`, and `3840px` (4K).
  - Styled the **4-Gate Architecture (`#pipeline`)** as an exploded layer stack (Git Diff -> Gate 0 -> Gate 1 -> Gate 2 -> Gate 3A -> Verdict/SARIF) with concise engineering specs.

### 6. `pZDXtXy8DgQ` — *Gemini 4 Neon Website Factory is INSANE! (3D Websites)*
- **Channel:** Julian Goldie SEO (`@JulianGoldieSEO`) · Duration: `11:02`
- **Source of Info:** Retrieved via `yt-dlp` (`pZDXtXy8DgQ.info.json` + `pZDXtXy8DgQ.en-orig.vtt` full transcript + 19 chapters).
- **Key Principles Extracted:**
  - **Show the Service Running Instead of Explaining It (~05:32–06:00, 09:13–09:17):** Let B2B visitors watch the workflow execute live rather than reading abstract claims.
  - **Layered SaaS Architecture Reveal (~06:50–07:14):** Visualize a SaaS stack as distinct glowing layers from raw inputs at the base to actionable output at the top, snapping cleanly into the CTA.
  - **Strict Design-Rules Consistency & Mobile Verification (~09:32–10:00):** Enforce one coherent CSS token system (`styles.css`) and verify every layout at mobile and wide viewports.
  - **Honest Copy Mandate (~10:02–10:10):** *"Keep the copy honest. No made-up reviews, no made-up numbers... drop in your proof."*
- **How Applied in `web/`:**
  - Placed the live **Interactive Prosecutor Simulator** immediately after the hero and verified proof strip so CTOs/VPs see Cordis catch a counterfeit PR right away.
  - Maintained zero fabricated testimonials/logos/metrics, grounding every number in verified codebase artifacts (`372` tests, `0` runtime deps, `0` LLM tokens, `anthropic-sdk-python#2053`, `instructor#2878`).

### 7. `w1cqNtCbF8U` — *Gemini 4 Neon is INSANE at Building Websites (Full Tutorial)*
- **Channel:** Brendan Jowett (`@brendanautomation`) · Duration: `22:12`
- **Source of Info:** Retrieved via `yt-dlp` (`w1cqNtCbF8U.info.json` + `w1cqNtCbF8U.en-orig.vtt` full transcript + 9 chapters).
- **Key Principles Extracted:**
  - **Remove "Obvious AI Template" Tells (~00:12–00:21, 09:50–10:15, 14:40–18:16):** Avoid default generic layouts, disconnected navbars, repetitive flat cards, muddy off-brand backgrounds, and heavy neon-slop glows. Real SaaS sites integrate the top bar cleanly into the hero surface, establish clear section cadence, and balance whitespace.
  - **Editorial Surface Rhythm & Semantic Restraint (~05:02–05:30, 11:00–12:25):** Alternate dark slate surfaces subtly with hairline borders; reserve bright accents (cyan, emerald, rose) strictly for semantic meaning (execution, pass/verified, counterfeit/blocked).
  - **Interactive Calculators / Tools + Structured Conversion Flow (~10:10–10:28, 13:50–14:25):** Combine dark SaaS technical clarity with hands-on interactive tools (policy/CI generator), clean pricing tiers, structured FAQ, and an anchored bottom CTA.
- **How Applied in `web/`:**
  - Built a cohesive, disciplined dark slate system (`#05080f` canvas, `#0b101b` surface, `#111827` elevated) with a sticky translucent header integrated into the hero grid, crisp 1px hairlines, and strictly semantic color usage.
  - Added multi-breakpoint fluid scaling (`clamp()` + progressive container widths up to `1840px` at `3840px` 4K) so layouts never look cramped at `1366px` or stranded in a narrow column at `2560px`/`3840px`.
