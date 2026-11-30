"""Shared Blender 5.2 geometry, material, lighting, and scene builders for Cordis 3D assets.

Used by both:
  - ``web/scripts/render_3d_assets.py`` (studio-lit EEVEE PNG/WebP renders)
  - ``web/scripts/build_bench_glb.py`` (Six-Gate Optical Bench glTF/GLB export)
"""

from __future__ import annotations

import math
from typing import Sequence

import bmesh
import bpy
from mathutils import Matrix, Vector

# ---------------------------------------------------------------------------
# Paths & Palette (matched to web/styles.css)
# ---------------------------------------------------------------------------

HEX_OBSIDIAN = "#05080f"
HEX_SURFACE = "#0b101b"
HEX_ELEVATED = "#111827"
HEX_TITANIUM = "#64748b"
HEX_STEEL_LIGHT = "#94a3b8"
HEX_CYAN = "#22d3ee"
HEX_EMERALD = "#10b981"
HEX_ROSE = "#f43f5e"
HEX_AMBER = "#f59e0b"
HEX_VIOLET = "#a78bfa"

# Case File (v3) editorial photography palette
HEX_PAPER_SWEEP = "#efe9dc"
HEX_CASE_RED = "#b4231f"
HEX_CASE_GREEN = "#1f6b4e"
HEX_CASE_AMBER = "#a86412"
HEX_ALUMINIUM_6061 = "#c8cdd2"
HEX_BLACK_ANODISED = "#1b1d21"
HEX_POLISHED_BRASS = "#d4af5a"
HEX_BOROSILICATE = "#f4f8f6"
HEX_WHITE_CERAMIC = "#f1eee7"
HEX_STEEL_RAIL = "#8e959e"


def srgb_to_linear(c: float) -> float:
    """Convert a single sRGB channel [0, 1] to linear RGB for Blender shaders."""
    if c <= 0.04045:
        return c / 12.92
    return ((c + 0.055) / 1.055) ** 2.4


def hex_to_linear_rgba(hex_color: str, alpha: float = 1.0) -> tuple[float, float, float, float]:
    """Convert a hex color string like '#22d3ee' into linear RGBA."""
    h = hex_color.lstrip("#")
    r, g, b = (int(h[i : i + 2], 16) / 255.0 for i in (0, 2, 4))
    return (srgb_to_linear(r), srgb_to_linear(g), srgb_to_linear(b), alpha)


def hex_to_linear_rgb(hex_color: str) -> tuple[float, float, float]:
    """Convert a hex color string into linear RGB."""
    r, g, b, _ = hex_to_linear_rgba(hex_color)
    return (r, g, b)


# ---------------------------------------------------------------------------
# Scene Reset, Render Settings, & Compositor
# ---------------------------------------------------------------------------


def reset_scene() -> bpy.types.Scene:
    """Clear all objects, meshes, materials, lights, and cameras cleanly."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    if scene.world is None:
        scene.world = bpy.data.worlds.new("CordisWorld")
    return scene


def configure_render(
    scene: bpy.types.Scene,
    width: int,
    height: int,
    samples: int = 64,
    exposure: float = 0.15,
    bloom_strength: float = 0.28,
    bloom_threshold: float = 1.25,
    file_format: str = "PNG",
) -> None:
    """Configure Blender 5.2 EEVEE with raytracing, AgX tone mapping, and glare bloom."""
    scene.render.engine = "BLENDER_EEVEE"
    scene.render.resolution_x = width
    scene.render.resolution_y = height
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = file_format
    if file_format == "WEBP":
        scene.render.image_settings.color_mode = "RGBA"
        scene.render.image_settings.quality = 86
    else:
        scene.render.image_settings.color_mode = "RGBA"
        scene.render.image_settings.color_depth = "8"
        scene.render.image_settings.compression = 15

    eevee = scene.eevee
    eevee.taa_render_samples = samples
    eevee.use_raytracing = True
    eevee.use_shadows = True
    eevee.use_volumetric_shadows = False
    eevee.gi_diffuse_bounces = 2
    eevee.volumetric_samples = 32
    eevee.volumetric_tile_size = "4"

    # AgX Color Management for Apple/Stripe hardware sheen without clipping highlights
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Medium High Contrast"
    scene.view_settings.exposure = exposure

    # Blender 5.2 Compositor node group for controlled optical bloom
    comp = bpy.data.node_groups.new("CordisCompositor", "CompositorNodeTree")
    scene.compositing_node_group = comp
    comp.interface.new_socket(name="Image", in_out="OUTPUT", socket_type="NodeSocketColor")

    rl = comp.nodes.new("CompositorNodeRLayers")
    rl.location = (-300, 0)

    glare = comp.nodes.new("CompositorNodeGlare")
    glare.location = (0, 0)
    glare.inputs["Type"].default_value = "Bloom"
    glare.inputs["Quality"].default_value = "High"
    glare.inputs["Threshold"].default_value = bloom_threshold
    glare.inputs["Smoothness"].default_value = 0.35
    glare.inputs["Strength"].default_value = bloom_strength
    glare.inputs["Size"].default_value = 0.62

    out = comp.nodes.new("NodeGroupOutput")
    out.location = (300, 0)

    comp.links.new(rl.outputs["Image"], glare.inputs["Image"])
    comp.links.new(glare.outputs["Image"], out.inputs["Image"])


def setup_world(
    scene: bpy.types.Scene,
    bg_hex: str = HEX_OBSIDIAN,
    bg_strength: float = 1.0,
    volume_density: float = 0.0,
    volume_anisotropy: float = 0.55,
) -> None:
    """Configure deep obsidian world backdrop and optional subtle optical haze."""
    world = scene.world
    if world.node_tree is None:
        world.use_nodes = True
    nt = world.node_tree
    nt.nodes.clear()

    out = nt.nodes.new("ShaderNodeOutputWorld")
    out.location = (300, 0)

    bg = nt.nodes.new("ShaderNodeBackground")
    bg.location = (0, 80)
    bg.inputs["Color"].default_value = hex_to_linear_rgba(bg_hex)
    bg.inputs["Strength"].default_value = bg_strength
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])

    if volume_density > 0.0:
        vol = nt.nodes.new("ShaderNodeVolumeScatter")
        vol.location = (0, -100)
        vol.inputs["Color"].default_value = hex_to_linear_rgba("#1e293b")
        vol.inputs["Density"].default_value = volume_density
        vol.inputs["Anisotropy"].default_value = volume_anisotropy
        nt.links.new(vol.outputs["Volume"], out.inputs["Volume"])


# ---------------------------------------------------------------------------
# Material Library
# ---------------------------------------------------------------------------


def _new_material(name: str) -> tuple[bpy.types.Material, bpy.types.NodeTree, bpy.types.Node]:
    mat = bpy.data.materials.new(name)
    if mat.node_tree is None:
        mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    return mat, nt, bsdf


def make_brushed_titanium(
    name: str,
    hex_color: str = "#334155",
    metallic: float = 0.94,
    roughness: float = 0.24,
    anisotropic: float = 0.45,
    gltf_safe: bool = False,
) -> bpy.types.Material:
    """Dark brushed titanium / anodized hardware metal with micro-machined sheen."""
    mat, nt, bsdf = _new_material(name)
    bsdf.inputs["Base Color"].default_value = hex_to_linear_rgba(hex_color)
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = roughness
    if gltf_safe:
        return mat

    bsdf.inputs["Anisotropic"].default_value = anisotropic
    bsdf.inputs["Coat Weight"].default_value = 0.15
    bsdf.inputs["Coat Roughness"].default_value = 0.12

    # Subtle directional micro-noise bump for studio brushed-metal highlights
    tex_coord = nt.nodes.new("ShaderNodeTexCoord")
    mapping = nt.nodes.new("ShaderNodeMapping")
    mapping.inputs["Scale"].default_value = (4.0, 60.0, 4.0)
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 18.0
    noise.inputs["Detail"].default_value = 6.0
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.035

    nt.links.new(tex_coord.outputs["Object"], mapping.inputs["Vector"])
    nt.links.new(mapping.outputs["Vector"], noise.inputs["Vector"])
    nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def make_matte_obsidian_armor(
    name: str,
    hex_color: str = "#0d1320",
    roughness: float = 0.42,
    metallic: float = 0.35,
    gltf_safe: bool = False,
) -> bpy.types.Material:
    """Matte stealth-ceramic / dark anodized armor plate material."""
    mat, nt, bsdf = _new_material(name)
    bsdf.inputs["Base Color"].default_value = hex_to_linear_rgba(hex_color)
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = roughness
    if gltf_safe:
        return mat

    bsdf.inputs["Specular IOR Level"].default_value = 0.55
    bsdf.inputs["Coat Weight"].default_value = 0.08
    bsdf.inputs["Coat Roughness"].default_value = 0.25
    return mat


def make_studio_floor(name: str = "StudioFloor", gltf_safe: bool = False) -> bpy.types.Material:
    """Deep satin obsidian studio floor with refined soft specular response."""
    mat, nt, bsdf = _new_material(name)
    bsdf.inputs["Base Color"].default_value = hex_to_linear_rgba("#020409")
    bsdf.inputs["Metallic"].default_value = 0.08
    bsdf.inputs["Roughness"].default_value = 0.28
    if gltf_safe:
        return mat

    bsdf.inputs["Specular IOR Level"].default_value = 0.50
    bsdf.inputs["Coat Weight"].default_value = 0.16
    bsdf.inputs["Coat Roughness"].default_value = 0.22
    return mat


def make_frosted_glass(
    name: str,
    tint_hex: str = "#bae6fd",
    roughness: float = 0.10,
    transmission: float = 0.88,
    alpha: float = 0.48,
    emission_hex: str | None = None,
    emission_strength: float = 0.0,
    gltf_safe: bool = False,
) -> bpy.types.Material:
    """Optical frosted glass (EEVEE refraction or glTF-safe alpha blend)."""
    mat, nt, bsdf = _new_material(name)
    mat.surface_render_method = "BLENDED"
    bsdf.inputs["Base Color"].default_value = hex_to_linear_rgba(tint_hex)
    bsdf.inputs["Metallic"].default_value = 0.0
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Alpha"].default_value = alpha

    if not gltf_safe:
        mat.use_raytrace_refraction = True
        mat.show_transparent_back = False
        bsdf.inputs["IOR"].default_value = 1.52
        bsdf.inputs["Transmission Weight"].default_value = transmission
        bsdf.inputs["Coat Weight"].default_value = 0.65
        bsdf.inputs["Coat Roughness"].default_value = 0.04
        bsdf.inputs["Thin Film Thickness"].default_value = 380.0
        bsdf.inputs["Thin Film IOR"].default_value = 1.38

    if emission_hex and emission_strength > 0.0:
        bsdf.inputs["Emission Color"].default_value = hex_to_linear_rgba(emission_hex)
        bsdf.inputs["Emission Strength"].default_value = emission_strength
    return mat


def make_emission(
    name: str,
    hex_color: str,
    strength: float = 8.0,
    alpha: float = 1.0,
    gltf_safe: bool = False,
) -> bpy.types.Material:
    """Clean luminous emission material (supports translucent outer energy sheaths)."""
    mat, nt, bsdf = _new_material(name)
    if gltf_safe:
        bsdf.inputs["Base Color"].default_value = hex_to_linear_rgba("#000000")
        bsdf.inputs["Metallic"].default_value = 0.0
        bsdf.inputs["Roughness"].default_value = 0.25
    else:
        bsdf.inputs["Base Color"].default_value = hex_to_linear_rgba(hex_color)
        bsdf.inputs["Roughness"].default_value = 0.15
    bsdf.inputs["Emission Color"].default_value = hex_to_linear_rgba(hex_color)
    bsdf.inputs["Emission Strength"].default_value = strength
    if alpha < 1.0:
        mat.surface_render_method = "BLENDED"
        bsdf.inputs["Alpha"].default_value = alpha
    return mat


def make_beam_gradient(
    name: str,
    hex_start: str,
    hex_end: str,
    strength: float = 10.0,
    alpha: float = 1.0,
) -> bpy.types.Material:
    """Linearly shaded glowing beam along local Z (for cylinders rotated along beam axis)."""
    mat, nt, bsdf = _new_material(name)
    nt.nodes.clear()

    out = nt.nodes.new("ShaderNodeOutputMaterial")
    out.location = (450, 0)

    tex = nt.nodes.new("ShaderNodeTexCoord")
    tex.location = (-450, 0)
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    sep.location = (-260, 0)
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.location = (-60, 0)
    ramp.color_ramp.elements[0].position = 0.0
    ramp.color_ramp.elements[0].color = hex_to_linear_rgba(hex_start)
    ramp.color_ramp.elements[1].position = 1.0
    ramp.color_ramp.elements[1].color = hex_to_linear_rgba(hex_end)

    emis = nt.nodes.new("ShaderNodeEmission")
    emis.location = (180, 60)
    emis.inputs["Strength"].default_value = strength

    nt.links.new(tex.outputs["Generated"], sep.inputs["Vector"])
    nt.links.new(sep.outputs["Z"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], emis.inputs["Color"])

    if alpha < 1.0:
        mat.surface_render_method = "BLENDED"
        transp = nt.nodes.new("ShaderNodeBsdfTransparent")
        transp.location = (180, -80)
        mix = nt.nodes.new("ShaderNodeMixShader")
        mix.location = (320, 0)
        mix.inputs["Fac"].default_value = alpha
        nt.links.new(transp.outputs["BSDF"], mix.inputs[1])
        nt.links.new(emis.outputs["Emission"], mix.inputs[2])
        nt.links.new(mix.outputs["Shader"], out.inputs["Surface"])
    else:
        nt.links.new(emis.outputs["Emission"], out.inputs["Surface"])
    return mat


# ---------------------------------------------------------------------------
# Case File (v3) Physical Hardware & Paper Sweep Materials
# ---------------------------------------------------------------------------


def make_paper_sweep(
    name: str = "PaperSweep",
    hex_color: str = HEX_PAPER_SWEEP,
    roughness: float = 0.85,
) -> bpy.types.Material:
    """Seamless warm paper sweep material (matte, no texture maps)."""
    mat, _, bsdf = _new_material(name)
    bsdf.inputs["Base Color"].default_value = hex_to_linear_rgba(hex_color)
    bsdf.inputs["Metallic"].default_value = 0.0
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Specular IOR Level"].default_value = 0.15
    return mat


def make_brushed_aluminium_6061(
    name: str = "M_Al6061",
    hex_color: str = HEX_ALUMINIUM_6061,
    metallic: float = 1.0,
    roughness: float = 0.38,
    anisotropic: float = 0.45,
) -> bpy.types.Material:
    """Brushed 6061 aluminium (metallic 1.0, roughness 0.38) with fine linear grain."""
    mat, nt, bsdf = _new_material(name)
    bsdf.inputs["Base Color"].default_value = hex_to_linear_rgba(hex_color)
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Anisotropic"].default_value = anisotropic

    tex_coord = nt.nodes.new("ShaderNodeTexCoord")
    mapping = nt.nodes.new("ShaderNodeMapping")
    mapping.inputs["Scale"].default_value = (4.0, 90.0, 4.0)
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 32.0
    noise.inputs["Detail"].default_value = 6.0
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.025

    nt.links.new(tex_coord.outputs["Object"], mapping.inputs["Vector"])
    nt.links.new(mapping.outputs["Vector"], noise.inputs["Vector"])
    nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def make_black_anodised(
    name: str = "M_BlackAnodised",
    hex_color: str = HEX_BLACK_ANODISED,
    metallic: float = 0.85,
    roughness: float = 0.55,
) -> bpy.types.Material:
    """Black anodised machined hardware (metallic 0.85, roughness 0.55)."""
    mat, _, bsdf = _new_material(name)
    bsdf.inputs["Base Color"].default_value = hex_to_linear_rgba(hex_color)
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Specular IOR Level"].default_value = 0.50
    return mat


def make_polished_brass(
    name: str = "M_PolishedBrass",
    hex_color: str = HEX_POLISHED_BRASS,
    metallic: float = 1.0,
    roughness: float = 0.22,
) -> bpy.types.Material:
    """Polished brass (metallic 1.0, roughness 0.22) reserved for the verified path."""
    mat, _, bsdf = _new_material(name)
    bsdf.inputs["Base Color"].default_value = hex_to_linear_rgba(hex_color)
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = roughness
    return mat


def make_borosilicate_glass(
    name: str = "M_Borosilicate",
    tint_hex: str = HEX_BOROSILICATE,
    transmission: float = 0.92,
    ior: float = 1.47,
    roughness: float = 0.04,
) -> bpy.types.Material:
    """Clear laboratory borosilicate optical glass (transmission 0.92, IOR 1.47)."""
    mat, _, bsdf = _new_material(name)
    bsdf.inputs["Base Color"].default_value = hex_to_linear_rgba(tint_hex)
    bsdf.inputs["Metallic"].default_value = 0.0
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["IOR"].default_value = ior
    bsdf.inputs["Transmission Weight"].default_value = transmission
    mat.use_raytrace_refraction = True
    return mat


def make_matte_ceramic(
    name: str = "M_WhiteCeramic",
    hex_color: str = HEX_WHITE_CERAMIC,
    roughness: float = 0.62,
) -> bpy.types.Material:
    """Matte white technical alumina ceramic."""
    mat, _, bsdf = _new_material(name)
    bsdf.inputs["Base Color"].default_value = hex_to_linear_rgba(hex_color)
    bsdf.inputs["Metallic"].default_value = 0.0
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Specular IOR Level"].default_value = 0.35
    return mat


def make_state_led(
    name: str,
    hex_color: str,
    strength: float = 2.8,
) -> bpy.types.Material:
    """Small 6mm station state LED indicator material (no bloom)."""
    mat, _, bsdf = _new_material(name)
    r, g, b, a = hex_to_linear_rgba(hex_color)
    bsdf.inputs["Base Color"].default_value = (r * 0.25, g * 0.25, b * 0.25, a)
    bsdf.inputs["Metallic"].default_value = 0.0
    bsdf.inputs["Roughness"].default_value = 0.18
    bsdf.inputs["Emission Color"].default_value = (r, g, b, a)
    bsdf.inputs["Emission Strength"].default_value = strength
    return mat


# ---------------------------------------------------------------------------
# Geometry & Modifier Helpers
# ---------------------------------------------------------------------------


def assign_material(obj: bpy.types.Object, mat: bpy.types.Material) -> None:
    if obj.data.materials:
        obj.data.materials[0] = mat
    else:
        obj.data.materials.append(mat)


def add_bevel(obj: bpy.types.Object, width: float = 0.015, segments: int = 3) -> None:
    mod = obj.modifiers.new("Bevel", "BEVEL")
    mod.width = width
    mod.segments = segments
    mod.limit_method = "ANGLE"
    mod.angle_limit = math.radians(30.0)


def set_smooth(obj: bpy.types.Object) -> None:
    for poly in obj.data.polygons:
        poly.use_smooth = True


def create_cylinder_between(
    name: str,
    p1: Sequence[float],
    p2: Sequence[float],
    radius: float,
    mat: bpy.types.Material,
    segments: int = 24,
) -> bpy.types.Object:
    """Create a smooth cylinder spanning exact 3D endpoints p1 -> p2."""
    v1 = Vector(p1)
    v2 = Vector(p2)
    diff = v2 - v1
    length = diff.length
    mid = (v1 + v2) * 0.5

    mesh = bpy.data.meshes.new(name + "_mesh")
    bm = bmesh.new()
    bmesh.ops.create_cone(
        bm,
        cap_ends=True,
        cap_tris=False,
        segments=segments,
        radius1=radius,
        radius2=radius,
        depth=length,
    )
    bm.to_mesh(mesh)
    bm.free()

    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    obj.location = mid
    obj.rotation_mode = "QUATERNION"
    obj.rotation_quaternion = Vector((0.0, 0.0, 1.0)).rotation_difference(diff.normalized())
    set_smooth(obj)
    assign_material(obj, mat)
    return obj


def create_torus_ring(
    name: str,
    major_radius: float,
    minor_radius: float,
    major_segments: int = 64,
    minor_segments: int = 24,
    location: Sequence[float] = (0.0, 0.0, 0.0),
    rotation: Sequence[float] = (0.0, 0.0, 0.0),
    mat: bpy.types.Material | None = None,
) -> bpy.types.Object:
    """Create a smooth torus using bmesh (no operator context side-effects)."""
    mesh = bpy.data.meshes.new(name + "_mesh")
    bm = bmesh.new()

    for i in range(major_segments):
        theta = 2.0 * math.pi * i / major_segments
        ct, st = math.cos(theta), math.sin(theta)
        for j in range(minor_segments):
            phi = 2.0 * math.pi * j / minor_segments
            cp, sp = math.cos(phi), math.sin(phi)
            r = major_radius + minor_radius * cp
            bm.verts.new((r * ct, r * st, minor_radius * sp))
    bm.verts.ensure_lookup_table()

    for i in range(major_segments):
        i_next = (i + 1) % major_segments
        for j in range(minor_segments):
            j_next = (j + 1) % minor_segments
            v1 = bm.verts[i * minor_segments + j]
            v2 = bm.verts[i_next * minor_segments + j]
            v3 = bm.verts[i_next * minor_segments + j_next]
            v4 = bm.verts[i * minor_segments + j_next]
            bm.faces.new((v1, v2, v3, v4))

    bm.normal_update()
    bm.to_mesh(mesh)
    bm.free()

    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    obj.location = location
    obj.rotation_euler = rotation
    set_smooth(obj)
    if mat is not None:
        assign_material(obj, mat)
    return obj


def create_hollow_annulus(
    name: str,
    outer_r: float,
    inner_r: float,
    depth: float,
    segments: int = 48,
    location: Sequence[float] = (0.0, 0.0, 0.0),
    rotation: Sequence[float] = (0.0, 0.0, 0.0),
    mat: bpy.types.Material | None = None,
    bevel_width: float = 0.014,
    bevel_segments: int = 3,
) -> bpy.types.Object:
    """Create a machined hollow ring/collar with clean quad topology and bevels."""
    mesh = bpy.data.meshes.new(name + "_mesh")
    bm = bmesh.new()
    half_d = depth * 0.5

    ring_verts: list[list[bmesh.types.BMVert]] = []
    profile = [
        (inner_r, -half_d),
        (outer_r, -half_d),
        (outer_r, half_d),
        (inner_r, half_d),
    ]
    for i in range(segments):
        ang = 2.0 * math.pi * i / segments
        ca, sa = math.cos(ang), math.sin(ang)
        loop = [bm.verts.new((r * ca, r * sa, z)) for (r, z) in profile]
        ring_verts.append(loop)

    for i in range(segments):
        nxt = (i + 1) % segments
        a, b = ring_verts[i], ring_verts[nxt]
        for k in range(4):
            k_nxt = (k + 1) % 4
            bm.faces.new((a[k], a[k_nxt], b[k_nxt], b[k]))

    bm.normal_update()
    bm.to_mesh(mesh)
    bm.free()

    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    obj.location = location
    obj.rotation_euler = rotation
    if bevel_width > 0.0:
        add_bevel(obj, width=bevel_width, segments=bevel_segments)
    set_smooth(obj)
    if mat is not None:
        assign_material(obj, mat)
    return obj


def create_box(
    name: str,
    size: Sequence[float],
    location: Sequence[float] = (0.0, 0.0, 0.0),
    rotation: Sequence[float] = (0.0, 0.0, 0.0),
    mat: bpy.types.Material | None = None,
    bevel_width: float = 0.015,
    bevel_segments: int = 3,
) -> bpy.types.Object:
    """Create a beveled box centered at location."""
    mesh = bpy.data.meshes.new(name + "_mesh")
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=size, verts=bm.verts)
    bm.to_mesh(mesh)
    bm.free()

    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    obj.location = location
    obj.rotation_euler = rotation
    if bevel_width > 0.0:
        add_bevel(obj, width=bevel_width, segments=bevel_segments)
    if mat is not None:
        assign_material(obj, mat)
    return obj


def create_cylinder(
    name: str,
    radius: float,
    depth: float,
    segments: int = 48,
    location: Sequence[float] = (0.0, 0.0, 0.0),
    rotation: Sequence[float] = (0.0, 0.0, 0.0),
    mat: bpy.types.Material | None = None,
    bevel_width: float = 0.012,
    bevel_segments: int = 3,
    radius_top: float | None = None,
) -> bpy.types.Object:
    """Create a cylinder or frustum with optional bevels."""
    mesh = bpy.data.meshes.new(name + "_mesh")
    bm = bmesh.new()
    bmesh.ops.create_cone(
        bm,
        cap_ends=True,
        cap_tris=False,
        segments=segments,
        radius1=radius,
        radius2=radius if radius_top is None else radius_top,
        depth=depth,
    )
    bm.to_mesh(mesh)
    bm.free()

    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    obj.location = location
    obj.rotation_euler = rotation
    if bevel_width > 0.0:
        add_bevel(obj, width=bevel_width, segments=bevel_segments)
    set_smooth(obj)
    if mat is not None:
        assign_material(obj, mat)
    return obj


def create_icosphere(
    name: str,
    radius: float,
    subdivisions: int = 2,
    location: Sequence[float] = (0.0, 0.0, 0.0),
    rotation: Sequence[float] = (0.0, 0.0, 0.0),
    mat: bpy.types.Material | None = None,
    smooth: bool = True,
) -> bpy.types.Object:
    """Create an icosphere centered at location."""
    mesh = bpy.data.meshes.new(name + "_mesh")
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=subdivisions, radius=radius)
    bm.to_mesh(mesh)
    bm.free()

    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    obj.location = location
    obj.rotation_euler = rotation
    if smooth:
        set_smooth(obj)
    if mat is not None:
        assign_material(obj, mat)
    return obj


def join_objects_into(
    name: str,
    objects: Sequence[bpy.types.Object],
    origin: Sequence[float] = (0.0, 0.0, 0.0),
) -> bpy.types.Object:
    """Evaluate modifiers and merge ``objects`` into one multi-material mesh object."""
    if not objects:
        raise ValueError(f"join_objects_into({name!r}): requires at least one object")

    bpy.context.view_layer.update()
    depsgraph = bpy.context.evaluated_depsgraph_get()
    inv_origin = Matrix.Translation(-Vector(origin))

    # Build unified material table and copy each object's evaluated geometry
    materials: list[bpy.types.Material] = []
    mat_to_idx: dict[bpy.types.Material, int] = {}
    merged_bm = bmesh.new()

    for src in objects:
        eval_obj = src.evaluated_get(depsgraph)
        tmp_mesh = bpy.data.meshes.new_from_object(eval_obj)

        local_remap: dict[int, int] = {}
        for slot_idx, mat in enumerate(tmp_mesh.materials):
            if mat is None:
                continue
            if mat not in mat_to_idx:
                mat_to_idx[mat] = len(materials)
                materials.append(mat)
            local_remap[slot_idx] = mat_to_idx[mat]

        src_bm = bmesh.new()
        src_bm.from_mesh(tmp_mesh)
        bmesh.ops.transform(src_bm, matrix=inv_origin @ src.matrix_world, verts=src_bm.verts)
        for face in src_bm.faces:
            face.material_index = local_remap.get(face.material_index, 0)

        temp_baked = bpy.data.meshes.new(name + "_tmp")
        src_bm.to_mesh(temp_baked)
        src_bm.free()
        merged_bm.from_mesh(temp_baked)

        bpy.data.meshes.remove(temp_baked)
        bpy.data.meshes.remove(tmp_mesh)

    out_mesh = bpy.data.meshes.new(name + "_mesh")
    merged_bm.normal_update()
    merged_bm.to_mesh(out_mesh)
    merged_bm.free()

    for mat in materials:
        out_mesh.materials.append(mat)

    out_obj = bpy.data.objects.new(name, out_mesh)
    bpy.context.collection.objects.link(out_obj)
    out_obj.location = origin

    # Clean up temporary source objects and their unlinked meshes
    for src in objects:
        src_mesh = src.data
        bpy.data.objects.remove(src, do_unlink=True)
        if src_mesh and src_mesh.users == 0:
            bpy.data.meshes.remove(src_mesh)

    return out_obj


# ---------------------------------------------------------------------------
# Camera, Lights, & Floor
# ---------------------------------------------------------------------------


def setup_camera_look_at(
    scene: bpy.types.Scene,
    location: Sequence[float],
    target: Sequence[float],
    lens: float = 48.0,
    dof_fstop: float | None = None,
) -> bpy.types.Object:
    """Create and aim the main studio camera."""
    cam_data = bpy.data.cameras.new("StudioCamera")
    cam_data.lens = lens
    cam_data.clip_start = 0.05
    cam_data.clip_end = 100.0
    if dof_fstop is not None:
        cam_data.dof.use_dof = True
        cam_data.dof.focus_distance = (Vector(target) - Vector(location)).length
        cam_data.dof.aperture_fstop = dof_fstop

    cam_obj = bpy.data.objects.new("StudioCamera", cam_data)
    bpy.context.collection.objects.link(cam_obj)
    cam_obj.location = location
    direction = Vector(target) - Vector(location)
    cam_obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    scene.camera = cam_obj
    return cam_obj


def add_area_light(
    name: str,
    location: Sequence[float],
    target: Sequence[float],
    energy: float,
    size: float,
    hex_color: str = "#ffffff",
    size_y: float | None = None,
) -> bpy.types.Object:
    """Create an aimed studio softbox area light."""
    ldata = bpy.data.lights.new(name, type="AREA")
    ldata.energy = energy
    ldata.color = hex_to_linear_rgb(hex_color)
    ldata.shape = "RECTANGLE" if size_y is not None else "DISK"
    ldata.size = size
    if size_y is not None:
        ldata.size_y = size_y

    lobj = bpy.data.objects.new(name, ldata)
    bpy.context.collection.objects.link(lobj)
    lobj.location = location
    direction = Vector(target) - Vector(location)
    lobj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    return lobj


def add_point_light(
    name: str,
    location: Sequence[float],
    energy: float,
    hex_color: str,
    radius: float = 0.25,
) -> bpy.types.Object:
    ldata = bpy.data.lights.new(name, type="POINT")
    ldata.energy = energy
    ldata.color = hex_to_linear_rgb(hex_color)
    ldata.shadow_soft_size = radius
    lobj = bpy.data.objects.new(name, ldata)
    bpy.context.collection.objects.link(lobj)
    lobj.location = location
    return lobj


def add_studio_floor_plane(
    z: float = -1.35,
    size: float = 40.0,
    segments: int = 4,
    gltf_safe: bool = False,
    name: str = "StudioFloor",
) -> bpy.types.Object:
    """Large dark studio floor plane receiving crisp hardware reflections."""
    mat = make_studio_floor(gltf_safe=gltf_safe)
    mesh = bpy.data.meshes.new(f"{name}_mesh")
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=segments, y_segments=segments, size=size * 0.5)
    bm.to_mesh(mesh)
    bm.free()

    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    obj.location = (0.0, 0.0, z)
    assign_material(obj, mat)
    return obj


def add_softbox_light(
    name: str,
    location: Sequence[float],
    target: Sequence[float],
    energy: float,
    size: float,
    size_y: float | None = None,
    temperature_k: float = 4300.0,
) -> bpy.types.Object:
    """Create an aimed studio softbox area light using blackbody Kelvin temperature."""
    ldata = bpy.data.lights.new(name, type="AREA")
    ldata.energy = energy
    ldata.color = (1.0, 1.0, 1.0)
    ldata.use_temperature = True
    ldata.temperature = temperature_k
    ldata.shape = "RECTANGLE" if size_y is not None else "DISK"
    ldata.size = size
    if size_y is not None:
        ldata.size_y = size_y

    lobj = bpy.data.objects.new(name, ldata)
    bpy.context.collection.objects.link(lobj)
    lobj.location = location
    direction = Vector(target) - Vector(location)
    lobj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    return lobj


def add_paper_sweep(
    z: float = 0.0,
    width: float = 14.0,
    front_y: float = -5.0,
    curve_start_y: float = 0.70,
    curve_radius: float = 0.85,
    back_height: float = 4.5,
    curve_segments: int = 24,
    hex_color: str = HEX_PAPER_SWEEP,
    roughness: float = 0.85,
    name: str = "PaperSweep",
) -> bpy.types.Object:
    """Create a seamless curved studio paper sweep (cyc) so paper edges bleed out of frame."""
    mat = make_paper_sweep(name=f"{name}_Mat", hex_color=hex_color, roughness=roughness)
    mesh = bpy.data.meshes.new(f"{name}_mesh")
    bm = bmesh.new()

    half_w = width * 0.5
    profile_yz: list[tuple[float, float]] = [
        (front_y, z),
        (curve_start_y, z),
    ]
    for i in range(1, curve_segments + 1):
        ang = (math.pi * 0.5) * (i / curve_segments)
        py = curve_start_y + curve_radius * math.sin(ang)
        pz = z + curve_radius * (1.0 - math.cos(ang))
        profile_yz.append((py, pz))
    profile_yz.append((curve_start_y + curve_radius, z + curve_radius + back_height))

    rows: list[tuple[bmesh.types.BMVert, bmesh.types.BMVert]] = []
    for py, pz in profile_yz:
        v_left = bm.verts.new((-half_w, py, pz))
        v_right = bm.verts.new((half_w, py, pz))
        rows.append((v_left, v_right))

    for i in range(len(rows) - 1):
        l0, r0 = rows[i]
        l1, r1 = rows[i + 1]
        bm.faces.new((l0, r0, r1, l1))

    bm.normal_update()
    bm.to_mesh(mesh)
    bm.free()

    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    set_smooth(obj)
    assign_material(obj, mat)
    return obj
