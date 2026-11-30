"""Render the Six-Gate Optical Bench 48-frame scroll sequence, posters, stills, and gate pins.

Implements the "Case File" (v3) paper-sweep photography recipe from
``docs/ART_DIRECTION.md``:
  - Seamless warm paper sweep ``#efe9dc`` (roughness 0.85, no texture maps)
  - One 4300 K area key light (220 W, 1.2 m, 35 deg elevation, 12 deg azimuth)
    with soft contact shadow + one 4600 K opposite fill (40 W, 1.8 m)
  - Physical hardware materials: brushed 6061 aluminium, black anodised,
    polished brass (verified path only), borosilicate glass, matte white ceramic
  - Emission strictly limited to one 6 mm state LED per station (no emissive rings,
    no laser beams, no bloom, no volumetric haze, no rim light)
  - 55 mm f/8.0 camera at 1.35 m height, 55 deg pitch, 6 deg roll

Outputs:
  - 48 WebP frames (1280x800, quality 80, RGB no-alpha): ``frame-000.webp`` .. ``frame-047.webp``
  - Hero poster at frame 24 (1600x1000): ``poster.webp`` (q85), ``poster.jpg`` (q82),
    and ``poster.avif`` (q52 via Pillow from ``poster.webp``)
  - Normalized screen coordinates and bounding boxes at frame 24: ``gates.json``
  - Section stills (1440x960): ``architecture.{webp,jpg,avif}`` and ``security.{webp,jpg,avif}``

Usage (Blender 5.2 headless):
  blender -b -P web/scripts/render_bench_sequence.py
  blender -b -P web/scripts/render_bench_sequence.py -- --mode bench --frame-start 0 --frame-end 47
  blender -b -P web/scripts/render_bench_sequence.py -- --mode stills
"""

from __future__ import annotations

import argparse
import json
import math
import shutil
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path

import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Euler, Vector

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

import scene_builders as sb  # noqa: E402

WEB_DIR = SCRIPT_DIR.parent
ASSETS_3D_DIR = WEB_DIR / "assets" / "3d"
DEFAULT_OUT_DIR = ASSETS_3D_DIR / "bench"

TOTAL_FRAMES = 48
HERO_POSTER_FRAME = 24
FRAME_WIDTH = 1280
FRAME_HEIGHT = 800
POSTER_WIDTH = 1600
POSTER_HEIGHT = 1000
STILL_WIDTH = 1440
STILL_HEIGHT = 960
BENCH_LENS_MM = 55.0
BENCH_APERTURE_FSTOP = 8.0
AVIF_QUALITY = 52
STILL_MAX_WEBP_BYTES = 95 * 1024

INTERACTIVE_GATES: dict[str, str] = {
    "g0": "Gate_0_Forge",
    "g1": "Gate_1_AST",
    "g2": "Gate_2_Mutation",
    "g3a": "Gate_3A_Fuzz",
}

# Real-world metric scale (1 Blender unit = 1 meter).
FLOOR_Z = 0.0
RAIL_BASE_H = 0.018
RAIL_SPINE_H = 0.012
RAIL_TOP_Z = RAIL_BASE_H + RAIL_SPINE_H  # 0.030 m
GATE_Z = 0.175  # optical axis 17.5 cm above paper sweep

# 6 mm diameter state LED (radius = 3 mm)
LED_RADIUS = 0.003
LED_BEZEL_RADIUS = 0.0048


@dataclass
class CaseFileMaterials:
    al_6061: bpy.types.Material
    black_anodised: bpy.types.Material
    steel_rail: bpy.types.Material
    polished_brass: bpy.types.Material
    borosilicate: bpy.types.Material
    white_ceramic: bpy.types.Material
    etch_white: bpy.types.Material
    led_green: bpy.types.Material
    led_red: bpy.types.Material
    led_amber: bpy.types.Material


def _create_case_file_materials() -> CaseFileMaterials:
    """Create Case File physical hardware materials + 6 mm LED emitters."""
    return CaseFileMaterials(
        al_6061=sb.make_brushed_aluminium_6061("M_CF_Al6061", sb.HEX_ALUMINIUM_6061, metallic=1.0, roughness=0.38),
        black_anodised=sb.make_black_anodised("M_CF_BlackAnodised", sb.HEX_BLACK_ANODISED, metallic=0.85, roughness=0.55),
        steel_rail=sb.make_brushed_aluminium_6061("M_CF_SteelRail", sb.HEX_STEEL_RAIL, metallic=1.0, roughness=0.34, anisotropic=0.35),
        polished_brass=sb.make_polished_brass("M_CF_PolishedBrass", sb.HEX_POLISHED_BRASS, metallic=1.0, roughness=0.22),
        borosilicate=sb.make_borosilicate_glass("M_CF_Borosilicate", sb.HEX_BOROSILICATE, transmission=0.92, ior=1.47, roughness=0.04),
        white_ceramic=sb.make_matte_ceramic("M_CF_WhiteCeramic", sb.HEX_WHITE_CERAMIC, roughness=0.62),
        etch_white=sb.make_matte_ceramic("M_CF_EtchWhite", "#fbfaf6", roughness=0.52),
        led_green=sb.make_state_led("LED_CF_Green", sb.HEX_CASE_GREEN, strength=3.0),
        led_red=sb.make_state_led("LED_CF_Red", sb.HEX_CASE_RED, strength=3.2),
        led_amber=sb.make_state_led("LED_CF_Amber", sb.HEX_CASE_AMBER, strength=3.0),
    )


def _create_text_mesh(
    name: str,
    text: str,
    size: float,
    extrude: float,
    location: tuple[float, float, float],
    rotation: tuple[float, float, float],
    mat: bpy.types.Material,
) -> bpy.types.Object:
    """Create a 3D Blender text object and convert it to a clean mesh (no textures)."""
    curve = bpy.data.curves.new(name=f"{name}_Curve", type="FONT")
    curve.body = text
    curve.align_x = "CENTER"
    curve.align_y = "CENTER"
    curve.size = size
    curve.extrude = extrude
    curve.bevel_depth = 0.00018
    curve.bevel_resolution = 1

    font_obj = bpy.data.objects.new(f"{name}_FontTmp", curve)
    bpy.context.collection.objects.link(font_obj)
    font_obj.location = location
    font_obj.rotation_euler = rotation
    bpy.context.view_layer.update()

    depsgraph = bpy.context.evaluated_depsgraph_get()
    eval_obj = font_obj.evaluated_get(depsgraph)
    mesh = bpy.data.meshes.new_from_object(eval_obj)
    mesh.name = f"{name}_Mesh"

    bpy.data.objects.remove(font_obj, do_unlink=True)
    bpy.data.curves.remove(curve)

    mesh_obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(mesh_obj)
    mesh_obj.location = location
    mesh_obj.rotation_euler = rotation
    sb.assign_material(mesh_obj, mat)
    return mesh_obj


def _station_plate(
    prefix: str,
    x: float,
    numeral: str,
    mats: CaseFileMaterials,
) -> list[bpy.types.Object]:
    """Thin dark anodised station plate with white etched numeral (1-4) on paper."""
    plate_w = 0.062
    plate_d = 0.056
    plate_t = 0.005
    tilt = math.radians(15.0)
    plate_y = -0.092
    # Rest front edge cleanly at FLOOR_Z while back edge meets Rail_Base
    plate_z = FLOOR_Z + (plate_d * 0.5) * math.sin(tilt) + (plate_t * 0.5) * math.cos(tilt)
    rot = (tilt, 0.0, 0.0)

    plate = sb.create_box(
        f"{prefix}_Plate",
        (plate_w, plate_d, plate_t),
        location=(x, plate_y, plate_z),
        rotation=rot,
        mat=mats.black_anodised,
        bevel_width=0.0010,
        bevel_segments=2,
    )

    # Offset the etched numeral flush along the tilted plate's +Z normal
    normal_offset = plate_t * 0.5 + 0.0002
    num_y = plate_y - normal_offset * math.sin(tilt)
    num_z = plate_z + normal_offset * math.cos(tilt)
    numeral_mesh = _create_text_mesh(
        name=f"{prefix}_Numeral",
        text=numeral,
        size=0.044,
        extrude=0.0005,
        location=(x, num_y, num_z),
        rotation=rot,
        mat=mats.etch_white,
    )
    return [plate, numeral_mesh]


def _station_carriage(
    prefix: str,
    x: float,
    mats: CaseFileMaterials,
    led_mat: bpy.types.Material,
    post_top_z: float,
) -> list[bpy.types.Object]:
    """Machined rail saddle, vertical optical post, and a single 6 mm front state LED."""
    saddle_z = RAIL_TOP_Z + 0.007
    post_bot_z = RAIL_TOP_Z + 0.012
    post_h = max(0.010, post_top_z - post_bot_z)
    post_mid_z = (post_bot_z + post_top_z) * 0.5

    # Front-facing 6 mm LED seated in a 9.6 mm black anodised bezel on the carriage
    led_y = -0.044
    led_z = saddle_z + 0.002
    rot_led = (math.radians(78.0), 0.0, 0.0)

    return [
        sb.create_box(
            f"{prefix}_Saddle",
            (0.068, 0.086, 0.014),
            location=(x, 0.0, saddle_z),
            mat=mats.black_anodised,
            bevel_width=0.0015,
            bevel_segments=2,
        ),
        sb.create_cylinder(
            f"{prefix}_PostCollar",
            0.014,
            0.014,
            segments=24,
            location=(x, 0.0, RAIL_TOP_Z + 0.020),
            mat=mats.al_6061,
            bevel_width=0.001,
            bevel_segments=2,
        ),
        sb.create_cylinder(
            f"{prefix}_Post",
            0.008,
            post_h,
            segments=20,
            location=(x, 0.0, post_mid_z),
            mat=mats.steel_rail,
            bevel_width=0.0008,
            bevel_segments=2,
        ),
        sb.create_cylinder(
            f"{prefix}_LedBezel",
            LED_BEZEL_RADIUS,
            0.005,
            segments=20,
            location=(x, led_y, led_z),
            rotation=rot_led,
            mat=mats.black_anodised,
            bevel_width=0.0005,
            bevel_segments=2,
        ),
        sb.create_cylinder(
            f"{prefix}_Led6mm",
            LED_RADIUS,
            0.004,
            segments=18,
            location=(x, led_y - 0.0012, led_z + 0.0003),
            rotation=rot_led,
            mat=led_mat,
            bevel_width=0.0006,
            bevel_segments=2,
        ),
    ]


def _build_emitter(x: float, mats: CaseFileMaterials) -> bpy.types.Object:
    """Incoming diff collimator barrel with ceramic insulator and borosilicate condenser lens."""
    rot_x = (0.0, math.radians(90.0), 0.0)
    parts = [
        sb.create_cylinder(
            "Emitter_Body",
            0.052,
            0.068,
            segments=32,
            location=(x - 0.012, 0.0, GATE_Z),
            rotation=rot_x,
            mat=mats.black_anodised,
            bevel_width=0.0018,
            bevel_segments=2,
            radius_top=0.042,
        ),
        sb.create_hollow_annulus(
            "Emitter_Collar",
            0.056,
            0.038,
            0.016,
            segments=32,
            location=(x + 0.024, 0.0, GATE_Z),
            rotation=rot_x,
            mat=mats.al_6061,
            bevel_width=0.0012,
            bevel_segments=2,
        ),
        sb.create_hollow_annulus(
            "Emitter_CeramicSleeve",
            0.038,
            0.028,
            0.018,
            segments=28,
            location=(x + 0.028, 0.0, GATE_Z),
            rotation=rot_x,
            mat=mats.white_ceramic,
            bevel_width=0.001,
            bevel_segments=2,
        ),
        sb.create_cylinder(
            "Emitter_CondenserLens",
            0.027,
            0.012,
            segments=28,
            location=(x + 0.030, 0.0, GATE_Z),
            rotation=rot_x,
            mat=mats.borosilicate,
            bevel_width=0.002,
            bevel_segments=3,
        ),
    ]
    parts.extend(_station_carriage("Emitter", x, mats, mats.led_amber, GATE_Z - 0.045))
    return sb.join_objects_into("Emitter_GitDiff", parts, origin=(x, 0.0, GATE_Z))


def _build_gate_0(x: float, mats: CaseFileMaterials) -> bpy.types.Object:
    """Gate 0 (Hooks): octagonal black anodised shutter iris with aluminium trim & ceramic index."""
    rot_x = (0.0, math.radians(90.0), 0.0)
    parts = [
        sb.create_hollow_annulus(
            "G0_OctCollar",
            0.112,
            0.086,
            0.018,
            segments=8,
            location=(x, 0.0, GATE_Z),
            rotation=rot_x,
            mat=mats.black_anodised,
            bevel_width=0.0016,
            bevel_segments=2,
        ),
        sb.create_hollow_annulus(
            "G0_OctTrim",
            0.116,
            0.104,
            0.008,
            segments=8,
            location=(x, 0.0, GATE_Z),
            rotation=rot_x,
            mat=mats.al_6061,
            bevel_width=0.001,
            bevel_segments=2,
        ),
        sb.create_hollow_annulus(
            "G0_GlassAperture",
            0.085,
            0.058,
            0.007,
            segments=32,
            location=(x, 0.0, GATE_Z),
            rotation=rot_x,
            mat=mats.borosilicate,
            bevel_width=0.0008,
            bevel_segments=2,
        ),
    ]
    for jaw_idx, (dy, dz, tilt) in enumerate(((-0.048, 0.022, 24.0), (0.048, -0.022, -24.0))):
        parts.append(
            sb.create_box(
                f"G0_IrisBlade_{jaw_idx}",
                (0.006, 0.040, 0.082),
                location=(x, dy, GATE_Z + dz),
                rotation=(math.radians(tilt), 0.0, 0.0),
                mat=mats.al_6061,
                bevel_width=0.0008,
                bevel_segments=2,
            )
        )
    for lug_i in range(4):
        ang = math.pi * 0.25 + lug_i * (math.pi * 0.5)
        parts.append(
            sb.create_box(
                f"G0_Lug_{lug_i}",
                (0.022, 0.011, 0.011),
                location=(x, math.cos(ang) * 0.108, GATE_Z + math.sin(ang) * 0.108),
                rotation=(ang, 0.0, 0.0),
                mat=mats.white_ceramic if lug_i == 0 else mats.black_anodised,
                bevel_width=0.0008,
                bevel_segments=2,
            )
        )
    parts.extend(_station_carriage("G0", x, mats, mats.led_green, GATE_Z - 0.102))
    parts.extend(_station_plate("G0", x, "1", mats))
    return sb.join_objects_into("Gate_0_Forge", parts, origin=(x, 0.0, GATE_Z))


def _build_gate_1(x: float, mats: CaseFileMaterials) -> bpy.types.Object:
    """Gate 1 (AST): split-prism borosilicate ring with aluminium balance beam."""
    rot_x = (0.0, math.radians(90.0), 0.0)
    parts = [
        sb.create_hollow_annulus(
            "G1_Collar",
            0.114,
            0.088,
            0.018,
            segments=36,
            location=(x, 0.0, GATE_Z),
            rotation=rot_x,
            mat=mats.black_anodised,
            bevel_width=0.0016,
            bevel_segments=2,
        ),
        sb.create_hollow_annulus(
            "G1_GlassRing",
            0.087,
            0.064,
            0.010,
            segments=36,
            location=(x, 0.0, GATE_Z),
            rotation=rot_x,
            mat=mats.borosilicate,
            bevel_width=0.001,
            bevel_segments=2,
        ),
        sb.create_box(
            "G1_SplitPrismA",
            (0.010, 0.042, 0.050),
            location=(x - 0.005, 0.024, GATE_Z + 0.010),
            rotation=(math.radians(16.0), math.radians(24.0), math.radians(10.0)),
            mat=mats.borosilicate,
            bevel_width=0.001,
            bevel_segments=2,
        ),
        sb.create_box(
            "G1_SplitPrismB",
            (0.010, 0.042, 0.050),
            location=(x + 0.005, -0.024, GATE_Z - 0.010),
            rotation=(math.radians(-16.0), math.radians(-24.0), math.radians(-10.0)),
            mat=mats.borosilicate,
            bevel_width=0.001,
            bevel_segments=2,
        ),
        sb.create_box(
            "G1_MarBeam",
            (0.010, 0.136, 0.007),
            location=(x, 0.0, GATE_Z + 0.098),
            rotation=(math.radians(10.0), 0.0, 0.0),
            mat=mats.al_6061,
            bevel_width=0.0008,
            bevel_segments=2,
        ),
        sb.create_box(
            "G1_MarCounterweight",
            (0.014, 0.016, 0.011),
            location=(x, -0.064, GATE_Z + 0.087),
            rotation=(math.radians(10.0), 0.0, 0.0),
            mat=mats.white_ceramic,
            bevel_width=0.0008,
            bevel_segments=2,
        ),
    ]
    parts.extend(_station_carriage("G1", x, mats, mats.led_red, GATE_Z - 0.104))
    parts.extend(_station_plate("G1", x, "2", mats))
    return sb.join_objects_into("Gate_1_AST", parts, origin=(x, 0.0, GATE_Z))


def _build_probe_coverage(x: float, mats: CaseFileMaterials) -> bpy.types.Object:
    """Pre-mutation coverage sieve collimator with ceramic calibration block."""
    rot_x = (0.0, math.radians(90.0), 0.0)
    parts = [
        sb.create_hollow_annulus(
            "Cov_Outer",
            0.090,
            0.066,
            0.014,
            segments=32,
            location=(x, 0.0, GATE_Z),
            rotation=rot_x,
            mat=mats.al_6061,
            bevel_width=0.0014,
            bevel_segments=2,
        ),
        sb.create_hollow_annulus(
            "Cov_SieveRing",
            0.054,
            0.034,
            0.006,
            segments=28,
            location=(x, 0.0, GATE_Z),
            rotation=rot_x,
            mat=mats.black_anodised,
            bevel_width=0.0006,
            bevel_segments=2,
        ),
    ]
    for vane_i in range(6):
        ang = vane_i * (2.0 * math.pi / 6.0)
        parts.append(
            sb.create_box(
                f"Cov_Vane_{vane_i}",
                (0.005, 0.018, 0.004),
                location=(x, math.cos(ang) * 0.059, GATE_Z + math.sin(ang) * 0.059),
                rotation=(ang, 0.0, 0.0),
                mat=mats.al_6061,
                bevel_width=0.0004,
                bevel_segments=1,
            )
        )
    parts.append(
        sb.create_box(
            "Cov_CalibrationBlock",
            (0.016, 0.026, 0.009),
            location=(x, 0.0, GATE_Z + 0.094),
            mat=mats.white_ceramic,
            bevel_width=0.0008,
            bevel_segments=2,
        )
    )
    parts.extend(_station_carriage("Cov", x, mats, mats.led_amber, GATE_Z - 0.082))
    return sb.join_objects_into("Probe_Coverage", parts, origin=(x, 0.0, GATE_Z))


def _build_gate_2(x: float, mats: CaseFileMaterials) -> bpy.types.Object:
    """Gate 2 (Mutation): borosilicate icosahedral AST prism suspended in a 3-pin gimbal."""
    rot_x = (0.0, math.radians(90.0), 0.0)
    parts = [
        sb.create_hollow_annulus(
            "G2_GimbalOuter",
            0.122,
            0.098,
            0.018,
            segments=36,
            location=(x, 0.0, GATE_Z),
            rotation=rot_x,
            mat=mats.black_anodised,
            bevel_width=0.0016,
            bevel_segments=2,
        ),
        sb.create_hollow_annulus(
            "G2_GimbalInner",
            0.088,
            0.080,
            0.008,
            segments=32,
            location=(x, 0.0, GATE_Z),
            rotation=(math.radians(24.0), math.radians(66.0), 0.0),
            mat=mats.al_6061,
            bevel_width=0.0008,
            bevel_segments=2,
        ),
        sb.create_icosphere(
            "G2_CrystalOuter",
            radius=0.042,
            subdivisions=1,
            location=(x, 0.0, GATE_Z),
            rotation=(math.radians(15.0), math.radians(22.0), math.radians(10.0)),
            mat=mats.borosilicate,
            smooth=False,
        ),
    ]
    center = Vector((x, 0.0, GATE_Z))
    for pod_i in range(3):
        ang = pod_i * (2.0 * math.pi / 3.0) + math.pi / 6.0
        pod_pos = Vector((x, math.cos(ang) * 0.096, GATE_Z + math.sin(ang) * 0.096))
        aim_pt = center + (pod_pos - center).normalized() * 0.038
        parts.append(
            sb.create_box(
                f"G2_ProbePod_{pod_i}",
                (0.018, 0.014, 0.014),
                location=pod_pos,
                rotation=(ang, 0.0, 0.0),
                mat=mats.white_ceramic if pod_i == 0 else mats.black_anodised,
                bevel_width=0.001,
                bevel_segments=2,
            )
        )
        parts.append(
            sb.create_cylinder_between(
                f"G2_MountPin_{pod_i}",
                pod_pos,
                aim_pt,
                radius=0.0022,
                mat=mats.al_6061,
                segments=12,
            )
        )
    parts.extend(_station_carriage("G2", x, mats, mats.led_red, GATE_Z - 0.112))
    parts.extend(_station_plate("G2", x, "3", mats))
    return sb.join_objects_into("Gate_2_Mutation", parts, origin=(x, 0.0, GATE_Z))


def _build_gate_3a(x: float, mats: CaseFileMaterials) -> bpy.types.Object:
    """Gate 3A (Edges / Fuzz): twin-collar diffraction comparator with radial port pins."""
    rot_x = (0.0, math.radians(90.0), 0.0)
    parts = [
        sb.create_hollow_annulus(
            "G3A_RingFront",
            0.114,
            0.088,
            0.010,
            segments=36,
            location=(x - 0.010, 0.0, GATE_Z),
            rotation=rot_x,
            mat=mats.black_anodised,
            bevel_width=0.0014,
            bevel_segments=2,
        ),
        sb.create_hollow_annulus(
            "G3A_RingRear",
            0.114,
            0.088,
            0.010,
            segments=36,
            location=(x + 0.010, 0.0, GATE_Z),
            rotation=rot_x,
            mat=mats.al_6061,
            bevel_width=0.0014,
            bevel_segments=2,
        ),
        sb.create_hollow_annulus(
            "G3A_DiffractionPlate",
            0.087,
            0.056,
            0.007,
            segments=36,
            location=(x, 0.0, GATE_Z),
            rotation=rot_x,
            mat=mats.borosilicate,
            bevel_width=0.0008,
            bevel_segments=2,
        ),
    ]
    for port_i in range(12):
        ang = 2.0 * math.pi * port_i / 12.0
        parts.append(
            sb.create_box(
                f"G3A_Port_{port_i}",
                (0.010, 0.009, 0.003),
                location=(x, math.cos(ang) * 0.096, GATE_Z + math.sin(ang) * 0.096),
                rotation=(ang, 0.0, 0.0),
                mat=mats.white_ceramic if port_i % 3 == 0 else mats.al_6061,
                bevel_width=0.0004,
                bevel_segments=1,
            )
        )
    parts.extend(_station_carriage("G3A", x, mats, mats.led_red, GATE_Z - 0.104))
    parts.extend(_station_plate("G3A", x, "4", mats))
    return sb.join_objects_into("Gate_3A_Fuzz", parts, origin=(x, 0.0, GATE_Z))


def _build_gate_3b(x: float, mats: CaseFileMaterials) -> bpy.types.Object:
    """Gate 3B (Latency / Stat): twin-caliper phase gauge with brass verified witness pin."""
    rot_x = (0.0, math.radians(90.0), 0.0)
    parts = [
        sb.create_hollow_annulus(
            "G3B_Collar",
            0.110,
            0.086,
            0.016,
            segments=36,
            location=(x, 0.0, GATE_Z),
            rotation=rot_x,
            mat=mats.black_anodised,
            bevel_width=0.0014,
            bevel_segments=2,
        ),
    ]
    for side_idx, y_off in enumerate((-0.044, 0.044)):
        parts.append(
            sb.create_box(
                f"G3B_CaliperRail_{side_idx}",
                (0.074, 0.008, 0.012),
                location=(x, y_off, GATE_Z),
                mat=mats.al_6061,
                bevel_width=0.0008,
                bevel_segments=2,
            )
        )
        parts.append(
            sb.create_box(
                f"G3B_CaliperInlay_{side_idx}",
                (0.064, 0.003, 0.003),
                location=(x, y_off * 0.88, GATE_Z),
                mat=mats.polished_brass,
                bevel_width=0.0,
            )
        )
    parts.extend(_station_carriage("G3B", x, mats, mats.led_green, GATE_Z - 0.100))
    return sb.join_objects_into("Gate_3B_Stat", parts, origin=(x, 0.0, GATE_Z))


def _build_quarantine_trap(trap_pos: Vector, mats: CaseFileMaterials) -> bpy.types.Object:
    """Grounded containment dish on paper sweep with ceramic tray and glass shards."""
    parts = [
        sb.create_hollow_annulus(
            "Trap_Base",
            0.074,
            0.044,
            0.014,
            segments=36,
            location=(trap_pos.x, trap_pos.y, FLOOR_Z + 0.007),
            mat=mats.black_anodised,
            bevel_width=0.0014,
            bevel_segments=2,
        ),
        sb.create_cylinder(
            "Trap_CeramicTray",
            0.044,
            0.006,
            segments=32,
            location=(trap_pos.x, trap_pos.y, FLOOR_Z + 0.003),
            mat=mats.white_ceramic,
            bevel_width=0.0006,
            bevel_segments=2,
        ),
    ]
    for fin_i in range(6):
        ang = 2.0 * math.pi * fin_i / 6.0
        parts.append(
            sb.create_box(
                f"Trap_Fin_{fin_i}",
                (0.013, 0.005, 0.016),
                location=(
                    trap_pos.x + math.cos(ang) * 0.070,
                    trap_pos.y + math.sin(ang) * 0.070,
                    FLOOR_Z + 0.008,
                ),
                rotation=(0.0, 0.0, ang),
                mat=mats.al_6061,
                bevel_width=0.0006,
                bevel_segments=2,
            )
        )
    # Three small shards resting inside the dish (grounded, crisp contrast against ceramic)
    shard_specs = [
        ((-0.013, 0.004, 0.012), (0.016, 0.010, 0.007), (0.3, 0.5, 0.2), mats.black_anodised),
        ((0.014, -0.008, 0.011), (0.013, 0.008, 0.006), (0.8, 0.2, 0.9), mats.borosilicate),
        ((0.002, 0.014, 0.010), (0.011, 0.007, 0.006), (0.2, 1.0, 0.4), mats.black_anodised),
    ]
    for s_idx, (off, scl, rot, shard_mat) in enumerate(shard_specs):
        shard = sb.create_icosphere(
            f"Trap_Shard_{s_idx}",
            radius=1.0,
            subdivisions=1,
            location=(trap_pos.x + off[0], trap_pos.y + off[1], FLOOR_Z + off[2]),
            rotation=rot,
            mat=shard_mat,
            smooth=False,
        )
        shard.scale = scl
        parts.append(shard)

    # Single 6 mm red state LED on front bezel
    led_rot = (math.radians(72.0), 0.0, 0.0)
    parts.extend(
        [
            sb.create_cylinder(
                "Trap_LedBezel",
                LED_BEZEL_RADIUS,
                0.005,
                segments=20,
                location=(trap_pos.x, trap_pos.y - 0.074, FLOOR_Z + 0.010),
                rotation=led_rot,
                mat=mats.black_anodised,
                bevel_width=0.0005,
                bevel_segments=2,
            ),
            sb.create_cylinder(
                "Trap_Led6mm",
                LED_RADIUS,
                0.004,
                segments=18,
                location=(trap_pos.x, trap_pos.y - 0.0755, FLOOR_Z + 0.0105),
                rotation=led_rot,
                mat=mats.led_red,
                bevel_width=0.0006,
                bevel_segments=2,
            ),
        ]
    )
    return sb.join_objects_into("Quarantine_Trap", parts, origin=trap_pos)


def _build_receipt_seal(x: float, mats: CaseFileMaterials) -> bpy.types.Object:
    """Verified merge-receipt vault: ceramic & black anodised plinth with polished brass core."""
    parts = [
        sb.create_cylinder(
            "Seal_Plinth",
            0.105,
            0.014,
            segments=6,
            location=(x, 0.0, RAIL_TOP_Z + 0.007),
            mat=mats.black_anodised,
            bevel_width=0.0012,
            bevel_segments=2,
        ),
        sb.create_cylinder(
            "Seal_CeramicMount",
            0.080,
            0.012,
            segments=6,
            location=(x, 0.0, RAIL_TOP_Z + 0.020),
            mat=mats.white_ceramic,
            bevel_width=0.001,
            bevel_segments=2,
        ),
        sb.create_icosphere(
            "Seal_BrassCore",
            radius=0.032,
            subdivisions=3,
            location=(x, 0.0, GATE_Z),
            mat=mats.polished_brass,
            smooth=True,
        ),
        sb.create_hollow_annulus(
            "Seal_BrassGyro",
            0.056,
            0.048,
            0.008,
            segments=36,
            location=(x, 0.0, GATE_Z),
            rotation=(math.radians(48.0), math.radians(22.0), 0.0),
            mat=mats.polished_brass,
            bevel_width=0.0008,
            bevel_segments=2,
        ),
        sb.create_cylinder(
            "Seal_CrownLower",
            0.082,
            0.014,
            segments=6,
            location=(x, 0.0, GATE_Z + 0.072),
            rotation=(0.0, 0.0, math.pi / 6.0),
            mat=mats.al_6061,
            bevel_width=0.0012,
            bevel_segments=2,
        ),
        sb.create_cylinder(
            "Seal_CrownCap",
            0.054,
            0.010,
            segments=6,
            location=(x, 0.0, GATE_Z + 0.084),
            rotation=(0.0, 0.0, math.pi / 6.0),
            mat=mats.black_anodised,
            bevel_width=0.001,
            bevel_segments=2,
        ),
    ]
    for sec_i in range(6):
        ang = 2.0 * math.pi * sec_i / 6.0
        parts.append(
            sb.create_box(
                f"Seal_Rib_{sec_i}",
                (0.015, 0.013, 0.132),
                location=(x + math.cos(ang) * 0.080, math.sin(ang) * 0.080, GATE_Z - 0.008),
                rotation=(0.0, 0.0, ang),
                mat=mats.al_6061 if sec_i % 2 == 0 else mats.black_anodised,
                bevel_width=0.0008,
                bevel_segments=2,
            )
        )
    # 6 mm green state LED on plinth front
    led_rot = (math.radians(78.0), 0.0, 0.0)
    parts.extend(
        [
            sb.create_cylinder(
                "Seal_LedBezel",
                LED_BEZEL_RADIUS,
                0.005,
                segments=20,
                location=(x, -0.102, RAIL_TOP_Z + 0.011),
                rotation=led_rot,
                mat=mats.black_anodised,
                bevel_width=0.0005,
                bevel_segments=2,
            ),
            sb.create_cylinder(
                "Seal_Led6mm",
                LED_RADIUS,
                0.004,
                segments=18,
                location=(x, -0.1035, RAIL_TOP_Z + 0.0114),
                rotation=led_rot,
                mat=mats.led_green,
                bevel_width=0.0006,
                bevel_segments=2,
            ),
        ]
    )
    return sb.join_objects_into("Receipt_Seal", parts, origin=(x, 0.0, GATE_Z))


def _build_steel_rail(
    station_xs: dict[str, float],
    trap_pos: Vector,
    mats: CaseFileMaterials,
) -> bpy.types.Object:
    """Machined steel & black anodised optical rail with thin brass inlay on the verified path."""
    rail_center_x = 0.065
    rail_len = 1.440
    parts = [
        sb.create_box(
            "Rail_Base",
            (rail_len, 0.130, RAIL_BASE_H),
            location=(rail_center_x, 0.0, FLOOR_Z + RAIL_BASE_H * 0.5),
            mat=mats.black_anodised,
            bevel_width=0.0018,
            bevel_segments=2,
        ),
        sb.create_box(
            "Rail_SteelSpine",
            (rail_len - 0.030, 0.068, RAIL_SPINE_H),
            location=(rail_center_x, 0.0, RAIL_BASE_H + RAIL_SPINE_H * 0.5),
            mat=mats.steel_rail,
            bevel_width=0.0012,
            bevel_segments=2,
        ),
    ]

    # Machined index cross-ribs along the rail
    rib_xs = (-0.54, -0.45, -0.36, -0.27, -0.18, -0.03, 0.135, 0.31, 0.485, 0.665)
    for idx, rx in enumerate(rib_xs):
        parts.append(
            sb.create_box(
                f"Rail_Rib_{idx}",
                (0.009, 0.114, 0.008),
                location=(rx, 0.0, RAIL_BASE_H + 0.004),
                mat=mats.al_6061,
                bevel_width=0.0008,
                bevel_segments=2,
            )
        )

    # Pre-verification dark anodised guide track (Emitter -> Gate 3A)
    x_emit = station_xs["Emitter_GitDiff"]
    x_g3a = station_xs["Gate_3A_Fuzz"]
    x_seal = station_xs["Receipt_Seal"]
    pre_len = x_g3a - x_emit
    parts.append(
        sb.create_box(
            "Rail_PrePathGroove",
            (pre_len, 0.005, 0.002),
            location=((x_emit + x_g3a) * 0.5, 0.0, RAIL_TOP_Z + 0.0008),
            mat=mats.black_anodised,
            bevel_width=0.0,
        )
    )

    # Thin polished brass inlay ONLY on the verified path (Gate 3A -> Gate 3B -> Receipt Seal)
    verified_len = x_seal - x_g3a
    parts.append(
        sb.create_box(
            "Rail_VerifiedBrassInlay",
            (verified_len, 0.006, 0.0025),
            location=((x_g3a + x_seal) * 0.5, 0.0, RAIL_TOP_Z + 0.0010),
            mat=mats.polished_brass,
            bevel_width=0.0003,
            bevel_segments=1,
        )
    )

    # Physical steel/anodised branch spur connecting Gate 1 -> Quarantine Trap on the paper
    spur_p1 = Vector((station_xs["Gate_1_AST"] + 0.044, -0.062, FLOOR_Z + 0.005))
    spur_p2 = Vector((trap_pos.x, trap_pos.y + 0.062, FLOOR_Z + 0.005))
    spur_vec = spur_p2 - spur_p1
    spur_len = spur_vec.length
    spur_mid = (spur_p1 + spur_p2) * 0.5
    spur_ang = math.atan2(spur_vec.y, spur_vec.x)
    parts.append(
        sb.create_box(
            "Rail_QuarantineSpur",
            (spur_len, 0.022, 0.010),
            location=spur_mid,
            rotation=(0.0, 0.0, spur_ang),
            mat=mats.black_anodised,
            bevel_width=0.001,
            bevel_segments=2,
        )
    )
    return sb.join_objects_into("Beam_Rail", parts, origin=(rail_center_x, 0.0, RAIL_BASE_H))


def build_case_file_bench_scene() -> None:
    """Build the Case File precision optical bench on a seamless warm paper sweep."""
    sb.reset_scene()
    mats = _create_case_file_materials()

    trap_pos = Vector((-0.085, -0.170, FLOOR_Z + 0.010))
    station_xs = {
        "Emitter_GitDiff": -0.540,
        "Gate_0_Forge": -0.360,
        "Gate_1_AST": -0.180,
        "Probe_Coverage": -0.030,
        "Gate_2_Mutation": 0.135,
        "Gate_3A_Fuzz": 0.310,
        "Gate_3B_Stat": 0.485,
        "Receipt_Seal": 0.665,
    }

    _build_emitter(station_xs["Emitter_GitDiff"], mats)
    _build_gate_0(station_xs["Gate_0_Forge"], mats)
    _build_gate_1(station_xs["Gate_1_AST"], mats)
    _build_probe_coverage(station_xs["Probe_Coverage"], mats)
    _build_gate_2(station_xs["Gate_2_Mutation"], mats)
    _build_gate_3a(station_xs["Gate_3A_Fuzz"], mats)
    _build_gate_3b(station_xs["Gate_3B_Stat"], mats)
    _build_quarantine_trap(trap_pos, mats)
    _build_receipt_seal(station_xs["Receipt_Seal"], mats)
    _build_steel_rail(station_xs, trap_pos, mats)

    sb.add_paper_sweep(
        z=FLOOR_Z,
        width=16.0,
        front_y=-5.0,
        curve_start_y=0.65,
        curve_radius=0.80,
        back_height=5.0,
        curve_segments=28,
        hex_color=sb.HEX_PAPER_SWEEP,
        roughness=0.85,
        name="PaperSweep",
    )


def _setup_lighting(scene: bpy.types.Scene) -> None:
    """Case File studio lighting: 4300K 220W key @ 1.2m + 4600K 40W opposite fill.

    No rim light, no point accents, no bloom, no volumetric haze.
    Balanced warm paper bounce keeps the sweep seamless at #efe9dc without dark void
    while preserving a visible soft contact shadow from the directional 220W key.
    """
    sb.setup_world(
        scene,
        bg_hex=sb.HEX_PAPER_SWEEP,
        bg_strength=0.72,
        volume_density=0.0,
    )

    subject_center = Vector((0.05, 0.0, 0.11))

    # Key: area light 1.2 m from subject, 35 deg elevation, 12 deg azimuth, 4300 K, 220 W
    key_dist = 1.20
    key_el = math.radians(35.0)
    key_az = math.radians(12.0)
    key_loc = Vector((
        subject_center.x + key_dist * math.cos(key_el) * math.sin(key_az),
        subject_center.y - key_dist * math.cos(key_el) * math.cos(key_az),
        subject_center.z + key_dist * math.sin(key_el),
    ))
    sb.add_softbox_light(
        "CaseFile_KeyLight",
        location=key_loc,
        target=subject_center,
        energy=220.0,
        size=0.45,
        size_y=0.32,
        temperature_k=4300.0,
    )

    # Fill: 1.8 m opposite, 4600 K, 40 W (soft low-intensity fill, no rim highlight)
    fill_dist = 1.80
    fill_el = math.radians(30.0)
    fill_az = math.radians(-168.0)
    fill_loc = Vector((
        subject_center.x + fill_dist * math.cos(fill_el) * math.sin(fill_az),
        subject_center.y - fill_dist * math.cos(fill_el) * math.cos(fill_az),
        subject_center.z + fill_dist * math.sin(fill_el),
    ))
    sb.add_softbox_light(
        "CaseFile_FillLight",
        location=fill_loc,
        target=subject_center,
        energy=40.0,
        size=1.40,
        size_y=0.90,
        temperature_k=4600.0,
    )


def _setup_color_management(scene: bpy.types.Scene) -> None:
    """Configure neutral AgX tone mapping with zero compositor post (no bloom, no vignette)."""
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Base Contrast"
    scene.view_settings.exposure = -0.28
    scene.compositing_node_group = None


def _camera_pose_for_frame(frame: int, total_frames: int = TOTAL_FRAMES) -> tuple[Vector, Vector]:
    """Deterministic scroll path passing through the hero frame at frame 24.

    Camera height 1.35 m, 55 deg pitch (35 deg downward elevation), 55 mm f/8.0.
    """
    t = max(0.0, min(1.0, frame / float(total_frames - 1)))
    t_hero = HERO_POSTER_FRAME / float(total_frames - 1)

    x_start = -0.05
    x_mid = 0.045
    x_end = 0.11
    if t <= t_hero:
        u = t / t_hero
        target_x = x_start + (x_mid - x_start) * u
    else:
        u = (t - t_hero) / (1.0 - t_hero)
        target_x = x_mid + (x_end - x_mid) * u

    target = Vector((target_x, 0.0, 0.105))

    # Subtle 10-degree azimuth pan across scroll while keeping 1.35 m height & 55 deg pitch
    azimuth = math.radians(-8.0 + 10.0 * t)
    cam_z = 1.35
    dz = cam_z - target.z
    pitch_from_nadir = math.radians(55.0)  # 35 deg downward from horizontal
    horiz_dist = dz * math.tan(pitch_from_nadir)

    cam_loc = Vector((
        target.x + horiz_dist * math.sin(azimuth),
        target.y - horiz_dist * math.cos(azimuth),
        cam_z,
    ))
    return cam_loc, target


def _create_camera(
    scene: bpy.types.Scene,
    lens_mm: float = BENCH_LENS_MM,
    aperture_fstop: float = BENCH_APERTURE_FSTOP,
    name: str = "BenchCamera",
) -> bpy.types.Object:
    """Create the Case File exhibit camera (default 55 mm f/8.0)."""
    cam_data = bpy.data.cameras.new(name)
    cam_data.lens = lens_mm
    cam_data.sensor_width = 36.0
    cam_data.sensor_fit = "HORIZONTAL"
    cam_data.clip_start = 0.05
    cam_data.clip_end = 50.0
    cam_data.dof.use_dof = True
    cam_data.dof.aperture_fstop = aperture_fstop

    cam_obj = bpy.data.objects.new(name, cam_data)
    bpy.context.collection.objects.link(cam_obj)
    scene.camera = cam_obj
    return cam_obj


def _aim_camera_at(
    cam_obj: bpy.types.Object,
    location: Vector,
    target: Vector,
    roll_deg: float = 0.0,
) -> None:
    """Position and aim ``cam_obj`` at ``target`` with optional roll in degrees."""
    cam_obj.location = location
    direction = target - location
    cam_obj.data.dof.focus_distance = direction.length
    track_quat = direction.to_track_quat("-Z", "Y")
    roll_quat = Euler((0.0, 0.0, math.radians(roll_deg)), "XYZ").to_quaternion()
    cam_obj.rotation_euler = (track_quat @ roll_quat).to_euler()
    bpy.context.view_layer.update()


def _aim_camera(cam_obj: bpy.types.Object, frame: int) -> None:
    """Position and aim camera deterministically for ``frame`` with 6 deg roll."""
    loc, target = _camera_pose_for_frame(frame)
    _aim_camera_at(cam_obj, loc, target, roll_deg=-6.0)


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
    eevee.gi_diffuse_bounces = 2


def _configure_cycles_cpu(scene: bpy.types.Scene, samples: int = 24) -> None:
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = samples
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.adaptive_threshold = 0.03
    scene.cycles.use_denoising = True
    scene.cycles.max_bounces = 8
    scene.cycles.transmission_bounces = 6


def _configure_render_backend(scene: bpy.types.Scene, backend_pref: str, cycles_samples: int = 24) -> str:
    eevee_id = _available_eevee_engine()
    if backend_pref in ("auto", "eevee") and eevee_id is not None:
        try:
            _configure_eevee(scene, eevee_id)
            return eevee_id
        except Exception as exc:  # noqa: BLE001 - intentional fallback to Cycles CPU
            if backend_pref == "eevee":
                raise
            print(f"[render_bench_sequence] EEVEE failed ({exc}); falling back to CYCLES CPU", file=sys.stderr)
    _configure_cycles_cpu(scene, samples=cycles_samples)
    return "CYCLES_CPU"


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
    filepath = filepath.resolve()
    filepath.parent.mkdir(parents=True, exist_ok=True)
    scene.render.filepath = str(filepath)
    bpy.ops.render.render(write_still=True)
    if not filepath.exists():
        raise RuntimeError(f"Expected rendered file missing: {filepath}")
    size = filepath.stat().st_size
    if size <= 0:
        raise RuntimeError(f"Rendered file is empty: {filepath}")
    return size


def _find_pillow_python() -> str | None:
    candidates: list[str] = []
    for candidate in (
        shutil.which("python"),
        shutil.which("python3"),
        str(Path(r"C:\agy-work\_factgate-py\Scripts\python.exe")),
    ):
        if candidate and Path(candidate).is_file() and candidate not in candidates:
            candidates.append(candidate)

    for py_exe in candidates:
        res = subprocess.run(
            [py_exe, "-c", "from PIL import Image, features; assert features.check('avif')"],
            capture_output=True,
            text=True,
        )
        if res.returncode == 0:
            return py_exe
    return None


def _generate_avif_from_webp(webp_path: Path, avif_path: Path, quality: int = AVIF_QUALITY) -> int:
    """Regenerate ``*.avif`` from ``*.webp`` using Pillow at quality 52."""
    try:
        from PIL import Image

        with Image.open(webp_path) as img:
            img.convert("RGB").save(avif_path, format="AVIF", quality=quality)
    except ImportError:
        py_exe = _find_pillow_python()
        if not py_exe:
            raise RuntimeError("Pillow with AVIF support not found in Blender Python or any external Python")
        code = (
            "from PIL import Image; "
            f"im = Image.open({str(webp_path)!r}); "
            f"im.convert('RGB').save({str(avif_path)!r}, format='AVIF', quality={quality})"
        )
        subprocess.run([py_exe, "-c", code], check=True)

    if not avif_path.exists() or avif_path.stat().st_size <= 0:
        raise RuntimeError(f"AVIF generation failed for {avif_path}")
    return avif_path.stat().st_size


def _compute_gates_projection(scene: bpy.types.Scene, cam_obj: bpy.types.Object) -> dict[str, dict[str, object]]:
    """Compute normalized DOM screen positions and bounding boxes (0..1, top-left origin) at frame 24."""
    scene.render.resolution_x = FRAME_WIDTH
    scene.render.resolution_y = FRAME_HEIGHT
    scene.render.resolution_percentage = 100
    _aim_camera(cam_obj, HERO_POSTER_FRAME)
    depsgraph = bpy.context.evaluated_depsgraph_get()

    gates: dict[str, dict[str, object]] = {}
    for gate_key, obj_name in INTERACTIVE_GATES.items():
        obj = bpy.data.objects.get(obj_name)
        if obj is None:
            raise RuntimeError(f"Missing expected station object {obj_name!r}")
        co_ndc = world_to_camera_view(scene, cam_obj, obj.matrix_world.translation)
        if co_ndc.z <= 0.0:
            raise RuntimeError(f"Station {obj_name!r} is behind camera at frame {HERO_POSTER_FRAME}")
        x_norm = float(co_ndc.x)
        y_norm = float(1.0 - co_ndc.y)
        if not (0.0 <= x_norm <= 1.0 and 0.0 <= y_norm <= 1.0):
            raise RuntimeError(
                f"Station {obj_name!r} out of frame at frame {HERO_POSTER_FRAME}: x={x_norm:.4f}, y={y_norm:.4f}"
            )

        eval_obj = obj.evaluated_get(depsgraph)
        mesh = eval_obj.to_mesh()
        xs_proj: list[float] = []
        ys_proj: list[float] = []
        try:
            mw = eval_obj.matrix_world
            for vert in mesh.vertices:
                v_ndc = world_to_camera_view(scene, cam_obj, mw @ vert.co)
                if v_ndc.z > 0.0:
                    xs_proj.append(float(v_ndc.x))
                    ys_proj.append(float(1.0 - v_ndc.y))
        finally:
            eval_obj.to_mesh_clear()

        if not xs_proj or not ys_proj:
            raise RuntimeError(f"Station {obj_name!r} has no projected vertices at frame {HERO_POSTER_FRAME}")

        min_x = max(0.0, min(xs_proj))
        max_x = min(1.0, max(xs_proj))
        min_y = max(0.0, min(ys_proj))
        max_y = min(1.0, max(ys_proj))
        gates[gate_key] = {
            "x": round(x_norm, 4),
            "y": round(y_norm, 4),
            "box": {
                "x": round(min_x, 4),
                "y": round(min_y, 4),
                "w": round(max(0.0, max_x - min_x), 4),
                "h": round(max(0.0, max_y - min_y), 4),
            },
        }
    return gates


def render_sequence(
    out_dir: Path,
    frame_start: int = 0,
    frame_end: int = TOTAL_FRAMES - 1,
    backend_pref: str = "cycles",
    render_posters: bool = True,
) -> dict[str, object]:
    """Build Case File bench scene, render frames + posters + gates.json, return summary."""
    if frame_start < 0 or frame_end >= TOTAL_FRAMES or frame_start > frame_end:
        raise ValueError(f"Invalid frame range {frame_start}..{frame_end} (expected within 0..{TOTAL_FRAMES - 1})")

    out_dir = out_dir.resolve()
    build_case_file_bench_scene()
    scene = bpy.context.scene
    _setup_lighting(scene)
    _setup_color_management(scene)
    cam_obj = _create_camera(scene)

    gates = _compute_gates_projection(scene, cam_obj)
    out_dir.mkdir(parents=True, exist_ok=True)
    gates_path = out_dir / "gates.json"
    gates_path.write_text(json.dumps(gates, indent=2) + "\n", encoding="utf-8")

    actual_backend = _configure_render_backend(scene, backend_pref, cycles_samples=24)
    _set_output_format(scene, FRAME_WIDTH, FRAME_HEIGHT, "WEBP", 80)

    frame_sizes: list[int] = []
    for frame in range(frame_start, frame_end + 1):
        frame_path = out_dir / f"frame-{frame:03d}.webp"
        _aim_camera(cam_obj, frame)
        size = _render_still(scene, frame_path)
        frame_sizes.append(size)

    poster_webp_bytes = 0
    poster_jpg_bytes = 0
    poster_avif_bytes = 0
    if render_posters:
        _aim_camera(cam_obj, HERO_POSTER_FRAME)
        if actual_backend == "CYCLES_CPU":
            scene.cycles.samples = 36
        _set_output_format(scene, POSTER_WIDTH, POSTER_HEIGHT, "WEBP", 85)
        poster_webp_path = out_dir / "poster.webp"
        poster_webp_bytes = _render_still(scene, poster_webp_path)

        _set_output_format(scene, POSTER_WIDTH, POSTER_HEIGHT, "JPEG", 82)
        poster_jpg_bytes = _render_still(scene, out_dir / "poster.jpg")

        poster_avif_bytes = _generate_avif_from_webp(poster_webp_path, out_dir / "poster.avif", quality=AVIF_QUALITY)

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
        "poster_avif_bytes": poster_avif_bytes,
        "gates": gates,
    }
    return summary


def _render_tri_format_still(
    scene: bpy.types.Scene,
    out_dir: Path,
    stem: str,
    width: int = STILL_WIDTH,
    height: int = STILL_HEIGHT,
    webp_quality: int = 85,
    jpg_quality: int = 82,
    avif_quality: int = AVIF_QUALITY,
    max_webp_bytes: int = STILL_MAX_WEBP_BYTES,
) -> dict[str, int]:
    """Render ``stem.webp``, ``stem.jpg``, and Pillow-converted ``stem.avif``."""
    out_dir = out_dir.resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    webp_path = out_dir / f"{stem}.webp"
    jpg_path = out_dir / f"{stem}.jpg"
    avif_path = out_dir / f"{stem}.avif"

    q = webp_quality
    _set_output_format(scene, width, height, "WEBP", q)
    webp_bytes = _render_still(scene, webp_path)
    while webp_bytes > max_webp_bytes and q > 65:
        q -= 5
        _set_output_format(scene, width, height, "WEBP", q)
        webp_bytes = _render_still(scene, webp_path)

    _set_output_format(scene, width, height, "JPEG", jpg_quality)
    jpg_bytes = _render_still(scene, jpg_path)

    avif_bytes = _generate_avif_from_webp(webp_path, avif_path, quality=avif_quality)
    return {
        "webp_bytes": webp_bytes,
        "webp_quality": q,
        "jpg_bytes": jpg_bytes,
        "avif_bytes": avif_bytes,
    }


def render_architecture_still(
    out_dir: Path = ASSETS_3D_DIR,
    backend_pref: str = "cycles",
) -> dict[str, object]:
    """Render 1440x960 diagrammatic overhead view of the Case File bench."""
    build_case_file_bench_scene()
    scene = bpy.context.scene
    _setup_lighting(scene)
    _setup_color_management(scene)
    actual_backend = _configure_render_backend(scene, backend_pref, cycles_samples=28)

    cam_obj = _create_camera(scene, lens_mm=50.0, aperture_fstop=11.0, name="ArchCamera")
    target = Vector((0.055, -0.025, 0.085))
    cam_z = 2.15
    dz = cam_z - target.z
    pitch_from_nadir = math.radians(34.0)  # 56 deg downward elevation for diagrammatic sequence clarity
    azimuth = math.radians(3.0)
    horiz_dist = dz * math.tan(pitch_from_nadir)
    cam_loc = Vector((
        target.x + horiz_dist * math.sin(azimuth),
        target.y - horiz_dist * math.cos(azimuth),
        cam_z,
    ))
    _aim_camera_at(cam_obj, cam_loc, target, roll_deg=0.0)

    sizes = _render_tri_format_still(scene, out_dir, "architecture")
    return {"asset": "architecture", "backend": actual_backend, **sizes}


def _make_clear_window_glass(name: str = "M_CF_WindowGlass") -> bpy.types.Material:
    """Crystal-clear borosilicate viewing window with transparent shadow rays for Cycles."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()

    out = nt.nodes.new("ShaderNodeOutputMaterial")
    out.location = (460, 0)

    light_path = nt.nodes.new("ShaderNodeLightPath")
    light_path.location = (-220, 180)

    transp_shadow = nt.nodes.new("ShaderNodeBsdfTransparent")
    transp_shadow.location = (0, 160)
    transp_shadow.inputs["Color"].default_value = (1.0, 1.0, 1.0, 1.0)

    # Subtle glossy + mostly transparent optical glass so the interior rail reads crisply
    transp_view = nt.nodes.new("ShaderNodeBsdfTransparent")
    transp_view.location = (-220, -40)
    transp_view.inputs["Color"].default_value = (0.96, 0.98, 0.97, 1.0)

    glossy = nt.nodes.new("ShaderNodeBsdfGlossy")
    glossy.location = (-220, -180)
    glossy.inputs["Color"].default_value = (0.95, 0.98, 0.97, 1.0)
    glossy.inputs["Roughness"].default_value = 0.03

    layer_weight = nt.nodes.new("ShaderNodeLayerWeight")
    layer_weight.location = (-420, -100)
    layer_weight.inputs["Blend"].default_value = 0.14

    glass_mix = nt.nodes.new("ShaderNodeMixShader")
    glass_mix.location = (0, -80)
    nt.links.new(layer_weight.outputs["Fresnel"], glass_mix.inputs["Fac"])
    nt.links.new(transp_view.outputs["BSDF"], glass_mix.inputs[1])
    nt.links.new(glossy.outputs["BSDF"], glass_mix.inputs[2])

    shadow_mix = nt.nodes.new("ShaderNodeMixShader")
    shadow_mix.location = (240, 20)
    nt.links.new(light_path.outputs["Is Shadow Ray"], shadow_mix.inputs["Fac"])
    nt.links.new(glass_mix.outputs["Shader"], shadow_mix.inputs[1])
    nt.links.new(transp_shadow.outputs["BSDF"], shadow_mix.inputs[2])
    nt.links.new(shadow_mix.outputs["Shader"], out.inputs["Surface"])
    return mat


def build_case_file_security_scene() -> None:
    """Build the Case File air-gapped enclosure on seamless warm paper sweep."""
    sb.reset_scene()
    mats = _create_case_file_materials()
    window_glass = _make_clear_window_glass()

    # Outer machined black anodised enclosure dimensions (meters)
    box_w = 0.560
    box_d = 0.380
    foot_h = 0.010
    wall_t = 0.034
    floor_t = 0.026
    body_h = 0.210
    body_bot_z = FLOOR_Z + foot_h
    body_top_z = body_bot_z + body_h

    inner_w = box_w - 2.0 * wall_t
    inner_d = box_d - 2.0 * wall_t
    inner_floor_z = body_bot_z + floor_t

    enclosure_parts: list[bpy.types.Object] = []

    # 4 machined aluminium isolation feet (grounded at FLOOR_Z)
    for fx in (-box_w * 0.40, box_w * 0.40):
        for fy in (-box_d * 0.38, box_d * 0.38):
            enclosure_parts.append(
                sb.create_cylinder(
                    f"Enc_Foot_{fx:.2f}_{fy:.2f}",
                    0.024,
                    foot_h,
                    segments=24,
                    location=(fx, fy, FLOOR_Z + foot_h * 0.5),
                    mat=mats.al_6061,
                    bevel_width=0.0012,
                    bevel_segments=2,
                )
            )

    # Solid bottom base plate (no network ports or cable pass-throughs)
    enclosure_parts.append(
        sb.create_box(
            "Enc_BaseSlab",
            (box_w, box_d, floor_t),
            location=(0.0, 0.0, body_bot_z + floor_t * 0.5),
            mat=mats.black_anodised,
            bevel_width=0.0025,
            bevel_segments=2,
        )
    )

    # Interior white ceramic metrology deck + rear reflector so the rail reads crisply inside
    enclosure_parts.extend(
        [
            sb.create_box(
                "Enc_InteriorDeck",
                (inner_w - 0.004, inner_d - 0.004, 0.008),
                location=(0.0, 0.0, inner_floor_z + 0.004),
                mat=mats.white_ceramic,
                bevel_width=0.001,
                bevel_segments=2,
            ),
            sb.create_box(
                "Enc_InteriorBackLiner",
                (inner_w - 0.008, 0.006, body_h - floor_t - 0.012),
                location=(0.0, inner_d * 0.5 - 0.003, inner_floor_z + (body_h - floor_t) * 0.5),
                mat=mats.white_ceramic,
                bevel_width=0.0008,
                bevel_segments=2,
            ),
        ]
    )

    # Back wall, left wall, right wall, and lower front wall (carving out an open viewing chamber)
    wall_h = body_h - floor_t
    wall_mid_z = inner_floor_z + wall_h * 0.5
    enclosure_parts.extend(
        [
            sb.create_box(
                "Enc_BackWall",
                (box_w, wall_t, wall_h),
                location=(0.0, box_d * 0.5 - wall_t * 0.5, wall_mid_z),
                mat=mats.black_anodised,
                bevel_width=0.002,
                bevel_segments=2,
            ),
            sb.create_box(
                "Enc_LeftWall",
                (wall_t, inner_d, wall_h),
                location=(-box_w * 0.5 + wall_t * 0.5, 0.0, wall_mid_z),
                mat=mats.black_anodised,
                bevel_width=0.002,
                bevel_segments=2,
            ),
            sb.create_box(
                "Enc_RightWall",
                (wall_t, inner_d, wall_h),
                location=(box_w * 0.5 - wall_t * 0.5, 0.0, wall_mid_z),
                mat=mats.black_anodised,
                bevel_width=0.002,
                bevel_segments=2,
            ),
            # Front lower wall leaves a front-facing viewing aperture as well as top viewing bay
            sb.create_box(
                "Enc_FrontApron",
                (inner_w, wall_t, 0.056),
                location=(0.0, -box_d * 0.5 + wall_t * 0.5, inner_floor_z + 0.028),
                mat=mats.black_anodised,
                bevel_width=0.002,
                bevel_segments=2,
            ),
            sb.create_box(
                "Enc_FrontLeftPillar",
                (wall_t, wall_t, wall_h),
                location=(-box_w * 0.5 + wall_t * 0.5, -box_d * 0.5 + wall_t * 0.5, wall_mid_z),
                mat=mats.black_anodised,
                bevel_width=0.002,
                bevel_segments=2,
            ),
            sb.create_box(
                "Enc_FrontRightPillar",
                (wall_t, wall_t, wall_h),
                location=(box_w * 0.5 - wall_t * 0.5, -box_d * 0.5 + wall_t * 0.5, wall_mid_z),
                mat=mats.black_anodised,
                bevel_width=0.002,
                bevel_segments=2,
            ),
            sb.create_box(
                "Enc_FrontTopHeader",
                (inner_w, wall_t, 0.022),
                location=(0.0, -box_d * 0.5 + wall_t * 0.5, body_top_z - 0.011),
                mat=mats.black_anodised,
                bevel_width=0.0018,
                bevel_segments=2,
            ),
        ]
    )

    # Machined side heat-sink / stiffening ribs (sealed exterior, zero ports)
    for side_x in (-box_w * 0.5 - 0.004, box_w * 0.5 + 0.004):
        for r_i in range(4):
            ry = -0.105 + r_i * 0.070
            enclosure_parts.append(
                sb.create_box(
                    f"Enc_SideRib_{side_x:.2f}_{r_i}",
                    (0.008, 0.018, body_h - 0.030),
                    location=(side_x, ry, body_bot_z + body_h * 0.5),
                    mat=mats.black_anodised,
                    bevel_width=0.001,
                    bevel_segments=2,
                )
            )

    # Top lid frame + brushed 6061 aluminium window bezel
    lid_z = body_top_z + 0.010
    win_w = 0.440
    win_d = 0.270
    frame_side_w = (box_w - win_w) * 0.5
    frame_fb_d = (box_d - win_d) * 0.5
    enclosure_parts.extend(
        [
            sb.create_box(
                "Enc_LidBack",
                (box_w + 0.006, frame_fb_d, 0.020),
                location=(0.0, box_d * 0.5 - frame_fb_d * 0.5, lid_z),
                mat=mats.black_anodised,
                bevel_width=0.0018,
                bevel_segments=2,
            ),
            sb.create_box(
                "Enc_LidFront",
                (box_w + 0.006, frame_fb_d, 0.020),
                location=(0.0, -box_d * 0.5 + frame_fb_d * 0.5, lid_z),
                mat=mats.black_anodised,
                bevel_width=0.0018,
                bevel_segments=2,
            ),
            sb.create_box(
                "Enc_LidLeft",
                (frame_side_w, win_d, 0.020),
                location=(-box_w * 0.5 + frame_side_w * 0.5, 0.0, lid_z),
                mat=mats.black_anodised,
                bevel_width=0.0018,
                bevel_segments=2,
            ),
            sb.create_box(
                "Enc_LidRight",
                (frame_side_w, win_d, 0.020),
                location=(box_w * 0.5 - frame_side_w * 0.5, 0.0, lid_z),
                mat=mats.black_anodised,
                bevel_width=0.0018,
                bevel_segments=2,
            ),
        ]
    )

    # Brushed aluminium bezel framing the top borosilicate glass window
    bezel_t = 0.014
    bezel_z = lid_z + 0.012
    enclosure_parts.extend(
        [
            sb.create_box("Enc_BezelF", (win_w + 0.028, bezel_t, 0.008), location=(0.0, -win_d * 0.5 - bezel_t * 0.5, bezel_z), mat=mats.al_6061, bevel_width=0.001, bevel_segments=2),
            sb.create_box("Enc_BezelB", (win_w + 0.028, bezel_t, 0.008), location=(0.0, win_d * 0.5 + bezel_t * 0.5, bezel_z), mat=mats.al_6061, bevel_width=0.001, bevel_segments=2),
            sb.create_box("Enc_BezelL", (bezel_t, win_d, 0.008), location=(-win_w * 0.5 - bezel_t * 0.5, 0.0, bezel_z), mat=mats.al_6061, bevel_width=0.001, bevel_segments=2),
            sb.create_box("Enc_BezelR", (bezel_t, win_d, 0.008), location=(win_w * 0.5 + bezel_t * 0.5, 0.0, bezel_z), mat=mats.al_6061, bevel_width=0.001, bevel_segments=2),
        ]
    )

    # Hex socket bolts around top window bezel
    for bx in (-0.220, -0.075, 0.075, 0.220):
        for by in (-win_d * 0.5 - bezel_t * 0.5, win_d * 0.5 + bezel_t * 0.5):
            enclosure_parts.append(
                sb.create_cylinder(
                    f"Enc_Bolt_{bx:.2f}_{by:.2f}",
                    0.0045,
                    0.004,
                    segments=6,
                    location=(bx, by, bezel_z + 0.004),
                    mat=mats.black_anodised,
                    bevel_width=0.0005,
                    bevel_segments=1,
                )
            )

    # Top and front clear borosilicate glass windows showing the rail inside
    enclosure_parts.append(
        sb.create_box(
            "Enc_TopGlassWindow",
            (win_w, win_d, 0.005),
            location=(0.0, 0.0, lid_z + 0.005),
            mat=window_glass,
            bevel_width=0.0008,
            bevel_segments=2,
        )
    )
    front_win_h = body_h - floor_t - 0.056 - 0.022
    front_win_z = inner_floor_z + 0.056 + front_win_h * 0.5
    enclosure_parts.append(
        sb.create_box(
            "Enc_FrontGlassWindow",
            (inner_w - 0.004, 0.005, front_win_h),
            location=(0.0, -box_d * 0.5 + wall_t * 0.5, front_win_z),
            mat=window_glass,
            bevel_width=0.0006,
            bevel_segments=2,
        )
    )

    # Polished brass tamper-evident seal bridging the lid & front chassis seam
    seal_x = 0.160
    seal_y = -box_d * 0.5 - 0.005
    seal_z = body_top_z
    enclosure_parts.extend(
        [
            sb.create_cylinder(
                "Enc_BrassSealCap",
                0.028,
                0.012,
                segments=6,
                location=(seal_x, -box_d * 0.5 + 0.032, lid_z + 0.014),
                mat=mats.polished_brass,
                bevel_width=0.0012,
                bevel_segments=2,
            ),
            sb.create_cylinder(
                "Enc_BrassSealInner",
                0.016,
                0.016,
                segments=24,
                location=(seal_x, -box_d * 0.5 + 0.032, lid_z + 0.016),
                mat=mats.polished_brass,
                bevel_width=0.001,
                bevel_segments=2,
            ),
            sb.create_box(
                "Enc_BrassSealBridgeTop",
                (0.032, 0.042, 0.009),
                location=(seal_x, -box_d * 0.5 + 0.014, lid_z + 0.013),
                mat=mats.polished_brass,
                bevel_width=0.001,
                bevel_segments=2,
            ),
            sb.create_box(
                "Enc_BrassSealHaspFront",
                (0.032, 0.011, 0.064),
                location=(seal_x, seal_y, seal_z - 0.012),
                mat=mats.polished_brass,
                bevel_width=0.0012,
                bevel_segments=2,
            ),
            sb.create_cylinder(
                "Enc_BrassSealPin",
                0.010,
                0.015,
                segments=6,
                location=(seal_x, seal_y - 0.006, seal_z - 0.024),
                rotation=(math.radians(90.0), 0.0, 0.0),
                mat=mats.polished_brass,
                bevel_width=0.0008,
                bevel_segments=2,
            ),
            # Ceramic witness tag + single 6 mm green state LED on front apron
            sb.create_box(
                "Enc_CeramicWitnessTag",
                (0.062, 0.004, 0.024),
                location=(-0.145, -box_d * 0.5 - 0.002, inner_floor_z + 0.028),
                mat=mats.white_ceramic,
                bevel_width=0.0008,
                bevel_segments=2,
            ),
            sb.create_cylinder(
                "Enc_LedBezel",
                LED_BEZEL_RADIUS,
                0.005,
                segments=20,
                location=(-0.205, -box_d * 0.5 - 0.002, inner_floor_z + 0.028),
                rotation=(math.radians(90.0), 0.0, 0.0),
                mat=mats.black_anodised,
                bevel_width=0.0005,
                bevel_segments=2,
            ),
            sb.create_cylinder(
                "Enc_Led6mm",
                LED_RADIUS,
                0.004,
                segments=18,
                location=(-0.205, -box_d * 0.5 - 0.0035, inner_floor_z + 0.028),
                rotation=(math.radians(90.0), 0.0, 0.0),
                mat=mats.led_green,
                bevel_width=0.0006,
                bevel_segments=2,
            ),
        ]
    )

    sb.join_objects_into("AirGapped_Enclosure", enclosure_parts, origin=(0.0, 0.0, FLOOR_Z))

    # Internal miniature optical rail + 2 gates visible cleanly through the glass window
    rail_base_z = inner_floor_z + 0.008
    rail_len = inner_w - 0.050
    rail_parts: list[bpy.types.Object] = [
        sb.create_box(
            "Int_RailBase",
            (rail_len, 0.098, 0.014),
            location=(0.0, 0.0, rail_base_z + 0.007),
            mat=mats.black_anodised,
            bevel_width=0.0012,
            bevel_segments=2,
        ),
        sb.create_box(
            "Int_RailSpine",
            (rail_len - 0.016, 0.052, 0.010),
            location=(0.0, 0.0, rail_base_z + 0.019),
            mat=mats.steel_rail,
            bevel_width=0.001,
            bevel_segments=2,
        ),
        sb.create_box(
            "Int_VerifiedBrassInlay",
            (rail_len - 0.030, 0.007, 0.003),
            location=(0.0, 0.0, rail_base_z + 0.025),
            mat=mats.polished_brass,
            bevel_width=0.0003,
            bevel_segments=1,
        ),
    ]
    for r_idx, rx in enumerate((-0.155, -0.052, 0.052, 0.155)):
        rail_parts.append(
            sb.create_box(
                f"Int_RailRib_{r_idx}",
                (0.008, 0.088, 0.007),
                location=(rx, 0.0, rail_base_z + 0.017),
                mat=mats.al_6061,
                bevel_width=0.0006,
                bevel_segments=2,
            )
        )

    int_top_z = rail_base_z + 0.024
    int_gate_z = int_top_z + 0.072
    rot_x = (0.0, math.radians(90.0), 0.0)
    for g_idx, (gx, segs, led_m) in enumerate(((-0.095, 8, mats.led_green), (0.095, 32, mats.led_green))):
        rail_parts.extend(
            [
                sb.create_box(
                    f"Int_Saddle_{g_idx}",
                    (0.050, 0.068, 0.011),
                    location=(gx, 0.0, int_top_z + 0.0055),
                    mat=mats.black_anodised,
                    bevel_width=0.001,
                    bevel_segments=2,
                ),
                sb.create_cylinder(
                    f"Int_Post_{g_idx}",
                    0.0065,
                    0.026,
                    segments=16,
                    location=(gx, 0.0, int_top_z + 0.022),
                    mat=mats.steel_rail,
                    bevel_width=0.0006,
                    bevel_segments=2,
                ),
                sb.create_hollow_annulus(
                    f"Int_Collar_{g_idx}",
                    0.062,
                    0.044,
                    0.014,
                    segments=segs,
                    location=(gx, 0.0, int_gate_z),
                    rotation=rot_x,
                    mat=mats.black_anodised,
                    bevel_width=0.001,
                    bevel_segments=2,
                ),
                sb.create_hollow_annulus(
                    f"Int_Trim_{g_idx}",
                    0.064,
                    0.056,
                    0.007,
                    segments=segs,
                    location=(gx, 0.0, int_gate_z),
                    rotation=rot_x,
                    mat=mats.polished_brass if g_idx == 1 else mats.al_6061,
                    bevel_width=0.0008,
                    bevel_segments=2,
                ),
                sb.create_hollow_annulus(
                    f"Int_Glass_{g_idx}",
                    0.043,
                    0.025,
                    0.005,
                    segments=28,
                    location=(gx, 0.0, int_gate_z),
                    rotation=rot_x,
                    mat=mats.borosilicate,
                    bevel_width=0.0006,
                    bevel_segments=2,
                ),
                sb.create_cylinder(
                    f"Int_Led_{g_idx}",
                    0.0028,
                    0.003,
                    segments=16,
                    location=(gx, -0.034, int_top_z + 0.006),
                    rotation=(math.radians(78.0), 0.0, 0.0),
                    mat=led_m,
                    bevel_width=0.0004,
                    bevel_segments=1,
                ),
            ]
        )

    sb.join_objects_into("Internal_Bench_Rail", rail_parts, origin=(0.0, 0.0, int_top_z))

    sb.add_paper_sweep(
        z=FLOOR_Z,
        width=16.0,
        front_y=-5.0,
        curve_start_y=0.65,
        curve_radius=0.80,
        back_height=5.0,
        curve_segments=28,
        hex_color=sb.HEX_PAPER_SWEEP,
        roughness=0.85,
        name="PaperSweep",
    )


def render_security_still(
    out_dir: Path = ASSETS_3D_DIR,
    backend_pref: str = "cycles",
) -> dict[str, object]:
    """Render 1440x960 Case File air-gapped enclosure still."""
    build_case_file_security_scene()
    scene = bpy.context.scene
    _setup_lighting(scene)
    _setup_color_management(scene)
    actual_backend = _configure_render_backend(scene, backend_pref, cycles_samples=32)

    cam_obj = _create_camera(scene, lens_mm=55.0, aperture_fstop=8.0, name="SecurityCamera")
    target = Vector((0.0, -0.01, 0.095))
    cam_z = 1.34
    dz = cam_z - target.z
    pitch_from_nadir = math.radians(42.0)  # 48 deg downward elevation clearly reveals the full rail through top glass + brass seal
    azimuth = math.radians(-24.0)
    horiz_dist = dz * math.tan(pitch_from_nadir)
    cam_loc = Vector((
        target.x + horiz_dist * math.sin(azimuth),
        target.y - horiz_dist * math.cos(azimuth),
        cam_z,
    ))
    _aim_camera_at(cam_obj, cam_loc, target, roll_deg=0.0)

    sizes = _render_tri_format_still(scene, out_dir, "security")
    return {"asset": "security", "backend": actual_backend, **sizes}


def _parse_args(argv: list[str]) -> argparse.Namespace:
    cli_args = argv[argv.index("--") + 1 :] if "--" in argv else []
    parser = argparse.ArgumentParser(description="Render Cordis Case File 3D bench sequence and section stills.")
    parser.add_argument(
        "--mode",
        choices=["all", "bench", "stills", "architecture", "security"],
        default="all",
        help="What to render (default: all)",
    )
    parser.add_argument("--out", type=Path, default=DEFAULT_OUT_DIR, help="Bench output directory")
    parser.add_argument("--stills-out", type=Path, default=ASSETS_3D_DIR, help="Section stills output directory")
    parser.add_argument("--frame-start", type=int, default=0, help="Start frame index (0..47)")
    parser.add_argument("--frame-end", type=int, default=TOTAL_FRAMES - 1, help="End frame index (0..47)")
    parser.add_argument("--skip-posters", action="store_true", help="Skip poster rendering when running bench")
    parser.add_argument(
        "--backend",
        choices=["auto", "eevee", "cycles"],
        default="cycles",
        help="Render backend preference",
    )
    return parser.parse_args(cli_args)


def main() -> int:
    args = _parse_args(sys.argv)
    results: dict[str, object] = {}
    if args.mode in ("all", "bench"):
        results["bench"] = render_sequence(
            out_dir=args.out,
            frame_start=args.frame_start,
            frame_end=args.frame_end,
            backend_pref=args.backend,
            render_posters=not args.skip_posters,
        )
    if args.mode in ("all", "stills", "architecture"):
        results["architecture"] = render_architecture_still(
            out_dir=args.stills_out,
            backend_pref=args.backend,
        )
    if args.mode in ("all", "stills", "security"):
        results["security"] = render_security_still(
            out_dir=args.stills_out,
            backend_pref=args.backend,
        )
    print(json.dumps(results, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
