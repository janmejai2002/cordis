"""Render 3D product and architecture visuals for the Cordis website using Blender 5.2.

Produces three studio-lit 3D PNG assets under ``web/assets/3d/``:
  1. ``hero-vault.png`` (1440x960) — 4-Gate Verification Chamber
  2. ``mutation-prism.png`` (1200x800) — AST Code Tree & Polyhedral Mutation Crystal
  3. ``security-enclave.png`` (1200x800) — Air-Gapped Obsidian Vault & Shielded Core

Usage (Windows PowerShell):
  & "C:\\Program Files\\Blender Foundation\\Blender 5.2\\blender.exe" --background --python web\\scripts\\render_3d_assets.py
"""

from __future__ import annotations

import math
import os
import sys
import time
from pathlib import Path
from typing import Iterable, Sequence

import bmesh
import bpy
from mathutils import Euler, Matrix, Vector

# ---------------------------------------------------------------------------
# Paths & Palette (matched to web/styles.css)
# ---------------------------------------------------------------------------

SCRIPT_DIR = Path(__file__).resolve().parent
WEB_DIR = SCRIPT_DIR.parent
OUT_DIR = WEB_DIR / "assets" / "3d"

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
) -> None:
    """Configure Blender 5.2 EEVEE with raytracing, AgX tone mapping, and glare bloom."""
    scene.render.engine = "BLENDER_EEVEE"
    scene.render.resolution_x = width
    scene.render.resolution_y = height
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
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
) -> bpy.types.Material:
    """Dark brushed titanium / anodized hardware metal with micro-machined sheen."""
    mat, nt, bsdf = _new_material(name)
    bsdf.inputs["Base Color"].default_value = hex_to_linear_rgba(hex_color)
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = roughness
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


def make_matte_obsidian_armor(name: str, hex_color: str = "#0d1320", roughness: float = 0.42) -> bpy.types.Material:
    """Matte stealth-ceramic / dark anodized armor plate material."""
    mat, nt, bsdf = _new_material(name)
    bsdf.inputs["Base Color"].default_value = hex_to_linear_rgba(hex_color)
    bsdf.inputs["Metallic"].default_value = 0.35
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Specular IOR Level"].default_value = 0.55
    bsdf.inputs["Coat Weight"].default_value = 0.08
    bsdf.inputs["Coat Roughness"].default_value = 0.25
    return mat


def make_studio_floor(name: str = "StudioFloor") -> bpy.types.Material:
    """Deep satin obsidian studio floor with refined soft specular response."""
    mat, nt, bsdf = _new_material(name)
    bsdf.inputs["Base Color"].default_value = hex_to_linear_rgba("#020409")
    bsdf.inputs["Metallic"].default_value = 0.08
    bsdf.inputs["Roughness"].default_value = 0.28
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
) -> bpy.types.Material:
    """Optical frosted glass with raytraced refraction and subtle edge tint."""
    mat, nt, bsdf = _new_material(name)
    mat.use_raytrace_refraction = True
    mat.surface_render_method = "BLENDED"
    mat.show_transparent_back = False

    bsdf.inputs["Base Color"].default_value = hex_to_linear_rgba(tint_hex)
    bsdf.inputs["Metallic"].default_value = 0.0
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["IOR"].default_value = 1.52
    bsdf.inputs["Transmission Weight"].default_value = transmission
    bsdf.inputs["Alpha"].default_value = alpha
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
) -> bpy.types.Material:
    """Clean luminous emission material (supports translucent outer energy sheaths)."""
    mat, nt, bsdf = _new_material(name)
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
        add_bevel(obj, width=bevel_width, segments=3)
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
        add_bevel(obj, width=bevel_width, segments=3)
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
        add_bevel(obj, width=bevel_width, segments=3)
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


def add_studio_floor_plane(z: float = -1.35, size: float = 40.0) -> bpy.types.Object:
    """Large dark studio floor plane receiving crisp hardware reflections."""
    mat = make_studio_floor()
    mesh = bpy.data.meshes.new("StudioFloor_mesh")
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=4, y_segments=4, size=size * 0.5)
    bm.to_mesh(mesh)
    bm.free()

    obj = bpy.data.objects.new("StudioFloor", mesh)
    bpy.context.collection.objects.link(obj)
    obj.location = (0.0, 0.0, z)
    assign_material(obj, mat)
    return obj


# ---------------------------------------------------------------------------
# Scene 1: Hero 4-Gate Verification Chamber (1440x960)
# ---------------------------------------------------------------------------

def render_hero_vault(out_path: Path) -> None:
    scene = reset_scene()
    configure_render(
        scene,
        width=1440,
        height=960,
        samples=48,
        exposure=0.18,
        bloom_strength=0.28,
        bloom_threshold=1.18,
    )
    setup_world(scene, HEX_OBSIDIAN, bg_strength=1.0, volume_density=0.008, volume_anisotropy=0.6)
    add_studio_floor_plane(z=-1.38)

    # Materials
    mat_titanium = make_brushed_titanium("TitaniumDark", "#1e293b", metallic=0.95, roughness=0.22)
    mat_titanium_bright = make_brushed_titanium("TitaniumBright", "#64748b", metallic=0.96, roughness=0.18)
    mat_obsidian = make_matte_obsidian_armor("ObsidianBody", "#090e1a", roughness=0.36)
    mat_glass_cyan = make_frosted_glass("GlassCyan", "#bae6fd", roughness=0.11, alpha=0.42, emission_hex=HEX_CYAN, emission_strength=0.25)
    mat_glass_emerald = make_frosted_glass("GlassEmerald", "#a7f3d0", roughness=0.10, alpha=0.45, emission_hex=HEX_EMERALD, emission_strength=0.32)

    mat_emit_amber = make_emission("EmitAmber", HEX_AMBER, strength=6.8)
    mat_emit_amber_soft = make_emission("EmitAmberSoft", HEX_AMBER, strength=2.6, alpha=0.20)
    mat_emit_cyan = make_emission("EmitCyan", HEX_CYAN, strength=7.5)
    mat_emit_emerald = make_emission("EmitEmerald", HEX_EMERALD, strength=7.8)
    mat_emit_emerald_soft = make_emission("EmitEmeraldSoft", HEX_EMERALD, strength=2.6, alpha=0.20)
    mat_emit_rose = make_emission("EmitRose", HEX_ROSE, strength=7.5)
    mat_emit_rose_soft = make_emission("EmitRoseSoft", HEX_ROSE, strength=2.2, alpha=0.22)
    mat_beam_transition = make_beam_gradient("BeamVerifyTransition", HEX_EMERALD, HEX_CYAN, strength=7.8)
    mat_shard_core = make_frosted_glass("ShardCrimsonGlass", "#e11d48", roughness=0.14, alpha=0.82, emission_hex=HEX_ROSE, emission_strength=1.8)

    # Optical Bench Rail along X
    rail_z = -1.16
    create_box("OpticalBenchBase", (7.4, 1.35, 0.24), (0.0, 0.0, rail_z - 0.12), mat=mat_obsidian, bevel_width=0.025)
    create_box("OpticalBenchSpine", (7.1, 0.72, 0.12), (0.0, 0.0, rail_z + 0.04), mat=mat_titanium, bevel_width=0.016)
    for y_side in (-0.42, 0.42):
        create_box(f"RailStrip_{y_side}", (6.8, 0.025, 0.025), (0.0, y_side, rail_z + 0.02), mat=mat_emit_cyan, bevel_width=0.004)
    # Cross ribs along the bench
    for idx, rx in enumerate((-3.0, -2.1, -1.4, -0.7, 0.0, 0.7, 1.4, 2.1, 3.0)):
        create_box(f"BenchRib_{idx}", (0.09, 1.18, 0.08), (rx, 0.0, rail_z + 0.02), mat=mat_titanium_bright, bevel_width=0.008)

    # 4 Floating Translucent Crystalline Gate Rings (Gates 0, 1, 2, 3A)
    gate_xs = [-2.15, -0.72, 0.72, 2.15]
    gate_z = 0.48
    gate_rot = (0.0, math.radians(90.0), 0.0)

    for idx, gx in enumerate(gate_xs):
        is_last = idx == 3
        ring_glass_mat = mat_glass_emerald if is_last else mat_glass_cyan
        pip_mat = mat_emit_emerald if is_last else (mat_emit_rose if idx == 1 else mat_emit_cyan)
        segments = 8 if idx == 0 else (48 if idx in (1, 3) else 24)

        # Levitation pad directly under gate
        create_cylinder(f"GatePad_{idx}", 0.42, 0.06, segments=32, location=(gx, 0.0, rail_z + 0.13), mat=mat_titanium, bevel_width=0.008)
        create_torus_ring(f"GatePadGlow_{idx}", 0.34, 0.012, location=(gx, 0.0, rail_z + 0.16), mat=pip_mat)

        # Outer machined titanium gimbal collar
        create_hollow_annulus(
            f"GateCollar_{idx}",
            outer_r=1.18,
            inner_r=0.96,
            depth=0.16,
            segments=segments,
            location=(gx, 0.0, gate_z),
            rotation=gate_rot,
            mat=mat_titanium,
            bevel_width=0.015,
        )
        # Bright metallic trim ring
        create_hollow_annulus(
            f"GateTrim_{idx}",
            outer_r=1.22,
            inner_r=1.14,
            depth=0.06,
            segments=segments,
            location=(gx, 0.0, gate_z),
            rotation=gate_rot,
            mat=mat_titanium_bright,
            bevel_width=0.006,
        )
        # Inner frosted crystalline ring
        create_hollow_annulus(
            f"GateCrystal_{idx}",
            outer_r=0.95,
            inner_r=0.66,
            depth=0.11,
            segments=48,
            location=(gx, 0.0, gate_z),
            rotation=gate_rot,
            mat=ring_glass_mat,
            bevel_width=0.012,
        )
        # Glowing calibration ring inside bore
        create_torus_ring(
            f"GateInnerGlow_{idx}",
            major_radius=0.64,
            minor_radius=0.014,
            location=(gx, 0.0, gate_z),
            rotation=gate_rot,
            mat=pip_mat,
        )

        # Cardinal clamp lugs & indicator pips
        num_lugs = 6 if idx == 2 else 4
        for lug_i in range(num_lugs):
            ang = 2.0 * math.pi * lug_i / num_lugs + (math.pi / 4.0 if num_lugs == 4 else 0.0)
            ly = math.cos(ang) * 1.15
            lz = gate_z + math.sin(ang) * 1.15
            create_box(
                f"GateLug_{idx}_{lug_i}",
                (0.22, 0.11, 0.11),
                (gx, ly, lz),
                rotation=(ang, 0.0, 0.0),
                mat=mat_obsidian,
                bevel_width=0.010,
            )
            create_box(
                f"GatePip_{idx}_{lug_i}",
                (0.24, 0.025, 0.025),
                (gx, math.cos(ang) * 1.21, gate_z + math.sin(ang) * 1.21),
                rotation=(ang, 0.0, 0.0),
                mat=pip_mat,
                bevel_width=0.003,
            )

    # Energy Beams
    # 1. Incoming Amber/Orange AI PR Beam (Left -> Chamber center between Gate 1 & 2)
    create_cylinder_between("BeamInCore", (-4.8, 0.0, gate_z), (-0.15, 0.0, gate_z), radius=0.032, mat=mat_emit_amber, segments=28)
    create_cylinder_between("BeamInSheath", (-4.8, 0.0, gate_z), (-0.15, 0.0, gate_z), radius=0.092, mat=mat_emit_amber_soft, segments=28)
    for pulse_i, px in enumerate((-3.55, -2.85, -1.45)):
        create_torus_ring(f"InPulse_{pulse_i}", 0.15, 0.010, location=(px, 0.0, gate_z), rotation=gate_rot, mat=mat_emit_amber)

    # Optical Splitter / Deflector Lens Plane at chamber center (x = -0.05)
    create_box(
        "DeflectorPrismPlate",
        (0.04, 0.56, 0.56),
        (-0.05, -0.04, gate_z),
        rotation=(math.radians(22.0), math.radians(38.0), math.radians(-16.0)),
        mat=mat_glass_cyan,
        bevel_width=0.008,
    )

    # 2. Deflected Crimson Tampered/Overfit Beam & Quarantine Containment Ring
    trap_pos = Vector((0.05, -1.25, -1.06))
    shard_hub = Vector((0.03, -0.82, -0.42))
    create_cylinder_between("BeamDeflectCore", (-0.05, 0.0, gate_z), shard_hub, radius=0.028, mat=mat_emit_rose, segments=24)
    create_cylinder_between("BeamDeflectSheath", (-0.05, 0.0, gate_z), shard_hub, radius=0.078, mat=mat_emit_rose_soft, segments=24)
    create_cylinder_between("BeamQuarantineDrop", shard_hub, (trap_pos.x, trap_pos.y, trap_pos.z + 0.14), radius=0.022, mat=mat_emit_rose, segments=20)

    # Red Containment Ring / Quarantine Trap in foreground (recessed obsidian core + crimson baffle rings)
    create_hollow_annulus("QuarantineBase", outer_r=0.72, inner_r=0.44, depth=0.12, segments=48, location=trap_pos, mat=mat_obsidian, bevel_width=0.014)
    create_torus_ring("QuarantineGlowOuter", 0.60, 0.018, location=(trap_pos.x, trap_pos.y, trap_pos.z + 0.07), mat=mat_emit_rose)
    create_torus_ring("QuarantineGlowInner", 0.42, 0.013, location=(trap_pos.x, trap_pos.y, trap_pos.z + 0.05), mat=mat_emit_rose)
    create_cylinder("QuarantineTrapFloor", 0.42, 0.03, segments=48, location=(trap_pos.x, trap_pos.y, trap_pos.z - 0.03), mat=mat_obsidian, bevel_width=0.004)
    create_torus_ring("QuarantineBaffleGlow", 0.24, 0.010, location=(trap_pos.x, trap_pos.y, trap_pos.z - 0.01), mat=mat_emit_rose)
    for k in range(6):
        ang = 2.0 * math.pi * k / 6.0
        create_box(
            f"TrapFin_{k}",
            (0.14, 0.05, 0.16),
            (trap_pos.x + math.cos(ang) * 0.69, trap_pos.y + math.sin(ang) * 0.69, trap_pos.z + 0.03),
            rotation=(0.0, 0.0, ang),
            mat=mat_titanium_bright,
            bevel_width=0.006,
        )

    # Fractured Crimson Prism Shards caught inside/above the quarantine ring
    shard_offsets = [
        ((0.00, 0.00, 0.00), (0.28, 0.16, 0.12), (0.4, 0.7, 0.2)),
        ((-0.18, 0.12, 0.16), (0.14, 0.09, 0.08), (1.1, 0.3, 0.8)),
        ((0.19, -0.10, 0.14), (0.15, 0.08, 0.09), (0.2, 1.2, 0.5)),
        ((0.06, 0.16, -0.19), (0.12, 0.07, 0.10), (0.8, 0.4, 1.3)),
        ((-0.14, -0.16, -0.14), (0.11, 0.08, 0.07), (1.4, 0.9, 0.1)),
        ((0.02, -0.06, -0.34), (0.16, 0.11, 0.09), (0.5, 1.0, 0.9)),
    ]
    for s_idx, (off, scl, rot) in enumerate(shard_offsets):
        shard = create_icosphere(
            f"CrimsonShard_{s_idx}",
            radius=1.0,
            subdivisions=1,
            location=(shard_hub.x + off[0], shard_hub.y + off[1], shard_hub.z + off[2]),
            rotation=rot,
            mat=mat_shard_core,
            smooth=False,
        )
        shard.scale = scl
        if s_idx in (0, 1, 2):
            wf = create_icosphere(
                f"CrimsonShardWire_{s_idx}",
                radius=1.03,
                subdivisions=1,
                location=shard.location,
                rotation=rot,
                mat=mat_emit_rose,
                smooth=False,
            )
            wf.scale = scl
            mod_wf = wf.modifiers.new("Wireframe", "WIREFRAME")
            mod_wf.thickness = 0.018
            mod_wf.use_replace = True

    # 3. Clean Emerald-Cyan Verified Exit Beam (Center -> Right)
    create_cylinder_between("BeamOutCore", (-0.02, 0.0, gate_z), (4.85, 0.0, gate_z), radius=0.034, mat=mat_beam_transition, segments=28)
    create_cylinder_between("BeamOutSheath", (-0.02, 0.0, gate_z), (4.85, 0.0, gate_z), radius=0.095, mat=mat_emit_emerald_soft, segments=28)
    for pulse_i, px in enumerate((1.45, 2.90, 3.65)):
        create_torus_ring(f"OutPulse_{pulse_i}", 0.15, 0.010, location=(px, 0.0, gate_z), rotation=gate_rot, mat=mat_emit_emerald)

    # Studio 3-Point Lighting + Local Semantic Accents
    add_area_light("KeyLight", (4.8, -5.6, 6.8), (0.0, 0.0, 0.1), energy=620.0, size=4.6, hex_color="#e2e8f0")
    add_area_light("RimBackLight", (-3.8, 4.8, 4.4), (0.0, 0.0, 0.4), energy=920.0, size=5.5, size_y=2.2, hex_color="#7dd3fc")
    add_area_light("FillRight", (6.2, 2.2, 2.4), (0.5, 0.0, 0.3), energy=300.0, size=4.0, hex_color="#99f6e4")
    add_point_light("AccentAmber", (-3.1, -0.6, 0.65), energy=65.0, hex_color=HEX_AMBER, radius=0.35)
    add_point_light("AccentRose", (trap_pos.x, trap_pos.y, trap_pos.z + 0.35), energy=75.0, hex_color=HEX_ROSE, radius=0.30)
    add_point_light("AccentEmerald", (2.8, -0.5, 0.65), energy=70.0, hex_color=HEX_EMERALD, radius=0.35)

    # Camera framed with generous breathing room for HUD overlays
    setup_camera_look_at(scene, location=(4.35, -7.45, 2.75), target=(-0.05, -0.20, 0.12), lens=42.0, dof_fstop=5.6)

    scene.render.filepath = str(out_path)
    bpy.ops.render.render(write_still=True)


# ---------------------------------------------------------------------------
# Scene 2: AST Code Tree & Polyhedral Mutation Crystal (1200x800)
# ---------------------------------------------------------------------------

def render_mutation_prism(out_path: Path) -> None:
    scene = reset_scene()
    configure_render(
        scene,
        width=1200,
        height=800,
        samples=48,
        exposure=0.16,
        bloom_strength=0.26,
        bloom_threshold=1.18,
    )
    setup_world(scene, HEX_OBSIDIAN, bg_strength=1.0, volume_density=0.008, volume_anisotropy=0.55)
    add_studio_floor_plane(z=-1.15)

    # Materials
    mat_titanium = make_brushed_titanium("PedestalTitanium", "#1e293b", metallic=0.95, roughness=0.20)
    mat_steel = make_brushed_titanium("PedestalSteel", "#64748b", metallic=0.96, roughness=0.16)
    mat_dark_glass = make_frosted_glass("PedestalDarkGlass", "#050a14", roughness=0.14, transmission=0.35, alpha=0.92)
    mat_crystal_glass = make_frosted_glass("CrystalPrismGlass", "#94a3b8", roughness=0.04, transmission=0.92, alpha=0.20, emission_hex=HEX_CYAN, emission_strength=0.04)
    mat_obsidian = make_matte_obsidian_armor("TurretObsidian", "#090e1a", roughness=0.38)

    mat_emit_cyan = make_emission("EmitCyan", HEX_CYAN, strength=6.8)
    mat_emit_cyan_soft = make_emission("EmitCyanSoft", HEX_CYAN, strength=2.4, alpha=0.20)
    mat_emit_violet = make_emission("EmitViolet", HEX_VIOLET, strength=6.8)
    mat_emit_violet_soft = make_emission("EmitVioletSoft", HEX_VIOLET, strength=2.4, alpha=0.20)
    mat_emit_emerald = make_emission("EmitEmerald", HEX_EMERALD, strength=6.5)
    mat_emit_rose = make_emission("EmitRose", HEX_ROSE, strength=6.8)
    mat_emit_amber = make_emission("EmitAmber", HEX_AMBER, strength=6.2)
    mat_shard_dark = make_frosted_glass("ShardDarkGlass", "#0f172a", roughness=0.18, alpha=0.72)

    # Precision Dark-Glass Pedestal
    ped_z = -0.92
    create_cylinder("PedBaseOuter", 2.05, 0.14, segments=64, location=(0.0, 0.0, ped_z), mat=mat_titanium, bevel_width=0.015)
    create_cylinder("PedBaseStep", 1.78, 0.14, segments=64, location=(0.0, 0.0, ped_z + 0.12), mat=mat_obsidian, bevel_width=0.012)
    create_cylinder("PedGlassDeck", 1.54, 0.10, segments=64, location=(0.0, 0.0, ped_z + 0.22), mat=mat_dark_glass, bevel_width=0.010)
    create_torus_ring("PedCalibrationRingOuter", 1.56, 0.014, location=(0.0, 0.0, ped_z + 0.26), mat=mat_emit_cyan)
    create_torus_ring("PedCalibrationRingInner", 0.92, 0.010, location=(0.0, 0.0, ped_z + 0.275), mat=mat_emit_violet)

    # Calibration tick marks on the pedestal deck
    for t_i in range(24):
        ang = 2.0 * math.pi * t_i / 24.0
        r_tick = 1.28
        tick_len = 0.12 if t_i % 6 == 0 else 0.06
        create_box(
            f"PedTick_{t_i}",
            (tick_len, 0.016, 0.012),
            (math.cos(ang) * r_tick, math.sin(ang) * r_tick, ped_z + 0.275),
            rotation=(0.0, 0.0, ang),
            mat=mat_emit_cyan if t_i % 2 == 0 else mat_steel,
            bevel_width=0.002,
        )

    # Suspended Polyhedral Crystal & Internal 3D AST Code Tree
    center = Vector((0.0, 0.0, 0.68))
    crystal_rot = (math.radians(12.0), math.radians(-10.0), math.radians(24.0))

    # Outer faceted translucent polyhedral crystal
    crystal = create_icosphere(
        "ASTPolyCrystal",
        radius=0.92,
        subdivisions=1,
        location=center,
        rotation=crystal_rot,
        mat=mat_crystal_glass,
        smooth=False,
    )
    crystal.scale = (0.95, 0.95, 1.18)
    add_bevel(crystal, width=0.018, segments=2)

    # Precision metallic/glowing wireframe cage around the polyhedral crystal
    crystal_cage = create_icosphere(
        "ASTCrystalCage",
        radius=0.945,
        subdivisions=1,
        location=center,
        rotation=crystal_rot,
        mat=mat_steel,
        smooth=False,
    )
    crystal_cage.scale = (0.95, 0.95, 1.18)
    wf_cage = crystal_cage.modifiers.new("Wireframe", "WIREFRAME")
    wf_cage.thickness = 0.018
    wf_cage.use_replace = True

    # 3D Hierarchical AST Code Tree suspended inside the crystal
    ast_nodes = {
        "root": (Vector((0.0, 0.0, 1.38)), 0.115, mat_emit_cyan),
        "L1_a": (Vector((-0.36, 0.12, 0.96)), 0.085, mat_emit_cyan),
        "L1_b": (Vector((0.36, -0.10, 0.96)), 0.085, mat_emit_violet),
        "L2_a1": (Vector((-0.56, -0.12, 0.50)), 0.068, mat_emit_emerald),
        "L2_a2": (Vector((-0.18, 0.34, 0.52)), 0.068, mat_emit_cyan),
        "L2_b1": (Vector((0.18, -0.32, 0.52)), 0.068, mat_emit_violet),
        "L2_b2": (Vector((0.54, 0.14, 0.50)), 0.072, mat_emit_rose),  # mutated AST leaf highlighted
        "L3_1": (Vector((-0.62, 0.10, 0.12)), 0.052, mat_emit_emerald),
        "L3_2": (Vector((-0.36, -0.24, 0.10)), 0.052, mat_emit_cyan),
        "L3_3": (Vector((0.02, 0.24, 0.12)), 0.052, mat_emit_violet),
        "L3_4": (Vector((0.46, -0.14, 0.10)), 0.055, mat_emit_amber),
    }
    ast_edges = [
        ("root", "L1_a", mat_emit_cyan),
        ("root", "L1_b", mat_emit_violet),
        ("L1_a", "L2_a1", mat_emit_emerald),
        ("L1_a", "L2_a2", mat_emit_cyan),
        ("L1_b", "L2_b1", mat_emit_violet),
        ("L1_b", "L2_b2", mat_emit_rose),
        ("L2_a1", "L3_1", mat_emit_emerald),
        ("L2_a1", "L3_2", mat_emit_cyan),
        ("L2_a2", "L3_3", mat_emit_violet),
        ("L2_b2", "L3_4", mat_emit_amber),
    ]

    for node_id, (pos, rad, nmat) in ast_nodes.items():
        create_icosphere(f"ASTNode_{node_id}", radius=rad, subdivisions=3, location=pos, mat=nmat, smooth=True)
        create_torus_ring(
            f"ASTNodeRing_{node_id}",
            major_radius=rad * 1.38,
            minor_radius=0.008,
            location=pos,
            rotation=(math.radians(30.0), math.radians(20.0), 0.0),
            mat=mat_steel,
        )

    for e_idx, (src, dst, emat) in enumerate(ast_edges):
        create_cylinder_between(
            f"ASTBranch_{e_idx}",
            ast_nodes[src][0],
            ast_nodes[dst][0],
            radius=0.022,
            mat=emat,
            segments=16,
        )

    # 4 Converging Cyan & Violet Laser Inspection Beams from Precision Turret Pods
    turret_specs = [
        (40.0, mat_emit_cyan, mat_emit_cyan_soft, Vector((0.35, 0.28, 0.86))),
        (130.0, mat_emit_violet, mat_emit_violet_soft, Vector((-0.28, 0.34, 0.62))),
        (220.0, mat_emit_cyan, mat_emit_cyan_soft, Vector((-0.34, -0.26, 0.78))),
        (310.0, mat_emit_violet, mat_emit_violet_soft, Vector((0.28, -0.32, 0.56))),
    ]
    for t_idx, (deg, beam_mat, soft_mat, target_pt) in enumerate(turret_specs):
        ang = math.radians(deg)
        pod_pos = Vector((math.cos(ang) * 1.68, math.sin(ang) * 1.68, ped_z + 0.34))
        # Turret base
        create_cylinder(f"TurretBase_{t_idx}", 0.16, 0.18, segments=24, location=(pod_pos.x, pod_pos.y, ped_z + 0.24), mat=mat_obsidian, bevel_width=0.010)
        # Aimed emitter barrel
        aim_dir = (target_pt - pod_pos).normalized()
        barrel_end = pod_pos + aim_dir * 0.24
        create_cylinder_between(f"TurretBarrel_{t_idx}", pod_pos, barrel_end, radius=0.068, mat=mat_steel, segments=24)
        create_icosphere(f"TurretLens_{t_idx}", radius=0.048, subdivisions=2, location=barrel_end, mat=beam_mat, smooth=True)
        # Laser beam + soft sheath + crystal impact flare
        create_cylinder_between(f"LaserCore_{t_idx}", barrel_end, target_pt, radius=0.011, mat=beam_mat, segments=16)
        create_cylinder_between(f"LaserSheath_{t_idx}", barrel_end, target_pt, radius=0.028, mat=soft_mat, segments=16)
        create_icosphere(f"LaserImpact_{t_idx}", radius=0.030, subdivisions=2, location=target_pt, mat=beam_mat, smooth=True)

    # Orbiting Floating Wireframe Mutation Shards
    orbit_shards = [
        (0, 1.48, 0.92, 0.16, mat_emit_cyan),
        (32, 1.62, 0.54, 0.13, mat_emit_violet),
        (68, 1.40, 1.24, 0.15, mat_emit_amber),
        (105, 1.68, 0.72, 0.14, mat_emit_cyan),
        (145, 1.52, 1.12, 0.17, mat_emit_rose),
        (182, 1.44, 0.42, 0.13, mat_emit_violet),
        (215, 1.66, 0.96, 0.15, mat_emit_emerald),
        (252, 1.46, 1.28, 0.14, mat_emit_cyan),
        (292, 1.60, 0.50, 0.16, mat_emit_rose),
        (328, 1.42, 0.98, 0.14, mat_emit_violet),
    ]
    for sh_i, (deg, rad, z_pos, sz, wmat) in enumerate(orbit_shards):
        ang = math.radians(deg)
        s_pos = (math.cos(ang) * rad, math.sin(ang) * rad, z_pos)
        s_rot = (ang * 0.7, ang * 0.4, ang * 1.1)
        # Dark translucent shard body
        body = create_icosphere(f"MutShardBody_{sh_i}", radius=sz, subdivisions=1, location=s_pos, rotation=s_rot, mat=mat_shard_dark, smooth=False)
        body.scale = (1.0, 0.75, 1.35)
        # Glowing wireframe overlay
        wire = create_icosphere(f"MutShardWire_{sh_i}", radius=sz * 1.04, subdivisions=1, location=s_pos, rotation=s_rot, mat=wmat, smooth=False)
        wire.scale = (1.0, 0.75, 1.35)
        wmod = wire.modifiers.new("Wireframe", "WIREFRAME")
        wmod.thickness = 0.011
        wmod.use_replace = True

    # Subtle tilted orbital fuzzing trajectory rings
    create_torus_ring("OrbitTrackA", 1.52, 0.006, location=(0.0, 0.0, 0.80), rotation=(math.radians(14.0), math.radians(-8.0), 0.0), mat=mat_emit_cyan_soft)
    create_torus_ring("OrbitTrackB", 1.56, 0.006, location=(0.0, 0.0, 0.78), rotation=(math.radians(-16.0), math.radians(12.0), 0.0), mat=mat_emit_violet_soft)

    # Studio Lighting (DISK key placed high to avoid rectangular box glare on glass deck)
    add_area_light("KeyLight", (4.5, -4.5, 6.2), (0.0, 0.0, 0.5), energy=540.0, size=4.5, hex_color="#e2e8f0")
    add_area_light("RimLeft", (-4.4, 3.6, 3.8), (0.0, 0.0, 0.6), energy=760.0, size=4.2, size_y=2.2, hex_color="#67e8f9")
    add_area_light("RimRight", (3.8, 4.2, 3.0), (0.0, 0.0, 0.5), energy=500.0, size=3.5, hex_color="#c4b5fd")
    add_point_light("CoreGlow", (0.0, 0.0, 0.75), energy=35.0, hex_color=HEX_CYAN, radius=0.45)

    setup_camera_look_at(scene, location=(3.90, -5.05, 2.35), target=(0.0, 0.0, 0.42), lens=46.0, dof_fstop=5.6)

    scene.render.filepath = str(out_path)
    bpy.ops.render.render(write_still=True)


# ---------------------------------------------------------------------------
# Scene 3: Air-Gapped Obsidian Vault & Shielded Runner Core (1200x800)
# ---------------------------------------------------------------------------

def render_security_enclave(out_path: Path) -> None:
    scene = reset_scene()
    configure_render(
        scene,
        width=1200,
        height=800,
        samples=48,
        exposure=0.18,
        bloom_strength=0.24,
        bloom_threshold=1.18,
    )
    setup_world(scene, HEX_OBSIDIAN, bg_strength=1.0, volume_density=0.008, volume_anisotropy=0.55)
    add_studio_floor_plane(z=-1.05)

    # Materials
    mat_obsidian = make_matte_obsidian_armor("EnclaveObsidian", "#090d16", roughness=0.38)
    mat_obsidian_dark = make_matte_obsidian_armor("EnclaveDeepMatte", "#04060b", roughness=0.55)
    mat_titanium = make_brushed_titanium("EnclaveTitanium", "#334155", metallic=0.95, roughness=0.22)
    mat_steel = make_brushed_titanium("EnclaveBrushedSteel", "#78879b", metallic=0.97, roughness=0.16)
    mat_glass_core = make_frosted_glass("CoreContainmentGlass", "#a5f3fc", roughness=0.08, transmission=0.90, alpha=0.35, emission_hex=HEX_CYAN, emission_strength=0.25)

    mat_emit_cyan = make_emission("EmitCyan", HEX_CYAN, strength=6.2)
    mat_emit_cyan_soft = make_emission("EmitCyanSoft", HEX_CYAN, strength=2.6, alpha=0.26)
    mat_emit_emerald = make_emission("EmitEmerald", HEX_EMERALD, strength=7.5)

    # 1. Air-Gapped Faraday Perimeter Base (Zero Outbound Leaks)
    base_z = -0.88
    create_cylinder("EnclavePlinth", 2.35, 0.14, segments=8, location=(0.0, 0.0, base_z), mat=mat_obsidian, bevel_width=0.018)
    create_hollow_annulus("AirGapMoatOuter", outer_r=2.28, inner_r=1.96, depth=0.10, segments=64, location=(0.0, 0.0, base_z + 0.08), mat=mat_titanium, bevel_width=0.010)
    create_hollow_annulus("AirGapTrench", outer_r=1.95, inner_r=1.55, depth=0.05, segments=64, location=(0.0, 0.0, base_z + 0.05), mat=mat_obsidian_dark, bevel_width=0.004)
    create_torus_ring("AirGapSealRing", 1.96, 0.012, location=(0.0, 0.0, base_z + 0.13), mat=mat_emit_cyan_soft)

    # 8 Inward-pointing Containment Lock Chevrons on the perimeter (symbolizing zero egress)
    for k in range(8):
        ang = 2.0 * math.pi * k / 8.0 + math.pi / 8.0
        r_lock = 2.10
        create_box(
            f"PerimeterLock_{k}",
            (0.28, 0.14, 0.13),
            (math.cos(ang) * r_lock, math.sin(ang) * r_lock, base_z + 0.12),
            rotation=(0.0, 0.0, ang),
            mat=mat_steel,
            bevel_width=0.010,
        )
        create_box(
            f"PerimeterStatus_{k}",
            (0.08, 0.028, 0.025),
            (math.cos(ang) * 1.98, math.sin(ang) * 1.98, base_z + 0.15),
            rotation=(0.0, 0.0, ang),
            mat=mat_emit_emerald if k % 2 == 0 else mat_emit_cyan,
            bevel_width=0.003,
        )

    # Vault Core Base Mount
    create_cylinder("VaultMountBase", 1.48, 0.22, segments=8, location=(0.0, 0.0, base_z + 0.18), mat=mat_titanium, bevel_width=0.018)
    create_torus_ring("VaultBaseGlow", 1.24, 0.016, location=(0.0, 0.0, base_z + 0.30), mat=mat_emit_cyan)

    # 2. Luminous Cyan Runner Core (deep inside the interlocking armor)
    core_center = (0.0, 0.0, 0.42)
    create_icosphere("LuminousCoreSphere", radius=0.44, subdivisions=4, location=core_center, mat=mat_emit_cyan, smooth=True)
    core_cage = create_icosphere("CoreGeodesicCage", radius=0.51, subdivisions=2, location=core_center, mat=mat_titanium, smooth=False)
    core_wf = core_cage.modifiers.new("Wireframe", "WIREFRAME")
    core_wf.thickness = 0.020
    core_wf.use_replace = True
    create_icosphere("CoreGlassShell", radius=0.64, subdivisions=3, location=core_center, mat=mat_glass_core, smooth=True)

    # Precision gyroscope containment rings around the glowing core
    create_torus_ring("CoreGyro1", 0.72, 0.024, location=core_center, rotation=(math.radians(55.0), math.radians(20.0), 0.0), mat=mat_steel)
    create_torus_ring("CoreGyro2", 0.76, 0.022, location=core_center, rotation=(math.radians(-48.0), math.radians(32.0), math.radians(40.0)), mat=mat_titanium)
    create_torus_ring("CoreGyroGlow", 0.68, 0.010, location=core_center, rotation=(math.radians(8.0), math.radians(-12.0), 0.0), mat=mat_emit_emerald)

    # 3. Interlocking Matte-Black & Brushed-Steel Armor Plates
    # Lower and upper baffled octagonal armor petals leaving dramatic precision viewing slits
    num_sectors = 8
    for s in range(num_sectors):
        ang = 2.0 * math.pi * s / num_sectors
        ca, sa = math.cos(ang), math.sin(ang)

        # Heavy brushed-steel structural rib pillar at every sector seam
        rib_r = 1.18
        create_box(
            f"ArmorRib_{s}",
            (0.24, 0.15, 1.36),
            (ca * rib_r, sa * rib_r, 0.34),
            rotation=(0.0, math.radians(-6.0), ang),
            mat=mat_steel,
            bevel_width=0.014,
        )

        # Lower matte-black sloped armor plate (slightly recessed on front-right sector to reveal core!)
        is_viewport_sector = s in (6, 7)  # front-right toward camera
        plate_ang = ang + math.pi / num_sectors
        pca, psa = math.cos(plate_ang), math.sin(plate_ang)

        lower_z = -0.10 if is_viewport_sector else 0.04
        lower_h = 0.68 if is_viewport_sector else 0.88
        create_box(
            f"LowerArmorPlate_{s}",
            (0.22, 0.82, lower_h),
            (pca * 1.12, psa * 1.12, lower_z),
            rotation=(0.0, math.radians(14.0), plate_ang),
            mat=mat_obsidian,
            bevel_width=0.018,
        )

        # Upper interlocking chamfered armor plate (stepped outward & angled inward)
        upper_z = 0.92 if is_viewport_sector else 0.78
        upper_h = 0.54 if is_viewport_sector else 0.72
        create_box(
            f"UpperArmorPlate_{s}",
            (0.20, 0.78, upper_h),
            (pca * 1.06, psa * 1.06, upper_z),
            rotation=(0.0, math.radians(-22.0), plate_ang),
            mat=mat_titanium if s % 2 == 0 else mat_obsidian,
            bevel_width=0.018,
        )

        # Precision titanium clamping bracket on each plate
        create_box(
            f"ArmorClamp_{s}",
            (0.26, 0.22, 0.14),
            (pca * 1.18, psa * 1.18, 0.42 if not is_viewport_sector else -0.32),
            rotation=(0.0, 0.0, plate_ang),
            mat=mat_steel,
            bevel_width=0.008,
        )

    # Top Vault Crown Cap (heavy octagonal shielded lid with glowing seam beneath)
    create_cylinder("VaultCapLower", 1.04, 0.16, segments=8, location=(0.0, 0.0, 1.24), rotation=(0.0, 0.0, math.pi / 8.0), mat=mat_titanium, bevel_width=0.016)
    create_cylinder("VaultCapUpper", 0.82, 0.14, segments=8, location=(0.0, 0.0, 1.37), rotation=(0.0, 0.0, math.pi / 8.0), mat=mat_obsidian, bevel_width=0.016)
    create_cylinder("VaultCapSeal", 0.46, 0.06, segments=8, location=(0.0, 0.0, 1.46), rotation=(0.0, 0.0, math.pi / 8.0), mat=mat_steel, bevel_width=0.008)
    create_torus_ring("VaultCapStatusRing", 0.48, 0.012, location=(0.0, 0.0, 1.44), mat=mat_emit_cyan)

    # Recessed hex bolts on crown cap
    for b_i in range(8):
        ang = 2.0 * math.pi * b_i / 8.0
        create_cylinder(
            f"CrownBolt_{b_i}",
            0.04,
            0.04,
            segments=6,
            location=(math.cos(ang) * 0.66, math.sin(ang) * 0.66, 1.44),
            mat=mat_steel,
            bevel_width=0.004,
        )

    # Studio 3-Point Lighting + Internal Core Light
    add_area_light("KeyLight", (4.6, -4.8, 5.4), (0.0, 0.0, 0.35), energy=620.0, size=4.2, hex_color="#e2e8f0")
    add_area_light("RimLeft", (-4.6, 3.2, 3.6), (0.0, 0.0, 0.4), energy=760.0, size=4.2, size_y=2.2, hex_color="#7dd3fc")
    add_area_light("RimBack", (1.2, 5.2, 3.2), (0.0, 0.0, 0.5), energy=520.0, size=3.6, hex_color="#94a3b8")
    add_point_light("CoreInternalLight", core_center, energy=180.0, hex_color=HEX_CYAN, radius=0.35)

    setup_camera_look_at(scene, location=(4.45, -5.05, 2.50), target=(0.0, 0.0, 0.22), lens=45.0, dof_fstop=5.6)

    scene.render.filepath = str(out_path)
    bpy.ops.render.render(write_still=True)


# ---------------------------------------------------------------------------
# Entrypoint
# ---------------------------------------------------------------------------

def main() -> int:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    jobs = [
        ("hero-vault.png", render_hero_vault),
        ("mutation-prism.png", render_mutation_prism),
        ("security-enclave.png", render_security_enclave),
    ]

    for filename, fn in jobs:
        out_path = OUT_DIR / filename
        t0 = time.perf_counter()
        print(f"[Cordis 3D] Rendering {out_path} ...")
        fn(out_path)
        dt = time.perf_counter() - t0
        size_kb = out_path.stat().st_size / 1024.0 if out_path.exists() else 0.0
        print(f"[Cordis 3D] Saved {filename} ({size_kb:.1f} KB) in {dt:.2f}s")

    return 0


if __name__ == "__main__":
    sys.exit(main())
