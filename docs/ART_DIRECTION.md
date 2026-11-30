# Cordis — Art Direction v3: "The Case File"

Decision record for replacing the dark-neon identity. Supersedes `docs/DESIGN_BRIEF.md` §2 D6 and any
`styles.css` token block before commit `c8bc9c2`.

## Why (evidence)
The 6 Blender "mood" variants produced for evaluation are **recolors of the same neon scene** — glowing
tori, laser beams, dark void, cyan/rose rim light. Lighting alone cannot fix that: the *scene and the
page* share the same fingerprint that critics name as AI-generated:

1. dark navy/charcoal canvas with a cyan accent,
2. Inter-class grotesk at one weight doing every job,
3. pill chips, glowing status dots, soft card shadows,
4. a 4-stat strip and uniform rounded cards,
5. a sci-fi 3D object that illustrates nothing a user can act on.

## The direction
**Cordis is a prosecutor. So the site is a case file.**

| Layer | Decision |
|---|---|
| Canvas | Warm paper `#f4f1ea`, sheet `#fffdf8`, ink `#14120f` |
| Signal | One red `#b4231f` (blocked / stamp), one green `#1f6b4e` (verified), amber `#a86412` (skipped). **No cyan anywhere.** |
| Type | Display **Newsreader** (OFL serif, 400–700 variable, 58 KB latin) · text **IBM Plex Sans** (45 KB) · data **IBM Plex Mono** (15 KB). Retire Inter Tight + JetBrains Mono. |
| Rules | 1px hairlines `rgba(20,18,15,.14)`; no shadows as depth; no glow; radius ≤ 2px (paper doesn't have 16px corners) |
| Grammar | Numbered exhibits (`Exhibit 02`), margin notes in the left gutter, footnotes, ledger tables, stamped verdicts |
| Motion | Only two moves: a stamp pressing down once (140 ms, cubic-bezier(.2,.8,.2,1)) and a 1px rule drawing across (320 ms). Nothing floats. |
| Photo | The bench is photographed **on paper**: warm sweep background, hard key from 35°, visible contact shadow, brushed steel + glass + brass, one small state LED per station — no emissive rings, no bloom, no laser. |
| Dark | Dark blocks are allowed only as *plates* (a photo or a code well) inset in the paper page, never as the page canvas. |

## Type scale
```
display   clamp(2.6rem, 4.6vw, 4.2rem) / 1.02 / -0.02em   Newsreader 500
h2        clamp(1.9rem, 3vw, 2.6rem)   / 1.08 / -0.015em  Newsreader 500
h3        1.15rem / 1.3                                   Plex Sans 600
body      1.0625rem (17px) / 1.55                          Plex Sans 400, measure 64ch
small     0.8125rem (13px)                                 Plex Sans 400 muted
data      0.8125rem (13px) tabular                         Plex Mono 500
eyebrow   0.75rem (12px) 0.14em tracking uppercase         Plex Mono 500
```

## Blender recipe (bench, "paper sweep")
- Background: seamless warm paper plane `#efe9dc`, roughness 0.85, no texture maps.
- Key: area light 1.2 m from subject, 35° elevation, 12° azimuth, 4300 K, 220 W, softbox shape, visible
  contact shadow. Fill: 1.8 m opposite, 4600 K, 40 W. No rim light.
- Materials: brushed 6061 aluminium (metallic 1.0, roughness 0.38), black anodised (0.85, 0.55),
  polished brass (1.0, 0.22) for the verified path, borosilicate glass (transmission 0.92, IOR 1.47),
  matte white ceramic. Emission only inside a 6 mm state LED per station.
- Camera: 50 mm, f/4.0, 1.35 m height, 55° pitch, slight 6° roll; orthographic fallback if the rail
  foreshortens badly at 880×550.
- Post: none. No bloom, no vignette. Frame right to the paper edge so it can bleed into the page.

## What dies
`--cyan`, `#05080f`, `Inter Tight`, `JetBrains Mono`, pill radii, `box-shadow` glow, ambient orbs,
`transition: all`, the neon bench render, the dark card language, the 4-stat strip styling.
