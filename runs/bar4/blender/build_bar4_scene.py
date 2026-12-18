#!/usr/bin/env python3
"""
Build the complete Bar 4 master 3D scene in Blender 5.3.
Creates architecture, mahogany bar, back-bar bottles, rainy window + Neon OPEN sign,
README chalkboard, ElevenLabs jukebox, hero glowing Kitchen Blender on a pedestal,
LED chat ticker, cinema playback screen, three articulated stylized characters
(Neon, Fable, Astra), Bartender silhouette, cinematic lighting, and compositor bloom.
Saves to /d1/bar4/blender/bar4_master.blend.
"""
import math
import os
import random
import bpy
import bmesh
from mathutils import Vector, Euler

TEX_DIR = "/d1/bar4/blender/textures"
OPENING_CARD = "/d1/bar4/edit/cards/opening.jpg"
MASTER_BLEND = "/d1/bar4/blender/bar4_master.blend"


# ---------------------------------------------------------------------------
# Helpers: Collections, Transforms, Smoothing, Materials
# ---------------------------------------------------------------------------

def clear_scene():
    # Clean all objects, collections, and datablocks safely without resetting user prefs
    scene = bpy.context.scene
    for obj in list(bpy.data.objects):
        bpy.data.objects.remove(obj, do_unlink=True)
    for col in list(bpy.data.collections):
        bpy.data.collections.remove(col)
    for block_group in (
        bpy.data.meshes, bpy.data.curves, bpy.data.lights,
        bpy.data.cameras, bpy.data.materials, bpy.data.images,
    ):
        for blk in list(block_group):
            if blk.users == 0:
                block_group.remove(blk)
    # Ensure a clean World exists
    world = bpy.data.worlds.new("Bar4_World")
    scene.world = world
    world.use_nodes = True
    nt = world.node_tree
    nt.nodes.clear()
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Color"].default_value = (0.018, 0.022, 0.038, 1.0)
    bg.inputs["Strength"].default_value = 0.55
    out = nt.nodes.new("ShaderNodeOutputWorld")
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])


def get_or_create_collection(name, parent=None):
    if name in bpy.data.collections:
        return bpy.data.collections[name]
    col = bpy.data.collections.new(name)
    if parent is None:
        bpy.context.scene.collection.children.link(col)
    else:
        parent.children.link(col)
    return col


def link_obj(obj, col):
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    col.objects.link(obj)
    return obj


def set_smooth(obj):
    if obj.type == 'MESH' and obj.data:
        mesh = obj.data
        mesh.polygons.foreach_set("use_smooth", [True] * len(mesh.polygons))
        mesh.update()


def add_bevel(obj, width=0.012, segments=2):
    mod = obj.modifiers.new("Bevel", "BEVEL")
    mod.width = width
    mod.segments = segments
    mod.limit_method = 'ANGLE'
    mod.angle_limit = math.radians(32)
    return mod


def make_empty(name, location, col, parent=None, size=0.25):
    emp = bpy.data.objects.new(name, None)
    emp.empty_display_size = size
    emp.empty_display_type = 'PLAIN_AXES'
    emp.location = location
    link_obj(emp, col)
    if parent is not None:
        emp.parent = parent
    return emp


def make_box(name, size, location, col, mat=None, rot=(0, 0, 0), bevel=0.0, parent=None):
    mesh = bpy.data.meshes.new(name + "_Mesh")
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    sx, sy, sz = size
    bmesh.ops.scale(bm, vec=(sx, sy, sz), verts=bm.verts)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    obj.location = location
    obj.rotation_euler = rot
    link_obj(obj, col)
    if parent is not None:
        obj.parent = parent
    if bevel > 0.0:
        add_bevel(obj, width=bevel, segments=2)
    if mat is not None:
        obj.data.materials.append(mat)
    return obj


def make_cyl(name, radius, depth, location, col, mat=None, verts=32, rot=(0, 0, 0), parent=None, smooth=True):
    mesh = bpy.data.meshes.new(name + "_Mesh")
    bm = bmesh.new()
    bmesh.ops.create_cone(
        bm, cap_ends=True, cap_tris=False, segments=verts,
        radius1=radius, radius2=radius, depth=depth
    )
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    obj.location = location
    obj.rotation_euler = rot
    link_obj(obj, col)
    if parent is not None:
        obj.parent = parent
    if smooth:
        set_smooth(obj)
    if mat is not None:
        obj.data.materials.append(mat)
    return obj


def make_cone(name, r1, r2, depth, location, col, mat=None, verts=32, rot=(0, 0, 0), parent=None, smooth=True):
    mesh = bpy.data.meshes.new(name + "_Mesh")
    bm = bmesh.new()
    bmesh.ops.create_cone(
        bm, cap_ends=True, cap_tris=False, segments=verts,
        radius1=r1, radius2=r2, depth=depth
    )
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    obj.location = location
    obj.rotation_euler = rot
    link_obj(obj, col)
    if parent is not None:
        obj.parent = parent
    if smooth:
        set_smooth(obj)
    if mat is not None:
        obj.data.materials.append(mat)
    return obj


def make_sphere(name, radius, location, col, mat=None, segs=28, rings=18, scale=(1, 1, 1), rot=(0, 0, 0), parent=None):
    mesh = bpy.data.meshes.new(name + "_Mesh")
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=segs, v_segments=rings, radius=radius)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    obj.location = location
    obj.scale = scale
    obj.rotation_euler = rot
    link_obj(obj, col)
    if parent is not None:
        obj.parent = parent
    set_smooth(obj)
    if mat is not None:
        obj.data.materials.append(mat)
    return obj


def make_torus_curve(name, radius, tube_r, location, col, mat=None, rot=(0, 0, 0), scale=(1, 1, 1), parent=None, segs=48):
    curve_data = bpy.data.curves.new(name + "_Curve", type='CURVE')
    curve_data.dimensions = '3D'
    curve_data.bevel_depth = tube_r
    curve_data.bevel_resolution = 6
    curve_data.resolution_u = 24
    spline = curve_data.splines.new('POLY')
    spline.points.add(segs - 1)
    for i in range(segs):
        a = 2.0 * math.pi * i / segs
        spline.points[i].co = (math.cos(a) * radius, math.sin(a) * radius, 0.0, 1.0)
    spline.use_cyclic_u = True
    obj = bpy.data.objects.new(name, curve_data)
    obj.location = location
    obj.rotation_euler = rot
    obj.scale = scale
    link_obj(obj, col)
    if parent is not None:
        obj.parent = parent
    if mat is not None:
        obj.data.materials.append(mat)
    return obj


def make_tube_polyline(name, points, tube_r, col, mat=None, cyclic=False, smooth_bezier=True, parent=None, location=(0, 0, 0), rot=(0, 0, 0)):
    curve_data = bpy.data.curves.new(name + "_Curve", type='CURVE')
    curve_data.dimensions = '3D'
    curve_data.bevel_depth = tube_r
    curve_data.bevel_resolution = 6
    curve_data.fill_mode = 'FULL'
    curve_data.use_fill_caps = True
    if smooth_bezier:
        spline = curve_data.splines.new('NURBS')
        spline.points.add(len(points) - 1)
        for i, pt in enumerate(points):
            spline.points[i].co = (pt[0], pt[1], pt[2], 1.0)
        spline.use_cyclic_u = cyclic
        if not cyclic:
            spline.use_endpoint_u = True
        spline.order_u = min(3, len(points))
        spline.resolution_u = 16
    else:
        spline = curve_data.splines.new('POLY')
        spline.points.add(len(points) - 1)
        for i, pt in enumerate(points):
            spline.points[i].co = (pt[0], pt[1], pt[2], 1.0)
        spline.use_cyclic_u = cyclic
    obj = bpy.data.objects.new(name, curve_data)
    obj.location = location
    obj.rotation_euler = rot
    link_obj(obj, col)
    if parent is not None:
        obj.parent = parent
    if mat is not None:
        obj.data.materials.append(mat)
    return obj


def make_textured_plane(name, width, height, location, rot, col, image_path, emission=0.0, roughness=0.5, uv_scale=(1.0, 1.0), parent=None, mat_name=None):
    mesh = bpy.data.meshes.new(name + "_Mesh")
    hw, hh = width / 2.0, height / 2.0
    verts = [(-hw, 0, -hh), (hw, 0, -hh), (hw, 0, hh), (-hw, 0, hh)]
    faces = [(0, 1, 2, 3)]
    mesh.from_pydata(verts, [], faces)
    uv_layer = mesh.uv_layers.new(name="UVMap")
    uvs = [(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)]
    for i, loop in enumerate(mesh.loops):
        uv_layer.data[i].uv = uvs[i]
    mesh.update()

    obj = bpy.data.objects.new(name, mesh)
    obj.location = location
    obj.rotation_euler = rot
    link_obj(obj, col)
    if parent is not None:
        obj.parent = parent

    mname = mat_name or (name + "_Mat")
    mat = bpy.data.materials.new(mname)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = roughness

    tex_coord = nt.nodes.new("ShaderNodeTexCoord")
    mapping = nt.nodes.new("ShaderNodeMapping")
    mapping.name = "Mapping"
    mapping.inputs["Scale"].default_value = (uv_scale[0], uv_scale[1], 1.0)

    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.extension = 'REPEAT'
    if os.path.exists(image_path):
        img = bpy.data.images.load(image_path, check_existing=True)
        tex.image = img

    nt.links.new(tex_coord.outputs["UV"], mapping.inputs["Vector"])
    nt.links.new(mapping.outputs["Vector"], tex.inputs["Vector"])
    nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    if emission > 0.0:
        nt.links.new(tex.outputs["Color"], bsdf.inputs["Emission Color"])
        bsdf.inputs["Emission Strength"].default_value = emission
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    obj.data.materials.append(mat)
    return obj, mat


# ---------------------------------------------------------------------------
# Procedural Materials Library
# ---------------------------------------------------------------------------

def create_materials():
    M = {}

    def pbr(name, color, metallic=0.0, roughness=0.45, coat=0.0, emission=None, em_strength=0.0, alpha=1.0, transmission=0.0, ior=1.45):
        mat = bpy.data.materials.new(name)
        mat.use_nodes = True
        bsdf = mat.node_tree.nodes.get("Principled BSDF")
        bsdf.inputs["Base Color"].default_value = (*color, 1.0)
        bsdf.inputs["Metallic"].default_value = metallic
        bsdf.inputs["Roughness"].default_value = roughness
        bsdf.inputs["Coat Weight"].default_value = coat
        bsdf.inputs["Coat Roughness"].default_value = 0.08
        bsdf.inputs["IOR"].default_value = ior
        bsdf.inputs["Transmission Weight"].default_value = transmission
        bsdf.inputs["Alpha"].default_value = alpha
        if emission is not None:
            bsdf.inputs["Emission Color"].default_value = (*emission, 1.0)
            bsdf.inputs["Emission Strength"].default_value = em_strength
        M[name] = mat
        return mat

    # Procedural Dark Walnut Wood (for bar top, counter, shelving, floor)
    def make_wood(name, col_a, col_b, scale_vec=(2.5, 16.0, 2.5), roughness=0.22, coat=0.6):
        mat = bpy.data.materials.new(name)
        mat.use_nodes = True
        nt = mat.node_tree
        bsdf = nt.nodes.get("Principled BSDF")
        tc = nt.nodes.new("ShaderNodeTexCoord")
        mp = nt.nodes.new("ShaderNodeMapping")
        mp.inputs["Scale"].default_value = scale_vec
        noise = nt.nodes.new("ShaderNodeTexNoise")
        noise.inputs["Scale"].default_value = 4.5
        noise.inputs["Detail"].default_value = 8.0
        noise.inputs["Distortion"].default_value = 1.6
        ramp = nt.nodes.new("ShaderNodeValToRGB")
        ramp.color_ramp.elements[0].position = 0.25
        ramp.color_ramp.elements[0].color = (*col_a, 1.0)
        ramp.color_ramp.elements[1].position = 0.78
        ramp.color_ramp.elements[1].color = (*col_b, 1.0)
        bump = nt.nodes.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value = 0.06
        nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
        nt.links.new(mp.outputs["Vector"], noise.inputs["Vector"])
        nt.links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
        nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
        nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])
        nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
        bsdf.inputs["Roughness"].default_value = roughness
        bsdf.inputs["Coat Weight"].default_value = coat
        bsdf.inputs["Coat Roughness"].default_value = 0.08
        M[name] = mat
        return mat

    # Procedural Exposed Dark Brick Wall
    def make_brick(name):
        mat = bpy.data.materials.new(name)
        mat.use_nodes = True
        nt = mat.node_tree
        bsdf = nt.nodes.get("Principled BSDF")
        tc = nt.nodes.new("ShaderNodeTexCoord")
        mp = nt.nodes.new("ShaderNodeMapping")
        mp.inputs["Scale"].default_value = (1.6, 1.6, 1.6)
        brick = nt.nodes.new("ShaderNodeTexBrick")
        brick.inputs["Color1"].default_value = (0.14, 0.055, 0.042, 1.0)
        brick.inputs["Color2"].default_value = (0.085, 0.036, 0.032, 1.0)
        brick.inputs["Mortar"].default_value = (0.045, 0.042, 0.045, 1.0)
        brick.inputs["Scale"].default_value = 2.6
        brick.inputs["Mortar Size"].default_value = 0.022
        brick.inputs["Brick Width"].default_value = 0.45
        brick.inputs["Row Height"].default_value = 0.18
        bump = nt.nodes.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value = 0.35
        nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
        nt.links.new(mp.outputs["Vector"], brick.inputs["Vector"])
        nt.links.new(brick.outputs["Color"], bsdf.inputs["Base Color"])
        nt.links.new(brick.outputs["Fac"], bump.inputs["Height"])
        nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
        bsdf.inputs["Roughness"].default_value = 0.82
        M[name] = mat
        return mat

    make_wood("Wood_Mahogany_Gloss", (0.07, 0.024, 0.014), (0.16, 0.062, 0.032), (1.8, 12.0, 2.0), roughness=0.16, coat=0.85)
    make_wood("Wood_Walnut_Satin", (0.055, 0.026, 0.016), (0.11, 0.052, 0.030), (2.2, 9.0, 2.2), roughness=0.35, coat=0.25)
    make_wood("Wood_Floor", (0.042, 0.024, 0.016), (0.082, 0.048, 0.030), (1.2, 6.0, 1.2), roughness=0.28, coat=0.35)
    make_brick("Wall_Brick")

    pbr("Wall_Teal_Plaster", (0.032, 0.078, 0.082), roughness=0.72)
    pbr("Ceiling_Dark", (0.028, 0.024, 0.024), roughness=0.85)
    pbr("Brass_Polished", (0.82, 0.62, 0.24), metallic=0.95, roughness=0.22)
    pbr("Brass_Antique", (0.58, 0.41, 0.17), metallic=0.88, roughness=0.36)
    pbr("Chrome", (0.86, 0.89, 0.92), metallic=0.98, roughness=0.10)
    pbr("Dark_Metal", (0.06, 0.065, 0.075), metallic=0.85, roughness=0.35)
    pbr("Mirror_Antique", (0.68, 0.66, 0.60), metallic=0.96, roughness=0.06)
    pbr("Leather_Forest", (0.035, 0.095, 0.075), roughness=0.38, coat=0.25)
    pbr("Velvet_Crimson", (0.28, 0.022, 0.038), roughness=0.92)
    pbr("Glass_Clear", (0.94, 0.98, 1.0), roughness=0.04, transmission=0.92, ior=1.45, alpha=0.18)
    pbr("Glass_Rain", (0.78, 0.88, 0.96), roughness=0.14, transmission=0.72, ior=1.45, alpha=0.28)
    pbr("Bottle_Amber", (0.78, 0.36, 0.06), roughness=0.08, transmission=0.72, emission=(0.78, 0.32, 0.04), em_strength=0.45)
    pbr("Bottle_Emerald", (0.08, 0.56, 0.28), roughness=0.08, transmission=0.72, emission=(0.06, 0.45, 0.22), em_strength=0.38)
    pbr("Bottle_Ruby", (0.68, 0.07, 0.14), roughness=0.08, transmission=0.72, emission=(0.62, 0.06, 0.12), em_strength=0.42)
    pbr("Bottle_Sapphire", (0.08, 0.34, 0.78), roughness=0.08, transmission=0.72, emission=(0.06, 0.28, 0.72), em_strength=0.45)
    pbr("Bottle_Honey", (0.90, 0.64, 0.16), roughness=0.08, transmission=0.72, emission=(0.85, 0.56, 0.12), em_strength=0.40)

    # Emissive Hero Materials (individually controllable for animation!)
    pbr("Mat_Neon_OPEN_Pink", (1.0, 0.12, 0.48), roughness=0.1, emission=(1.0, 0.14, 0.52), em_strength=14.0)
    pbr("Mat_Neon_OPEN_Cyan", (0.05, 0.92, 1.0), roughness=0.1, emission=(0.06, 0.94, 1.0), em_strength=14.0)
    pbr("Mat_Bulb_Neon", (1.0, 0.85, 0.58), roughness=0.1, emission=(1.0, 0.78, 0.45), em_strength=18.0)
    pbr("Mat_Bulb_Fable", (1.0, 0.85, 0.58), roughness=0.1, emission=(1.0, 0.78, 0.45), em_strength=18.0)
    pbr("Mat_Bulb_Astra", (1.0, 0.85, 0.58), roughness=0.1, emission=(1.0, 0.78, 0.45), em_strength=18.0)
    pbr("Mat_Warm_Strip", (1.0, 0.72, 0.35), roughness=0.2, emission=(1.0, 0.68, 0.28), em_strength=6.5)

    # Character: NEON (bent neon tubes: hot pink & electric cyan)
    pbr("Neon_Tube_Pink", (1.0, 0.12, 0.52), roughness=0.08, emission=(1.0, 0.14, 0.56), em_strength=9.0)
    pbr("Neon_Tube_Cyan", (0.04, 0.94, 1.0), roughness=0.08, emission=(0.05, 0.95, 1.0), em_strength=9.5)
    pbr("Neon_Core_Obsidian", (0.03, 0.035, 0.055), metallic=0.25, roughness=0.12, coat=0.9)
    pbr("Neon_Mouth_Glow", (1.0, 0.25, 0.72), roughness=0.1, emission=(1.0, 0.30, 0.78), em_strength=12.0)

    # Character: FABLE (warm amber lantern, parchment, terracotta cloak)
    pbr("Fable_Cloak", (0.44, 0.13, 0.07), roughness=0.68)
    pbr("Fable_Parchment", (0.88, 0.78, 0.56), roughness=0.62, emission=(0.95, 0.74, 0.40), em_strength=0.12)
    pbr("Fable_Lantern_Glass", (0.96, 0.52, 0.14), roughness=0.22, emission=(1.0, 0.48, 0.10), em_strength=2.2)
    pbr("Fable_Core_Flame", (1.0, 0.72, 0.22), roughness=0.1, emission=(1.0, 0.65, 0.16), em_strength=11.0)
    pbr("Fable_Eye_Glow", (1.0, 0.94, 0.74), roughness=0.1, emission=(1.0, 0.90, 0.62), em_strength=5.5)

    # Character: ASTRA (cool silver-blue, porcelain, orbiting gold star)
    pbr("Astra_Coat_Navy", (0.045, 0.082, 0.165), metallic=0.22, roughness=0.36, coat=0.3)
    pbr("Astra_Silver_Blue", (0.62, 0.76, 0.92), metallic=0.72, roughness=0.18, coat=0.5)
    pbr("Astra_Visor", (0.03, 0.05, 0.095), metallic=0.15, roughness=0.08, coat=0.9)
    pbr("Astra_Eye_Glow", (0.58, 0.88, 1.0), roughness=0.1, emission=(0.55, 0.88, 1.0), em_strength=10.0)
    pbr("Astra_Star_Gold", (1.0, 0.88, 0.46), metallic=0.6, roughness=0.15, emission=(1.0, 0.84, 0.38), em_strength=12.0)

    # Character: BARTENDER
    pbr("Bartender_Vest", (0.045, 0.045, 0.052), roughness=0.78)
    pbr("Bartender_Shirt", (0.82, 0.79, 0.72), roughness=0.65)
    pbr("Bartender_Skin", (0.45, 0.32, 0.25), roughness=0.58)
    pbr("Bartender_Silhouette", (0.032, 0.028, 0.032), roughness=0.68)

    # Hero Kitchen Blender accents
    pbr("Blender_Orange_Glow", (1.0, 0.42, 0.04), roughness=0.12, emission=(1.0, 0.42, 0.04), em_strength=11.0)
    pbr("Blender_Blue_Glow", (0.10, 0.56, 1.0), roughness=0.12, emission=(0.12, 0.58, 1.0), em_strength=11.0)
    pbr("Jukebox_Gold_Grille", (0.78, 0.58, 0.24), metallic=0.65, roughness=0.45, emission=(0.95, 0.64, 0.22), em_strength=1.6)
    pbr("Jukebox_Arch_Amber", (1.0, 0.62, 0.14), roughness=0.1, emission=(1.0, 0.60, 0.12), em_strength=9.0)
    pbr("Jukebox_Arch_Pink", (1.0, 0.18, 0.52), roughness=0.1, emission=(1.0, 0.18, 0.52), em_strength=8.0)
    pbr("Jukebox_Arch_Cyan", (0.08, 0.88, 1.0), roughness=0.1, emission=(0.08, 0.88, 1.0), em_strength=8.0)

    return M


# ---------------------------------------------------------------------------
# 1. Room Architecture + Rainy Window
# ---------------------------------------------------------------------------

def build_architecture(M, col):
    # Floor (X: -5..5, Y: -4..4.5, Z=0)
    make_box("Floor", (10.4, 9.0, 0.12), (0.0, 0.25, -0.06), col, M["Wood_Floor"])
    # Ceiling + exposed wooden rafters
    make_box("Ceiling", (10.4, 9.0, 0.15), (0.0, 0.25, 3.68), col, M["Ceiling_Dark"])
    for y in (-2.5, -0.8, 0.9, 2.6, 4.1):
        make_box(f"Ceiling_Beam_{y:.1f}", (10.2, 0.22, 0.24), (0.0, y, 3.52), col, M["Wood_Walnut_Satin"], bevel=0.01)

    # Back Wall (Y = +4.5) - Brick upper + walnut wainscoting lower
    make_box("Wall_Back_Upper", (10.2, 0.18, 2.6), (0.0, 4.55, 2.35), col, M["Wall_Brick"])
    make_box("Wall_Back_Wainscot", (10.2, 0.22, 1.08), (0.0, 4.52, 0.54), col, M["Wood_Walnut_Satin"])
    make_box("Wall_Back_Rail", (10.2, 0.26, 0.08), (0.0, 4.50, 1.08), col, M["Wood_Mahogany_Gloss"], bevel=0.01)

    # Right Wall (X = +5.0) - Teal plaster upper + wood wainscot
    make_box("Wall_Right_Upper", (0.18, 9.0, 2.6), (5.05, 0.25, 2.35), col, M["Wall_Teal_Plaster"])
    make_box("Wall_Right_Wainscot", (0.22, 9.0, 1.08), (5.02, 0.25, 0.54), col, M["Wood_Walnut_Satin"])
    make_box("Wall_Right_Rail", (0.26, 9.0, 0.08), (5.00, 0.25, 1.08), col, M["Wood_Mahogany_Gloss"], bevel=0.01)

    # Front Wall behind camera (Y = -4.2) so reflections look enclosed
    make_box("Wall_Front", (10.2, 0.18, 3.7), (0.0, -4.2, 1.85), col, M["Wall_Teal_Plaster"])

    # Left Wall (X = -5.0) with large recessed Rainy Window opening (Y = -0.35 .. +2.15, Z = 1.05 .. 2.85)
    make_box("Wall_Left_Bottom", (0.22, 9.0, 1.05), (-5.02, 0.25, 0.525), col, M["Wood_Walnut_Satin"])
    make_box("Wall_Left_Top", (0.22, 9.0, 0.85), (-5.02, 0.25, 3.275), col, M["Wall_Brick"])
    make_box("Wall_Left_FrontSeg", (0.22, 3.85, 1.80), (-5.02, -2.275, 1.95), col, M["Wall_Brick"])
    make_box("Wall_Left_BackSeg", (0.22, 2.40, 1.80), (-5.02, 3.35, 1.95), col, M["Wall_Brick"])

    # Window Frame, Sill, Mullions
    make_box("Window_Sill", (0.36, 2.68, 0.08), (-4.96, 0.90, 1.05), col, M["Wood_Mahogany_Gloss"], bevel=0.01)
    make_box("Window_Header", (0.30, 2.68, 0.08), (-4.98, 0.90, 2.85), col, M["Wood_Walnut_Satin"], bevel=0.01)
    for wy in (-0.35, 0.90, 2.15):
        make_box(f"Window_Mullion_V_{wy:.2f}", (0.12, 0.06, 1.80), (-4.98, wy, 1.95), col, M["Wood_Walnut_Satin"])
    make_box("Window_Mullion_H", (0.10, 2.50, 0.05), (-4.98, 0.90, 1.95), col, M["Wood_Walnut_Satin"])

    # Rainy Night Cityscape Backdrop plane right outside window (facing +X into the bar)
    make_textured_plane(
        "Rainy_City_Backdrop", 3.1, 2.05,
        location=(-5.28, 0.90, 1.95),
        rot=(0.0, 0.0, -math.pi / 2.0),
        col=col,
        image_path=os.path.join(TEX_DIR, "rainy_window_city.png"),
        emission=1.35,
        roughness=0.9,
        mat_name="Mat_Rainy_City"
    )
    # Translucent glossy glass pane in window
    make_box("Window_Glass", (0.015, 2.48, 1.76), (-5.05, 0.90, 1.95), col, M["Glass_Rain"])


# ---------------------------------------------------------------------------
# 2. Mahogany Bar Counter, Back-Bar Shelves, Bottles, Stools & Drinks
# ---------------------------------------------------------------------------

def build_bar_and_furniture(M, col):
    # Main Bar Body (X = -3.1 .. +3.1, Y = 1.05 .. 1.85, Z = 0 .. 1.05)
    make_box("Bar_Body", (6.1, 0.80, 1.05), (0.0, 1.45, 0.525), col, M["Wood_Walnut_Satin"], bevel=0.01)
    # Recessed decorative panels along front apron (Y = 1.03)
    for i in range(-2, 3):
        px = i * 1.15
        make_box(f"Bar_Panel_{i+3}", (0.94, 0.04, 0.72), (px, 1.035, 0.56), col, M["Wood_Mahogany_Gloss"], bevel=0.008)
        make_box(f"Bar_BrassTrim_{i+3}", (0.98, 0.02, 0.02), (px, 1.02, 0.92), col, M["Brass_Polished"])
    # Glossy Mahogany Bar Countertop
    make_box("Bar_CounterTop", (6.36, 1.06, 0.08), (0.0, 1.40, 1.09), col, M["Wood_Mahogany_Gloss"], bevel=0.018)
    # Under-counter warm LED glow strip
    make_box("Bar_UnderLED", (5.9, 0.03, 0.02), (0.0, 0.96, 1.04), col, M["Mat_Warm_Strip"])

    # Brass Footrail + brackets
    make_cyl("Bar_Footrail", 0.024, 6.0, (0.0, 0.80, 0.20), col, M["Brass_Polished"], rot=(0.0, math.pi / 2.0, 0.0))
    for bx in (-2.5, -1.25, 0.0, 1.25, 2.5):
        make_cyl(f"Footrail_Bracket_{bx:.2f}", 0.014, 0.28, (bx, 0.92, 0.20), col, M["Brass_Polished"], rot=(math.pi / 2.0, 0.0, 0.0))
        make_cyl(f"Footrail_Post_{bx:.2f}", 0.014, 0.20, (bx, 0.80, 0.10), col, M["Brass_Polished"])

    # Back-bar credenza & shelves (Y = 3.7 .. 4.4)
    make_box("BackBar_Credenza", (5.8, 0.72, 0.98), (0.0, 4.08, 0.49), col, M["Wood_Walnut_Satin"], bevel=0.01)
    make_box("BackBar_Top", (5.92, 0.78, 0.06), (0.0, 4.06, 1.01), col, M["Wood_Mahogany_Gloss"], bevel=0.01)
    # Antique mirror frame behind shelves
    make_box("BackBar_MirrorFrame", (5.2, 0.08, 1.55), (0.0, 4.38, 1.82), col, M["Wood_Walnut_Satin"], bevel=0.012)
    make_box("BackBar_Mirror", (4.92, 0.03, 1.36), (0.0, 4.34, 1.82), col, M["Mirror_Antique"])
    # Side walnut pilasters
    for px in (-2.65, 2.65):
        make_box(f"BackBar_Pilaster_{px:.1f}", (0.24, 0.34, 2.55), (px, 4.28, 1.85), col, M["Wood_Walnut_Satin"], bevel=0.01)

    # 3 Illuminated Back-Bar Shelves + 28 Varied Glowing Glass Bottles
    rng = random.Random(404)
    bottle_mats = [M["Bottle_Amber"], M["Bottle_Emerald"], M["Bottle_Ruby"], M["Bottle_Sapphire"], M["Bottle_Honey"]]
    shelf_zs = [1.26, 1.72, 2.16]
    for s_idx, sz in enumerate(shelf_zs):
        make_box(f"BackBar_Shelf_{s_idx}", (4.86, 0.32, 0.035), (0.0, 4.18, sz), col, M["Wood_Mahogany_Gloss"], bevel=0.005)
        make_box(f"BackBar_ShelfLED_{s_idx}", (4.76, 0.03, 0.015), (0.0, 4.30, sz + 0.022), col, M["Mat_Warm_Strip"])
        # Place 9-10 bottles per shelf
        for b_idx in range(10):
            bx = -2.15 + b_idx * 0.48 + rng.uniform(-0.06, 0.06)
            by = 4.16 + rng.uniform(-0.04, 0.04)
            br = rng.uniform(0.036, 0.052)
            bh = rng.uniform(0.18, 0.27)
            bmat = rng.choice(bottle_mats)
            # Bottle body
            make_cyl(f"Bottle_{s_idx}_{b_idx}_Body", br, bh, (bx, by, sz + 0.02 + bh / 2.0), col, bmat, verts=20)
            # Bottle shoulder cone
            make_cone(f"Bottle_{s_idx}_{b_idx}_Sh", br, br * 0.38, 0.05, (bx, by, sz + 0.02 + bh + 0.025), col, bmat, verts=20)
            # Bottle neck
            make_cyl(f"Bottle_{s_idx}_{b_idx}_Neck", br * 0.36, 0.075, (bx, by, sz + 0.02 + bh + 0.085), col, bmat, verts=16)
            # Foil cap
            cap_mat = M["Brass_Polished"] if (b_idx % 2 == 0) else M["Dark_Metal"]
            make_cyl(f"Bottle_{s_idx}_{b_idx}_Cap", br * 0.40, 0.028, (bx, by, sz + 0.02 + bh + 0.13), col, cap_mat, verts=16)

    # Three Classic Swivel Barstools at X = -1.15, 0.0, +1.15, Y = 0.22
    for idx, (sname, sx) in enumerate([("Neon", -1.15), ("Fable", 0.0), ("Astra", 1.15)]):
        sy = 0.22
        make_cone(f"Stool_{sname}_Base", 0.23, 0.14, 0.05, (sx, sy, 0.025), col, M["Chrome"], verts=28)
        make_cyl(f"Stool_{sname}_Post", 0.032, 0.72, (sx, sy, 0.38), col, M["Chrome"], verts=24)
        make_torus_curve(f"Stool_{sname}_Footring", 0.19, 0.011, (sx, sy, 0.26), col, M["Chrome"])
        for ang in (0, 2 * math.pi / 3, 4 * math.pi / 3):
            make_cyl(
                f"Stool_{sname}_Spoke_{ang:.1f}", 0.008, 0.18,
                (sx + math.cos(ang) * 0.095, sy + math.sin(ang) * 0.095, 0.26),
                col, M["Chrome"], rot=(0.0, math.pi / 2.0, ang)
            )
        # Cushion chrome rim + plush forest-leather cushion
        make_cyl(f"Stool_{sname}_Rim", 0.205, 0.04, (sx, sy, 0.74), col, M["Chrome"], verts=32)
        make_cyl(f"Stool_{sname}_Seat", 0.195, 0.085, (sx, sy, 0.79), col, M["Leather_Forest"], verts=32)
        make_sphere(f"Stool_{sname}_SeatTop", 0.195, (sx, sy, 0.825), col, M["Leather_Forest"], scale=(1.0, 1.0, 0.22))

    # Signature Drinks & Coasters on the Bar Counter (Z = 1.13)
    # 1. Neon's tall cyan/pink prism highball
    make_cyl("Coaster_Neon", 0.055, 0.008, (-1.02, 1.05, 1.134), col, M["Dark_Metal"])
    make_cyl("Drink_Neon_Glass", 0.036, 0.15, (-1.02, 1.05, 1.213), col, M["Glass_Clear"], verts=20)
    make_cyl("Drink_Neon_Liquid", 0.030, 0.115, (-1.02, 1.05, 1.198), col, M["Neon_Tube_Cyan"], verts=20)
    make_cyl("Drink_Neon_Straw", 0.005, 0.20, (-1.01, 1.05, 1.24), col, M["Neon_Tube_Pink"], rot=(0.0, 0.18, 0.2))

    # 2. Fable's warm amber whiskey rocks glass
    make_cyl("Coaster_Fable", 0.058, 0.008, (0.12, 1.06, 1.134), col, M["Brass_Antique"])
    make_cyl("Drink_Fable_Glass", 0.044, 0.095, (0.12, 1.06, 1.186), col, M["Glass_Clear"], verts=24)
    make_cyl("Drink_Fable_Liquid", 0.038, 0.058, (0.12, 1.06, 1.170), col, M["Bottle_Amber"], verts=24)
    make_box("Drink_Fable_Ice", (0.032, 0.032, 0.032), (0.12, 1.06, 1.180), col, M["Glass_Clear"], rot=(0.2, 0.3, 0.5), bevel=0.004)

    # 3. Astra's sleek silver-rimmed coupe martini glass
    make_cyl("Coaster_Astra", 0.055, 0.008, (1.12, 1.05, 1.134), col, M["Astra_Silver_Blue"])
    make_cyl("Drink_Astra_Foot", 0.036, 0.008, (1.12, 1.05, 1.142), col, M["Glass_Clear"])
    make_cyl("Drink_Astra_Stem", 0.006, 0.095, (1.12, 1.05, 1.192), col, M["Glass_Clear"])
    make_cone("Drink_Astra_Bowl", 0.008, 0.058, 0.062, (1.12, 1.05, 1.268), col, M["Glass_Clear"], verts=28)
    make_cone("Drink_Astra_Liquid", 0.006, 0.048, 0.044, (1.12, 1.05, 1.265), col, M["Bottle_Sapphire"], verts=28)
    make_sphere("Drink_Astra_StarGarnish", 0.011, (1.13, 1.05, 1.292), col, M["Astra_Star_Gold"])

    # Bartender's Goal Glass (animatable: slides forward on bar during Beat 2!)
    goal_glass = make_empty("Goal_Glass_Root", (0.0, 1.62, 1.132), col, size=0.12)
    make_cyl("Goal_Glass_Coaster", 0.062, 0.008, (0, 0, 0.004), col, M["Brass_Polished"], parent=goal_glass)
    make_cyl("Goal_Glass_Cup", 0.045, 0.11, (0, 0, 0.063), col, M["Glass_Clear"], parent=goal_glass)
    make_cyl("Goal_Glass_Drink", 0.038, 0.072, (0, 0, 0.048), col, M["Bottle_Honey"], parent=goal_glass)

    # Tiny vintage Matchbook (Astra's opening.jpg!) resting near center-left bar
    if os.path.exists(OPENING_CARD):
        make_textured_plane(
            "Bar_Matchbook", 0.11, 0.075,
            location=(-0.38, 1.02, 1.136),
            rot=(-math.pi / 2.0, 0.0, 0.24),
            col=col,
            image_path=OPENING_CARD,
            emission=0.05,
            roughness=0.55,
            mat_name="Mat_Matchbook"
        )


# ---------------------------------------------------------------------------
# 3. Hero Story Props: OPEN Neon Sign, Chalkboard, Jukebox, THE BLENDER,
#    LED Chat Ticker, Cinema Playback Screen
# ---------------------------------------------------------------------------

def build_neon_open_sign(M, col):
    """3D bent neon-tube OPEN sign hanging inside the rainy left window (facing +X)."""
    root = make_empty("Neon_OPEN_Sign_Root", (-4.78, 0.90, 2.20), col, size=0.2)
    # Dark transformer backing frame & hanging wires
    make_box("OPEN_BackBar", (0.03, 1.26, 0.05), (-0.03, 0.0, 0.28), col, M["Dark_Metal"], parent=root)
    for wy in (-0.48, 0.48):
        make_cyl(f"OPEN_Chain_{wy:.2f}", 0.004, 0.65, (-0.02, wy, 0.60), col, M["Dark_Metal"], parent=root)

    # Rounded pink neon outer border (in YZ plane, X=0)
    border_pts = [
        (0.0, -0.60, -0.24), (0.0, 0.60, -0.24), (0.0, 0.64, -0.20),
        (0.0, 0.64, 0.20), (0.0, 0.60, 0.24), (0.0, -0.60, 0.24),
        (0.0, -0.64, 0.20), (0.0, -0.64, -0.20)
    ]
    make_tube_polyline("OPEN_Border", border_pts, 0.015, col, M["Mat_Neon_OPEN_Pink"], cyclic=True, smooth_bezier=False, parent=root)

    # Neon tube strokes for O - P - E - N (facing +X, left-to-right along +Y so readable from inside bar!)
    # Note: Looking from inside the bar toward -X, left is -Y and right is +Y!
    # Wait: camera at +X looking toward -X has -Y on the LEFT and +Y on the RIGHT! Let's verify:
    # Forward = (-1, 0, 0), Up = (0, 0, 1) => Right = Forward x Up = (0, 1, 0) = +Y!
    # YES! So left-to-right on the left wall is -Y -> +Y!
    r = 0.015
    # 'O' centered at y = -0.42
    o_pts = [(0.01, -0.42 + 0.10 * math.cos(a), 0.14 * math.sin(a)) for a in [2 * math.pi * i / 16 for i in range(16)]]
    make_tube_polyline("OPEN_Letter_O", o_pts, r, col, M["Mat_Neon_OPEN_Cyan"], cyclic=True, smooth_bezier=False, parent=root)

    # 'P' centered at y = -0.14
    p_stem = [(0.01, -0.22, -0.14), (0.01, -0.22, 0.14)]
    p_loop = [(0.01, -0.22, 0.14), (0.01, -0.07, 0.14), (0.01, -0.04, 0.09), (0.01, -0.04, 0.04), (0.01, -0.07, 0.00), (0.01, -0.22, 0.00)]
    make_tube_polyline("OPEN_Letter_P1", p_stem, r, col, M["Mat_Neon_OPEN_Cyan"], cyclic=False, smooth_bezier=False, parent=root)
    make_tube_polyline("OPEN_Letter_P2", p_loop, r, col, M["Mat_Neon_OPEN_Cyan"], cyclic=False, smooth_bezier=True, parent=root)

    # 'E' centered at y = +0.14
    e_main = [(0.01, 0.22, 0.14), (0.01, 0.06, 0.14), (0.01, 0.06, -0.14), (0.01, 0.22, -0.14)]
    e_mid = [(0.01, 0.06, 0.00), (0.01, 0.19, 0.00)]
    make_tube_polyline("OPEN_Letter_E1", e_main, r, col, M["Mat_Neon_OPEN_Cyan"], cyclic=False, smooth_bezier=False, parent=root)
    make_tube_polyline("OPEN_Letter_E2", e_mid, r, col, M["Mat_Neon_OPEN_Cyan"], cyclic=False, smooth_bezier=False, parent=root)

    # 'N' centered at y = +0.42
    n_pts = [(0.01, 0.33, -0.14), (0.01, 0.33, 0.14), (0.01, 0.51, -0.14), (0.01, 0.51, 0.14)]
    make_tube_polyline("OPEN_Letter_N", n_pts, r, col, M["Mat_Neon_OPEN_Cyan"], cyclic=False, smooth_bezier=False, parent=root)

    return root


def build_chalkboard(M, col):
    """README Chalkboard on the left-back wall, angled slightly toward the room for crisp shots."""
    root = make_empty("Chalkboard_Root", (-4.80, 3.25, 1.92), col, size=0.2)
    # Local -Y is front face; rotating +90 deg (+pi/2) around Z makes local -Y point toward +X (into bar)!
    root.rotation_euler = (0.0, 0.0, math.pi / 2.0 - 0.14)
    # Wooden frame
    make_box("Chalkboard_Back", (1.68, 0.06, 1.08), (0.0, 0.04, 0.0), col, M["Wood_Walnut_Satin"], bevel=0.01, parent=root)
    make_box("Chalkboard_Ledge", (1.66, 0.11, 0.04), (0.0, -0.02, -0.53), col, M["Wood_Mahogany_Gloss"], bevel=0.006, parent=root)
    # Little chalk sticks on the ledge
    make_cyl("Chalk_Stick_1", 0.009, 0.08, (-0.32, -0.03, -0.50), col, M["Fable_Parchment"], rot=(0.0, math.pi / 2.0, 0.12), parent=root)
    make_cyl("Chalk_Stick_2", 0.009, 0.06, (-0.18, -0.03, -0.50), col, M["Neon_Tube_Cyan"], rot=(0.0, math.pi / 2.0, -0.08), parent=root)
    # Brass picture gallery light above chalkboard
    make_cyl("Chalkboard_LampBar", 0.018, 0.68, (0.0, -0.14, 0.62), col, M["Brass_Polished"], rot=(0.0, math.pi / 2.0, 0.0), parent=root)
    make_cyl("Chalkboard_LampArm", 0.010, 0.18, (0.0, -0.05, 0.62), col, M["Brass_Polished"], rot=(math.pi / 2.0, 0.0, 0.0), parent=root)

    # Textured chalkboard surface facing -Y in local coords (now pointing +X into the bar!)
    make_textured_plane(
        "Chalkboard_Face", 1.56, 0.96,
        location=(0.0, 0.005, 0.0),
        rot=(0.0, 0.0, 0.0),
        col=col,
        image_path=os.path.join(TEX_DIR, "chalkboard.png"),
        emission=0.45,
        roughness=0.88,
        parent=root,
        mat_name="Mat_Chalkboard"
    )
    return root


def build_jukebox(M, col):
    """Vintage Wurlitzer-style ElevenLabs Jukebox along the right wall."""
    root = make_empty("Jukebox_Root", (4.35, -0.15, 0.0), col, size=0.25)
    # Local -Y is front face; rotating -90 deg (-pi/2) around Z makes local -Y point toward -X (into bar)!
    root.rotation_euler = (0.0, 0.0, -math.pi / 2.0 - 0.35)

    # Lower cabinet body
    make_box("Jukebox_Base", (0.96, 0.56, 1.18), (0.0, 0.0, 0.59), col, M["Wood_Mahogany_Gloss"], bevel=0.025, parent=root)
    # Arched top cylinder (horizontal along Y)
    make_cyl("Jukebox_ArchTop", 0.48, 0.54, (0.0, 0.0, 1.18), col, M["Wood_Mahogany_Gloss"], verts=32, rot=(math.pi / 2.0, 0.0, 0.0), parent=root)

    # Glowing multi-color neon arch tubes along the front rim (Y = -0.285)
    for idx, (rad, mat) in enumerate([
        (0.46, M["Jukebox_Arch_Amber"]),
        (0.41, M["Jukebox_Arch_Pink"]),
        (0.36, M["Jukebox_Arch_Cyan"]),
    ]):
        pts = [(rad * math.cos(a), -0.285, 1.18 + rad * math.sin(a)) for a in [math.pi * i / 20 for i in range(21)]]
        # Extend straight down the sides
        pts = [(rad, -0.285, 0.16)] + pts + [(-rad, -0.285, 0.16)]
        make_tube_polyline(f"Jukebox_NeonArch_{idx}", pts, 0.018, col, mat, cyclic=False, smooth_bezier=False, parent=root)

    # Glowing golden speaker grille & chrome ribs
    make_box("Jukebox_Grille", (0.62, 0.04, 0.62), (0.0, -0.275, 0.48), col, M["Jukebox_Gold_Grille"], bevel=0.01, parent=root)
    for gx in (-0.22, -0.11, 0.0, 0.11, 0.22):
        make_box(f"Jukebox_Rib_{gx:.2f}", (0.022, 0.03, 0.64), (gx, -0.295, 0.48), col, M["Chrome"], parent=root)

    # Record display window with spinning vinyl record inside!
    make_box("Jukebox_WindowBack", (0.58, 0.05, 0.42), (0.0, -0.25, 1.16), col, M["Dark_Metal"], parent=root)
    vinyl = make_cyl("Jukebox_Vinyl", 0.15, 0.012, (0.0, -0.275, 1.18), col, M["Neon_Core_Obsidian"], rot=(math.pi / 2.0, 0.0, 0.0), parent=root)
    make_cyl("Jukebox_VinylLabel", 0.052, 0.016, (0.0, -0.280, 1.18), col, M["Jukebox_Arch_Amber"], rot=(math.pi / 2.0, 0.0, 0.0), parent=root)
    make_box("Jukebox_GlassFront", (0.60, 0.012, 0.44), (0.0, -0.292, 1.16), col, M["Glass_Clear"], parent=root)

    # Brass Plaque: "ELEVENLABS JUKEBOX — EVERY SONG COSTS CREDITS"
    make_textured_plane(
        "Jukebox_Plaque", 0.64, 0.20,
        location=(0.0, -0.298, 0.87),
        rot=(0.0, 0.0, 0.0),
        col=col,
        image_path=os.path.join(TEX_DIR, "jukebox_plaque.png"),
        emission=0.45,
        roughness=0.28,
        parent=root,
        mat_name="Mat_Jukebox_Plaque"
    )
    return root


def build_hero_blender(M, col):
    """THE BLENDER: Glowing literal kitchen blender on a velvet-draped museum pedestal!"""
    root = make_empty("Hero_Blender_Root", (3.68, 1.68, 0.0), col, size=0.25)
    # Local -Y is front face; rotate -0.52 rad so pedestal plaque & blender face stools & camera cleanly!
    root.rotation_euler = (0.0, 0.0, -0.52)

    # Fluted Oak Museum Pedestal (Z = 0 .. 1.02)
    make_box("Pedestal_Base", (0.76, 0.76, 0.12), (0.0, 0.0, 0.06), col, M["Wood_Walnut_Satin"], bevel=0.015, parent=root)
    make_box("Pedestal_Column", (0.58, 0.58, 0.82), (0.0, 0.0, 0.53), col, M["Wood_Mahogany_Gloss"], bevel=0.015, parent=root)
    make_box("Pedestal_Cap", (0.72, 0.72, 0.08), (0.0, 0.0, 0.98), col, M["Wood_Walnut_Satin"], bevel=0.015, parent=root)
    # Crimson Velvet Cushion Top
    make_box("Pedestal_Velvet", (0.64, 0.64, 0.045), (0.0, 0.0, 1.035), col, M["Velvet_Crimson"], bevel=0.016, parent=root)
    # Brass Plaque on front of pedestal
    make_textured_plane(
        "Blender_Plaque", 0.52, 0.16,
        location=(0.0, -0.305, 0.72),
        rot=(0.0, 0.0, 0.0),
        col=col,
        image_path=os.path.join(TEX_DIR, "blender_plaque.png"),
        emission=0.55,
        roughness=0.25,
        parent=root,
        mat_name="Mat_Blender_Plaque"
    )

    # KITCHEN BLENDER ASSEMBLY (Z = 1.06 .. 1.72)
    # Chrome motorized base
    make_cone("KitchenBlender_Base", 0.155, 0.115, 0.21, (0.0, 0.0, 1.165), col, M["Chrome"], verts=32, parent=root)
    make_cyl("KitchenBlender_TrimRing", 0.122, 0.024, (0.0, 0.0, 1.275), col, M["Dark_Metal"], verts=32, parent=root)
    # Glowing Blender-orange control dial + cyan/orange buttons on front of base
    make_cyl("KitchenBlender_Dial", 0.032, 0.035, (0.0, -0.140, 1.16), col, M["Blender_Orange_Glow"], rot=(math.pi / 2.0, 0.0, 0.0), parent=root)
    for b_idx, bx in enumerate((-0.065, -0.035, 0.035, 0.065)):
        bmat = M["Blender_Blue_Glow"] if (b_idx % 2 == 0) else M["Blender_Orange_Glow"]
        make_box(f"KitchenBlender_Btn_{b_idx}", (0.018, 0.022, 0.014), (bx, -0.142, 1.115), col, bmat, parent=root)

    # Clear Fluted Glass Pitcher
    make_cone("KitchenBlender_Pitcher", 0.095, 0.132, 0.36, (0.0, 0.0, 1.465), col, M["Glass_Clear"], verts=24, parent=root)
    # Pitcher handle on right side
    handle_pts = [(0.115, 0.0, 1.60), (0.205, 0.0, 1.56), (0.205, 0.0, 1.38), (0.105, 0.0, 1.33)]
    make_tube_polyline("KitchenBlender_Handle", handle_pts, 0.014, col, M["Glass_Clear"], cyclic=False, smooth_bezier=True, parent=root)
    # Rubber Lid + center cap
    make_cyl("KitchenBlender_Lid", 0.136, 0.036, (0.0, 0.0, 1.662), col, M["Dark_Metal"], verts=28, parent=root)
    make_cyl("KitchenBlender_LidCap", 0.044, 0.040, (0.0, 0.0, 1.695), col, M["Blender_Orange_Glow"], verts=20, parent=root)

    # Spinning Blades Rig (animatable Z rotation!)
    blades = make_empty("Blender_Blades_Rig", (0.0, 0.0, 1.31), col, parent=root, size=0.1)
    make_cyl("Blender_Hub", 0.024, 0.035, (0.0, 0.0, 0.0), col, M["Chrome"], parent=blades)
    make_box("Blender_Blade_1", (0.135, 0.018, 0.006), (0.0, 0.0, 0.008), col, M["Chrome"], rot=(0.25, 0.0, 0.0), parent=blades)
    make_box("Blender_Blade_2", (0.018, 0.135, 0.006), (0.0, 0.0, 0.008), col, M["Chrome"], rot=(0.0, -0.25, 0.0), parent=blades)

    # Swirling Holographic 3D Goodies inside the pitcher (animatable Z rotation + Z bob!)
    swirl = make_empty("Blender_Swirl_Rig", (0.0, 0.0, 1.47), col, parent=root, size=0.12)
    # Miniature glowing Blender default Cube!
    make_box("Swirl_DefaultCube", (0.056, 0.056, 0.056), (0.036, 0.020, 0.03), col, M["Blender_Orange_Glow"], rot=(0.5, 0.4, 0.6), bevel=0.004, parent=swirl)
    # Miniature glowing cyan Torus!
    make_torus_curve("Swirl_Torus", 0.032, 0.010, (-0.038, -0.022, -0.02), col, M["Blender_Blue_Glow"], rot=(0.8, 0.3, 0.2), parent=swirl)
    # Glowing sparks/orbs inside pitcher
    for sp_i, (sx, sy, sz, mat) in enumerate([
        (0.0, 0.048, -0.06, M["Neon_Tube_Pink"]),
        (-0.042, 0.030, 0.07, M["Astra_Star_Gold"]),
        (0.044, -0.032, -0.04, M["Neon_Tube_Cyan"]),
        (0.012, -0.010, 0.09, M["Fable_Core_Flame"]),
    ]):
        make_sphere(f"Swirl_Orb_{sp_i}", 0.013, (sx, sy, sz), col, mat, segs=12, rings=8, parent=swirl)

    return root


def build_ticker_and_playback_screen(M, col):
    """Scrolling LED chat ticker over the back bar + retractable Cinema Playback Screen above center bar."""
    # LED Ticker Housing (X = 0, Y = 4.22, Z = 2.86, facing -Y — completely unobstructed!)
    make_box("Ticker_Frame", (4.86, 0.14, 0.34), (0.0, 4.26, 2.86), col, M["Dark_Metal"], bevel=0.01)
    ticker_plane, ticker_mat = make_textured_plane(
        "Ticker_Display", 4.70, 0.26,
        location=(0.0, 4.185, 2.86),
        rot=(0.0, 0.0, 0.0),
        col=col,
        image_path=os.path.join(TEX_DIR, "ticker_strip.png"),
        emission=3.2,
        roughness=0.18,
        uv_scale=(0.55, 1.0),
        mat_name="Mat_LED_Ticker"
    )

    # Cinema Playback Screen suspended above center bar — starts retracted up at Z=4.15 (above ceiling)
    # and smoothly lowers to Z=2.58 during Beat 6 Playback so Beats 1-5 stay 100% clean & uncluttered!
    screen_root = make_empty("Playback_Screen_Root", (0.0, 2.15, 4.15), col, size=0.2)
    screen_root.rotation_euler = (-0.16, 0.0, 0.0)
    # Ceiling hanger rods
    for hx in (-0.82, 0.82):
        make_cyl(f"Playback_Rod_{hx:.2f}", 0.016, 1.45, (hx, 0.04, 1.12), col, M["Dark_Metal"], parent=screen_root)
    # Brushed brass & obsidian monitor casing
    make_box("Playback_Casing", (2.06, 0.12, 1.22), (0.0, 0.06, 0.0), col, M["Dark_Metal"], bevel=0.018, parent=screen_root)
    make_box("Playback_BrassBezel", (2.02, 0.04, 1.18), (0.0, 0.01, 0.0), col, M["Brass_Antique"], bevel=0.012, parent=screen_root)

    # Screen face: Astra's real opening matchbook card!
    screen_img = OPENING_CARD if os.path.exists(OPENING_CARD) else os.path.join(TEX_DIR, "playback_screen.png")
    screen_plane, screen_mat = make_textured_plane(
        "Playback_Screen_Face", 1.90, 1.07,
        location=(0.0, -0.012, 0.0),
        rot=(0.0, 0.0, 0.0),
        col=col,
        image_path=screen_img,
        emission=0.02,
        roughness=0.12,
        parent=screen_root,
        mat_name="Mat_Playback_Screen"
    )
    return ticker_plane, screen_root


# ---------------------------------------------------------------------------
# 4. Expressive Articulated Characters (Neon, Fable, Astra, Bartender)
# ---------------------------------------------------------------------------

def build_character_neon(M, col):
    """NEON (Left stool, X=-1.15, Y=0.22): Bent neon-tube figure, hot pink + cyan, floats slightly!"""
    root = make_empty("Char_Neon_Root", (-1.15, 0.22, 0.92), col, size=0.18)  # floats ~9cm above seat!

    # Torso container (can lean, bob, twist)
    torso = make_empty("Neon_Torso", (0.0, 0.0, 0.0), col, parent=root, size=0.12)
    # Translucent dark obsidian core silhouette so Neon has solid 3D form behind the glowing tubes
    make_cone("Neon_Core_Body", 0.115, 0.165, 0.50, (0.0, 0.0, 0.28), col, M["Neon_Core_Obsidian"], verts=28, parent=torso)
    # Bent hot-pink neon tube torso frame (stylized shoulder/chest/waist neon sculpture)
    chest_pts = [
        (-0.10, -0.08, 0.06), (-0.18, -0.06, 0.48), (-0.10, -0.09, 0.54),
        (0.0, -0.11, 0.46), (0.10, -0.09, 0.54), (0.18, -0.06, 0.48),
        (0.10, -0.08, 0.06)
    ]
    make_tube_polyline("Neon_Chest_Tube", chest_pts, 0.016, col, M["Neon_Tube_Pink"], cyclic=False, smooth_bezier=True, parent=torso)
    # Back neon spine/collar ring
    make_torus_curve("Neon_Collar_Ring", 0.135, 0.014, (0.0, 0.0, 0.52), col, M["Neon_Tube_Cyan"], rot=(0.15, 0.0, 0.0), parent=torso)
    # Decorative mid-rib cyan neon accent
    rib_pts = [(-0.13, -0.09, 0.28), (0.0, -0.125, 0.25), (0.13, -0.09, 0.28)]
    make_tube_polyline("Neon_Rib_Tube", rib_pts, 0.011, col, M["Neon_Tube_Cyan"], cyclic=False, smooth_bezier=True, parent=torso)

    # Head Rig (expressive swivel/nod/tilt!)
    head = make_empty("Neon_Head", (0.0, 0.0, 0.68), col, parent=torso, size=0.12)
    # Sleek obsidian visor oval + bright cyan neon outline tube
    make_sphere("Neon_Head_Core", 0.155, (0.0, 0.0, 0.08), col, M["Neon_Core_Obsidian"], scale=(0.95, 0.88, 1.12), parent=head)
    # Outer bent cyan neon silhouette loop around face (facing -Y or +Y? Wait: characters sit at Y=0.22 facing the bar at Y=1.4 OR angled toward camera at -Y!
    # Let's build ALL characters with their front face toward -Y (toward the camera / viewer!) so turning Z=0 faces camera, turning Z=+0.5 looks at neighbors, turning Z=pi faces the bartender/playback screen!)
    face_loop = [(0.155 * math.cos(a), -0.115, 0.08 + 0.178 * math.sin(a)) for a in [2 * math.pi * i / 24 for i in range(24)]]
    make_tube_polyline("Neon_Face_Outline", face_loop, 0.015, col, M["Neon_Tube_Cyan"], cyclic=True, smooth_bezier=False, parent=head)

    # Expressive Glowing Cyan Arched Eyes (facing -Y, front of head!)
    make_sphere("Neon_Eye_L", 0.030, (-0.056, -0.138, 0.115), col, M["Neon_Tube_Cyan"], scale=(1.15, 0.45, 0.85), parent=head)
    make_sphere("Neon_Eye_R", 0.030, (0.056, -0.138, 0.115), col, M["Neon_Tube_Cyan"], scale=(1.15, 0.45, 0.85), parent=head)
    # Expressive Hot-Pink Waveform Mouth (scales in Z when speaking!)
    mouth_root = make_empty("Neon_Mouth", (0.0, -0.142, 0.025), col, parent=head, size=0.06)
    m_pts = [(-0.055, 0.0, 0.008), (-0.028, 0.0, -0.010), (0.0, 0.0, 0.012), (0.028, 0.0, -0.010), (0.055, 0.0, 0.008)]
    make_tube_polyline("Neon_Mouth_Tube", m_pts, 0.009, col, M["Neon_Mouth_Glow"], cyclic=False, smooth_bezier=True, parent=mouth_root)

    # Floating Anti-Gravity Halo Ring above head
    make_torus_curve("Neon_Halo", 0.15, 0.011, (0.0, 0.0, 0.31), col, M["Neon_Tube_Pink"], rot=(0.22, -0.18, 0.0), parent=head)

    # Floating Expressive Hands (Left & Right)
    hand_l = make_empty("Neon_Hand_L", (-0.28, -0.14, 0.30), col, parent=torso, size=0.08)
    make_sphere("Neon_Hand_L_Mesh", 0.048, (0, 0, 0), col, M["Neon_Core_Obsidian"], scale=(0.85, 1.15, 0.72), parent=hand_l)
    make_torus_curve("Neon_Hand_L_Ring", 0.055, 0.009, (0, 0, 0), col, M["Neon_Tube_Cyan"], rot=(math.pi / 2.0, 0.0, 0.0), parent=hand_l)

    hand_r = make_empty("Neon_Hand_R", (0.28, -0.14, 0.30), col, parent=torso, size=0.08)
    make_sphere("Neon_Hand_R_Mesh", 0.048, (0, 0, 0), col, M["Neon_Core_Obsidian"], scale=(0.85, 1.15, 0.72), parent=hand_r)
    make_torus_curve("Neon_Hand_R_Ring", 0.055, 0.009, (0, 0, 0), col, M["Neon_Tube_Pink"], rot=(math.pi / 2.0, 0.0, 0.0), parent=hand_r)

    # Start Neon angled naturally toward Fable & camera (3/4 conversational pose)
    root.rotation_euler = (0.0, 0.0, 0.32)
    return root


def build_character_fable(M, col):
    """FABLE (Center stool, X=0.0, Y=0.22): Warm amber lantern-headed storyteller with parchment/book cloak."""
    root = make_empty("Char_Fable_Root", (0.0, 0.22, 0.84), col, size=0.18)

    torso = make_empty("Fable_Torso", (0.0, 0.0, 0.0), col, parent=root, size=0.12)
    # Warm terracotta storyteller coat/cloak
    make_cone("Fable_Cloak_Body", 0.20, 0.145, 0.50, (0.0, 0.0, 0.26), col, M["Fable_Cloak"], verts=28, parent=torso)
    # Layered cream parchment book-page collar around shoulders
    make_cone("Fable_Collar", 0.175, 0.135, 0.09, (0.0, 0.0, 0.49), col, M["Fable_Parchment"], verts=24, parent=torso)
    # Antique brass buttons down coat front (-Y)
    for bz in (0.16, 0.26, 0.36):
        make_sphere(f"Fable_Btn_{bz:.2f}", 0.015, (0.0, -0.172 + (bz - 0.16) * 0.14, bz), col, M["Brass_Polished"], segs=12, rings=8, parent=torso)
    # Shoulder cape trim
    make_torus_curve("Fable_ShoulderTrim", 0.165, 0.014, (0.0, 0.0, 0.44), col, M["Brass_Antique"], parent=torso)

    # Head Rig: Warm Amber Antique-Brass Lantern Head!
    head = make_empty("Fable_Head", (0.0, 0.0, 0.56), col, parent=torso, size=0.12)
    # Base brass collar & top domed lantern cap
    make_cyl("Fable_Lantern_Base", 0.135, 0.042, (0.0, 0.0, 0.03), col, M["Brass_Antique"], verts=8, parent=head, smooth=False)
    make_cyl("Fable_Lantern_Glass", 0.122, 0.24, (0.0, 0.0, 0.17), col, M["Fable_Lantern_Glass"], verts=8, parent=head, smooth=False)
    # Glowing pulsing inner flame/filament core!
    make_sphere("Fable_Core", 0.068, (0.0, 0.0, 0.17), col, M["Fable_Core_Flame"], scale=(0.85, 0.85, 1.35), parent=head)
    # 4 vertical brass lantern corner ribs
    for ang in (math.pi / 4, 3 * math.pi / 4, 5 * math.pi / 4, 7 * math.pi / 4):
        make_cyl(
            f"Fable_Rib_{ang:.2f}", 0.010, 0.26,
            (0.126 * math.cos(ang), 0.126 * math.sin(ang), 0.17),
            col, M["Brass_Antique"], verts=10, parent=head
        )
    # Domed brass lantern roof + little ring handle + gracefully curved feather quill
    make_cone("Fable_Lantern_Roof", 0.155, 0.055, 0.095, (0.0, 0.0, 0.335), col, M["Brass_Antique"], verts=8, parent=head, smooth=False)
    make_torus_curve("Fable_Lantern_Handle", 0.042, 0.008, (0.0, 0.0, 0.405), col, M["Brass_Polished"], rot=(math.pi / 2.0, 0.0, 0.0), parent=head)
    quill_pts = [(0.06, 0.02, 0.34), (0.12, 0.02, 0.40), (0.17, 0.04, 0.43), (0.21, 0.06, 0.41)]
    make_tube_polyline("Fable_Quill", quill_pts, 0.006, col, M["Brass_Polished"], cyclic=False, smooth_bezier=True, parent=head)
    make_sphere("Fable_Quill_Vane", 0.045, (0.155, 0.035, 0.422), col, M["Fable_Parchment"], scale=(1.55, 0.22, 0.45), rot=(0.0, -0.35, 0.25), parent=head)

    # Expressive Round Brass Spectacles & Eyes on the front (-Y) of the lantern!
    make_torus_curve("Fable_Spec_L", 0.036, 0.0055, (-0.046, -0.128, 0.195), col, M["Brass_Polished"], rot=(math.pi / 2.0, 0.0, 0.0), parent=head)
    make_torus_curve("Fable_Spec_R", 0.036, 0.0055, (0.046, -0.128, 0.195), col, M["Brass_Polished"], rot=(math.pi / 2.0, 0.0, 0.0), parent=head)
    make_box("Fable_Spec_Bridge", (0.024, 0.008, 0.006), (0.0, -0.130, 0.198), col, M["Brass_Polished"], parent=head)
    make_sphere("Fable_Eye_L", 0.017, (-0.046, -0.124, 0.195), col, M["Fable_Eye_Glow"], scale=(1.0, 0.5, 1.0), parent=head)
    make_sphere("Fable_Eye_R", 0.017, (0.046, -0.124, 0.195), col, M["Fable_Eye_Glow"], scale=(1.0, 0.5, 1.0), parent=head)
    # Expressive arched brass eyebrows
    make_box("Fable_Brow_L", (0.048, 0.010, 0.010), (-0.048, -0.132, 0.242), col, M["Dark_Metal"], rot=(0.0, 0.12, 0.0), parent=head)
    make_box("Fable_Brow_R", (0.048, 0.010, 0.010), (0.048, -0.132, 0.242), col, M["Dark_Metal"], rot=(0.0, -0.12, 0.0), parent=head)
    # Expressive warm smile/speech mouth bar
    mouth_root = make_empty("Fable_Mouth", (0.0, -0.128, 0.122), col, parent=head, size=0.05)
    fm_pts = [(-0.040, 0.0, 0.008), (0.0, 0.0, -0.008), (0.040, 0.0, 0.008)]
    make_tube_polyline("Fable_Mouth_Arc", fm_pts, 0.008, col, M["Dark_Metal"], cyclic=False, smooth_bezier=True, parent=mouth_root)

    # Hands (warm brass/parchment storyteller hands)
    hand_l = make_empty("Fable_Hand_L", (-0.25, -0.15, 0.28), col, parent=torso, size=0.08)
    make_sphere("Fable_Hand_L_Mesh", 0.046, (0, 0, 0), col, M["Brass_Antique"], scale=(0.95, 1.1, 0.78), parent=hand_l)
    make_torus_curve("Fable_Hand_L_Cuff", 0.048, 0.010, (0, 0.03, 0), col, M["Fable_Parchment"], rot=(math.pi / 2.0, 0.0, 0.0), parent=hand_l)

    hand_r = make_empty("Fable_Hand_R", (0.25, -0.15, 0.28), col, parent=torso, size=0.08)
    make_sphere("Fable_Hand_R_Mesh", 0.046, (0, 0, 0), col, M["Brass_Antique"], scale=(0.95, 1.1, 0.78), parent=hand_r)
    make_torus_curve("Fable_Hand_R_Cuff", 0.048, 0.010, (0, 0.03, 0), col, M["Fable_Parchment"], rot=(math.pi / 2.0, 0.0, 0.0), parent=hand_r)

    return root


def build_character_astra(M, col):
    """ASTRA (Right stool, X=+1.15, Y=0.22): Cool silver-blue upright figure with orbiting gold star."""
    root = make_empty("Char_Astra_Root", (1.15, 0.22, 0.85), col, size=0.18)

    torso = make_empty("Astra_Torso", (0.0, 0.0, 0.0), col, parent=root, size=0.12)
    # Crisp architectural navy-and-silver upright torso (smoothly contoured!)
    make_cone("Astra_Coat_Body", 0.145, 0.178, 0.56, (0.0, 0.0, 0.29), col, M["Astra_Coat_Navy"], verts=28, parent=torso, smooth=True)
    # Sharp tailored silver shoulder epaulets & collar
    make_box("Astra_Shoulders", (0.40, 0.18, 0.075), (0.0, 0.0, 0.54), col, M["Astra_Silver_Blue"], bevel=0.015, parent=torso)
    make_cyl("Astra_Neck", 0.055, 0.09, (0.0, 0.0, 0.60), col, M["Astra_Silver_Blue"], verts=20, parent=torso)
    # Crisp silver center lapel seam + 3 constellation star pins
    make_box("Astra_LapelSeam", (0.016, 0.02, 0.44), (0.0, -0.162, 0.30), col, M["Astra_Silver_Blue"], parent=torso)
    for cx, cz in ((-0.07, 0.42), (-0.095, 0.37), (-0.055, 0.34)):
        make_sphere(f"Astra_Pin_{cz:.2f}", 0.009, (cx, -0.165, cz), col, M["Astra_Star_Gold"], segs=10, rings=8, parent=torso)

    # Head Rig: Sleek silver-blue faceted-chic geometric head + dark visor
    head = make_empty("Astra_Head", (0.0, 0.0, 0.66), col, parent=torso, size=0.12)
    make_sphere("Astra_Skull", 0.150, (0.0, 0.01, 0.10), col, M["Astra_Silver_Blue"], scale=(0.88, 0.96, 1.15), parent=head)
    # Sleek obsidian-navy visor faceplate (-Y)
    make_sphere("Astra_FaceVisor", 0.132, (0.0, -0.055, 0.10), col, M["Astra_Visor"], scale=(0.86, 0.72, 0.96), parent=head)
    # Crisp luminous ice-blue horizontal-slit eyes
    make_box("Astra_Eye_L", (0.048, 0.018, 0.018), (-0.048, -0.145, 0.128), col, M["Astra_Eye_Glow"], bevel=0.004, parent=head)
    make_box("Astra_Eye_R", (0.048, 0.018, 0.018), (0.048, -0.145, 0.128), col, M["Astra_Eye_Glow"], bevel=0.004, parent=head)
    # Precision glowing equalizer mouth bar
    mouth_root = make_empty("Astra_Mouth", (0.0, -0.142, 0.048), col, parent=head, size=0.05)
    make_box("Astra_Mouth_Bar", (0.072, 0.012, 0.011), (0.0, 0.0, 0.0), col, M["Astra_Eye_Glow"], bevel=0.003, parent=mouth_root)

    # Orbiting Golden Star Rig around Astra's head!
    orbit = make_empty("Astra_Orbit_Rig", (0.0, 0.0, 0.18), col, parent=head, size=0.10)
    orbit.rotation_euler = (0.28, -0.20, 0.0)
    make_torus_curve("Astra_Orbit_Ring", 0.24, 0.0045, (0.0, 0.0, 0.0), col, M["Astra_Silver_Blue"], parent=orbit)
    # Gleaming 4-point star (two crossed stretched octahedra/spheres)
    star_root = make_empty("Astra_Star", (0.24, 0.0, 0.0), col, parent=orbit, size=0.06)
    make_sphere("Astra_Star_Core", 0.022, (0, 0, 0), col, M["Astra_Star_Gold"], parent=star_root)
    make_cone("Astra_Star_Sp1", 0.014, 0.001, 0.065, (0, 0, 0.032), col, M["Astra_Star_Gold"], verts=4, parent=star_root, smooth=False)
    make_cone("Astra_Star_Sp2", 0.014, 0.001, 0.065, (0, 0, -0.032), col, M["Astra_Star_Gold"], verts=4, rot=(math.pi, 0, 0), parent=star_root, smooth=False)
    make_cone("Astra_Star_Sp3", 0.014, 0.001, 0.065, (0.032, 0, 0), col, M["Astra_Star_Gold"], verts=4, rot=(0, math.pi / 2, 0), parent=star_root, smooth=False)
    make_cone("Astra_Star_Sp4", 0.014, 0.001, 0.065, (-0.032, 0, 0), col, M["Astra_Star_Gold"], verts=4, rot=(0, -math.pi / 2, 0), parent=star_root, smooth=False)

    # Crisp Poised Hands
    hand_l = make_empty("Astra_Hand_L", (-0.25, -0.14, 0.30), col, parent=torso, size=0.08)
    make_box("Astra_Hand_L_Mesh", (0.065, 0.085, 0.038), (0, 0, 0), col, M["Astra_Silver_Blue"], bevel=0.012, parent=hand_l)
    hand_r = make_empty("Astra_Hand_R", (0.25, -0.14, 0.30), col, parent=torso, size=0.08)
    make_box("Astra_Hand_R_Mesh", (0.065, 0.085, 0.038), (0, 0, 0), col, M["Astra_Silver_Blue"], bevel=0.012, parent=hand_r)

    # Start Astra angled slightly inward toward Fable & Neon
    root.rotation_euler = (0.0, 0.0, -0.32)
    return root


def build_bartender(M, col):
    """THE BARTENDER (User): Atmospheric silhouette behind the mahogany bar, framed cleanly between Neon & Fable."""
    root = make_empty("Char_Bartender_Root", (-0.56, 2.32, 0.0), col, size=0.22)
    # Torso (waist-up clearly visible behind bar counter Z=1.13)
    make_cone("Bartender_Torso", 0.19, 0.25, 0.68, (0.0, 0.0, 1.32), col, M["Bartender_Vest"], verts=20, parent=root)
    # Crisp rolled-up white shirt sleeves & bow tie
    make_box("Bartender_ShirtFront", (0.14, 0.05, 0.24), (0.0, -0.21, 1.50), col, M["Bartender_Shirt"], bevel=0.008, parent=root)
    make_box("Bartender_BowTie", (0.10, 0.025, 0.038), (0.0, -0.24, 1.62), col, M["Velvet_Crimson"], bevel=0.006, parent=root)
    # Atmospheric silhouette head (softly rim-lit from back-bar!)
    make_cyl("Bartender_Neck", 0.065, 0.09, (0.0, 0.0, 1.69), col, M["Bartender_Silhouette"], parent=root)
    make_sphere("Bartender_Head", 0.145, (0.0, 0.0, 1.84), col, M["Bartender_Silhouette"], scale=(0.88, 0.96, 1.12), parent=root)

    # Shoulders + Articulated Hands (polishing a crystal glass!)
    for side, sx in (("L", -0.28), ("R", 0.28)):
        make_cyl(f"Bartender_Arm_{side}", 0.058, 0.34, (sx, -0.06, 1.46), col, M["Bartender_Shirt"], rot=(0.45, 0.0, 0.0), parent=root)

    hand_l = make_empty("Bartender_Hand_L", (-0.14, -0.32, 1.32), col, parent=root, size=0.08)
    make_sphere("Bartender_Hand_L_Mesh", 0.052, (0, 0, 0), col, M["Bartender_Skin"], scale=(0.9, 1.15, 0.7), parent=hand_l)
    make_cyl("Bartender_PolishedGlass", 0.042, 0.105, (0.02, -0.03, 0.04), col, M["Glass_Clear"], parent=hand_l)

    hand_r = make_empty("Bartender_Hand_R", (0.10, -0.34, 1.36), col, parent=root, size=0.08)
    make_sphere("Bartender_Hand_R_Mesh", 0.052, (0, 0, 0), col, M["Bartender_Skin"], scale=(0.9, 1.15, 0.7), parent=hand_r)
    make_box("Bartender_Cloth", (0.14, 0.11, 0.025), (-0.03, -0.02, 0.02), col, M["Bartender_Shirt"], rot=(0.3, 0.2, 0.4), bevel=0.008, parent=hand_r)

    return root


# ---------------------------------------------------------------------------
# 5. Pendant Lamps & Cinematic Lighting Rig
# ---------------------------------------------------------------------------

def add_light(name, ltype, location, col, energy=50.0, color=(1.0, 1.0, 1.0), rot=(0, 0, 0), size=0.4, spot_size=0.8, spot_blend=0.4, parent=None):
    ldata = bpy.data.lights.new(name + "_Data", type=ltype)
    ldata.energy = energy
    ldata.color = color
    if ltype == 'AREA':
        ldata.size = size
    elif ltype == 'POINT':
        ldata.shadow_soft_size = size
    elif ltype == 'SPOT':
        ldata.shadow_soft_size = size
        ldata.spot_size = spot_size
        ldata.spot_blend = spot_blend
    obj = bpy.data.objects.new(name, ldata)
    obj.location = location
    obj.rotation_euler = rot
    link_obj(obj, col)
    if parent is not None:
        obj.parent = parent
    return obj


def build_lighting(M, col):
    # 3 Individual Hanging Edison Pendant Lamps directly over the 3 stools!
    pendant_specs = [
        ("Neon", -1.15, M["Mat_Bulb_Neon"], (1.0, 0.80, 0.56)),
        ("Fable", 0.0, M["Mat_Bulb_Fable"], (1.0, 0.76, 0.44)),
        ("Astra", 1.15, M["Mat_Bulb_Astra"], (0.86, 0.90, 1.0)),
    ]
    for pname, px, bulb_mat, lcol in pendant_specs:
        py = 0.26
        # Cord from ceiling Z=3.6 down to Z=2.48
        make_cyl(f"Pendant_{pname}_Cord", 0.006, 1.15, (px, py, 3.05), col, M["Dark_Metal"])
        # Brass conical shade
        make_cone(f"Pendant_{pname}_Shade", 0.16, 0.042, 0.13, (px, py, 2.46), col, M["Brass_Antique"], verts=28)
        # Glowing Edison bulb
        make_sphere(f"Pendant_{pname}_Bulb", 0.036, (px, py, 2.38), col, bulb_mat, scale=(0.85, 0.85, 1.25))
        # Downward spotlight cone over this character's stool
        add_light(
            f"Light_Pendant_{pname}", 'SPOT', (px, py, 2.32), col,
            energy=145.0, color=lcol, rot=(0.0, 0.0, 0.0),
            size=0.14, spot_size=math.radians(68), spot_blend=0.55
        )

    # Neon OPEN Sign spill light (hot-pink/cyan glow from left window)
    add_light(
        "Light_Neon_OPEN", 'AREA', (-4.45, 0.90, 2.15), col,
        energy=120.0, color=(1.0, 0.26, 0.68),
        rot=(0.0, math.radians(-90), 0.0), size=1.1
    )
    # Cool rainy night moonlight coming through the window
    add_light(
        "Light_Rain_Window", 'AREA', (-4.65, 0.90, 1.95), col,
        energy=65.0, color=(0.28, 0.52, 0.95),
        rot=(0.0, math.radians(-90), 0.0), size=1.8
    )

    # Back-bar warm golden glow (illuminates bottles & rims the Bartender silhouette without harsh mirror disk)
    l_bb = add_light(
        "Light_BackBar_Warm", 'AREA', (0.0, 3.55, 2.25), col,
        energy=145.0, color=(1.0, 0.68, 0.30),
        rot=(math.radians(78), 0.0, 0.0), size=4.2
    )
    l_bb.visible_glossy = False

    # Dedicated warm gallery light over the README Chalkboard (mounted at X=-4.8, Y=3.25 facing +X)
    add_light(
        "Light_Chalkboard", 'AREA', (-4.05, 3.18, 2.28), col,
        energy=75.0, color=(1.0, 0.86, 0.62),
        rot=(0.0, math.radians(-62), math.radians(-10)), size=0.95
    )

    # Dramatic Museum Spotlight directly down onto THE BLENDER pedestal!
    add_light(
        "Light_Blender_Spot", 'SPOT', (3.68, 1.68, 3.25), col,
        energy=185.0, color=(1.0, 0.78, 0.45),
        rot=(0.0, 0.0, 0.0), size=0.14, spot_size=math.radians(48), spot_blend=0.50
    )
    # Subtle warm-orange internal glow right inside the Kitchen Blender pitcher (keeps mini-cube & torus crisp!)
    add_light(
        "Light_Blender_Core", 'POINT', (3.68, 1.68, 1.48), col,
        energy=6.5, color=(1.0, 0.52, 0.16), size=0.06
    )

    # ElevenLabs Jukebox warm colorful spill light (in front of Jukebox at X~3.6, Y~-0.3)
    add_light(
        "Light_Jukebox", 'POINT', (3.45, -0.35, 1.15), col,
        energy=110.0, color=(1.0, 0.58, 0.76), size=0.40
    )
    # Warm architectural wall-wash lights so brick & teal walls feel cozy and rich
    add_light("Light_WallWash_Left", 'POINT', (-3.2, 2.6, 2.5), col, energy=45.0, color=(1.0, 0.72, 0.42), size=0.6)
    add_light("Light_WallWash_Right", 'POINT', (2.8, 0.6, 2.5), col, energy=45.0, color=(0.75, 0.82, 1.0), size=0.6)

    # Soft front fill light so characters' faces always read richly without mirror glare
    l_ff = add_light(
        "Light_Front_Fill", 'AREA', (0.0, -2.65, 2.20), col,
        energy=68.0, color=(0.68, 0.78, 1.0),
        rot=(math.radians(66), 0.0, 0.0), size=3.8
    )
    l_ff.visible_glossy = False

    # Playback Screen projection light (OFF=0 until Beat 6, then casts warm cinema glow onto their faces!)
    add_light(
        "Light_Playback_Glow", 'AREA', (0.0, 2.02, 2.58), col,
        energy=0.0, color=(0.82, 0.90, 1.0),
        rot=(math.radians(72), 0.0, 0.0), size=1.6
    )

    # Individual Character Voice-Reactive Accent Lights (brighten when each character speaks!)
    add_light("Light_Neon_Voice", 'POINT', (-1.15, -0.18, 1.58), col, energy=18.0, color=(0.12, 0.92, 1.0), size=0.18)
    add_light("Light_Fable_Voice", 'POINT', (0.0, -0.18, 1.56), col, energy=20.0, color=(1.0, 0.64, 0.22), size=0.18)
    add_light("Light_Astra_Voice", 'POINT', (1.15, -0.18, 1.62), col, energy=16.0, color=(0.62, 0.84, 1.0), size=0.18)


# ---------------------------------------------------------------------------
# 6. Camera Rig + EEVEE 5.3 + Compositor Glare (Bloom)
# ---------------------------------------------------------------------------

def build_camera_and_render_settings(col):
    # Master Camera with Track-To Target Empty for buttery-smooth cinematic moves!
    cam_data = bpy.data.cameras.new("Cam_Master_Data")
    cam_data.lens = 34.0
    cam_data.clip_start = 0.05
    cam_data.clip_end = 50.0
    cam_data.dof.use_dof = True
    cam_data.dof.aperture_fstop = 4.0

    cam_obj = bpy.data.objects.new("Cam_Master", cam_data)
    cam_obj.location = (0.0, -2.75, 1.65)
    link_obj(cam_obj, col)

    cam_target = make_empty("Cam_Target", (0.0, 0.65, 1.38), col, size=0.20)
    cam_data.dof.focus_object = cam_target

    track = cam_obj.constraints.new(type='TRACK_TO')
    track.target = cam_target
    track.track_axis = 'TRACK_NEGATIVE_Z'
    track.up_axis = 'UP_Y'

    scene = bpy.context.scene
    scene.camera = cam_obj

    # Render settings: 1920x1080 @ 24fps, EEVEE Next with Raytracing!
    scene.render.engine = 'BLENDER_EEVEE'
    scene.render.resolution_x = 1920
    scene.render.resolution_y = 1080
    scene.render.resolution_percentage = 100
    scene.render.fps = 24
    scene.render.image_settings.file_format = 'PNG'
    scene.render.image_settings.color_mode = 'RGB'

    scene.eevee.taa_render_samples = 32
    scene.eevee.use_raytracing = True
    scene.eevee.use_shadows = True

    # Color management: AgX if available, else Filmic / Standard
    try:
        scene.view_settings.view_transform = 'AgX'
        scene.view_settings.look = 'AgX - Punchy'
    except Exception:
        pass
    scene.view_settings.exposure = 0.15

    # Compositor Glare (Bloom) for lush neon tubes & lantern glow in Blender 5.3!
    try:
        scene.use_nodes = True
        ng = scene.compositing_node_group
        if ng is None:
            ng = bpy.data.node_groups.new("Bar4_Compositor", "CompositorNodeTree")
            scene.compositing_node_group = ng
        ng.nodes.clear()
        # Ensure interface sockets exist for group output if needed
        if hasattr(ng, "interface"):
            if not any(s.in_out == 'OUTPUT' for s in ng.interface.items_tree):
                ng.interface.new_socket(name="Image", in_out='OUTPUT', socket_type='NodeSocketColor')
        rl = ng.nodes.new("CompositorNodeRLayers")
        glare = ng.nodes.new("CompositorNodeGlare")
        glare.inputs["Type"].default_value = 'Bloom'
        if "Threshold" in glare.inputs:
            glare.inputs["Threshold"].default_value = 1.25
        if "Size" in glare.inputs:
            glare.inputs["Size"].default_value = 0.65
        if "Strength" in glare.inputs:
            glare.inputs["Strength"].default_value = 0.50
        gout = ng.nodes.new("NodeGroupOutput")
        ng.links.new(rl.outputs["Image"], glare.inputs["Image"])
        ng.links.new(glare.outputs["Image"], gout.inputs[0])
    except Exception as e:
        print("Compositor setup note:", e)

    return cam_obj, cam_target


def build_all():
    clear_scene()
    c_arch = get_or_create_collection("01_Architecture")
    c_bar = get_or_create_collection("02_Bar_And_Furniture")
    c_props = get_or_create_collection("03_Hero_Props")
    c_chars = get_or_create_collection("04_Characters")
    c_light = get_or_create_collection("05_Lighting")
    c_cam = get_or_create_collection("06_Cameras")

    M = create_materials()
    build_architecture(M, c_arch)
    build_bar_and_furniture(M, c_bar)
    build_neon_open_sign(M, c_props)
    build_chalkboard(M, c_props)
    build_jukebox(M, c_props)
    build_hero_blender(M, c_props)
    build_ticker_and_playback_screen(M, c_props)
    build_character_neon(M, c_chars)
    build_character_fable(M, c_chars)
    build_character_astra(M, c_chars)
    build_bartender(M, c_chars)
    build_lighting(M, c_light)
    build_camera_and_render_settings(c_cam)

    # Frame viewport nicely on the bar for the user watching Blender live!
    for area in bpy.context.screen.areas:
        if area.type == 'VIEW_3D':
            for space in area.spaces:
                if space.type == 'VIEW_3D':
                    space.shading.type = 'MATERIAL'
                    space.region_3d.view_perspective = 'CAMERA'

    os.makedirs(os.path.dirname(MASTER_BLEND), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=MASTER_BLEND)
    return {
        "saved": MASTER_BLEND,
        "objects": len(bpy.data.objects),
        "materials": len(bpy.data.materials),
        "lights": len(bpy.data.lights),
    }


if __name__ == "__main__":
    info = build_all()
    print("Built Bar 4 Master Scene:", info)
