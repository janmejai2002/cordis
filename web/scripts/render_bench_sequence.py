"""Render the Six-Gate Optical Bench 48-frame scroll sequence, posters, and gate pins.

Imports the optical bench scene from ``build_bench_glb.build_bench_scene``
(no geometry duplication) and renders:
  - 48 WebP frames (880x550, quality 80, RGB no-alpha): ``frame-000.webp`` .. ``frame-047.webp``
  - Hero poster at frame 24 (1440x960): ``poster.webp`` (q85) and ``poster.jpg`` (q82)
  - Normalized screen coordinates at frame 24: ``gates.json``

Usage (Blender 5.2 headless):
  blender -b -P web/scripts/render_bench_sequence.py
  blender -b -P web/scripts/render_bench_sequence.py -- --out web/assets/3d/bench --frame-start 0 --frame-end 47
"""

from __future__ import annotations

import argparse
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


def _configure_materials_for_render() -> None:
    """Tune bench material shaders for dark obsidian studio rendering."""
    emission_boosts = {
        "EM_Cyan_Exec": 4.8,
        "EM_Emerald_Verified": 5.2,
        "EM_Rose_Blocked": 5.6,
        "EM_Amber_Warn": 4.8,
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
            bsdf.inputs["Base Color"].default_value = sb.hex_to_linear_rgba("#020409")
            bsdf.inputs["Metallic"].default_value = 0.08
            bsdf.inputs["Roughness"].default_value = 0.28
            if "Coat Weight" in bsdf.inputs:
                bsdf.inputs["Coat Weight"].default_value = 0.14
                bsdf.inputs["Coat Roughness"].default_value = 0.22


def _setup_lighting(scene: bpy.types.Scene) -> None:
    """Set up dark obsidian world, one key, one rim, and semantic station accents."""
    sb.setup_world(
        scene,
        bg_hex=sb.HEX_OBSIDIAN,
        bg_strength=0.95,
        volume_density=0.0,
    )

    # One key light (soft overhead front-right studio box)
    sb.add_area_light(
        "Bench_KeyLight",
        location=(2.8, -7.8, 6.4),
        target=(0.3, 0.0, 0.2),
        energy=820.0,
        size=7.0,
        size_y=3.2,
        hex_color="#e2e8f0",
    )

    # One rim light (cool cyan-slate backlight carving out titanium edges)
    sb.add_area_light(
        "Bench_RimLight",
        location=(-1.4, 7.2, 4.9),
        target=(0.3, 0.0, 0.3),
        energy=1150.0,
        size=8.5,
        size_y=2.8,
        hex_color="#7dd3fc",
    )

    # Emissive station accents (amber=incoming PR, cyan=executing, rose=blocked, emerald=verified)
    sb.add_point_light("Accent_Amber_PR", (-5.2, -0.85, 0.65), energy=45.0, hex_color=sb.HEX_AMBER, radius=0.35)
    sb.add_point_light("Accent_Cyan_Exec", (-0.4, -0.95, 0.70), energy=55.0, hex_color=sb.HEX_CYAN, radius=0.40)
    sb.add_point_light("Accent_Rose_Blocked", (-0.85, -1.70, -0.50), energy=65.0, hex_color=sb.HEX_ROSE, radius=0.30)
    sb.add_point_light("Accent_Emerald_Verified", (4.85, -0.95, 0.70), energy=60.0, hex_color=sb.HEX_EMERALD, radius=0.40)


def _setup_compositor(scene: bpy.types.Scene) -> None:
    """Configure AgX color management and subtle optical bloom."""
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Medium High Contrast"
    scene.view_settings.exposure = 0.14

    comp = bpy.data.node_groups.new("CordisBenchCompositor", "CompositorNodeTree")
    scene.compositing_node_group = comp
    comp.interface.new_socket(name="Image", in_out="OUTPUT", socket_type="NodeSocketColor")

    rl = comp.nodes.new("CompositorNodeRLayers")
    rl.location = (-300, 0)

    glare = comp.nodes.new("CompositorNodeGlare")
    glare.location = (0, 0)
    glare.inputs["Type"].default_value = "Bloom"
    glare.inputs["Quality"].default_value = "High"
    glare.inputs["Threshold"].default_value = 1.25
    glare.inputs["Smoothness"].default_value = 0.35
    glare.inputs["Strength"].default_value = 0.24
    glare.inputs["Size"].default_value = 0.60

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


def _create_camera(scene: bpy.types.Scene) -> bpy.types.Object:
    """Create the bench camera (30mm full-frame horizontal FOV)."""
    cam_data = bpy.data.cameras.new("BenchCamera")
    cam_data.lens = 30.0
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


def _configure_eevee(scene: bpy.types.Scene, engine_id: str) -> None:
    scene.render.engine = engine_id
    eevee = scene.eevee
    eevee.taa_render_samples = 32
    eevee.use_raytracing = True
    eevee.use_shadows = True
    eevee.use_volumetric_shadows = False
    eevee.gi_diffuse_bounces = 1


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
    filepath.parent.mkdir(parents=True, exist_ok=True)
    scene.render.filepath = str(filepath)
    bpy.ops.render.render(write_still=True)
    if not filepath.exists():
        raise RuntimeError(f"Expected rendered file missing: {filepath}")
    size = filepath.stat().st_size
    if size <= 0:
        raise RuntimeError(f"Rendered file is empty: {filepath}")
    return size


def _compute_gates_projection(scene: bpy.types.Scene, cam_obj: bpy.types.Object) -> dict[str, dict[str, float]]:
    """Compute normalized DOM screen positions (0..1, top-left origin) at frame 24."""
    scene.render.resolution_x = FRAME_WIDTH
    scene.render.resolution_y = FRAME_HEIGHT
    scene.render.resolution_percentage = 100
    _aim_camera(cam_obj, HERO_POSTER_FRAME)

    gates: dict[str, dict[str, float]] = {}
    for gate_key, obj_name in INTERACTIVE_GATES.items():
        obj = bpy.data.objects.get(obj_name)
        if obj is None:
            raise RuntimeError(f"Missing expected station object {obj_name!r}")
        co_ndc = world_to_camera_view(scene, cam_obj, obj.matrix_world.translation)
        if co_ndc.z <= 0.0:
            raise RuntimeError(f"Station {obj_name!r} is behind camera at frame {HERO_POSTER_FRAME}")
        x_norm = float(co_ndc.x)
        # Convert Blender bottom-left Y (0=bottom, 1=top) to DOM top-left Y (0=top, 1=bottom)
        y_norm = float(1.0 - co_ndc.y)
        if not (0.0 <= x_norm <= 1.0 and 0.0 <= y_norm <= 1.0):
            raise RuntimeError(
                f"Station {obj_name!r} out of frame at frame {HERO_POSTER_FRAME}: x={x_norm:.4f}, y={y_norm:.4f}"
            )
        gates[gate_key] = {
            "x": round(x_norm, 4),
            "y": round(y_norm, 4),
        }
    return gates


def render_sequence(
    out_dir: Path,
    frame_start: int = 0,
    frame_end: int = TOTAL_FRAMES - 1,
    backend_pref: str = "auto",
) -> dict[str, object]:
    """Build bench scene once, render frames + posters + gates.json, return summary."""
    if frame_start < 0 or frame_end >= TOTAL_FRAMES or frame_start > frame_end:
        raise ValueError(f"Invalid frame range {frame_start}..{frame_end} (expected within 0..{TOTAL_FRAMES - 1})")

    bench.build_bench_scene(lod=0)
    scene = bpy.context.scene
    _configure_materials_for_render()
    _setup_lighting(scene)
    _setup_compositor(scene)
    cam_obj = _create_camera(scene)

    # Export deterministic gates.json at frame 24
    gates = _compute_gates_projection(scene, cam_obj)
    out_dir.mkdir(parents=True, exist_ok=True)
    gates_path = out_dir / "gates.json"
    gates_path.write_text(json.dumps(gates, indent=2) + "\n", encoding="utf-8")

    # Select rendering backend: try EEVEE first, fall back to Cycles CPU if GPU context fails
    actual_backend = ""
    eevee_id = _available_eevee_engine()
    if backend_pref in ("auto", "eevee") and eevee_id is not None:
        try:
            _configure_eevee(scene, eevee_id)
            _set_output_format(scene, FRAME_WIDTH, FRAME_HEIGHT, "WEBP", 80)
            _aim_camera(cam_obj, frame_start)
            probe_path = out_dir / f"frame-{frame_start:03d}.webp"
            _render_still(scene, probe_path)
            actual_backend = eevee_id
        except Exception as exc:  # noqa: BLE001 - intentional fallback to Cycles CPU
            if backend_pref == "eevee":
                raise
            print(f"[render_bench_sequence] EEVEE failed ({exc}); falling back to CYCLES CPU", file=sys.stderr)

    if not actual_backend:
        _configure_cycles_cpu(scene)
        _set_output_format(scene, FRAME_WIDTH, FRAME_HEIGHT, "WEBP", 80)
        _aim_camera(cam_obj, frame_start)
        _render_still(scene, out_dir / f"frame-{frame_start:03d}.webp")
        actual_backend = "CYCLES_CPU"

    # Render remaining frames in sequence
    _set_output_format(scene, FRAME_WIDTH, FRAME_HEIGHT, "WEBP", 80)
    frame_sizes: list[int] = []
    for frame in range(frame_start, frame_end + 1):
        frame_path = out_dir / f"frame-{frame:03d}.webp"
        if frame == frame_start and frame_path.exists():
            frame_sizes.append(frame_path.stat().st_size)
            continue
        _aim_camera(cam_obj, frame)
        size = _render_still(scene, frame_path)
        frame_sizes.append(size)

    # Render hero posters at frame 24 (1440x960)
    _aim_camera(cam_obj, HERO_POSTER_FRAME)
    _set_output_format(scene, POSTER_WIDTH, POSTER_HEIGHT, "WEBP", 85)
    poster_webp_bytes = _render_still(scene, out_dir / "poster.webp")

    _set_output_format(scene, POSTER_WIDTH, POSTER_HEIGHT, "JPEG", 82)
    poster_jpg_bytes = _render_still(scene, out_dir / "poster.jpg")

    total_bytes = sum(frame_sizes)
    frame_count = len(frame_sizes)
    summary: dict[str, object] = {
        "backend": actual_backend,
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
    parser = argparse.ArgumentParser(description="Render Cordis Six-Gate Optical Bench frame sequence.")
    parser.add_argument("--out", type=Path, default=DEFAULT_OUT_DIR, help="Output directory")
    parser.add_argument("--frame-start", type=int, default=0, help="Start frame index (0..47)")
    parser.add_argument("--frame-end", type=int, default=TOTAL_FRAMES - 1, help="End frame index (0..47)")
    parser.add_argument(
        "--backend",
        choices=["auto", "eevee", "cycles"],
        default="auto",
        help="Render backend preference",
    )
    return parser.parse_args(cli_args)


def main() -> int:
    args = _parse_args(sys.argv)
    summary = render_sequence(
        out_dir=args.out,
        frame_start=args.frame_start,
        frame_end=args.frame_end,
        backend_pref=args.backend,
    )
    print(json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
