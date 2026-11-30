"""Render the Six-Gate Optical Bench 48-frame scroll sequence, posters, moods, and gate pins.

Imports the optical bench scene from ``build_bench_glb.build_bench_scene``
(no geometry duplication) and renders:
  - 48 WebP frames (880x550, quality 80, RGB no-alpha): ``frame-000.webp`` .. ``frame-047.webp``
  - Hero poster at frame 24 (1440x960): ``poster.webp`` (q85) and ``poster.jpg`` (q82)
  - Normalized screen coordinates at frame 24: ``gates.json``
  - Optional art-direction mood hero stills (1440x960 WebP q85) via ``--mood`` and ``--frames``

Usage (Blender 5.2 headless):
  blender -b -P web/scripts/render_bench_sequence.py
  blender -b -P web/scripts/render_bench_sequence.py -- --out web/assets/3d/bench --frame-start 0 --frame-end 47
  blender -b -P web/scripts/render_bench_sequence.py -- --mood all --frames 24 --out web/assets/3d/moods
"""

from __future__ import annotations

import argparse
from dataclasses import asdict, dataclass
import json
import math
import sys
from pathlib import Path

import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

import build_bench_glb as bench  # noqa: E402
import scene_builders as sb  # noqa: E402

WEB_DIR = SCRIPT_DIR.parent
DEFAULT_OUT_DIR = WEB_DIR / "assets" / "3d" / "bench"

TOTAL_FRAMES = 48
HERO_POSTER_FRAME = 24
FRAME_WIDTH = 880
FRAME_HEIGHT = 550
POSTER_WIDTH = 1440
POSTER_HEIGHT = 960

INTERACTIVE_GATES: dict[str, str] = {
    "g0": "Gate_0_Forge",
    "g1": "Gate_1_AST",
    "g2": "Gate_2_Mutation",
    "g3a": "Gate_3A_Fuzz",
}


@dataclass(frozen=True)
class MoodPreset:
    """Art-direction preset controlling world, lighting, material emissions, camera, and AgX grading."""

    name: str
    title: str
    description: str
    bg_hex: str
    bg_strength: float
    volume_density: float
    volume_anisotropy: float
    key_location: tuple[float, float, float]
    key_target: tuple[float, float, float]
    key_energy: float
    key_size: float
    key_size_y: float
    key_hex: str
    rim_location: tuple[float, float, float]
    rim_target: tuple[float, float, float]
    rim_energy: float
    rim_size: float
    rim_size_y: float
    rim_hex: str
    fill_location: tuple[float, float, float] | None
    fill_target: tuple[float, float, float]
    fill_energy: float
    fill_size: float
    fill_hex: str
    accent_amber_energy: float
    accent_cyan_energy: float
    accent_rose_energy: float
    accent_emerald_energy: float
    em_cyan_strength: float
    em_emerald_strength: float
    em_rose_strength: float
    em_amber_strength: float
    floor_hex: str
    floor_metallic: float
    floor_roughness: float
    floor_coat_weight: float
    agx_look: str
    exposure: float
    bloom_threshold: float
    bloom_strength: float
    bloom_size: float
    lens_mm: float


MOOD_PRESETS: dict[str, MoodPreset] = {
    "obsidian-studio": MoodPreset(
        name="obsidian-studio",
        title="Obsidian Studio (Baseline)",
        description="Deep obsidian studio void with neutral overhead key, cool cyan-slate rim, and balanced semantic station beacons.",
        bg_hex=sb.HEX_OBSIDIAN,
        bg_strength=0.95,
        volume_density=0.0,
        volume_anisotropy=0.55,
        key_location=(2.8, -7.8, 6.4),
        key_target=(0.3, 0.0, 0.2),
        key_energy=820.0,
        key_size=7.0,
        key_size_y=3.2,
        key_hex="#e2e8f0",
        rim_location=(-1.4, 7.2, 4.9),
        rim_target=(0.3, 0.0, 0.3),
        rim_energy=1150.0,
        rim_size=8.5,
        rim_size_y=2.8,
        rim_hex="#7dd3fc",
        fill_location=None,
        fill_target=(0.0, 0.0, 0.2),
        fill_energy=0.0,
        fill_size=4.0,
        fill_hex="#94a3b8",
        accent_amber_energy=45.0,
        accent_cyan_energy=55.0,
        accent_rose_energy=65.0,
        accent_emerald_energy=60.0,
        em_cyan_strength=4.8,
        em_emerald_strength=5.2,
        em_rose_strength=5.6,
        em_amber_strength=4.8,
        floor_hex="#020409",
        floor_metallic=0.08,
        floor_roughness=0.28,
        floor_coat_weight=0.14,
        agx_look="AgX - Medium High Contrast",
        exposure=0.14,
        bloom_threshold=1.25,
        bloom_strength=0.24,
        bloom_size=0.60,
        lens_mm=30.0,
    ),
    "cleanroom-titanium": MoodPreset(
        name="cleanroom-titanium",
        title="Cleanroom Titanium",
        description="Precision metrology-lab lighting: lifted slate ambient, bright overhead diffuser, crisp edge rim, and tight bloom so every chamfer reads clearly.",
        bg_hex="#0b1120",
        bg_strength=1.15,
        volume_density=0.0,
        volume_anisotropy=0.55,
        key_location=(1.8, -6.8, 7.2),
        key_target=(0.0, 0.0, 0.25),
        key_energy=1180.0,
        key_size=8.2,
        key_size_y=3.8,
        key_hex="#f8fafc",
        rim_location=(-2.0, 6.8, 5.2),
        rim_target=(0.2, 0.0, 0.35),
        rim_energy=1380.0,
        rim_size=9.2,
        rim_size_y=2.6,
        rim_hex="#bae6fd",
        fill_location=(-5.8, -5.2, 2.2),
        fill_target=(-1.5, 0.0, 0.2),
        fill_energy=240.0,
        fill_size=4.5,
        fill_hex="#cbd5e1",
        accent_amber_energy=40.0,
        accent_cyan_energy=52.0,
        accent_rose_energy=58.0,
        accent_emerald_energy=56.0,
        em_cyan_strength=4.4,
        em_emerald_strength=4.8,
        em_rose_strength=5.2,
        em_amber_strength=4.4,
        floor_hex="#040812",
        floor_metallic=0.16,
        floor_roughness=0.20,
        floor_coat_weight=0.22,
        agx_look="AgX - High Contrast",
        exposure=0.20,
        bloom_threshold=1.35,
        bloom_strength=0.15,
        bloom_size=0.52,
        lens_mm=32.0,
    ),
    "quarantine-crimson": MoodPreset(
        name="quarantine-crimson",
        title="Quarantine Crimson",
        description="Counterfeit-red prosecution chiaroscuro: restrained key light with boosted rose quarantine trap and amber incoming PR energy.",
        bg_hex="#03050a",
        bg_strength=0.75,
        volume_density=0.008,
        volume_anisotropy=0.60,
        key_location=(3.4, -8.2, 5.8),
        key_target=(-0.6, -0.3, 0.1),
        key_energy=480.0,
        key_size=6.2,
        key_size_y=2.8,
        key_hex="#cbd5e1",
        rim_location=(-2.2, 7.0, 4.4),
        rim_target=(-0.3, 0.0, 0.25),
        rim_energy=860.0,
        rim_size=8.0,
        rim_size_y=2.4,
        rim_hex="#94a3b8",
        fill_location=(-1.0, -4.6, 1.4),
        fill_target=(-0.85, -1.7, -0.6),
        fill_energy=95.0,
        fill_size=2.4,
        fill_hex="#fda4af",
        accent_amber_energy=72.0,
        accent_cyan_energy=34.0,
        accent_rose_energy=150.0,
        accent_emerald_energy=24.0,
        em_cyan_strength=3.2,
        em_emerald_strength=2.6,
        em_rose_strength=8.4,
        em_amber_strength=6.6,
        floor_hex="#020307",
        floor_metallic=0.10,
        floor_roughness=0.24,
        floor_coat_weight=0.18,
        agx_look="AgX - High Contrast",
        exposure=0.10,
        bloom_threshold=1.12,
        bloom_strength=0.28,
        bloom_size=0.64,
        lens_mm=30.0,
    ),
    "verified-emerald": MoodPreset(
        name="verified-emerald",
        title="Verified Emerald",
        description="Clean merge approval: cool slate key paired with emerald-mint rim light and radiant output seal diagnostics.",
        bg_hex="#040a0e",
        bg_strength=0.95,
        volume_density=0.0,
        volume_anisotropy=0.55,
        key_location=(2.4, -7.6, 6.2),
        key_target=(0.8, 0.0, 0.22),
        key_energy=760.0,
        key_size=7.2,
        key_size_y=3.2,
        key_hex="#dbeafe",
        rim_location=(0.6, 7.2, 4.8),
        rim_target=(1.2, 0.0, 0.30),
        rim_energy=1220.0,
        rim_size=8.6,
        rim_size_y=2.8,
        rim_hex="#6ee7b7",
        fill_location=(5.4, -4.8, 2.0),
        fill_target=(4.8, 0.0, 0.3),
        fill_energy=140.0,
        fill_size=3.2,
        fill_hex="#a7f3d0",
        accent_amber_energy=38.0,
        accent_cyan_energy=68.0,
        accent_rose_energy=22.0,
        accent_emerald_energy=135.0,
        em_cyan_strength=5.8,
        em_emerald_strength=8.0,
        em_rose_strength=2.2,
        em_amber_strength=4.0,
        floor_hex="#03080d",
        floor_metallic=0.10,
        floor_roughness=0.24,
        floor_coat_weight=0.18,
        agx_look="AgX - Medium High Contrast",
        exposure=0.16,
        bloom_threshold=1.18,
        bloom_strength=0.24,
        bloom_size=0.58,
        lens_mm=30.0,
    ),
    "volumetric-chamber": MoodPreset(
        name="volumetric-chamber",
        title="Volumetric Chamber",
        description="Dark optical-lab cavity with subtle forward-scattering haze, high-energy cyan backlight, and luminous coherent beam bloom.",
        bg_hex="#020408",
        bg_strength=0.82,
        volume_density=0.014,
        volume_anisotropy=0.62,
        key_location=(2.2, -7.4, 6.0),
        key_target=(0.0, 0.0, 0.22),
        key_energy=640.0,
        key_size=6.5,
        key_size_y=2.8,
        key_hex="#e2e8f0",
        rim_location=(-0.8, 6.8, 4.6),
        rim_target=(0.2, 0.0, 0.28),
        rim_energy=1480.0,
        rim_size=8.8,
        rim_size_y=2.4,
        rim_hex="#38bdf8",
        fill_location=None,
        fill_target=(0.0, 0.0, 0.2),
        fill_energy=0.0,
        fill_size=4.0,
        fill_hex="#38bdf8",
        accent_amber_energy=65.0,
        accent_cyan_energy=82.0,
        accent_rose_energy=85.0,
        accent_emerald_energy=82.0,
        em_cyan_strength=6.4,
        em_emerald_strength=6.8,
        em_rose_strength=7.2,
        em_amber_strength=6.2,
        floor_hex="#010307",
        floor_metallic=0.12,
        floor_roughness=0.22,
        floor_coat_weight=0.20,
        agx_look="AgX - Medium High Contrast",
        exposure=0.14,
        bloom_threshold=1.08,
        bloom_strength=0.32,
        bloom_size=0.66,
        lens_mm=28.0,
    ),
    "editorial-monolith": MoodPreset(
        name="editorial-monolith",
        title="Editorial Monolith",
        description="Architectural warm-neutral key vs steel-blue rim over a matte obsidian deck, tighter 35mm compression, and restrained bloom.",
        bg_hex="#06080f",
        bg_strength=0.88,
        volume_density=0.0,
        volume_anisotropy=0.55,
        key_location=(4.2, -7.2, 5.6),
        key_target=(-0.2, 0.0, 0.22),
        key_energy=860.0,
        key_size=6.0,
        key_size_y=3.4,
        key_hex="#f5efe6",
        rim_location=(-3.2, 7.0, 4.6),
        rim_target=(0.2, 0.0, 0.30),
        rim_energy=1280.0,
        rim_size=8.4,
        rim_size_y=2.5,
        rim_hex="#60a5fa",
        fill_location=None,
        fill_target=(0.0, 0.0, 0.2),
        fill_energy=0.0,
        fill_size=4.0,
        fill_hex="#94a3b8",
        accent_amber_energy=46.0,
        accent_cyan_energy=50.0,
        accent_rose_energy=62.0,
        accent_emerald_energy=54.0,
        em_cyan_strength=4.6,
        em_emerald_strength=5.0,
        em_rose_strength=5.4,
        em_amber_strength=4.8,
        floor_hex="#020306",
        floor_metallic=0.04,
        floor_roughness=0.38,
        floor_coat_weight=0.06,
        agx_look="AgX - High Contrast",
        exposure=0.12,
        bloom_threshold=1.32,
        bloom_strength=0.16,
        bloom_size=0.50,
        lens_mm=35.0,
    ),
}

MOOD_ALIASES: dict[str, str] = {
    "default": "obsidian-studio",
}


def resolve_mood_names(mood_arg: str) -> list[str]:
    """Resolve ``--mood`` argument into a non-empty ordered list of preset keys."""
    raw = mood_arg.strip().lower()
    if raw == "all":
        return list(MOOD_PRESETS.keys())
    resolved: list[str] = []
    for token in raw.split(","):
        key = token.strip()
        if not key:
            continue
        key = MOOD_ALIASES.get(key, key)
        if key not in MOOD_PRESETS:
            valid = ", ".join(list(MOOD_PRESETS.keys()) + ["all", "default"])
            raise ValueError(f"Unknown mood {token!r}; expected one of: {valid}")
        if key not in resolved:
            resolved.append(key)
    if not resolved:
        raise ValueError("--mood cannot be empty")
    return resolved


def parse_frames_arg(frames_arg: str | None, frame_start: int, frame_end: int) -> list[int]:
    """Parse ``--frames`` (e.g. ``'24'`` or ``'0,12,24,47'`` or ``'0-3,24'``) into sorted frame indices."""
    if frames_arg is None or not frames_arg.strip():
        if frame_start < 0 or frame_end >= TOTAL_FRAMES or frame_start > frame_end:
            raise ValueError(
                f"Invalid frame range {frame_start}..{frame_end} (expected within 0..{TOTAL_FRAMES - 1})"
            )
        return list(range(frame_start, frame_end + 1))

    indices: set[int] = set()
    for part in frames_arg.split(","):
        token = part.strip()
        if not token:
            continue
        if "-" in token:
            bounds = token.split("-", 1)
            try:
                lo, hi = int(bounds[0]), int(bounds[1])
            except ValueError as exc:
                raise ValueError(f"Invalid frame range token {token!r}") from exc
            if lo < 0 or hi >= TOTAL_FRAMES or lo > hi:
                raise ValueError(f"Frame range {token!r} out of bounds 0..{TOTAL_FRAMES - 1}")
            indices.update(range(lo, hi + 1))
        else:
            try:
                idx = int(token)
            except ValueError as exc:
                raise ValueError(f"Invalid frame index {token!r}") from exc
            if idx < 0 or idx >= TOTAL_FRAMES:
                raise ValueError(f"Frame index {idx} out of bounds 0..{TOTAL_FRAMES - 1}")
            indices.add(idx)

    if not indices:
        raise ValueError("--frames produced an empty frame list")
    return sorted(indices)


def _configure_materials_for_render(mood: MoodPreset) -> None:
    """Tune bench material shaders for the active studio mood."""
    emission_boosts = {
        "EM_Cyan_Exec": mood.em_cyan_strength,
        "EM_Emerald_Verified": mood.em_emerald_strength,
        "EM_Rose_Blocked": mood.em_rose_strength,
        "EM_Amber_Warn": mood.em_amber_strength,
    }
    for mat_name, strength in emission_boosts.items():
        mat = bpy.data.materials.get(mat_name)
        if mat and mat.node_tree:
            bsdf = mat.node_tree.nodes.get("Principled BSDF")
            if bsdf:
                bsdf.inputs["Emission Strength"].default_value = strength

    floor_mat = bpy.data.materials.get("StudioFloor")
    if floor_mat and floor_mat.node_tree:
        bsdf = floor_mat.node_tree.nodes.get("Principled BSDF")
        if bsdf:
            bsdf.inputs["Base Color"].default_value = sb.hex_to_linear_rgba(mood.floor_hex)
            bsdf.inputs["Metallic"].default_value = mood.floor_metallic
            bsdf.inputs["Roughness"].default_value = mood.floor_roughness
            if "Coat Weight" in bsdf.inputs:
                bsdf.inputs["Coat Weight"].default_value = mood.floor_coat_weight
                bsdf.inputs["Coat Roughness"].default_value = 0.22


def _setup_lighting(scene: bpy.types.Scene, mood: MoodPreset) -> None:
    """Set up world backdrop, key/rim/optional fill lights, and semantic station accents."""
    sb.setup_world(
        scene,
        bg_hex=mood.bg_hex,
        bg_strength=mood.bg_strength,
        volume_density=mood.volume_density,
        volume_anisotropy=mood.volume_anisotropy,
    )

    sb.add_area_light(
        "Bench_KeyLight",
        location=mood.key_location,
        target=mood.key_target,
        energy=mood.key_energy,
        size=mood.key_size,
        size_y=mood.key_size_y,
        hex_color=mood.key_hex,
    )

    sb.add_area_light(
        "Bench_RimLight",
        location=mood.rim_location,
        target=mood.rim_target,
        energy=mood.rim_energy,
        size=mood.rim_size,
        size_y=mood.rim_size_y,
        hex_color=mood.rim_hex,
    )

    if mood.fill_location is not None and mood.fill_energy > 0.0:
        sb.add_area_light(
            "Bench_FillLight",
            location=mood.fill_location,
            target=mood.fill_target,
            energy=mood.fill_energy,
            size=mood.fill_size,
            size_y=mood.fill_size * 0.65,
            hex_color=mood.fill_hex,
        )

    # Emissive station accents (amber=incoming PR, cyan=executing, rose=blocked, emerald=verified)
    sb.add_point_light(
        "Accent_Amber_PR",
        (-5.2, -0.85, 0.65),
        energy=mood.accent_amber_energy,
        hex_color=sb.HEX_AMBER,
        radius=0.35,
    )
    sb.add_point_light(
        "Accent_Cyan_Exec",
        (-0.4, -0.95, 0.70),
        energy=mood.accent_cyan_energy,
        hex_color=sb.HEX_CYAN,
        radius=0.40,
    )
    sb.add_point_light(
        "Accent_Rose_Blocked",
        (-0.85, -1.70, -0.50),
        energy=mood.accent_rose_energy,
        hex_color=sb.HEX_ROSE,
        radius=0.30,
    )
    sb.add_point_light(
        "Accent_Emerald_Verified",
        (4.85, -0.95, 0.70),
        energy=mood.accent_emerald_energy,
        hex_color=sb.HEX_EMERALD,
        radius=0.40,
    )


def _setup_compositor(scene: bpy.types.Scene, mood: MoodPreset) -> None:
    """Configure AgX color management and subtle optical bloom."""
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = mood.agx_look
    scene.view_settings.exposure = mood.exposure

    comp = bpy.data.node_groups.new("CordisBenchCompositor", "CompositorNodeTree")
    scene.compositing_node_group = comp
    comp.interface.new_socket(name="Image", in_out="OUTPUT", socket_type="NodeSocketColor")

    rl = comp.nodes.new("CompositorNodeRLayers")
    rl.location = (-300, 0)

    glare = comp.nodes.new("CompositorNodeGlare")
    glare.location = (0, 0)
    glare.inputs["Type"].default_value = "Bloom"
    glare.inputs["Quality"].default_value = "High"
    glare.inputs["Threshold"].default_value = mood.bloom_threshold
    glare.inputs["Smoothness"].default_value = 0.35
    glare.inputs["Strength"].default_value = mood.bloom_strength
    glare.inputs["Size"].default_value = mood.bloom_size

    out = comp.nodes.new("NodeGroupOutput")
    out.location = (300, 0)

    comp.links.new(rl.outputs["Image"], glare.inputs["Image"])
    comp.links.new(glare.outputs["Image"], out.inputs["Image"])


def _camera_pose_for_frame(frame: int, total_frames: int = TOTAL_FRAMES) -> tuple[Vector, Vector]:
    """Deterministic single continuous path along the rail with a gentle 15-degree orbit.

    - Slow dolly along X from Emitter_GitDiff (-5.40) toward Receipt_Seal (+6.65).
    - Gentle 15-degree azimuth orbit (-17.5 deg -> -2.5 deg) around the bench.
    - At frame 24, centers near x=-0.25 so all 4 interactive gates (g0..g3a) are cleanly framed.
    """
    t = max(0.0, min(1.0, frame / float(total_frames - 1)))
    t_hero = HERO_POSTER_FRAME / float(total_frames - 1)

    # Piecewise-smooth linear-in-t interpolation passing exactly through x=-0.25 at frame 24
    # while travelling continuously from x=-3.60 (frame 0) to x=+3.10 (frame 47).
    x_start = -3.60
    x_mid = -0.25
    x_end = 3.10
    if t <= t_hero:
        u = t / t_hero
        target_x = x_start + (x_mid - x_start) * u
    else:
        u = (t - t_hero) / (1.0 - t_hero)
        target_x = x_mid + (x_end - x_mid) * u

    target = Vector((target_x, 0.0, 0.22))

    # Gentle 15-degree orbit around the bench (-17.5 deg to -2.5 deg)
    azimuth = math.radians(-17.5 + 15.0 * t)
    # Slightly closer at ends to showcase Emitter/Seal, wider at mid-bench so g0..g3a all fit
    distance = 8.45 - 0.55 * abs(2.0 * (t - 0.5))
    cam_z = 1.72 - 0.16 * t

    cam_loc = Vector((
        target.x + distance * math.sin(azimuth),
        target.y - distance * math.cos(azimuth),
        cam_z,
    ))
    return cam_loc, target


def _create_camera(scene: bpy.types.Scene, lens_mm: float = 30.0) -> bpy.types.Object:
    """Create the bench camera (full-frame horizontal FOV)."""
    cam_data = bpy.data.cameras.new("BenchCamera")
    cam_data.lens = lens_mm
    cam_data.sensor_width = 36.0
    cam_data.sensor_fit = "HORIZONTAL"
    cam_data.clip_start = 0.05
    cam_data.clip_end = 100.0

    cam_obj = bpy.data.objects.new("BenchCamera", cam_data)
    bpy.context.collection.objects.link(cam_obj)
    scene.camera = cam_obj
    return cam_obj


def _aim_camera(cam_obj: bpy.types.Object, frame: int) -> None:
    """Position and aim camera deterministically for ``frame``."""
    loc, target = _camera_pose_for_frame(frame)
    cam_obj.location = loc
    direction = target - loc
    cam_obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    bpy.context.view_layer.update()


def _available_eevee_engine() -> str | None:
    enum_items = bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items
    for candidate in ("BLENDER_EEVEE_NEXT", "BLENDER_EEVEE"):
        if candidate in enum_items:
            return candidate
    return None


def _configure_eevee(scene: bpy.types.Scene, engine_id: str, volume_enabled: bool = False) -> None:
    scene.render.engine = engine_id
    eevee = scene.eevee
    eevee.taa_render_samples = 32
    eevee.use_raytracing = True
    eevee.use_shadows = True
    eevee.use_volumetric_shadows = False
    eevee.gi_diffuse_bounces = 1
    if volume_enabled:
        eevee.volumetric_samples = 32
        eevee.volumetric_tile_size = "4"


def _configure_cycles_cpu(scene: bpy.types.Scene) -> None:
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = 48
    scene.cycles.use_denoising = True


def _set_output_format(
    scene: bpy.types.Scene,
    width: int,
    height: int,
    file_format: str,
    quality: int,
) -> None:
    scene.render.resolution_x = width
    scene.render.resolution_y = height
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = file_format
    scene.render.image_settings.color_mode = "RGB"
    scene.render.image_settings.quality = quality


def _render_still(scene: bpy.types.Scene, filepath: Path) -> int:
    resolved = filepath.resolve()
    resolved.parent.mkdir(parents=True, exist_ok=True)
    scene.render.filepath = str(resolved)
    bpy.ops.render.render(write_still=True)
    if not resolved.exists():
        raise RuntimeError(f"Expected rendered file missing: {resolved}")
    size = resolved.stat().st_size
    if size <= 0:
        raise RuntimeError(f"Rendered file is empty: {resolved}")
    return size


def _select_and_probe_backend(
    scene: bpy.types.Scene,
    cam_obj: bpy.types.Object,
    backend_pref: str,
    probe_frame: int,
    probe_path: Path,
    width: int,
    height: int,
    file_format: str,
    quality: int,
    volume_enabled: bool = False,
) -> str:
    """Configure EEVEE (preferred) or Cycles CPU fallback by rendering the first output frame."""
    eevee_id = _available_eevee_engine()
    if backend_pref in ("auto", "eevee") and eevee_id is not None:
        try:
            _configure_eevee(scene, eevee_id, volume_enabled=volume_enabled)
            _set_output_format(scene, width, height, file_format, quality)
            _aim_camera(cam_obj, probe_frame)
            _render_still(scene, probe_path)
            return eevee_id
        except Exception as exc:  # noqa: BLE001 - intentional fallback to Cycles CPU
            if backend_pref == "eevee":
                raise
            print(f"[render_bench_sequence] EEVEE failed ({exc}); falling back to CYCLES CPU", file=sys.stderr)

    _configure_cycles_cpu(scene)
    _set_output_format(scene, width, height, file_format, quality)
    _aim_camera(cam_obj, probe_frame)
    _render_still(scene, probe_path)
    return "CYCLES_CPU"


def _compute_gates_projection(
    scene: bpy.types.Scene,
    cam_obj: bpy.types.Object,
    frame: int = HERO_POSTER_FRAME,
) -> dict[str, dict[str, float]]:
    """Compute normalized DOM screen positions (0..1, top-left origin) at ``frame``."""
    scene.render.resolution_x = FRAME_WIDTH
    scene.render.resolution_y = FRAME_HEIGHT
    scene.render.resolution_percentage = 100
    _aim_camera(cam_obj, frame)

    gates: dict[str, dict[str, float]] = {}
    for gate_key, obj_name in INTERACTIVE_GATES.items():
        obj = bpy.data.objects.get(obj_name)
        if obj is None:
            raise RuntimeError(f"Missing expected station object {obj_name!r}")
        co_ndc = world_to_camera_view(scene, cam_obj, obj.matrix_world.translation)
        if co_ndc.z <= 0.0:
            raise RuntimeError(f"Station {obj_name!r} is behind camera at frame {frame}")
        x_norm = float(co_ndc.x)
        # Convert Blender bottom-left Y (0=bottom, 1=top) to DOM top-left Y (0=top, 1=bottom)
        y_norm = float(1.0 - co_ndc.y)
        if not (0.0 <= x_norm <= 1.0 and 0.0 <= y_norm <= 1.0):
            raise RuntimeError(
                f"Station {obj_name!r} out of frame at frame {frame}: x={x_norm:.4f}, y={y_norm:.4f}"
            )
        gates[gate_key] = {
            "x": round(x_norm, 4),
            "y": round(y_norm, 4),
        }
    return gates


def _build_mood_scene(mood: MoodPreset) -> tuple[bpy.types.Scene, bpy.types.Object]:
    """Build fresh bench scene and apply ``mood`` materials, lights, compositor, and camera."""
    bench.build_bench_scene(lod=0)
    scene = bpy.context.scene
    _configure_materials_for_render(mood)
    _setup_lighting(scene, mood)
    _setup_compositor(scene, mood)
    cam_obj = _create_camera(scene, lens_mm=mood.lens_mm)
    return scene, cam_obj


def render_mood_stills(
    out_dir: Path,
    mood_names: list[str],
    frames: list[int],
    backend_pref: str = "auto",
) -> dict[str, object]:
    """Render 1440x960 hero mood stills + ``manifest.json`` into ``out_dir``."""
    out_dir = out_dir.resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    rendered_stills: list[dict[str, object]] = []
    multi_frame = len(frames) > 1

    for mood_name in mood_names:
        mood = MOOD_PRESETS[mood_name]
        scene, cam_obj = _build_mood_scene(mood)
        gates_by_frame = {
            str(f): _compute_gates_projection(scene, cam_obj, frame=f)
            for f in frames
        }

        actual_backend = ""
        for idx, frame in enumerate(frames):
            filename = f"{mood.name}-f{frame:03d}.webp" if multi_frame else f"{mood.name}.webp"
            filepath = out_dir / filename
            if idx == 0:
                actual_backend = _select_and_probe_backend(
                    scene=scene,
                    cam_obj=cam_obj,
                    backend_pref=backend_pref,
                    probe_frame=frame,
                    probe_path=filepath,
                    width=POSTER_WIDTH,
                    height=POSTER_HEIGHT,
                    file_format="WEBP",
                    quality=85,
                    volume_enabled=mood.volume_density > 0.0,
                )
                size = filepath.stat().st_size
            else:
                _set_output_format(scene, POSTER_WIDTH, POSTER_HEIGHT, "WEBP", 85)
                _aim_camera(cam_obj, frame)
                size = _render_still(scene, filepath)

            rendered_stills.append(
                {
                    "mood": mood.name,
                    "title": mood.title,
                    "description": mood.description,
                    "frame": frame,
                    "file": filename,
                    "width": POSTER_WIDTH,
                    "height": POSTER_HEIGHT,
                    "format": "WEBP",
                    "quality": 85,
                    "bytes": size,
                    "backend": actual_backend,
                    "gates": gates_by_frame[str(frame)],
                    "params": asdict(mood),
                }
            )

    manifest: dict[str, object] = {
        "schema_version": 1,
        "resolution": {"width": POSTER_WIDTH, "height": POSTER_HEIGHT},
        "frames": frames,
        "mood_count": len(mood_names),
        "still_count": len(rendered_stills),
        "total_bytes": sum(int(item["bytes"]) for item in rendered_stills),
        "stills": rendered_stills,
    }
    manifest_path = out_dir / "manifest.json"
    manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    return manifest


def render_sequence(
    out_dir: Path,
    frame_start: int = 0,
    frame_end: int = TOTAL_FRAMES - 1,
    backend_pref: str = "auto",
    mood_name: str = "obsidian-studio",
    frames_override: list[int] | None = None,
    render_posters: bool = True,
) -> dict[str, object]:
    """Build bench scene once, render frames (+ optional posters & gates.json), return summary."""
    out_dir = out_dir.resolve()
    frames = frames_override if frames_override is not None else parse_frames_arg(None, frame_start, frame_end)
    mood = MOOD_PRESETS[MOOD_ALIASES.get(mood_name, mood_name)]

    scene, cam_obj = _build_mood_scene(mood)

    # Export deterministic gates.json at frame 24
    gates = _compute_gates_projection(scene, cam_obj, frame=HERO_POSTER_FRAME)
    out_dir.mkdir(parents=True, exist_ok=True)
    gates_path = out_dir / "gates.json"
    gates_path.write_text(json.dumps(gates, indent=2) + "\n", encoding="utf-8")

    # Select rendering backend on the first requested frame
    first_frame = frames[0]
    first_path = out_dir / f"frame-{first_frame:03d}.webp"
    actual_backend = _select_and_probe_backend(
        scene=scene,
        cam_obj=cam_obj,
        backend_pref=backend_pref,
        probe_frame=first_frame,
        probe_path=first_path,
        width=FRAME_WIDTH,
        height=FRAME_HEIGHT,
        file_format="WEBP",
        quality=80,
        volume_enabled=mood.volume_density > 0.0,
    )

    # Render remaining frames in sequence
    _set_output_format(scene, FRAME_WIDTH, FRAME_HEIGHT, "WEBP", 80)
    frame_sizes: list[int] = []
    for frame in frames:
        frame_path = out_dir / f"frame-{frame:03d}.webp"
        if frame == first_frame and frame_path.exists():
            frame_sizes.append(frame_path.stat().st_size)
            continue
        _aim_camera(cam_obj, frame)
        size = _render_still(scene, frame_path)
        frame_sizes.append(size)

    poster_webp_bytes = 0
    poster_jpg_bytes = 0
    if render_posters:
        _aim_camera(cam_obj, HERO_POSTER_FRAME)
        _set_output_format(scene, POSTER_WIDTH, POSTER_HEIGHT, "WEBP", 85)
        poster_webp_bytes = _render_still(scene, out_dir / "poster.webp")

        _set_output_format(scene, POSTER_WIDTH, POSTER_HEIGHT, "JPEG", 82)
        poster_jpg_bytes = _render_still(scene, out_dir / "poster.jpg")

    total_bytes = sum(frame_sizes)
    frame_count = len(frame_sizes)
    summary: dict[str, object] = {
        "mood": mood.name,
        "backend": actual_backend,
        "frames": frames,
        "frame_count": frame_count,
        "total_bytes": total_bytes,
        "avg_bytes": round(total_bytes / frame_count, 2) if frame_count else 0,
        "max_frame_bytes": max(frame_sizes) if frame_sizes else 0,
        "poster_webp_bytes": poster_webp_bytes,
        "poster_jpg_bytes": poster_jpg_bytes,
        "gates": gates,
    }
    return summary


def _parse_args(argv: list[str]) -> argparse.Namespace:
    cli_args = argv[argv.index("--") + 1 :] if "--" in argv else []
    parser = argparse.ArgumentParser(description="Render Cordis Six-Gate Optical Bench frame sequence or mood stills.")
    parser.add_argument("--out", type=Path, default=DEFAULT_OUT_DIR, help="Output directory")
    parser.add_argument("--frame-start", type=int, default=0, help="Start frame index (0..47)")
    parser.add_argument("--frame-end", type=int, default=TOTAL_FRAMES - 1, help="End frame index (0..47)")
    parser.add_argument(
        "--frames",
        type=str,
        default=None,
        help="Comma-separated frame indices or ranges (e.g. '24' or '0,12,24,47')",
    )
    parser.add_argument(
        "--mood",
        type=str,
        default="obsidian-studio",
        help="Art-direction mood preset name, comma-separated list, or 'all'",
    )
    parser.add_argument(
        "--still",
        action="store_true",
        help="Render 1440x960 hero mood still(s) + manifest.json (implied when --mood all or multiple moods)",
    )
    parser.add_argument(
        "--no-posters",
        action="store_true",
        help="Skip rendering poster.webp / poster.jpg in sequence mode",
    )
    parser.add_argument(
        "--backend",
        choices=["auto", "eevee", "cycles"],
        default="auto",
        help="Render backend preference",
    )
    return parser.parse_args(cli_args)


def main() -> int:
    args = _parse_args(sys.argv)
    mood_names = resolve_mood_names(args.mood)
    still_mode = args.still or args.mood.strip().lower() == "all" or len(mood_names) > 1

    if still_mode:
        frames = (
            parse_frames_arg(args.frames, HERO_POSTER_FRAME, HERO_POSTER_FRAME)
            if args.frames is not None
            else [HERO_POSTER_FRAME]
        )
        summary = render_mood_stills(
            out_dir=args.out,
            mood_names=mood_names,
            frames=frames,
            backend_pref=args.backend,
        )
    else:
        frames = (
            parse_frames_arg(args.frames, args.frame_start, args.frame_end)
            if args.frames is not None
            else None
        )
        summary = render_sequence(
            out_dir=args.out,
            frame_start=args.frame_start,
            frame_end=args.frame_end,
            backend_pref=args.backend,
            mood_name=mood_names[0],
            frames_override=frames,
            render_posters=not args.no_posters,
        )

    print(json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
