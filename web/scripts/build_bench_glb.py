"""Build and export the Six-Gate Optical Bench GLB assets for Cordis.

Usage (Blender 5.2 headless):
  blender -b -P web/scripts/build_bench_glb.py -- --out web/assets/3d --lod 0
  blender -b -P web/scripts/build_bench_glb.py -- --out web/assets/3d --lod 1
  blender -b -P web/scripts/build_bench_glb.py -- --out web/assets/3d --lod all
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from dataclasses import dataclass
from pathlib import Path

import bpy
from mathutils import Vector

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

import scene_builders as sb  # noqa: E402

WEB_DIR = SCRIPT_DIR.parent
DEFAULT_OUT_DIR = WEB_DIR / "assets" / "3d"

STATION_ORDER = [
    "Emitter_GitDiff",
    "Gate_0_Forge",
    "Gate_1_AST",
    "Probe_Coverage",
    "Gate_2_Mutation",
    "Gate_3A_Fuzz",
    "Gate_3B_Stat",
    "Quarantine_Trap",
    "Receipt_Seal",
    "Beam_Rail",
]


@dataclass(frozen=True)
class LODProfile:
    lod: int
    filename: str
    max_tris: int
    max_bytes: int
    ring_segs: int
    torus_major_segs: int
    torus_minor_segs: int
    cyl_segs: int
    bevel_segs: int
    main_bevel: float
    small_bevel: float
    fuzz_ports: int
    include_pad_glow: bool
    rail_rib_count: int
    shard_count: int
    detail_level: int


LOD_PROFILES: dict[int, LODProfile] = {
    0: LODProfile(
        lod=0,
        filename="cordis-bench-lod0.glb",
        max_tris=14_000,
        max_bytes=160 * 1024,
        ring_segs=16,
        torus_major_segs=16,
        torus_minor_segs=4,
        cyl_segs=12,
        bevel_segs=1,
        main_bevel=0.0,
        small_bevel=0.0,
        fuzz_ports=12,
        include_pad_glow=True,
        rail_rib_count=8,
        shard_count=3,
        detail_level=1,
    ),
    1: LODProfile(
        lod=1,
        filename="cordis-bench-lod1.glb",
        max_tris=5_500,
        max_bytes=65 * 1024,
        ring_segs=8,
        torus_major_segs=8,
        torus_minor_segs=3,
        cyl_segs=6,
        bevel_segs=1,
        main_bevel=0.0,
        small_bevel=0.0,
        fuzz_ports=4,
        include_pad_glow=False,
        rail_rib_count=3,
        shard_count=2,
        detail_level=0,
    ),
}


@dataclass
class BenchMaterials:
    obsidian: bpy.types.Material
    titanium_dark: bpy.types.Material
    titanium_bright: bpy.types.Material
    glass: bpy.types.Material
    em_cyan: bpy.types.Material
    em_emerald: bpy.types.Material
    em_rose: bpy.types.Material
    em_amber: bpy.types.Material


def create_bench_materials() -> BenchMaterials:
    """Create glTF-safe PBR and semantic emission materials with standardized names."""
    return BenchMaterials(
        obsidian=sb.make_matte_obsidian_armor("M_Cordis_Obsidian", "#090e1a", roughness=0.38, metallic=0.15, gltf_safe=True),
        titanium_dark=sb.make_brushed_titanium("M_Cordis_TitaniumDark", "#1e293b", metallic=0.94, roughness=0.24, gltf_safe=True),
        titanium_bright=sb.make_brushed_titanium("M_Cordis_TitaniumBright", "#64748b", metallic=0.96, roughness=0.18, gltf_safe=True),
        glass=sb.make_frosted_glass("M_Cordis_GlassOptic", "#bae6fd", roughness=0.12, alpha=0.36, gltf_safe=True),
        em_cyan=sb.make_emission("EM_Cyan_Exec", sb.HEX_CYAN, strength=2.4, gltf_safe=True),
        em_emerald=sb.make_emission("EM_Emerald_Verified", sb.HEX_EMERALD, strength=2.6, gltf_safe=True),
        em_rose=sb.make_emission("EM_Rose_Blocked", sb.HEX_ROSE, strength=2.8, gltf_safe=True),
        em_amber=sb.make_emission("EM_Amber_Warn", sb.HEX_AMBER, strength=2.5, gltf_safe=True),
    )


def _pad(prefix: str, x: float, rail_z: float, mats: BenchMaterials, emit: bpy.types.Material, p: LODProfile) -> list[bpy.types.Object]:
    parts = [
        sb.create_cylinder(
            f"{prefix}_Pad",
            0.38,
            0.06,
            segments=p.cyl_segs,
            location=(x, 0.0, rail_z + 0.13),
            mat=mats.titanium_dark,
            bevel_width=p.small_bevel,
            bevel_segments=p.bevel_segs,
        ),
    ]
    if p.include_pad_glow:
        parts.append(
            sb.create_torus_ring(
                f"{prefix}_PadGlow",
                0.30,
                0.012,
                major_segments=p.torus_major_segs,
                minor_segments=p.torus_minor_segs,
                location=(x, 0.0, rail_z + 0.165),
                mat=emit,
            )
        )
    return parts


def _build_emitter(x: float, gate_z: float, rail_z: float, mats: BenchMaterials, p: LODProfile) -> bpy.types.Object:
    rot_x = (0.0, math.radians(90.0), 0.0)
    parts = [
        sb.create_cylinder(
            "Emitter_Body",
            0.52,
            0.65,
            segments=p.cyl_segs,
            location=(x - 0.12, 0.0, gate_z),
            rotation=rot_x,
            mat=mats.obsidian,
            bevel_width=p.main_bevel,
            bevel_segments=p.bevel_segs,
            radius_top=0.38,
        ),
        sb.create_hollow_annulus(
            "Emitter_Collar",
            0.58,
            0.40,
            0.14,
            segments=p.ring_segs,
            location=(x + 0.22, 0.0, gate_z),
            rotation=rot_x,
            mat=mats.titanium_bright,
            bevel_width=p.main_bevel,
            bevel_segments=p.bevel_segs,
        ),
        sb.create_torus_ring(
            "Emitter_Aperture",
            0.36,
            0.020,
            major_segments=p.torus_major_segs,
            minor_segments=p.torus_minor_segs,
            location=(x + 0.30, 0.0, gate_z),
            rotation=rot_x,
            mat=mats.em_amber,
        ),
    ]
    packet_offsets = (0.48, 0.72, 0.96) if p.lod == 0 else (0.60,)
    for idx, dx in enumerate(packet_offsets):
        parts.append(
            sb.create_torus_ring(
                f"Emitter_Packet_{idx}",
                0.15,
                0.011,
                major_segments=p.torus_major_segs,
                minor_segments=p.torus_minor_segs,
                location=(x + dx, 0.0, gate_z),
                rotation=rot_x,
                mat=mats.em_amber,
            )
        )
    parts.extend(_pad("Emitter", x, rail_z, mats, mats.em_amber, p))
    return sb.join_objects_into("Emitter_GitDiff", parts, origin=(x, 0.0, gate_z))


def _build_gate_0(x: float, gate_z: float, rail_z: float, mats: BenchMaterials, p: LODProfile) -> bpy.types.Object:
    """Octagonal dual-shutter iris (Forge / Policy / Hooks guard)."""
    rot_x = (0.0, math.radians(90.0), 0.0)
    parts = [
        sb.create_hollow_annulus(
            "G0_OctCollar",
            1.12,
            0.88,
            0.16,
            segments=8,
            location=(x, 0.0, gate_z),
            rotation=rot_x,
            mat=mats.titanium_dark,
            bevel_width=p.main_bevel,
            bevel_segments=p.bevel_segs,
        ),
        sb.create_torus_ring(
            "G0_Glow",
            0.80,
            0.016,
            major_segments=p.torus_major_segs,
            minor_segments=p.torus_minor_segs,
            location=(x, 0.0, gate_z),
            rotation=rot_x,
            mat=mats.em_cyan,
        ),
    ]
    if p.detail_level > 0:
        parts.append(
            sb.create_hollow_annulus(
                "G0_OctTrim",
                1.16,
                1.08,
                0.06,
                segments=8,
                location=(x, 0.0, gate_z),
                rotation=rot_x,
                mat=mats.titanium_bright,
                bevel_width=p.small_bevel,
                bevel_segments=p.bevel_segs,
            )
        )
    # Dual-shutter iris blades (upper-left & lower-right interlocking jaws)
    for jaw_idx, (dy, dz, tilt) in enumerate(((-0.50, 0.24, 24.0), (0.50, -0.24, -24.0))):
        parts.append(
            sb.create_box(
                f"G0_IrisBlade_{jaw_idx}",
                (0.06, 0.42, 0.86),
                location=(x, dy, gate_z + dz),
                rotation=(math.radians(tilt), 0.0, 0.0),
                mat=mats.obsidian,
                bevel_width=p.small_bevel,
                bevel_segments=p.bevel_segs,
            )
        )
        parts.append(
            sb.create_box(
                f"G0_IrisEdge_{jaw_idx}",
                (0.07, 0.025, 0.80),
                location=(x, dy * 0.62, gate_z + dz * 0.62),
                rotation=(math.radians(tilt), 0.0, 0.0),
                mat=mats.em_cyan,
                bevel_width=0.0,
            )
        )
    # 4 cardinal clamp lugs (LOD 0)
    if p.detail_level > 0:
        for lug_i in range(4):
            ang = math.pi * 0.25 + lug_i * (math.pi * 0.5)
            parts.append(
                sb.create_box(
                    f"G0_Lug_{lug_i}",
                    (0.20, 0.10, 0.10),
                    location=(x, math.cos(ang) * 1.09, gate_z + math.sin(ang) * 1.09),
                    rotation=(ang, 0.0, 0.0),
                    mat=mats.obsidian,
                    bevel_width=p.small_bevel,
                    bevel_segments=p.bevel_segs,
                )
            )
    parts.extend(_pad("G0", x, rail_z, mats, mats.em_cyan, p))
    return sb.join_objects_into("Gate_0_Forge", parts, origin=(x, 0.0, gate_z))


def _build_gate_1(x: float, gate_z: float, rail_z: float, mats: BenchMaterials, p: LODProfile) -> bpy.types.Object:
    """Split-prism ring with BLAKE2b reticle & MAR balance beam."""
    rot_x = (0.0, math.radians(90.0), 0.0)
    parts = [
        sb.create_hollow_annulus(
            "G1_Collar",
            1.14,
            0.90,
            0.16,
            segments=p.ring_segs,
            location=(x, 0.0, gate_z),
            rotation=rot_x,
            mat=mats.titanium_dark,
            bevel_width=p.main_bevel,
            bevel_segments=p.bevel_segs,
        ),
        sb.create_hollow_annulus(
            "G1_GlassRing",
            0.88,
            0.66,
            0.09,
            segments=p.ring_segs,
            location=(x, 0.0, gate_z),
            rotation=rot_x,
            mat=mats.glass,
            bevel_width=p.small_bevel,
            bevel_segments=p.bevel_segs,
        ),
        sb.create_torus_ring(
            "G1_Glow",
            0.64,
            0.016,
            major_segments=p.torus_major_segs,
            minor_segments=p.torus_minor_segs,
            location=(x, 0.0, gate_z),
            rotation=rot_x,
            mat=mats.em_cyan,
        ),
        # Split prism wedges inside bore
        sb.create_box(
            "G1_SplitPrismA",
            (0.08, 0.42, 0.50),
            location=(x - 0.05, 0.24, gate_z + 0.10),
            rotation=(math.radians(16.0), math.radians(24.0), math.radians(10.0)),
            mat=mats.glass,
            bevel_width=p.small_bevel,
            bevel_segments=p.bevel_segs,
        ),
        sb.create_box(
            "G1_SplitPrismB",
            (0.08, 0.42, 0.50),
            location=(x + 0.05, -0.24, gate_z - 0.10),
            rotation=(math.radians(-16.0), math.radians(-24.0), math.radians(-10.0)),
            mat=mats.glass,
            bevel_width=p.small_bevel,
            bevel_segments=p.bevel_segs,
        ),
        # MAR balance beam across top arc
        sb.create_box(
            "G1_MarBeam",
            (0.08, 1.36, 0.055),
            location=(x, 0.0, gate_z + 0.96),
            rotation=(math.radians(10.0), 0.0, 0.0),
            mat=mats.titanium_bright,
            bevel_width=p.small_bevel,
            bevel_segments=p.bevel_segs,
        ),
        sb.create_box(
            "G1_MarTipRose",
            (0.10, 0.14, 0.08),
            location=(x, -0.66, gate_z + 0.85),
            rotation=(math.radians(10.0), 0.0, 0.0),
            mat=mats.em_rose,
            bevel_width=0.0,
        ),
    ]
    parts.extend(_pad("G1", x, rail_z, mats, mats.em_rose, p))
    return sb.join_objects_into("Gate_1_AST", parts, origin=(x, 0.0, gate_z))


def _build_probe_coverage(x: float, gate_z: float, rail_z: float, mats: BenchMaterials, p: LODProfile) -> bpy.types.Object:
    """Low-profile pre-mutation collimator slit / sieve disc."""
    rot_x = (0.0, math.radians(90.0), 0.0)
    parts = [
        sb.create_hollow_annulus(
            "Cov_Outer",
            0.90,
            0.66,
            0.12,
            segments=p.ring_segs,
            location=(x, 0.0, gate_z),
            rotation=rot_x,
            mat=mats.titanium_dark,
            bevel_width=p.main_bevel,
            bevel_segments=p.bevel_segs,
        ),
        # Inner sieve disc ring
        sb.create_hollow_annulus(
            "Cov_SieveRing",
            0.54,
            0.34,
            0.05,
            segments=p.ring_segs,
            location=(x, 0.0, gate_z),
            rotation=rot_x,
            mat=mats.titanium_bright,
            bevel_width=0.0,
        ),
        sb.create_torus_ring(
            "Cov_ApertureGlow",
            0.33,
            0.013,
            major_segments=p.torus_major_segs,
            minor_segments=p.torus_minor_segs,
            location=(x, 0.0, gate_z),
            rotation=rot_x,
            mat=mats.em_cyan,
        ),
    ]
    # Radial sieve vanes bridging outer collar and inner disc
    vane_count = 6 if p.detail_level > 0 else 3
    for vane_i in range(vane_count):
        ang = vane_i * (2.0 * math.pi / vane_count)
        parts.append(
            sb.create_box(
                f"Cov_Vane_{vane_i}",
                (0.05, 0.18, 0.035),
                location=(x, math.cos(ang) * 0.59, gate_z + math.sin(ang) * 0.59),
                rotation=(ang, 0.0, 0.0),
                mat=mats.titanium_bright,
                bevel_width=0.0,
            )
        )
    parts.append(
        sb.create_box(
            "Cov_StatusBar",
            (0.14, 0.24, 0.04),
            location=(x, 0.0, gate_z + 0.92),
            mat=mats.em_amber,
            bevel_width=0.0,
        )
    )
    parts.extend(_pad("Cov", x, rail_z, mats, mats.em_cyan, p))
    return sb.join_objects_into("Probe_Coverage", parts, origin=(x, 0.0, gate_z))


def _build_gate_2(x: float, gate_z: float, rail_z: float, mats: BenchMaterials, p: LODProfile) -> bpy.types.Object:
    """Icosahedral AST crystal core suspended inside a 3-emitter gimbal ring."""
    rot_x = (0.0, math.radians(90.0), 0.0)
    parts = [
        sb.create_hollow_annulus(
            "G2_GimbalOuter",
            1.22,
            1.00,
            0.16,
            segments=p.ring_segs,
            location=(x, 0.0, gate_z),
            rotation=rot_x,
            mat=mats.titanium_dark,
            bevel_width=p.main_bevel,
            bevel_segments=p.bevel_segs,
        ),
        sb.create_torus_ring(
            "G2_GimbalInner",
            0.84,
            0.022,
            major_segments=p.torus_major_segs,
            minor_segments=p.torus_minor_segs,
            location=(x, 0.0, gate_z),
            rotation=(math.radians(24.0), math.radians(66.0), 0.0),
            mat=mats.titanium_bright,
        ),
        # Suspended AST icosahedral glass prism + glowing inner core
        sb.create_icosphere(
            "G2_CrystalOuter",
            radius=0.42,
            subdivisions=1,
            location=(x, 0.0, gate_z),
            rotation=(math.radians(15.0), math.radians(22.0), math.radians(10.0)),
            mat=mats.glass,
            smooth=p.detail_level == 0,
        ),
        sb.create_icosphere(
            "G2_CrystalCore",
            radius=0.20,
            subdivisions=1,
            location=(x, 0.0, gate_z),
            rotation=(math.radians(15.0), math.radians(22.0), math.radians(10.0)),
            mat=mats.em_cyan,
            smooth=p.detail_level == 0,
        ),
    ]
    # 3 emitter pods spaced 120 deg around gimbal aiming inward at the AST crystal
    center = Vector((x, 0.0, gate_z))
    for pod_i in range(3):
        ang = pod_i * (2.0 * math.pi / 3.0) + math.pi / 6.0
        pod_pos = Vector((x, math.cos(ang) * 0.96, gate_z + math.sin(ang) * 0.96))
        aim_pt = center + (pod_pos - center).normalized() * 0.44
        if p.detail_level > 0:
            parts.append(
                sb.create_box(
                    f"G2_EmitterPod_{pod_i}",
                    (0.18, 0.14, 0.14),
                    location=pod_pos,
                    rotation=(ang, 0.0, 0.0),
                    mat=mats.obsidian,
                    bevel_width=p.small_bevel,
                    bevel_segments=p.bevel_segs,
                )
            )
        parts.append(
            sb.create_cylinder_between(
                f"G2_Laser_{pod_i}",
                pod_pos,
                aim_pt,
                radius=0.014,
                mat=mats.em_emerald if pod_i != 2 else mats.em_rose,
                segments=max(5, p.cyl_segs // 2),
            )
        )
    parts.extend(_pad("G2", x, rail_z, mats, mats.em_cyan, p))
    return sb.join_objects_into("Gate_2_Mutation", parts, origin=(x, 0.0, gate_z))


def _build_gate_3a(x: float, gate_z: float, rail_z: float, mats: BenchMaterials, p: LODProfile) -> bpy.types.Object:
    """200-port diffraction ring / twin-comparator fuzzer stage."""
    rot_x = (0.0, math.radians(90.0), 0.0)
    parts = [
        sb.create_hollow_annulus(
            "G3A_RingFront",
            1.14,
            0.90,
            0.09,
            segments=p.ring_segs,
            location=(x - 0.09, 0.0, gate_z),
            rotation=rot_x,
            mat=mats.titanium_dark,
            bevel_width=p.main_bevel,
            bevel_segments=p.bevel_segs,
        ),
        sb.create_torus_ring(
            "G3A_GlowA",
            0.86,
            0.015,
            major_segments=p.torus_major_segs,
            minor_segments=p.torus_minor_segs,
            location=(x - 0.09, 0.0, gate_z),
            rotation=rot_x,
            mat=mats.em_emerald,
        ),
    ]
    if p.detail_level > 0:
        parts.extend(
            [
                sb.create_hollow_annulus(
                    "G3A_RingRear",
                    1.14,
                    0.90,
                    0.09,
                    segments=p.ring_segs,
                    location=(x + 0.09, 0.0, gate_z),
                    rotation=rot_x,
                    mat=mats.titanium_bright,
                    bevel_width=p.main_bevel,
                    bevel_segments=p.bevel_segs,
                ),
                sb.create_torus_ring(
                    "G3A_GlowB",
                    0.86,
                    0.015,
                    major_segments=p.torus_major_segs,
                    minor_segments=p.torus_minor_segs,
                    location=(x + 0.09, 0.0, gate_z),
                    rotation=rot_x,
                    mat=mats.em_emerald,
                ),
            ]
        )
    # Radial port array representing the 200-port differential fuzzing matrix
    for port_i in range(p.fuzz_ports):
        ang = 2.0 * math.pi * port_i / p.fuzz_ports
        parts.append(
            sb.create_box(
                f"G3A_Port_{port_i}",
                (0.08, 0.09, 0.022),
                location=(x, math.cos(ang) * 0.96, gate_z + math.sin(ang) * 0.96),
                rotation=(ang, 0.0, 0.0),
                mat=mats.em_emerald if port_i % 5 == 0 else mats.titanium_bright,
                bevel_width=0.0,
            )
        )
    parts.extend(_pad("G3A", x, rail_z, mats, mats.em_emerald, p))
    return sb.join_objects_into("Gate_3A_Fuzz", parts, origin=(x, 0.0, gate_z))


def _build_gate_3b(x: float, gate_z: float, rail_z: float, mats: BenchMaterials, p: LODProfile) -> bpy.types.Object:
    """Twin-caliper phase stabiliser / 30-round Mann-Whitney U latency gate."""
    rot_x = (0.0, math.radians(90.0), 0.0)
    parts = [
        sb.create_hollow_annulus(
            "G3B_Collar",
            1.10,
            0.88,
            0.14,
            segments=p.ring_segs,
            location=(x, 0.0, gate_z),
            rotation=rot_x,
            mat=mats.titanium_dark,
            bevel_width=p.main_bevel,
            bevel_segments=p.bevel_segs,
        ),
        sb.create_torus_ring(
            "G3B_PhaseRing",
            0.78,
            0.016,
            major_segments=p.torus_major_segs,
            minor_segments=p.torus_minor_segs,
            location=(x, 0.0, gate_z),
            rotation=rot_x,
            mat=mats.em_emerald,
        ),
    ]
    # Twin parallel timing caliper rails straddling the beam axis
    for side_idx, y_off in enumerate((-0.44, 0.44)):
        parts.append(
            sb.create_box(
                f"G3B_CaliperRail_{side_idx}",
                (0.74, 0.07, 0.11),
                location=(x, y_off, gate_z),
                mat=mats.titanium_bright,
                bevel_width=p.small_bevel,
                bevel_segments=p.bevel_segs,
            )
        )
        parts.append(
            sb.create_box(
                f"G3B_CaliperStrip_{side_idx}",
                (0.68, 0.022, 0.022),
                location=(x, y_off * 0.88, gate_z),
                mat=mats.em_cyan,
                bevel_width=0.0,
            )
        )
    parts.extend(_pad("G3B", x, rail_z, mats, mats.em_emerald, p))
    return sb.join_objects_into("Gate_3B_Stat", parts, origin=(x, 0.0, gate_z))


def _build_quarantine_trap(
    trap_pos: Vector, mats: BenchMaterials, p: LODProfile
) -> bpy.types.Object:
    """Foreground rose containment ring + baffle fins + fractured counterfeit shards."""
    parts = [
        sb.create_hollow_annulus(
            "Trap_Base",
            0.74,
            0.44,
            0.12,
            segments=p.ring_segs,
            location=trap_pos,
            mat=mats.obsidian,
            bevel_width=p.main_bevel,
            bevel_segments=p.bevel_segs,
        ),
        sb.create_cylinder(
            "Trap_Floor",
            0.42,
            0.03,
            segments=p.cyl_segs,
            location=(trap_pos.x, trap_pos.y, trap_pos.z - 0.03),
            mat=mats.titanium_dark,
            bevel_width=0.0,
        ),
        sb.create_torus_ring(
            "Trap_GlowOuter",
            0.60,
            0.018,
            major_segments=p.torus_major_segs,
            minor_segments=p.torus_minor_segs,
            location=(trap_pos.x, trap_pos.y, trap_pos.z + 0.07),
            mat=mats.em_rose,
        ),
    ]
    if p.detail_level > 0:
        parts.append(
            sb.create_torus_ring(
                "Trap_GlowInner",
                0.34,
                0.012,
                major_segments=p.torus_major_segs,
                minor_segments=p.torus_minor_segs,
                location=(trap_pos.x, trap_pos.y, trap_pos.z + 0.03),
                mat=mats.em_rose,
            )
        )
    fin_count = 6 if p.detail_level > 0 else 3
    for fin_i in range(fin_count):
        ang = 2.0 * math.pi * fin_i / fin_count
        parts.append(
            sb.create_box(
                f"Trap_Fin_{fin_i}",
                (0.13, 0.05, 0.15),
                location=(trap_pos.x + math.cos(ang) * 0.70, trap_pos.y + math.sin(ang) * 0.70, trap_pos.z + 0.03),
                rotation=(0.0, 0.0, ang),
                mat=mats.titanium_bright,
                bevel_width=p.small_bevel,
                bevel_segments=p.bevel_segs,
            )
        )
    # Deterministic fractured rose shards hovering over the trap
    shard_specs = [
        ((0.00, 0.00, 0.42), (0.18, 0.11, 0.09), (0.4, 0.7, 0.2)),
        ((-0.16, 0.10, 0.56), (0.12, 0.07, 0.08), (1.1, 0.3, 0.8)),
        ((0.17, -0.09, 0.52), (0.13, 0.08, 0.07), (0.2, 1.2, 0.5)),
        ((0.03, 0.08, 0.26), (0.11, 0.07, 0.09), (0.8, 0.4, 1.3)),
    ]
    for s_idx, (off, scl, rot) in enumerate(shard_specs[: p.shard_count]):
        shard = sb.create_icosphere(
            f"Trap_Shard_{s_idx}",
            radius=1.0,
            subdivisions=1,
            location=(trap_pos.x + off[0], trap_pos.y + off[1], trap_pos.z + off[2]),
            rotation=rot,
            mat=mats.em_rose,
            smooth=p.detail_level == 0,
        )
        shard.scale = scl
        parts.append(shard)
    return sb.join_objects_into("Quarantine_Trap", parts, origin=trap_pos)


def _build_receipt_seal(x: float, gate_z: float, rail_z: float, mats: BenchMaterials, p: LODProfile) -> bpy.types.Object:
    """Hexagonal armored receipt vault & luminous merge-receipt seal core."""
    base_z = rail_z + 0.12
    parts = [
        sb.create_cylinder(
            "Seal_Plinth",
            1.18,
            0.14,
            segments=6,
            location=(x, 0.0, base_z),
            mat=mats.obsidian,
            bevel_width=p.main_bevel,
            bevel_segments=p.bevel_segs,
        ),
        sb.create_cylinder(
            "Seal_Mount",
            0.88,
            0.14,
            segments=6,
            location=(x, 0.0, base_z + 0.14),
            mat=mats.titanium_dark,
            bevel_width=p.small_bevel,
            bevel_segments=p.bevel_segs,
        ),
        sb.create_icosphere(
            "Seal_Core",
            radius=0.34,
            subdivisions=2 if p.lod == 0 else 1,
            location=(x, 0.0, gate_z),
            mat=mats.em_emerald,
            smooth=True,
        ),
        sb.create_torus_ring(
            "Seal_Gyro",
            0.52,
            0.020,
            major_segments=p.torus_major_segs,
            minor_segments=p.torus_minor_segs,
            location=(x, 0.0, gate_z),
            rotation=(math.radians(48.0), math.radians(22.0), 0.0),
            mat=mats.titanium_bright,
        ),
        sb.create_cylinder(
            "Seal_CrownLower",
            0.84,
            0.14,
            segments=6,
            location=(x, 0.0, gate_z + 0.72),
            rotation=(0.0, 0.0, math.pi / 6.0),
            mat=mats.titanium_dark,
            bevel_width=p.main_bevel,
            bevel_segments=p.bevel_segs,
        ),
        sb.create_cylinder(
            "Seal_CrownCap",
            0.54,
            0.10,
            segments=6,
            location=(x, 0.0, gate_z + 0.84),
            rotation=(0.0, 0.0, math.pi / 6.0),
            mat=mats.obsidian,
            bevel_width=p.small_bevel,
            bevel_segments=p.bevel_segs,
        ),
    ]
    if p.detail_level > 0:
        parts.append(
            sb.create_torus_ring(
                "Seal_CrownGlow",
                0.56,
                0.014,
                major_segments=p.torus_major_segs,
                minor_segments=p.torus_minor_segs,
                location=(x, 0.0, gate_z + 0.79),
                mat=mats.em_cyan,
            )
        )
    # Hexagonal armor pillars (leaving front/beam entry open for visibility)
    rib_count = 6 if p.detail_level > 0 else 3
    for sec_i in range(rib_count):
        ang = 2.0 * math.pi * sec_i / rib_count
        parts.append(
            sb.create_box(
                f"Seal_Rib_{sec_i}",
                (0.16, 0.14, 1.38),
                location=(x + math.cos(ang) * 0.82, math.sin(ang) * 0.82, gate_z - 0.08),
                rotation=(0.0, 0.0, ang),
                mat=mats.titanium_bright if sec_i % 2 == 0 else mats.obsidian,
                bevel_width=p.small_bevel,
                bevel_segments=p.bevel_segs,
            )
        )
    return sb.join_objects_into("Receipt_Seal", parts, origin=(x, 0.0, gate_z))


def _build_beam_rail(
    station_xs: dict[str, float],
    trap_pos: Vector,
    gate_z: float,
    rail_z: float,
    mats: BenchMaterials,
    p: LODProfile,
) -> bpy.types.Object:
    """Machined optical rail along +X plus segmented semantic laser beam."""
    rail_center_x = 0.60
    rail_len = 13.4
    parts = [
        sb.create_box(
            "Rail_Base",
            (rail_len, 1.30, 0.22),
            location=(rail_center_x, 0.0, rail_z - 0.11),
            mat=mats.obsidian,
            bevel_width=p.main_bevel,
            bevel_segments=p.bevel_segs,
        ),
        sb.create_box(
            "Rail_Spine",
            (rail_len - 0.30, 0.68, 0.10),
            location=(rail_center_x, 0.0, rail_z + 0.04),
            mat=mats.titanium_dark,
            bevel_width=p.small_bevel,
            bevel_segments=p.bevel_segs,
        ),
    ]
    if p.detail_level > 0:
        for y_side in (-0.42, 0.42):
            parts.append(
                sb.create_box(
                    f"Rail_Strip_{y_side}",
                    (rail_len - 0.50, 0.025, 0.025),
                    location=(rail_center_x, y_side, rail_z + 0.02),
                    mat=mats.em_cyan,
                    bevel_width=0.0,
                )
            )
    rib_xs = (-5.4, -4.5, -3.6, -2.7, -1.8, -0.3, 1.35, 3.1, 4.85, 6.65)
    if p.rail_rib_count < len(rib_xs):
        rib_xs = (-5.4, -1.8, 1.35, 6.65)[: p.rail_rib_count]
    for idx, rx in enumerate(rib_xs):
        parts.append(
            sb.create_box(
                f"Rail_Rib_{idx}",
                (0.09, 1.14, 0.08),
                location=(rx, 0.0, rail_z + 0.02),
                mat=mats.titanium_bright,
                bevel_width=p.small_bevel,
                bevel_segments=p.bevel_segs,
            )
        )

    beam_segs = max(6, p.cyl_segs // 2)
    x_emit = station_xs["Emitter_GitDiff"] + 0.30
    x_g1 = station_xs["Gate_1_AST"]
    x_g3a = station_xs["Gate_3A_Fuzz"]
    x_seal = station_xs["Receipt_Seal"] - 0.25

    parts.extend(
        [
            sb.create_cylinder_between(
                "Beam_InAmber",
                (x_emit, 0.0, gate_z),
                (x_g1, 0.0, gate_z),
                radius=0.032,
                mat=mats.em_amber,
                segments=beam_segs,
            ),
            sb.create_cylinder_between(
                "Beam_ExecCyan",
                (x_g1, 0.0, gate_z),
                (x_g3a, 0.0, gate_z),
                radius=0.032,
                mat=mats.em_cyan,
                segments=beam_segs,
            ),
            sb.create_cylinder_between(
                "Beam_VerifiedEmerald",
                (x_g3a, 0.0, gate_z),
                (x_seal, 0.0, gate_z),
                radius=0.032,
                mat=mats.em_emerald,
                segments=beam_segs,
            ),
            sb.create_cylinder_between(
                "Beam_DeflectRose",
                (x_g1, 0.0, gate_z),
                (trap_pos.x, trap_pos.y, trap_pos.z + 0.45),
                radius=0.024,
                mat=mats.em_rose,
                segments=beam_segs,
            ),
        ]
    )
    return sb.join_objects_into("Beam_Rail", parts, origin=(rail_center_x, 0.0, rail_z))


def build_bench_scene(lod: int) -> LODProfile:
    """Construct the Six-Gate Optical Bench scene for the requested LOD (0 or 1)."""
    if lod not in LOD_PROFILES:
        raise ValueError(f"Unsupported LOD {lod!r}; expected one of {sorted(LOD_PROFILES)}")
    p = LOD_PROFILES[lod]

    sb.reset_scene()
    mats = create_bench_materials()

    gate_z = 0.50
    rail_z = -1.16
    floor_z = -1.38
    trap_pos = Vector((-0.85, -1.70, -1.06))
    station_xs = {
        "Emitter_GitDiff": -5.40,
        "Gate_0_Forge": -3.60,
        "Gate_1_AST": -1.80,
        "Probe_Coverage": -0.30,
        "Gate_2_Mutation": 1.35,
        "Gate_3A_Fuzz": 3.10,
        "Gate_3B_Stat": 4.85,
        "Receipt_Seal": 6.65,
    }

    # Build stations in exact STATION_ORDER
    _build_emitter(station_xs["Emitter_GitDiff"], gate_z, rail_z, mats, p)
    _build_gate_0(station_xs["Gate_0_Forge"], gate_z, rail_z, mats, p)
    _build_gate_1(station_xs["Gate_1_AST"], gate_z, rail_z, mats, p)
    _build_probe_coverage(station_xs["Probe_Coverage"], gate_z, rail_z, mats, p)
    _build_gate_2(station_xs["Gate_2_Mutation"], gate_z, rail_z, mats, p)
    _build_gate_3a(station_xs["Gate_3A_Fuzz"], gate_z, rail_z, mats, p)
    _build_gate_3b(station_xs["Gate_3B_Stat"], gate_z, rail_z, mats, p)
    _build_quarantine_trap(trap_pos, mats, p)
    _build_receipt_seal(station_xs["Receipt_Seal"], gate_z, rail_z, mats, p)
    _build_beam_rail(station_xs, trap_pos, gate_z, rail_z, mats, p)

    # Low-poly obsidian floor plane (2 triangles)
    sb.add_studio_floor_plane(z=floor_z, size=24.0, segments=1, gltf_safe=True, name="Obsidian_Floor")
    return p


def _count_scene_stats() -> tuple[int, int]:
    """Return (total_triangles, mesh_object_count) for current scene."""
    tri_count = 0
    obj_count = 0
    for obj in bpy.context.scene.objects:
        if obj.type != "MESH":
            continue
        obj_count += 1
        obj.data.calc_loop_triangles()
        tri_count += len(obj.data.loop_triangles)
    return tri_count, obj_count


def export_bench_glb(out_dir: Path, lod: int) -> dict[str, object]:
    """Build and export one LOD GLB file, returning a JSON-serializable summary."""
    profile = build_bench_scene(lod)
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / profile.filename

    tri_count, obj_count = _count_scene_stats()
    if tri_count > profile.max_tris:
        raise RuntimeError(
            f"LOD {lod} triangle count {tri_count} exceeds budget {profile.max_tris}"
        )

    bpy.ops.export_scene.gltf(
        filepath=str(out_path),
        export_format="GLB",
        export_apply=True,
        export_yup=True,
        export_cameras=False,
        export_lights=False,
        export_texcoords=False,
        export_tangents=False,
        export_materials="EXPORT",
        export_shared_accessors=True,
        export_extras=True,
        export_animations=False,
        export_draco_mesh_compression_enable=False,
        export_meshopt_compression_enable=False,
    )

    out_bytes = out_path.stat().st_size
    if out_bytes > profile.max_bytes:
        raise RuntimeError(
            f"LOD {lod} GLB size {out_bytes} bytes exceeds budget {profile.max_bytes} bytes"
        )

    return {
        "lod": lod,
        "filepath": str(out_path),
        "triangles": tri_count,
        "objects": obj_count,
        "bytes": out_bytes,
    }


def _parse_args(argv: list[str]) -> argparse.Namespace:
    if "--" in argv:
        cli_args = argv[argv.index("--") + 1 :]
    else:
        cli_args = []
    parser = argparse.ArgumentParser(description="Build Cordis Six-Gate Optical Bench GLB.")
    parser.add_argument("--out", type=Path, default=DEFAULT_OUT_DIR, help="Output directory for GLB files")
    parser.add_argument("--lod", choices=["0", "1", "all"], default="0", help="LOD level to export (0, 1, or all)")
    return parser.parse_args(cli_args)


def main() -> int:
    args = _parse_args(sys.argv)
    lods = [0, 1] if args.lod == "all" else [int(args.lod)]
    summaries = []
    for lod in lods:
        summary = export_bench_glb(args.out, lod)
        summaries.append(summary)
        print(json.dumps(summary))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
