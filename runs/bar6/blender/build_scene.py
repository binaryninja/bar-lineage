#!/usr/bin/env python3
"""
Build the complete sunlit seaside THE SUNDAE BAR master 3D scene for 'MAKE A WISH' in Blender 5.3.
Includes:
  - Cream enamel counter, scrolling conveyor belt + rollers, awning + bunting, pier rail, seaside sky/sea backdrop
  - 3 instanced pale-pink retro enamel desk fans (FAN_1, FAN_2, FAN_3 with oscillating head + spinning rotors)
  - Hero serving tray (PR_Tray) with butter-yellow ceramic coupe, 3 ice-cream scoops, piped cream swirl,
    90 sprinkles, wafer, spiral birthday candle, dual-cone gold/blue flame + light, straw-wrapper telltale,
    and animated smoke ribbon
  - 3 articulated paper characters:
      * NEON: 8-hinged-wedge vermilion/coral paper cocktail umbrella + bead eyes/lids + cream moustache
      * FABLE: 9-hinged-pleat mint lemon-print accordion paper fan + whistle notch + painted eyes/lids + sneeze/flinch bursts
      * ASTRA: cobalt origami sailboat + hinged white sail + hinged side shield-flap + bow dot eyes/lids + vanilla drip
  - Matchbox with 5 spent matches Easter egg + hero match + Jeremy chambray cuff/hand + gold birthday crown + gobos
  - High-key coastal daylight lighting (lavender-lifted shadows, >=12% luma everywhere) + AgX + subtle Flame Bloom
"""
import bpy
import bmesh
import math
import os
import random
from mathutils import Vector, Euler, Matrix

TEX_DIR = "/d1/bar6/blender/textures"
EDIT_DIR = "/d1/bar6/edit"
BLEND_OUT = "/d1/bar6/blender/bar6_master.blend"


def pick_board_tex(name_lower):
    """Prefer Astra's bespoke chalkboard in edit/ if present, otherwise our procedural board."""
    edit_p = os.path.join(EDIT_DIR, name_lower)
    if os.path.exists(edit_p):
        return edit_p
    return os.path.join(TEX_DIR, name_lower)


def clear_scene():
    scene = bpy.context.scene
    for obj in list(bpy.data.objects):
        bpy.data.objects.remove(obj, do_unlink=True)
    for col in list(bpy.data.collections):
        bpy.data.collections.remove(col)
    for block_coll in [
        bpy.data.meshes, bpy.data.curves, bpy.data.lights, bpy.data.cameras,
        bpy.data.materials, bpy.data.images, bpy.data.worlds, bpy.data.node_groups,
    ]:
        for b in list(block_coll):
            if b.users == 0:
                block_coll.remove(b)
    if scene.compositing_node_group:
        old_ng = scene.compositing_node_group
        scene.compositing_node_group = None
        if old_ng.users == 0:
            bpy.data.node_groups.remove(old_ng)


def get_or_create_collection(name, parent=None):
    col = bpy.data.collections.get(name)
    if col is None:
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


def set_smooth(obj, smooth=True):
    if obj.type == 'MESH' and obj.data:
        mesh = obj.data
        mesh.polygons.foreach_set("use_smooth", [smooth] * len(mesh.polygons))
        mesh.update()


def add_bevel(obj, width=0.006, segments=2):
    mod = obj.modifiers.new("Bevel", 'BEVEL')
    mod.width = width
    mod.segments = segments
    mod.limit_method = 'ANGLE'
    mod.angle_limit = math.radians(30)
    return mod


def make_empty(name, col, loc=(0, 0, 0), rot=(0, 0, 0), parent=None, size=0.05):
    e = bpy.data.objects.new(name, None)
    e.empty_display_size = size
    e.location = loc
    e.rotation_euler = rot
    if parent is not None:
        e.parent = parent
    link_obj(e, col)
    return e


def hex_to_linear(hex_str):
    h = hex_str.lstrip("#")
    srgb = [int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4)]
    def s2l(c):
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    return (s2l(srgb[0]), s2l(srgb[1]), s2l(srgb[2]), 1.0)


# ---------------------------------------------------------------------------
# Materials
# ---------------------------------------------------------------------------
def make_pbr_mat(name, color=(0.8, 0.8, 0.8, 1.0), metallic=0.0, roughness=0.45,
                 coat=0.0, coat_rough=0.1, emission=None, emission_strength=0.0,
                 alpha=1.0, subsurface=0.0, noise_scale=0.0, bump_strength=0.0):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = color
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = roughness
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = coat
        bsdf.inputs["Coat Roughness"].default_value = coat_rough
    if "Subsurface Weight" in bsdf.inputs and subsurface > 0.0:
        bsdf.inputs["Subsurface Weight"].default_value = subsurface
        if "Subsurface Scale" in bsdf.inputs:
            bsdf.inputs["Subsurface Scale"].default_value = 0.008
    bsdf.inputs["Alpha"].default_value = alpha
    if emission is not None and "Emission Color" in bsdf.inputs:
        bsdf.inputs["Emission Color"].default_value = (*emission[:3], 1.0)
        bsdf.inputs["Emission Strength"].default_value = emission_strength
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    if noise_scale > 0.0:
        tc = nt.nodes.new("ShaderNodeTexCoord")
        noise = nt.nodes.new("ShaderNodeTexNoise")
        noise.inputs["Scale"].default_value = noise_scale
        noise.inputs["Detail"].default_value = 5.0
        noise.inputs["Roughness"].default_value = 0.55
        nt.links.new(tc.outputs["Object"], noise.inputs["Vector"])

        mr = nt.nodes.new("ShaderNodeMapRange")
        mr.inputs["From Min"].default_value = 0.25
        mr.inputs["From Max"].default_value = 0.75
        mr.inputs["To Min"].default_value = max(0.05, roughness - 0.08)
        mr.inputs["To Max"].default_value = min(0.95, roughness + 0.10)
        nt.links.new(noise.outputs["Fac"], mr.inputs["Value"])
        nt.links.new(mr.outputs["Result"], bsdf.inputs["Roughness"])

        if bump_strength > 0.0:
            bump = nt.nodes.new("ShaderNodeBump")
            bump.inputs["Strength"].default_value = bump_strength
            bump.inputs["Distance"].default_value = 0.003
            nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])
            nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])

    return mat


def make_image_mat(name, filepath, roughness=0.65, coat=0.0, emission_strength=0.0,
                   uv_scale=(1.0, 1.0), mapping_name=None, subsurface=0.0):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = roughness
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = coat
    if "Subsurface Weight" in bsdf.inputs and subsurface > 0.0:
        bsdf.inputs["Subsurface Weight"].default_value = subsurface
        if "Subsurface Scale" in bsdf.inputs:
            bsdf.inputs["Subsurface Scale"].default_value = 0.006

    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    if mapping_name:
        mp.name = mapping_name
    mp.inputs["Scale"].default_value = (uv_scale[0], uv_scale[1], 1.0)
    nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])

    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.name = "ImageTex"
    if os.path.exists(filepath):
        img = bpy.data.images.load(filepath, check_existing=True)
        tex.image = img
    nt.links.new(mp.outputs["Vector"], tex.inputs["Vector"])
    nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])

    if emission_strength > 0.0 and "Emission Color" in bsdf.inputs:
        nt.links.new(tex.outputs["Color"], bsdf.inputs["Emission Color"])
        bsdf.inputs["Emission Strength"].default_value = emission_strength

    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def make_flame_mat(name, is_inner=False):
    """Animatable gold-to-blue glowing flame material with soft Fresnel edge fade."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (0.0, 0.0, 0.0, 1.0)
    bsdf.inputs["Roughness"].default_value = 1.0

    # Mix node driven by animate_film.py via node name 'BlueMix' and 'FlameStrength'
    mix = nt.nodes.new("ShaderNodeMix")
    mix.name = "BlueMix"
    mix.data_type = 'RGBA'
    mix.inputs["Factor"].default_value = 0.0  # 0=gold, 1=blue bead
    if is_inner:
        mix.inputs[6].default_value = (1.0, 0.72, 0.14, 1.0)   # rich luminous butter-gold core (resists AgX pale peach!)
        mix.inputs[7].default_value = (0.30, 0.78, 1.0, 1.0)   # luminous ice-cyan core
        strength_val = 15.0
        alpha_val = 0.98
    else:
        mix.inputs[6].default_value = (1.0, 0.34, 0.012, 1.0)  # deep saturated golden-amber outer (reads vivid gold under AgX!)
        mix.inputs[7].default_value = (0.04, 0.24, 1.0, 1.0)   # electric sapphire-blue bead so it pops in bright daylight!
        strength_val = 10.5
        alpha_val = 0.90

    val_strength = nt.nodes.new("ShaderNodeValue")
    val_strength.name = "FlameStrength"
    val_strength.outputs[0].default_value = strength_val

    nt.links.new(mix.outputs[2], bsdf.inputs["Emission Color"])
    nt.links.new(val_strength.outputs[0], bsdf.inputs["Emission Strength"])
    bsdf.inputs["Alpha"].default_value = alpha_val
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def make_smoke_mat():
    """Soft sunlit translucent smoke ribbon material (no volume cost!)."""
    mat = bpy.data.materials.new("Mat_SmokeRibbon")
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (0.94, 0.96, 1.0, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.85
    bsdf.inputs["Emission Color"].default_value = (0.96, 0.98, 1.0, 1.0)
    bsdf.inputs["Emission Strength"].default_value = 0.85
    bsdf.inputs["Alpha"].default_value = 0.55
    if hasattr(mat, "surface_render_method"):
        mat.surface_render_method = 'BLENDED'
    # Keep SmokeOpacity node present for animate_film compatibility
    op_val = nt.nodes.new("ShaderNodeValue")
    op_val.name = "SmokeOpacity"
    op_val.outputs[0].default_value = 0.55
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def make_box(name, size, loc, col, mat, parent=None, bevel=0.005, rot=(0, 0, 0)):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=size, verts=bm.verts)
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    obj.location = loc
    obj.rotation_euler = rot
    if parent:
        obj.parent = parent
    if mat:
        obj.data.materials.append(mat)
    if bevel > 0:
        add_bevel(obj, width=bevel, segments=2)
    set_smooth(obj)
    link_obj(obj, col)
    return obj


def make_cylinder(name, radius, depth, loc, col, mat, segs=32, parent=None, rot=(0, 0, 0), smooth=True):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=segs,
                          radius1=radius, radius2=radius, depth=depth)
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    obj.location = loc
    obj.rotation_euler = rot
    if parent:
        obj.parent = parent
    if mat:
        obj.data.materials.append(mat)
    set_smooth(obj, smooth)
    link_obj(obj, col)
    return obj


def make_uv_plane(name, width, height, loc, rot, col, mat, parent=None, subdiv_x=1, subdiv_y=1):
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")
    verts = []
    for iy in range(subdiv_y + 1):
        row = []
        fy = iy / subdiv_y
        y = (fy - 0.5) * height
        for ix in range(subdiv_x + 1):
            fx = ix / subdiv_x
            x = (fx - 0.5) * width
            row.append(bm.verts.new((x, y, 0.0)))
        verts.append(row)
    for iy in range(subdiv_y):
        for ix in range(subdiv_x):
            v00 = verts[iy][ix]
            v10 = verts[iy][ix + 1]
            v11 = verts[iy + 1][ix + 1]
            v01 = verts[iy + 1][ix]
            f = bm.faces.new((v00, v10, v11, v01))
            uvs = [
                (ix / subdiv_x, iy / subdiv_y),
                ((ix + 1) / subdiv_x, iy / subdiv_y),
                ((ix + 1) / subdiv_x, (iy + 1) / subdiv_y),
                (ix / subdiv_x, (iy + 1) / subdiv_y),
            ]
            for loop, uv in zip(f.loops, uvs):
                loop[uv_layer].uv = uv
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    obj.location = loc
    obj.rotation_euler = rot
    if parent:
        obj.parent = parent
    if mat:
        obj.data.materials.append(mat)
    set_smooth(obj)
    link_obj(obj, col)
    return obj


# ---------------------------------------------------------------------------
# Environment: THE SUNDAE BAR (Seaside Pier Kiosk)
# ---------------------------------------------------------------------------
def build_environment(mats):
    col = get_or_create_collection("Environment")

    # 1. Sunlit wooden pier deck (Z = 0)
    make_box("SET_PierDeck", (10.0, 6.0, 0.12), (0.0, 0.2, -0.06), col, mats["pier_wood"], bevel=0.01)

    # 2. Main Cream Enamel Counter (3.6m long X=-1.8..+1.8, top at Z=0.90!)
    # Base body slightly inset under overhanging enamel countertop
    make_box("SET_CounterBase", (3.54, 0.66, 0.84), (0.0, 0.0, 0.42), col, mats["counter_cream"], bevel=0.01)
    # Decorative pastel seaside trim bands on front of counter
    make_box("SET_CounterTrimTop", (3.62, 0.74, 0.06), (0.0, 0.0, 0.87), col, mats["counter_enamel"], bevel=0.012)
    make_box("SET_CounterChromeLip", (3.64, 0.025, 0.032), (0.0, -0.365, 0.875), col, mats["chrome"], bevel=0.005)
    make_box("SET_CounterYellowBand", (3.56, 0.016, 0.08), (0.0, -0.332, 0.72), col, mats["butter_paint"], bevel=0.003)
    make_box("SET_CounterMintBand", (3.56, 0.016, 0.05), (0.0, -0.332, 0.14), col, mats["mint_paint"], bevel=0.003)
    # Vertical beadboard ribs on front facade for rich daylight detail
    for i in range(-17, 18):
        make_box(f"SET_BeadRib_{i+17}", (0.014, 0.012, 0.50), (i * 0.10, -0.333, 0.43), col, mats["counter_cream"], bevel=0.002)

    # 3. Serving Belt (SET_Belt) along front half of counter top (X=-1.72..+1.70, Y=-0.10, Z=0.903)
    belt_frame = make_box("SET_BeltFrame", (3.48, 0.34, 0.012), (-0.01, -0.10, 0.901), col, mats["chrome"], bevel=0.003)
    belt_plane = make_uv_plane(
        "SET_Belt", 3.42, 0.30, (-0.01, -0.10, 0.908), (0.0, 0.0, 0.0),
        col, mats["belt_stripes"], subdiv_x=2, subdiv_y=1
    )
    # End chrome rollers
    for side, rx in [("L", -1.73), ("R", 1.71)]:
        make_cylinder(f"SET_BeltRoller_{side}", 0.014, 0.33, (rx, -0.10, 0.904),
                      col, mats["chrome"], segs=24, rot=(math.radians(90), 0, 0))

    # 4. Kiosk Awning Posts & Striped Butter-Yellow/White Awning
    for side, px in [("L", -1.96), ("R", 1.98)]:
        make_box(f"SET_Post_{side}", (0.085, 0.085, 2.25), (px, 0.32, 1.125), col, mats["wood_white"], bevel=0.008)
        make_box(f"SET_PostCap_{side}", (0.11, 0.11, 0.05), (px, 0.32, 2.24), col, mats["butter_paint"], bevel=0.006)
        # Front thin awning support rods placed cleanly OUTSIDE counter/board edges!
        make_cylinder(f"SET_FrontRod_{side}", 0.016, 1.25, (px * 1.04, -0.34, 1.52), col, mats["chrome"], segs=16)

    # Sloped striped awning canopy
    awning = make_uv_plane(
        "SET_Awning", 4.30, 1.45, (0.0, -0.02, 2.14), (math.radians(14), 0.0, 0.0),
        col, mats["awning_stripes"], subdiv_x=16, subdiv_y=4
    )
    # Front scalloped awning valance hanging cleanly above chalkboard line
    valance = make_uv_plane(
        "SET_AwningValance", 4.30, 0.22, (0.0, -0.71, 1.88), (math.radians(90), 0.0, 0.0),
        col, mats["awning_stripes"], subdiv_x=20, subdiv_y=2
    )
    # Subtle wave modifier on valance for coastal breeze
    wm_v = valance.modifiers.new("Breeze", 'WAVE')
    wm_v.use_x = True
    wm_v.use_y = False
    wm_v.height = 0.014
    wm_v.width = 0.65
    wm_v.speed = 0.08

    # 5. Festive Seaside Bunting strung cleanly ABOVE chalkboard (zero overlap with lettering!)
    bunting_root = make_empty("SET_BuntingRoot", col, loc=(0, 0, 0))
    bunting_mats = [mats["neon_vermilion"], mats["butter_paint"], mats["mint_paint"], mats["astra_cobalt"], mats["wood_white"]]
    for row_idx, (by, bz_end, sag) in enumerate([(-0.68, 1.80, 0.08), (0.34, 2.08, 0.14)]):
        n_flags = 15
        for i in range(n_flags):
            t = (i + 0.5) / n_flags
            bx = -1.88 + t * 3.76
            bz = bz_end - sag * 4.0 * t * (1.0 - t)
            bm = bmesh.new()
            v0 = bm.verts.new((-0.068, 0.0, 0.0))
            v1 = bm.verts.new((0.068, 0.0, 0.0))
            v2 = bm.verts.new((0.0, 0.0, -0.125))
            bm.faces.new((v0, v1, v2))
            mesh = bpy.data.meshes.new(f"Bunting_{row_idx}_{i}")
            bm.to_mesh(mesh)
            bm.free()
            flag = bpy.data.objects.new(f"SET_Bunting_{row_idx}_{i}", mesh)
            flag.location = (bx, by, bz)
            flag.data.materials.append(bunting_mats[(i + row_idx * 2) % len(bunting_mats)])
            flag.parent = bunting_root
            link_obj(flag, col)

    # 6. Pier Railing behind kiosk (Y = +1.75)
    make_box("SET_PierRailTop", (10.0, 0.09, 0.06), (0.0, 1.75, 1.08), col, mats["wood_white"], bevel=0.008)
    make_box("SET_PierRailMid", (10.0, 0.05, 0.04), (0.0, 1.75, 0.60), col, mats["wood_white"], bevel=0.005)
    for i in range(-12, 13):
        make_box(f"SET_RailPost_{i+12}", (0.06, 0.06, 1.08), (i * 0.42, 1.75, 0.54), col, mats["wood_white"], bevel=0.005)

    # 7. Curved Seaside Sky & Sea Backdrop (wraps around +Y, -X, +X so NO void ever shows!)
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")
    segs_u = 48
    segs_v = 12
    radius = 8.0
    z_bot, z_top = -1.2, 6.2
    grid = []
    for iv in range(segs_v + 1):
        fv = iv / segs_v
        z = z_bot + fv * (z_top - z_bot)
        row = []
        for iu in range(segs_u + 1):
            fu = iu / segs_u
            # Span from angle -30 deg (+X side) through +90 deg (+Y back) to +210 deg (-X side)
            ang = math.radians(-35.0 + fu * 250.0)
            x = radius * math.cos(ang)
            y = radius * math.sin(ang) + 0.5
            row.append(bm.verts.new((x, y, z)))
        grid.append(row)
    for iv in range(segs_v):
        for iu in range(segs_u):
            v00 = grid[iv][iu]
            v10 = grid[iv][iu + 1]
            v11 = grid[iv + 1][iu + 1]
            v01 = grid[iv + 1][iu]
            # Face inward toward origin
            f = bm.faces.new((v00, v01, v11, v10))
            uvs = [
                (1.0 - iu / segs_u, iv / segs_v),
                (1.0 - iu / segs_u, (iv + 1) / segs_v),
                (1.0 - (iu + 1) / segs_u, (iv + 1) / segs_v),
                (1.0 - (iu + 1) / segs_u, iv / segs_v),
            ]
            for loop, uv in zip(f.loops, uvs):
                loop[uv_layer].uv = uv
    mesh = bpy.data.meshes.new("SET_BackdropMesh")
    bm.to_mesh(mesh)
    bm.free()
    bd = bpy.data.objects.new("SET_Backdrop", mesh)
    bd.data.materials.append(mats["seaside_backdrop"])
    set_smooth(bd)
    bd.visible_shadow = False
    link_obj(bd, col)

    # 8. Chalk Menu Board (PR_Board) hung cleanly at far-right end (X=+1.64, Z=1.48) — hidden in S47, revealed on S49 tilt!
    board_root = make_empty("PR_Board", col, loc=(1.64, 0.24, 1.48), rot=(0.0, 0.0, math.radians(-5.0)))
    make_box("PR_BoardFrame", (0.86, 0.036, 0.56), (0.0, 0.0, 0.0), col, mats["wood_white"], parent=board_root, bevel=0.008)
    make_box("PR_BoardInnerTrim", (0.81, 0.040, 0.51), (0.0, -0.002, 0.0), col, mats["butter_paint"], parent=board_root, bevel=0.004)
    # Board A face (front, Y=-0.022) and Board B face (slightly behind until swapped cleanly via hide_render!)
    board_a = make_uv_plane(
        "PR_Board_FaceA", 0.78, 0.4875, (0.0, -0.023, 0.0), (math.radians(90), 0.0, 0.0),
        col, mats["board_a"], parent=board_root
    )
    board_b = make_uv_plane(
        "PR_Board_FaceB", 0.78, 0.4875, (0.0, -0.023, 0.0), (math.radians(90), 0.0, 0.0),
        col, mats["board_b"], parent=board_root
    )
    board_b.hide_viewport = True
    board_b.hide_render = True

    # 9. Counter Dressing Props: Straw Dispenser (left back) & Napkin Holder + Flyaway Napkin (right back)
    # Straw Dispenser at X=-1.45, Y=+0.22
    sd = make_empty("PR_StrawDispenser", col, loc=(-1.45, 0.22, 0.90))
    make_cylinder("PR_SD_Base", 0.048, 0.02, (0, 0, 0.01), col, mats["chrome"], parent=sd)
    make_cylinder("PR_SD_Body", 0.042, 0.19, (0, 0, 0.115), col, mats["counter_cream"], parent=sd)
    make_cylinder("PR_SD_Lid", 0.046, 0.018, (0, 0, 0.215), col, mats["chrome"], parent=sd)
    make_cylinder("PR_SD_Knob", 0.012, 0.018, (0, 0, 0.232), col, mats["neon_vermilion"], parent=sd)

    # Napkin Holder at X=+1.32, Y=+0.22
    nh = make_empty("PR_NapkinHolder", col, loc=(1.32, 0.22, 0.90))
    make_box("PR_NH_Base", (0.14, 0.075, 0.012), (0, 0, 0.006), col, mats["chrome"], parent=nh, bevel=0.003)
    make_box("PR_NH_Front", (0.135, 0.008, 0.11), (0, -0.032, 0.062), col, mats["pink_enamel"], parent=nh, bevel=0.003)
    make_box("PR_NH_Back", (0.135, 0.008, 0.11), (0, 0.032, 0.062), col, mats["pink_enamel"], parent=nh, bevel=0.003)
    make_box("PR_NH_Stack", (0.12, 0.045, 0.115), (0, 0.0, 0.068), col, mats["napkin_paper"], parent=nh, bevel=0.002)

    # Hero Flyaway Napkin (lifts out of holder & tumbles across counter at S41 blocked blow 2:28.2!)
    nap_fly = make_uv_plane(
        "PR_Napkin_Fly", 0.115, 0.115, (1.32, 0.22, 0.975), (math.radians(90), 0.0, 0.0),
        col, mats["napkin_paper"], subdiv_x=4, subdiv_y=4
    )

    # 10. Gold Paper Birthday Crown (PR_Crown) at far right (X=+1.75, Y=-0.10, Z=1.06 — clean clearance below PR_Board!)
    crown_root = make_empty("PR_Crown", col, loc=(1.75, -0.10, 1.06))
    bm = bmesh.new()
    segs = 32
    peaks = 8
    r_bot = 0.095
    r_top = 0.108
    h_base = 0.055
    h_peak = 0.105
    ring_bot = []
    ring_top = []
    for i in range(segs):
        ang = 2.0 * math.pi * i / segs
        ca, sa = math.cos(ang), math.sin(ang)
        ring_bot.append(bm.verts.new((r_bot * ca, r_bot * sa, 0.0)))
        # Triangular crown zig-zag peaks
        phase = (i * peaks / segs) % 1.0
        tri = 1.0 - abs(phase * 2.0 - 1.0)
        z_t = h_base + tri * (h_peak - h_base)
        ring_top.append(bm.verts.new((r_top * ca, r_top * sa, z_t)))
    for i in range(segs):
        ni = (i + 1) % segs
        bm.faces.new((ring_bot[i], ring_bot[ni], ring_top[ni], ring_top[i]))
    mesh = bpy.data.meshes.new("PR_CrownMesh")
    bm.to_mesh(mesh)
    bm.free()
    crown_obj = bpy.data.objects.new("PR_Crown_Mesh", mesh)
    crown_obj.parent = crown_root
    crown_obj.data.materials.append(mats["gold_crown"])
    sol = crown_obj.modifiers.new("Solidify", 'SOLIDIFY')
    sol.thickness = 0.0025
    set_smooth(crown_obj, False)
    link_obj(crown_obj, col)


# ---------------------------------------------------------------------------
# Three Instanced Pale-Pink Enamel Retro Desk Fans (FAN_1, FAN_2, FAN_3)
# ---------------------------------------------------------------------------
def build_fans(mats):
    col = get_or_create_collection("Fans")

    # Shared procedural meshes so all 3 fans share geometry datablocks (instanced!)
    # 1) Base mesh
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=32, radius1=0.092, radius2=0.058, depth=0.032)
    m_base = bpy.data.meshes.new("Fan_BaseMesh")
    bm.to_mesh(m_base)
    bm.free()
    m_base.materials.append(mats["pink_enamel"])

    # 2) Neck mesh
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=20, radius1=0.022, radius2=0.017, depth=0.145)
    m_neck = bpy.data.meshes.new("Fan_NeckMesh")
    bm.to_mesh(m_neck)
    bm.free()
    m_neck.materials.append(mats["pink_enamel"])

    # 3) Motor housing mesh (elongated rounded retro torpedo)
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=24, v_segments=16, radius=0.055)
    bmesh.ops.scale(bm, vec=(1.0, 1.45, 1.0), verts=bm.verts)
    m_motor = bpy.data.meshes.new("Fan_MotorMesh")
    bm.to_mesh(m_motor)
    bm.free()
    m_motor.materials.append(mats["pink_enamel"])

    # 4) Wire Cage mesh (front/back concentric chrome rings + radial spokes)
    bm = bmesh.new()
    cage_r = 0.145
    # Create rings via extruded circles (lightweight torus rings)
    def add_ring(radius, y_off, tube_r=0.0032, n_seg=32, n_tube=8):
        verts_ring = []
        for i in range(n_seg):
            a = 2 * math.pi * i / n_seg
            cx, cz = radius * math.cos(a), radius * math.sin(a)
            radial = Vector((math.cos(a), 0, math.sin(a)))
            ring_v = []
            for j in range(n_tube):
                b = 2 * math.pi * j / n_tube
                p = Vector((cx, y_off, cz)) + radial * (tube_r * math.cos(b)) + Vector((0, tube_r * math.sin(b), 0))
                ring_v.append(bm.verts.new(p))
            verts_ring.append(ring_v)
        for i in range(n_seg):
            ni = (i + 1) % n_seg
            for j in range(n_tube):
                nj = (j + 1) % n_tube
                bm.faces.new((verts_ring[i][j], verts_ring[ni][j], verts_ring[ni][nj], verts_ring[i][nj]))

    add_ring(cage_r, -0.058, 0.004)
    add_ring(cage_r, -0.010, 0.0035)
    add_ring(cage_r * 0.65, -0.070, 0.0025)
    add_ring(cage_r * 0.30, -0.075, 0.0025)

    # 12 radial curved wire spokes
    for k in range(12):
        ang = 2 * math.pi * k / 12
        ca, sa = math.cos(ang), math.sin(ang)
        pts = [
            Vector((0.025 * ca, -0.076, 0.025 * sa)),
            Vector((cage_r * 0.65 * ca, -0.070, cage_r * 0.65 * sa)),
            Vector((cage_r * ca, -0.058, cage_r * sa)),
            Vector((cage_r * ca, -0.010, cage_r * sa)),
            Vector((0.045 * ca, 0.015, 0.045 * sa)),
        ]
        # Simple square-profile wire strips along pts
        perp = Vector((-sa, 0, ca)) * 0.0022
        up = Vector((0, 0.0022, 0))
        prev_ring = None
        for p in pts:
            r = [
                bm.verts.new(p - perp - up),
                bm.verts.new(p + perp - up),
                bm.verts.new(p + perp + up),
                bm.verts.new(p - perp + up),
            ]
            if prev_ring is not None:
                for j in range(4):
                    nj = (j + 1) % 4
                    bm.faces.new((prev_ring[j], prev_ring[nj], r[nj], r[j]))
            prev_ring = r

    m_cage = bpy.data.meshes.new("Fan_CageMesh")
    bm.to_mesh(m_cage)
    bm.free()
    m_cage.materials.append(mats["chrome"])

    # 5) 3-Blade Rotor mesh (distinct pitched retro mint-cream blades + chrome spinner hub)
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=16, v_segments=12, radius=0.028)
    for k in range(3):
        ang = 2 * math.pi * k / 3
        # Build one broad swept blade in local coords then rotate around Y
        blade_pts = [
            (0.018, 0.0, -0.010),
            (0.060, 0.008, -0.032),
            (0.118, 0.012, -0.036),
            (0.128, 0.002, 0.000),
            (0.118, -0.012, 0.036),
            (0.060, -0.008, 0.032),
            (0.018, 0.0, 0.010),
        ]
        rot_m = Matrix.Rotation(ang, 3, 'Y')
        bverts = [bm.verts.new(rot_m @ Vector(p)) for p in blade_pts]
        bm.faces.new(bverts)
    m_rotor = bpy.data.meshes.new("Fan_RotorMesh")
    bm.to_mesh(m_rotor)
    bm.free()
    m_rotor.materials.append(mats["fan_blade"])

    # Center badge disc
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=20, radius1=0.026, radius2=0.026, depth=0.008)
    m_badge = bpy.data.meshes.new("Fan_BadgeMesh")
    bm.to_mesh(m_badge)
    bm.free()
    m_badge.materials.append(mats["pink_enamel"])

    # Instance the 3 fans at X = -0.80, 0.00, +0.90 on back edge of counter (Y = +0.21, Z = 0.90)
    fan_positions = [("FAN_1", -0.80), ("FAN_2", 0.00), ("FAN_3", 0.90)]
    for fname, fx in fan_positions:
        root = make_empty(fname, col, loc=(fx, 0.21, 0.90))
        base = bpy.data.objects.new(f"{fname}_Base", m_base)
        base.location = (0, 0, 0.016)
        base.parent = root
        set_smooth(base)
        link_obj(base, col)

        neck = bpy.data.objects.new(f"{fname}_Neck", m_neck)
        neck.location = (0, 0.01, 0.098)
        neck.rotation_euler = (math.radians(-8), 0, 0)
        neck.parent = root
        set_smooth(neck)
        link_obj(neck, col)

        # Oscillating / tilt head pivot at Z=0.195 (world Z=1.095, right at character height!)
        head = make_empty(f"{fname}_Head", col, loc=(0, 0.0, 0.195), parent=root)

        motor = bpy.data.objects.new(f"{fname}_Motor", m_motor)
        motor.location = (0, 0.035, 0.0)
        motor.parent = head
        set_smooth(motor)
        link_obj(motor, col)

        cage = bpy.data.objects.new(f"{fname}_Cage", m_cage)
        cage.location = (0, 0.0, 0.0)
        cage.parent = head
        set_smooth(cage)
        link_obj(cage, col)

        badge = bpy.data.objects.new(f"{fname}_Badge", m_badge)
        badge.location = (0, -0.077, 0.0)
        badge.rotation_euler = (math.radians(90), 0, 0)
        badge.parent = head
        set_smooth(badge)
        link_obj(badge, col)

        # Spinning rotor (rotates around local Y!)
        rotor = bpy.data.objects.new(f"{fname}_Rotor", m_rotor)
        rotor.location = (0, -0.042, 0.0)
        rotor.parent = head
        sol = rotor.modifiers.new("Solidify", 'SOLIDIFY')
        sol.thickness = 0.0025
        set_smooth(rotor)
        link_obj(rotor, col)


# ---------------------------------------------------------------------------
# Hero Sundae Tray, Coupe, Scoops, Candle, Flame, Wrapper & Smoke
# ---------------------------------------------------------------------------
def build_sundae_tray(mats):
    col = get_or_create_collection("SundaeTray")

    # PR_Tray moves along X on the belt (starts X=-1.70, Y=-0.10, Z=0.909)
    tray = make_empty("PR_Tray", col, loc=(-1.70, -0.10, 0.909), size=0.08)

    # Melamine serving tray with raised rim
    make_box("PR_Tray_Base", (0.28, 0.21, 0.008), (0, 0, 0.004), col, mats["counter_cream"], parent=tray, bevel=0.004)
    make_box("PR_Tray_RimF", (0.285, 0.012, 0.016), (0, -0.102, 0.009), col, mats["mint_paint"], parent=tray, bevel=0.004)
    make_box("PR_Tray_RimB", (0.285, 0.012, 0.016), (0, 0.102, 0.009), col, mats["mint_paint"], parent=tray, bevel=0.004)
    make_box("PR_Tray_RimL", (0.012, 0.215, 0.016), (-0.138, 0, 0.009), col, mats["mint_paint"], parent=tray, bevel=0.004)
    make_box("PR_Tray_RimR", (0.012, 0.215, 0.016), (0.138, 0, 0.009), col, mats["mint_paint"], parent=tray, bevel=0.004)

    # Butter-yellow ceramic coupe (lathed profile for silky Pixar silhouette!)
    profile = [
        (0.001, 0.008), (0.052, 0.008), (0.056, 0.014), (0.044, 0.022),
        (0.020, 0.032), (0.016, 0.052), (0.024, 0.064), (0.068, 0.076),
        (0.095, 0.096), (0.104, 0.112), (0.100, 0.116), (0.093, 0.112),
        (0.084, 0.096), (0.055, 0.080), (0.001, 0.076),
    ]
    bm = bmesh.new()
    segs = 40
    rings = []
    for r, z in profile:
        ring = []
        for i in range(segs):
            a = 2 * math.pi * i / segs
            ring.append(bm.verts.new((r * math.cos(a), r * math.sin(a), z)))
        rings.append(ring)
    for k in range(len(rings) - 1):
        for i in range(segs):
            ni = (i + 1) % segs
            bm.faces.new((rings[k][i], rings[k][ni], rings[k + 1][ni], rings[k + 1][i]))
    mesh = bpy.data.meshes.new("PR_CoupeMesh")
    bm.to_mesh(mesh)
    bm.free()
    coupe = bpy.data.objects.new("PR_Coupe", mesh)
    coupe.parent = tray
    coupe.data.materials.append(mats["coupe_butter"])
    set_smooth(coupe)
    link_obj(coupe, col)

    # 3 Creamy Ice Cream Scoops (sculpted with subtle lumpy scoop texture + scalloped bottom rim)
    def make_scoop(name, loc, radius, mat, seed):
        rng = random.Random(seed)
        bm = bmesh.new()
        bmesh.ops.create_uvsphere(bm, u_segments=28, v_segments=18, radius=radius)
        for v in bm.verts:
            # Flatten bottom slightly + subtle scalloped ruffle near equator
            ang = math.atan2(v.co.y, v.co.x)
            if v.co.z < -radius * 0.25:
                v.co.z = -radius * 0.25 + (v.co.z + radius * 0.25) * 0.35
                ruffle = 1.0 + 0.09 * math.sin(ang * 9.0 + seed)
                v.co.x *= ruffle
                v.co.y *= ruffle
            n = 1.0 + 0.045 * math.sin(v.co.x * 75 + seed) * math.cos(v.co.y * 75 - seed) + rng.uniform(-0.015, 0.015)
            v.co *= n
        mesh = bpy.data.meshes.new(name)
        bm.to_mesh(mesh)
        bm.free()
        obj = bpy.data.objects.new(name, mesh)
        obj.location = loc
        obj.parent = tray
        obj.data.materials.append(mat)
        set_smooth(obj)
        link_obj(obj, col)
        return obj

    # Left-front strawberry, Right-front vanilla (where Astra wakes!), Back-center pistachio
    make_scoop("PR_Scoop_Strawberry", (-0.044, -0.022, 0.118), 0.048, mats["scoop_strawberry"], 11)
    make_scoop("PR_Scoop_Vanilla", (0.045, -0.024, 0.118), 0.049, mats["scoop_vanilla"], 22)
    make_scoop("PR_Scoop_Pistachio", (0.000, 0.038, 0.120), 0.048, mats["scoop_pistachio"], 33)

    # Piped Whipped Cream Swirl (center-left cushion where Neon lands in Beat 4 — compact so Fable reads clearly!)
    bm = bmesh.new()
    turns = 2.4
    steps = 72
    star_pts = 10
    prev_ring = None
    for i in range(steps + 1):
        t = i / steps
        ang = t * turns * 2.0 * math.pi
        rad_path = 0.026 * (1.0 - t) ** 0.85
        tube_r = 0.011 * (1.0 - 0.72 * t)
        cx = -0.022 + rad_path * math.cos(ang)
        cy = -0.008 + rad_path * math.sin(ang)
        cz = 0.132 + t * 0.032
        ring = []
        for j in range(star_pts):
            sa = 2 * math.pi * j / star_pts
            sr = tube_r * (1.0 + 0.22 * math.cos(j * 5))
            # Tube oriented around path tangent roughly radially + Z
            px = cx + sr * math.cos(sa) * math.cos(ang)
            py = cy + sr * math.cos(sa) * math.sin(ang)
            pz = cz + sr * math.sin(sa)
            ring.append(bm.verts.new((px, py, pz)))
        if prev_ring is not None:
            for j in range(star_pts):
                nj = (j + 1) % star_pts
                bm.faces.new((prev_ring[j], prev_ring[nj], ring[nj], ring[j]))
        prev_ring = ring
    mesh = bpy.data.meshes.new("PR_WhippedCreamMesh")
    bm.to_mesh(mesh)
    bm.free()
    cream = bpy.data.objects.new("PR_WhippedCream", mesh)
    cream.parent = tray
    cream.data.materials.append(mats["whipped_cream"])
    set_smooth(cream)
    link_obj(cream, col)

    # Crispy Wafer Biscuit tucked on left edge of coupe
    wafer = make_box("PR_Wafer", (0.042, 0.006, 0.072), (-0.072, 0.018, 0.142),
                     col, mats["wafer"], parent=tray, bevel=0.0015,
                     rot=(math.radians(8), math.radians(-26), math.radians(18)))

    # 85 Colorful Rainbow Sprinkles on scoops & cream (single merged multi-material mesh for speed!)
    sprinkle_mats = [mats["neon_vermilion"], mats["butter_paint"], mats["mint_paint"], mats["astra_cobalt"], mats["pink_enamel"]]
    rng = random.Random(108)
    for m_idx, smat in enumerate(sprinkle_mats):
        bm = bmesh.new()
        for k in range(18):
            # Place on one of the 3 scoops
            choice = rng.choice([(-0.044, -0.022, 0.118, 0.047), (0.045, -0.024, 0.118, 0.048), (0.000, 0.038, 0.120, 0.047)])
            theta = rng.uniform(0, 2 * math.pi)
            phi = rng.uniform(0.18, 1.05)
            sx = choice[0] + choice[3] * math.sin(phi) * math.cos(theta)
            sy = choice[1] + choice[3] * math.sin(phi) * math.sin(theta)
            sz = choice[2] + choice[3] * math.cos(phi) + 0.001
            rot_m = Euler((rng.uniform(0, 3.14), rng.uniform(0, 3.14), rng.uniform(0, 3.14))).to_matrix().to_4x4()
            mat_xform = Matrix.Translation((sx, sy, sz)) @ rot_m
            bmesh.ops.create_cone(bm, cap_ends=True, segments=8, radius1=0.0018, radius2=0.0018, depth=0.0095, matrix=mat_xform)
        mesh = bpy.data.meshes.new(f"PR_Sprinkles_{m_idx}")
        bm.to_mesh(mesh)
        bm.free()
        sp = bpy.data.objects.new(f"PR_Sprinkles_{m_idx}", mesh)
        sp.parent = tray
        sp.data.materials.append(smat)
        set_smooth(sp)
        link_obj(sp, col)

    # Animated Sneeze Sprinkle Burst (S06, 24 sprinkles parented to Fable's sneeze pivot)
    sneeze_root = make_empty("FX_SneezeSprinkles", col, loc=(0.0, -0.01, 0.165), parent=tray)
    sneeze_root.scale = (0.001, 0.001, 0.001)
    for k in range(20):
        rng_s = random.Random(500 + k)
        sp_o = make_cylinder(
            f"FX_SneezeSp_{k}", 0.0018, 0.0085,
            (rng_s.uniform(-0.04, 0.04), rng_s.uniform(-0.04, 0.04), rng_s.uniform(0.0, 0.035)),
            col, sprinkle_mats[k % len(sprinkle_mats)], segs=6, parent=sneeze_root,
            rot=(rng_s.uniform(0, 3), rng_s.uniform(0, 3), rng_s.uniform(0, 3))
        )

    # Animated Sugar-Dust Flinch Puff (S24, streaking from Fable toward the wick!)
    puff_root = make_empty("FX_FlinchPuff", col, loc=(0.04, 0.0, 0.215), parent=tray)
    puff_root.scale = (0.001, 0.001, 0.001)
    for k in range(18):
        rng_p = random.Random(700 + k)
        make_box(
            f"FX_PuffMote_{k}", (0.0045, 0.0022, 0.0022),
            (-k * 0.0032, rng_p.uniform(-0.012, 0.012), rng_p.uniform(-0.012, 0.012)),
            col, mats["whipped_cream"], parent=puff_root, bevel=0.0005
        )

    # Animated Counter Sprinkles rolling on S41 blocked blow
    roll_root = make_empty("FX_RollSprinkles", col, loc=(1.55, -0.10, 0.912))
    for k in range(14):
        rng_r = random.Random(900 + k)
        make_cylinder(
            f"FX_RollSp_{k}", 0.002, 0.010,
            (rng_r.uniform(-0.08, 0.08), rng_r.uniform(-0.08, 0.08), 0.002),
            col, sprinkle_mats[k % len(sprinkle_mats)], segs=6, parent=roll_root,
            rot=(math.radians(90), 0, rng_r.uniform(0, 3.14))
        )

    # Red-and-white spiral birthday candle (PR_Candle) right at center of sundae!
    # Cylindrical UV unwrap so spiral stripes wrap seamlessly
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")
    segs_c = 28
    r_c = 0.0072
    h_c = 0.082
    bot_v = [bm.verts.new((r_c * math.cos(2 * math.pi * i / segs_c), r_c * math.sin(2 * math.pi * i / segs_c), 0.0)) for i in range(segs_c)]
    top_v = [bm.verts.new((r_c * math.cos(2 * math.pi * i / segs_c), r_c * math.sin(2 * math.pi * i / segs_c), h_c)) for i in range(segs_c)]
    for i in range(segs_c):
        ni = (i + 1) % segs_c
        f = bm.faces.new((bot_v[i], bot_v[ni], top_v[ni], top_v[i]))
        u0, u1 = i / segs_c, (i + 1) / segs_c
        for loop, uv in zip(f.loops, [(u0, 0.0), (u1, 0.0), (u1, 1.0), (u0, 1.0)]):
            loop[uv_layer].uv = uv
    bm.faces.new(top_v)
    mesh = bpy.data.meshes.new("PR_CandleMesh")
    bm.to_mesh(mesh)
    bm.free()
    candle = bpy.data.objects.new("PR_Candle", mesh)
    candle.location = (0.0, 0.0, 0.135)
    candle.parent = tray
    candle.data.materials.append(mats["candle_stripes"])
    set_smooth(candle)
    link_obj(candle, col)

    # Dark braided wick at top of candle (local Z = 0.217..0.227)
    make_cylinder("PR_Wick", 0.0014, 0.011, (0.0, 0.0, 0.222), col, mats["wick_char"], segs=10, parent=tray)

    # Hero Dual-Cone Teardrop Flame (FX_Flame_Root at local Z=0.225!)
    flame_root = make_empty("FX_Flame_Root", col, loc=(0.0, 0.0, 0.225), parent=tray, size=0.02)

    def make_teardrop(name, max_r, height, mat):
        bm = bmesh.new()
        segs_u = 24
        segs_v = 14
        rings = []
        for iv in range(segs_v + 1):
            t = iv / segs_v  # 0 at wick -> 1 at tip
            z = t * height
            # Classic teardrop profile: swells near bottom (t=0.28), tapers smoothly to tip
            r = max_r * math.sin(math.pi * (t ** 0.72)) * (1.0 - 0.35 * t)
            r = max(r, 0.0003)
            ring = [bm.verts.new((r * math.cos(2 * math.pi * iu / segs_u), r * math.sin(2 * math.pi * iu / segs_u), z)) for iu in range(segs_u)]
            rings.append(ring)
        for iv in range(segs_v):
            for iu in range(segs_u):
                niu = (iu + 1) % segs_u
                bm.faces.new((rings[iv][iu], rings[iv][niu], rings[iv + 1][niu], rings[iv + 1][iu]))
        mesh = bpy.data.meshes.new(name)
        bm.to_mesh(mesh)
        bm.free()
        obj = bpy.data.objects.new(name, mesh)
        obj.parent = flame_root
        obj.data.materials.append(mat)
        obj.visible_shadow = False
        set_smooth(obj)
        link_obj(obj, col)
        return obj

    # Outer flame (~2.8cm tall when flame=1.0) + inner core
    make_teardrop("FX_Flame_Outer", 0.0085, 0.029, mats["flame_outer"])
    make_teardrop("FX_Flame_Inner", 0.0046, 0.018, mats["flame_inner"])

    # Warm Point Light inside the flame (miniature-scale calibrated: 0.35W healthy -> 0.04W blue bead -> 0W out!)
    fl_data = bpy.data.lights.new("FX_Flame_LightData", 'POINT')
    fl_data.energy = 0.35
    fl_data.color = (1.0, 0.68, 0.24)
    fl_data.shadow_soft_size = 0.012
    fl_obj = bpy.data.objects.new("FX_Flame_Light", fl_data)
    fl_obj.location = (0.0, 0.0, 0.016)
    fl_obj.parent = flame_root
    link_obj(fl_obj, col)

    # Smoke Wisp (graceful 3D S-curved wispy tube rising from wick, always visible from every angle!)
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")
    steps_s = 36
    height_s = 0.44
    n_seg = 10
    prev_ring = None
    for i in range(steps_s + 1):
        t = i / steps_s
        z = t * height_s
        cx = 0.022 * math.sin(t * 7.2) * (t ** 0.7) + 0.032 * t
        cy = 0.012 * math.cos(t * 5.0) * (t ** 0.8) + 0.014 * t
        rad = 0.0022 + 0.0095 * math.sin(math.pi * (t ** 0.75))
        ring = []
        for j in range(n_seg):
            ang = 2.0 * math.pi * j / n_seg
            ring.append(bm.verts.new((cx + rad * math.cos(ang), cy + rad * math.sin(ang), z)))
        if prev_ring is not None:
            t0 = (i - 1) / steps_s
            for j in range(n_seg):
                nj = (j + 1) % n_seg
                f = bm.faces.new((prev_ring[j], prev_ring[nj], ring[nj], ring[j]))
                u0, u1 = j / n_seg, (j + 1) / n_seg
                for loop, uv in zip(f.loops, [(u0, t0), (u1, t0), (u1, t), (u0, t)]):
                    loop[uv_layer].uv = uv
        prev_ring = ring
    mesh = bpy.data.meshes.new("FX_SmokeRibbonMesh")
    bm.to_mesh(mesh)
    bm.free()
    smoke = bpy.data.objects.new("FX_SmokeRibbon", mesh)
    smoke.location = (0.0, 0.0, 0.226)
    smoke.parent = tray
    smoke.data.materials.append(mats["smoke_ribbon"])
    smoke.visible_shadow = False
    set_smooth(smoke)
    link_obj(smoke, col)

    # Wind Telltale Straw Wrapper (PR_Wrapper): positioned right near coupe rim & candle height
    # so it is clearly visible in CAM_FLAME macro shots!
    wrap_root = make_empty("PR_Wrapper_Root", col, loc=(-0.056, 0.016, 0.190), parent=tray, size=0.015)
    # Little paper tie + hanging/fluttering striped ribbon strip
    wrapper = make_uv_plane(
        "PR_Wrapper", 0.014, 0.052, (0.0, 0.0, -0.024), (math.radians(90), 0.0, math.radians(15)),
        col, mats["straw_wrapper"], parent=wrap_root, subdiv_x=2, subdiv_y=10
    )
    wm_w = wrapper.modifiers.new("Flutter", 'WAVE')
    wm_w.use_x = False
    wm_w.use_y = True
    wm_w.height = 0.002
    wm_w.width = 0.028
    wm_w.speed = 0.25

    return tray


# ---------------------------------------------------------------------------
# Articulated Paper Characters: NEON, FABLE, ASTRA
# ---------------------------------------------------------------------------
def build_neon_character(mats, tray):
    """
    NEON: Vermilion (#FF4B2B) paper cocktail umbrella with coral printed rim.
    - 8 individually hinged rigid paper wedges (Neon_Wedge_0..7, pivoted at apex!)
    - Toothpick stem + squash/lean pivot
    - Two glossy bead eyes with white catchlights + blinking eyelids right under the front edge
    - Whipped-cream moustache prop (Neon_Moustache) for Beat 4-6!
    """
    col = get_or_create_collection("Char_Neon")
    # Mover orbits/hops around the tray; Body handles tilt/squash/spin
    mover = make_empty("CHAR_Neon_Mover", col, loc=(-0.072, -0.008, 0.145), parent=tray, size=0.02)
    body = make_empty("CHAR_Neon_Body", col, loc=(0, 0, 0), parent=mover, size=0.02)

    # Wooden toothpick stem (Z=0..0.088)
    make_cylinder("Neon_Stem", 0.0022, 0.088, (0, 0, 0.044), col, mats["wood_stick"], segs=12, parent=body)
    # Cute paper collar ring holding the ribs
    make_cylinder("Neon_Collar", 0.0055, 0.007, (0, 0, 0.062), col, mats["butter_paint"], segs=16, parent=body)
    # Little wooden tip finial at very top
    make_cylinder("Neon_Tip", 0.0032, 0.010, (0, 0, 0.091), col, mats["neon_vermilion"], segs=12, parent=body)

    # Canopy Apex Hub at Z=0.088 — holds 8 hinged rigid wedges!
    apex = make_empty("Neon_Apex", col, loc=(0, 0, 0.088), parent=body, size=0.015)

    n_wedges = 8
    wedge_len = 0.056
    half_angle = math.pi / n_wedges
    w_outer = wedge_len * math.tan(half_angle) * 1.04  # tiny 4% overlap so canopy looks watertight & crisp!

    for i in range(n_wedges):
        az = i * (2.0 * math.pi / n_wedges) + math.pi / n_wedges
        # Azimuth pivot rotates around Z; Hinge rotates wedge outward around local X (0° = closed down along stem, 80° = wide open!)
        az_e = make_empty(f"Neon_WedgeAz_{i}", col, loc=(0, 0, 0), rot=(0, 0, az), parent=apex, size=0.006)
        hinge = make_empty(f"Neon_WedgeHinge_{i}", col, loc=(0, 0, 0), rot=(math.radians(72), 0, 0), parent=az_e, size=0.006)

        # Rigid triangular paper wedge hanging along -Z when hinge X=0, opening outward to +Y as hinge X increases!
        bm = bmesh.new()
        uv_layer = bm.loops.layers.uv.new("UVMap")
        v_top = bm.verts.new((0.0, 0.0, 0.0))
        v_bl = bm.verts.new((-w_outer, 0.0, -wedge_len))
        v_bm = bm.verts.new((0.0, 0.003, -wedge_len * 1.03))  # slightly scalloped outer point!
        v_br = bm.verts.new((w_outer, 0.0, -wedge_len))
        f1 = bm.faces.new((v_top, v_bl, v_bm))
        f2 = bm.faces.new((v_top, v_bm, v_br))
        for f, uvs in [
            (f1, [(0.5, 0.0), (0.0, 1.0), (0.5, 1.0)]),
            (f2, [(0.5, 0.0), (0.5, 1.0), (1.0, 1.0)]),
        ]:
            for loop, uv in zip(f.loops, uvs):
                loop[uv_layer].uv = uv
        mesh = bpy.data.meshes.new(f"Neon_WedgeMesh_{i}")
        bm.to_mesh(mesh)
        bm.free()
        w_obj = bpy.data.objects.new(f"Neon_Wedge_{i}", mesh)
        w_obj.parent = hinge
        w_obj.data.materials.append(mats["neon_canopy"])
        sol = w_obj.modifiers.new("Solidify", 'SOLIDIFY')
        sol.thickness = 0.0012
        set_smooth(w_obj, False)
        link_obj(w_obj, col)

        # Tiny bamboo spoke rib under each wedge seam
        make_cylinder(f"Neon_Rib_{i}", 0.0008, wedge_len * 0.92, (0, -0.0015, -wedge_len * 0.46),
                      col, mats["wood_stick"], segs=6, parent=hinge)

    # Expressive Face Hub cleanly forward under the canopy rim (never buried in canopy shadow!)
    face = make_empty("Neon_Face", col, loc=(0.0, -0.022, 0.066), parent=body, size=0.01)
    for side, ex in [("L", -0.0105), ("R", 0.0105)]:
        # Bright crisp white sclera ring backing the glossy bead eye so her eyes read vividly in every 3-shot!
        bm = bmesh.new()
        bmesh.ops.create_uvsphere(bm, u_segments=16, v_segments=12, radius=0.0066)
        m_w = bpy.data.meshes.new(f"Neon_EyeRingMesh_{side}")
        bm.to_mesh(m_w)
        bm.free()
        ring = bpy.data.objects.new(f"Neon_EyeRing_{side}", m_w)
        ring.location = (ex, 0.0012, 0.0)
        ring.scale = (0.98, 0.55, 1.12)
        ring.parent = face
        ring.data.materials.append(mats["eye_white"])
        set_smooth(ring)
        link_obj(ring, col)

        # Cute bright glossy bead pupil + crisp white catchlight dot
        bm = bmesh.new()
        bmesh.ops.create_uvsphere(bm, u_segments=16, v_segments=12, radius=0.0052)
        m_e = bpy.data.meshes.new(f"Neon_EyeMesh_{side}")
        bm.to_mesh(m_e)
        bm.free()
        eye = bpy.data.objects.new(f"Neon_Eye_{side}", m_e)
        eye.location = (ex, -0.0015, 0.0)
        eye.scale = (0.92, 0.65, 1.05)
        eye.parent = face
        eye.data.materials.append(mats["eye_bead"])
        set_smooth(eye)
        link_obj(eye, col)

        # White catchlight dot so her eyes sparkle in every shot!
        bm = bmesh.new()
        bmesh.ops.create_uvsphere(bm, u_segments=10, v_segments=8, radius=0.0021)
        m_c = bpy.data.meshes.new(f"Neon_CatchMesh_{side}")
        bm.to_mesh(m_c)
        bm.free()
        catch = bpy.data.objects.new(f"Neon_Catch_{side}", m_c)
        catch.location = (ex + 0.0018, -0.0046, 0.0022)
        catch.parent = face
        catch.data.materials.append(mats["eye_white"])
        set_smooth(catch)
        link_obj(catch, col)

        # Articulated eyelid shutter (scale Z 0.01 = wide open, 1.0 = closed asleep!)
        lid = make_box(f"Neon_Lid_{side}", (0.0145, 0.007, 0.0145), (ex, -0.0022, 0.0068),
                       col, mats["neon_vermilion"], parent=face, bevel=0.002)
        lid.scale = (1.0, 1.0, 0.02)

    # Whipped-Cream Moustache prop (Neon_Moustache, hidden until Beat 4 S17!)
    moust = make_empty("Neon_Moustache", col, loc=(0.0, -0.0055, -0.0085), parent=face, size=0.008)
    for side, mx, ang in [("L", -0.0065, 18), ("R", 0.0065, -18)]:
        bm = bmesh.new()
        bmesh.ops.create_uvsphere(bm, u_segments=14, v_segments=10, radius=0.0052)
        bmesh.ops.scale(bm, vec=(1.65, 0.75, 0.78), verts=bm.verts)
        mm = bpy.data.meshes.new(f"Neon_Moust_{side}")
        bm.to_mesh(mm)
        bm.free()
        mo = bpy.data.objects.new(f"Neon_Moust_{side}", mm)
        mo.location = (mx, 0.0, 0.0)
        mo.rotation_euler = (0, math.radians(ang), 0)
        mo.parent = moust
        mo.data.materials.append(mats["whipped_cream"])
        set_smooth(mo)
        link_obj(mo, col)
    moust.scale = (0.001, 0.001, 0.001)  # hidden at start!


def build_fable_character(mats, tray):
    """
    FABLE: Mint (#7FD8B6) accordion-pleated paper fan with lemon print.
    - 9 individually hinged rigid pleats (Fable_PleatHinge_0..8) pivoting around the bottom brass rivet!
    - Twin wooden craft-stick guards (Fable_Stick_L / R)
    - Painted warm eyes + blinking lids on front binding + top-fold whistle slit!
    """
    col = get_or_create_collection("Char_Fable")
    mover = make_empty("CHAR_Fable_Mover", col, loc=(0.022, 0.046, 0.156), parent=tray, size=0.02)
    body = make_empty("CHAR_Fable_Body", col, loc=(0, 0, 0), parent=mover, size=0.02)

    # Brass pivot rivet at bottom center (local Z=0.010)
    rivet = make_cylinder("Fable_Rivet", 0.0052, 0.014, (0, 0, 0.010), col, mats["brass"], segs=16, parent=body, rot=(math.radians(90), 0, 0))
    pivot = make_empty("Fable_FanPivot", col, loc=(0, 0, 0.010), parent=body, size=0.015)

    # Twin wooden craft-stick handle guards
    stick_l = make_empty("Fable_StickHinge_L", col, loc=(0, -0.005, 0), parent=pivot, size=0.008)
    make_box("Fable_Stick_L", (0.011, 0.003, 0.068), (0, 0, 0.032), col, mats["wood_stick"], parent=stick_l, bevel=0.001)
    stick_r = make_empty("Fable_StickHinge_R", col, loc=(0, 0.005, 0), parent=pivot, size=0.008)
    make_box("Fable_Stick_R", (0.011, 0.003, 0.068), (0, 0, 0.032), col, mats["wood_stick"], parent=stick_r, bevel=0.001)

    # 9 Hinged Lemon-Print Accordion Pleats fanning symmetrically around local Y!
    n_pleats = 9
    pleat_h = 0.066
    pleat_w = 0.0155
    for i in range(n_pleats):
        ph = make_empty(f"Fable_PleatHinge_{i}", col, loc=(0, 0, 0), parent=pivot, size=0.006)
        # Alternate slight Y accordion fold depth so pleats look crisply folded!
        y_off = 0.0028 if (i % 2 == 0) else -0.0028
        bm = bmesh.new()
        uv_layer = bm.loops.layers.uv.new("UVMap")
        v0 = bm.verts.new((-pleat_w * 0.25, 0.0, 0.012))
        v1 = bm.verts.new((pleat_w * 0.25, 0.0, 0.012))
        v2 = bm.verts.new((pleat_w * 0.55, y_off, pleat_h))
        v3 = bm.verts.new((-pleat_w * 0.55, -y_off, pleat_h))
        f = bm.faces.new((v0, v1, v2, v3))
        u0 = i / n_pleats
        u1 = (i + 1) / n_pleats
        for loop, uv in zip(f.loops, [(u0, 0.0), (u1, 0.0), (u1, 1.0), (u0, 1.0)]):
            loop[uv_layer].uv = uv
        mesh = bpy.data.meshes.new(f"Fable_PleatMesh_{i}")
        bm.to_mesh(mesh)
        bm.free()
        po = bpy.data.objects.new(f"Fable_Pleat_{i}", mesh)
        po.parent = ph
        po.data.materials.append(mats["fable_lemon"])
        sol = po.modifiers.new("Solidify", 'SOLIDIFY')
        sol.thickness = 0.0012
        set_smooth(po, False)
        link_obj(po, col)

        # Center pleat (#4) has the tiny golden-rimmed whistle slit at top!
        if i == 4:
            make_box("Fable_WhistleSlit", (0.0065, 0.0038, 0.0035), (0, 0.0, pleat_h - 0.003),
                     col, mats["brass"], parent=ph, bevel=0.0006)

    # Charming Painted Eyes on the front wooden binding collar (elevated so scoops/cream never block them!)
    face = make_empty("Fable_Face", col, loc=(0.0, -0.011, 0.038), parent=body, size=0.01)
    # Cream paper binding badge behind his eyes so they pop cleanly
    make_box("Fable_BindingBadge", (0.026, 0.004, 0.016), (0.0, 0.001, 0.0),
             col, mats["counter_cream"], parent=face, bevel=0.002)
    for side, ex in [("L", -0.0065), ("R", 0.0065)]:
        bm = bmesh.new()
        bmesh.ops.create_uvsphere(bm, u_segments=14, v_segments=10, radius=0.0036)
        me = bpy.data.meshes.new(f"Fable_EyeMesh_{side}")
        bm.to_mesh(me)
        bm.free()
        eye = bpy.data.objects.new(f"Fable_Eye_{side}", me)
        eye.location = (ex, -0.0015, 0.0)
        eye.scale = (1.0, 0.55, 1.15)
        eye.parent = face
        eye.data.materials.append(mats["eye_espresso"])
        set_smooth(eye)
        link_obj(eye, col)

        bm = bmesh.new()
        bmesh.ops.create_uvsphere(bm, u_segments=8, v_segments=6, radius=0.0012)
        mc = bpy.data.meshes.new(f"Fable_CatchMesh_{side}")
        bm.to_mesh(mc)
        bm.free()
        catch = bpy.data.objects.new(f"Fable_Catch_{side}", mc)
        catch.location = (ex + 0.0012, -0.0034, 0.0014)
        catch.parent = face
        catch.data.materials.append(mats["eye_white"])
        set_smooth(catch)
        link_obj(catch, col)

        lid = make_box(f"Fable_Lid_{side}", (0.009, 0.004, 0.009), (ex, -0.0022, 0.0042),
                       col, mats["mint_paint"], parent=face, bevel=0.001)
        lid.scale = (1.0, 1.0, 0.02)


def build_astra_character(mats, tray):
    """
    ASTRA: Cobalt (#2457D6) origami paper sailboat with crisp white sail.
    - Authentic faceted origami paper hull with upturned bow & stern
    - Hinged mast + crisp white triangular origami sail (Astra_SailHinge)
    - Hinged side shield-flap (Astra_FlapHinge) that flicks like a raised eyebrow & unfolds into a flat windbreak!
    - Two crisp white dot eyes with cobalt pupils + blinking lids at the bow
    - Vanilla ice-cream drip (Astra_Drip) for Beat 2 S07!
    """
    col = get_or_create_collection("Char_Astra")
    mover = make_empty("CHAR_Astra_Mover", col, loc=(0.062, -0.024, 0.158), parent=tray, size=0.02)
    body = make_empty("CHAR_Astra_Body", col, loc=(0, 0, 0), parent=mover, size=0.02)

    # Crisp Faceted Origami Boat Hull (long axis along X, facing -Y or angled cleanly!)
    bm = bmesh.new()
    # Bottom keel points (Z=0), upper gunwale flare (Z=0.022), proud pointed bow/stern (X=+-0.044, Z=0.028)
    v_kb = bm.verts.new((-0.026, 0.0, 0.0))      # 0 keel left
    v_ks = bm.verts.new((0.026, 0.0, 0.0))       # 1 keel right
    v_fl = bm.verts.new((-0.044, 0.0, 0.027))    # 2 bow tip left
    v_fr = bm.verts.new((0.044, 0.0, 0.027))     # 3 stern tip right
    v_mf = bm.verts.new((0.0, -0.022, 0.023))    # 4 mid front gunwale
    v_mb = bm.verts.new((0.0, 0.022, 0.023))     # 5 mid back gunwale
    v_bf = bm.verts.new((-0.022, -0.015, 0.003)) # 6 bottom front-left
    v_sf = bm.verts.new((0.022, -0.015, 0.003))  # 7 bottom front-right
    v_bb = bm.verts.new((-0.022, 0.015, 0.003))  # 8 bottom back-left
    v_sb = bm.verts.new((0.022, 0.015, 0.003))   # 9 bottom back-right

    # Outer hull faces
    bm.faces.new((v_bf, v_sf, v_mf))
    bm.faces.new((v_fl, v_bf, v_mf))
    bm.faces.new((v_mf, v_sf, v_fr))
    bm.faces.new((v_sb, v_bb, v_mb))
    bm.faces.new((v_mb, v_bb, v_fl))
    bm.faces.new((v_fr, v_sb, v_mb))
    bm.faces.new((v_bf, v_bb, v_sb, v_sf))
    bm.faces.new((v_fl, v_kb, v_bf))
    bm.faces.new((v_fl, v_bb, v_kb))
    bm.faces.new((v_fr, v_sf, v_ks))
    bm.faces.new((v_fr, v_ks, v_sb))
    # Crisp origami inner deck rim
    v_deck = bm.verts.new((0.0, 0.0, 0.012))
    bm.faces.new((v_fl, v_mf, v_deck))
    bm.faces.new((v_mf, v_fr, v_deck))
    bm.faces.new((v_fr, v_mb, v_deck))
    bm.faces.new((v_mb, v_fl, v_deck))

    mesh = bpy.data.meshes.new("Astra_HullMesh")
    bm.to_mesh(mesh)
    bm.free()
    hull = bpy.data.objects.new("Astra_Hull", mesh)
    hull.parent = body
    hull.data.materials.append(mats["astra_cobalt"])
    sol = hull.modifiers.new("Solidify", 'SOLIDIFY')
    sol.thickness = 0.0014
    set_smooth(hull, False)
    link_obj(hull, col)

    # Crisp White Paper Band Fold along the hull crease
    make_box("Astra_FoldTrim", (0.068, 0.036, 0.0025), (0, 0, 0.019),
             col, mats["astra_white"], parent=body, bevel=0.0005)

    # Articulated Leaning Mast & Foldable White Triangular Origami Sail!
    mast_piv = make_empty("Astra_MastPivot", col, loc=(0.0, 0.0, 0.015), parent=body, size=0.01)
    sail_hinge = make_empty("Astra_SailHinge", col, loc=(0.0, 0.0, 0.0), parent=mast_piv, size=0.01)

    # Origami central paper mast spine + twin crisp triangular sail panels
    bm = bmesh.new()
    v_a = bm.verts.new((0.0, 0.0, 0.068))        # crisp apex
    v_b = bm.verts.new((-0.032, -0.004, 0.005))  # front-left base
    v_c = bm.verts.new((0.032, -0.004, 0.005))   # front-right base
    v_d = bm.verts.new((0.0, 0.007, 0.005))      # back ridge crease
    bm.faces.new((v_a, v_b, v_c))
    bm.faces.new((v_a, v_c, v_d))
    bm.faces.new((v_a, v_d, v_b))
    mesh = bpy.data.meshes.new("Astra_SailMesh")
    bm.to_mesh(mesh)
    bm.free()
    sail = bpy.data.objects.new("Astra_Sail", mesh)
    sail.parent = sail_hinge
    sail.data.materials.append(mats["astra_white"])
    sol_s = sail.modifiers.new("Solidify", 'SOLIDIFY')
    sol_s.thickness = 0.0014
    set_smooth(sail, False)
    link_obj(sail, col)

    # Cobalt accent chevron stripe near top of sail
    make_box("Astra_SailStripe", (0.016, 0.0045, 0.005), (0, -0.0015, 0.044),
             col, mats["astra_cobalt"], parent=sail_hinge, bevel=0.0005)

    # Hinged Side Shield-Flap (folds flat along hull when astra_flap=0 via rot_x=-90°, unfolds upright when 1!)
    flap_hinge = make_empty("Astra_FlapHinge", col, loc=(-0.026, 0.008, 0.018), rot=(math.radians(-88), 0, 0), parent=body, size=0.008)
    bm = bmesh.new()
    vf0 = bm.verts.new((0.0, 0.0, 0.0))
    vf1 = bm.verts.new((-0.038, 0.0, 0.004))
    vf2 = bm.verts.new((-0.034, 0.0, 0.052))
    vf3 = bm.verts.new((0.0, 0.0, 0.046))
    bm.faces.new((vf0, vf1, vf2, vf3))
    mesh = bpy.data.meshes.new("Astra_FlapMesh")
    bm.to_mesh(mesh)
    bm.free()
    flap = bpy.data.objects.new("Astra_Flap", mesh)
    flap.parent = flap_hinge
    flap.data.materials.append(mats["astra_cobalt"])
    sol_f = flap.modifiers.new("Solidify", 'SOLIDIFY')
    sol_f.thickness = 0.0016
    set_smooth(flap, False)
    link_obj(flap, col)

    # Crisp White Dot Eyes + Cobalt Pupils + Blinking Lids on the front bow (-Y side!)
    face = make_empty("Astra_Face", col, loc=(-0.002, -0.0185, 0.0155), parent=body, size=0.01)
    for side, ex in [("L", -0.0085), ("R", 0.0085)]:
        bm = bmesh.new()
        bmesh.ops.create_uvsphere(bm, u_segments=14, v_segments=10, radius=0.0042)
        me = bpy.data.meshes.new(f"Astra_EyeMesh_{side}")
        bm.to_mesh(me)
        bm.free()
        eye = bpy.data.objects.new(f"Astra_Eye_{side}", me)
        eye.location = (ex, 0.0, 0.0)
        eye.scale = (1.0, 0.55, 1.0)
        eye.parent = face
        eye.data.materials.append(mats["eye_white"])
        set_smooth(eye)
        link_obj(eye, col)

        # Tiny cobalt pupil
        bm = bmesh.new()
        bmesh.ops.create_uvsphere(bm, u_segments=10, v_segments=8, radius=0.0020)
        mp = bpy.data.meshes.new(f"Astra_PupilMesh_{side}")
        bm.to_mesh(mp)
        bm.free()
        pupil = bpy.data.objects.new(f"Astra_Pupil_{side}", mp)
        pupil.location = (ex, -0.0022, 0.0)
        pupil.scale = (1.0, 0.5, 1.0)
        pupil.parent = face
        pupil.data.materials.append(mats["eye_bead"])
        set_smooth(pupil)
        link_obj(pupil, col)

        lid = make_box(f"Astra_Lid_{side}", (0.010, 0.0045, 0.010), (ex, -0.0016, 0.0045),
                       col, mats["astra_cobalt"], parent=face, bevel=0.001)
        lid.scale = (1.0, 1.0, 0.02)

    # Vanilla Ice-Cream Drip on Astra's bow (S07!)
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=12, v_segments=10, radius=0.0042)
    bmesh.ops.scale(bm, vec=(0.75, 0.75, 1.65), verts=bm.verts)
    md = bpy.data.meshes.new("Astra_DripMesh")
    bm.to_mesh(md)
    bm.free()
    drip = bpy.data.objects.new("Astra_Drip", md)
    drip.location = (-0.030, -0.014, 0.022)
    drip.parent = body
    drip.data.materials.append(mats["scoop_vanilla"])
    set_smooth(drip)
    link_obj(drip, col)


# ---------------------------------------------------------------------------
# Jeremy's Cuff/Hand, Matchbox (5 Spent Matches Easter Egg!) & Shadow Gobos
# ---------------------------------------------------------------------------
def build_jeremy_and_gobos(mats):
    col = get_or_create_collection("Jeremy_And_Gobos")

    # 1. Matchbox at X=-1.56, Y=-0.26, Z=0.905 (macro S03!)
    mb = make_empty("PR_Matchbox", col, loc=(-1.56, -0.26, 0.905), rot=(0, 0, math.radians(-18)))
    # Outer sleeve with vintage SUNDAE BAR label
    make_box("PR_MB_Sleeve", (0.056, 0.038, 0.016), (0, 0, 0.008), col, mats["wood_stick"], parent=mb, bevel=0.001)
    make_uv_plane("PR_MB_Label", 0.054, 0.036, (0, 0, 0.0165), (0, 0, 0), col, mats["matchbox_label"], parent=mb)
    make_box("PR_MB_Striker", (0.054, 0.002, 0.013), (0, -0.0195, 0.008), col, mats["striker_strip"], parent=mb, bevel=0.0005)
    # Half-open inner tray drawer with FIVE SPENT MATCHES (bar1-bar5 Easter egg!)
    drawer = make_empty("PR_MB_Drawer", col, loc=(-0.032, 0.0, 0.007), parent=mb)
    make_box("PR_MB_DrawerBox", (0.050, 0.033, 0.012), (0, 0, 0), col, mats["counter_cream"], parent=drawer, bevel=0.001)
    for k in range(5):
        my = -0.010 + k * 0.0052
        rot_z = math.radians((k - 2) * 3.5)
        make_box(f"PR_SpentMatch_{k+1}", (0.038, 0.0024, 0.0024), (-0.003, my, 0.0075),
                 col, mats["wood_stick"], parent=drawer, bevel=0.0004, rot=(0, 0, rot_z))
        make_box(f"PR_SpentTip_{k+1}", (0.0065, 0.0032, 0.0032), (-0.022, my, 0.0075),
                 col, mats["wick_char"], parent=drawer, bevel=0.0008, rot=(0, 0, rot_z))

    # 2. Hero Wooden Match (PR_Match) with red sulphur tip + flare glow light!
    match = make_empty("PR_Match", col, loc=(-1.58, -0.285, 0.922), rot=(0, math.radians(15), math.radians(12)))
    make_box("PR_MatchStick", (0.048, 0.0028, 0.0028), (0.024, 0, 0), col, mats["wood_stick"], parent=match, bevel=0.0005)
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=14, v_segments=10, radius=0.0044)
    bmesh.ops.scale(bm, vec=(1.4, 0.9, 0.9), verts=bm.verts)
    mm = bpy.data.meshes.new("PR_MatchHeadMesh")
    bm.to_mesh(mm)
    bm.free()
    mhead = bpy.data.objects.new("PR_MatchHead", mm)
    mhead.location = (0.0, 0.0, 0.0)
    mhead.parent = match
    mhead.data.materials.append(mats["match_head"])
    set_smooth(mhead)
    link_obj(mhead, col)

    # Match flare glow sphere + point light
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=16, v_segments=12, radius=0.012)
    mfm = bpy.data.meshes.new("PR_MatchFlareMesh")
    bm.to_mesh(mfm)
    bm.free()
    mflare = bpy.data.objects.new("PR_MatchFlare", mfm)
    mflare.location = (0.0, 0.0, 0.006)
    mflare.scale = (0.001, 0.001, 0.001)
    mflare.parent = match
    mflare.data.materials.append(mats["match_flare"])
    mflare.visible_shadow = False
    set_smooth(mflare)
    link_obj(mflare, col)

    ml_data = bpy.data.lights.new("PR_MatchLightData", 'POINT')
    ml_data.energy = 0.0
    ml_data.color = (1.0, 0.72, 0.28)
    ml_data.shadow_soft_size = 0.02
    ml_obj = bpy.data.objects.new("PR_MatchLight", ml_data)
    ml_obj.location = (0.0, 0.0, 0.012)
    ml_obj.parent = match
    link_obj(ml_obj, col)

    # 3. Jeremy's Stylized Chambray Shirt Cuff + Brass Button + Soft Stylized Hand (parked off-screen by default!)
    cuff = make_empty("CHAR_Jeremy_Cuff", col, loc=(-1.36, -0.22, 3.20))
    # Tapered chambray sleeve + stitched cuff + gleaming brass button
    make_cylinder("Jeremy_Sleeve", 0.046, 0.28, (0.17, 0.0, 0.04), col, mats["chambray"],
                  segs=24, parent=cuff, rot=(0, math.radians(78), 0))
    make_cylinder("Jeremy_CuffBand", 0.050, 0.055, (0.032, 0.0, 0.010), col, mats["chambray_light"],
                  segs=24, parent=cuff, rot=(0, math.radians(78), 0))
    make_cylinder("Jeremy_BrassButton", 0.0095, 0.004, (0.028, -0.050, 0.006), col, mats["brass"],
                  segs=18, parent=cuff, rot=(math.radians(90), 0, 0))
    # Soft warm stylized hand (wrist + sculpted palm + curled fingers + pointing index finger)
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=18, v_segments=12, radius=0.036)
    bmesh.ops.scale(bm, vec=(1.35, 0.62, 0.90), verts=bm.verts)
    mh = bpy.data.meshes.new("Jeremy_HandMesh")
    bm.to_mesh(mh)
    bm.free()
    hand = bpy.data.objects.new("Jeremy_Hand", mh)
    hand.location = (-0.042, 0.0, -0.005)
    hand.parent = cuff
    hand.data.materials.append(mats["skin_warm"])
    set_smooth(hand)
    link_obj(hand, col)
    # Thumb + 3 softly curled fingers + pointing index finger
    make_cylinder("Jeremy_Thumb", 0.010, 0.048, (-0.055, -0.016, 0.022), col, mats["skin_warm"],
                  segs=12, parent=cuff, rot=(math.radians(25), math.radians(65), math.radians(-18)))
    for fi, fz in enumerate([-0.012, -0.024, -0.034]):
        make_cylinder(f"Jeremy_Finger_{fi}", 0.0085, 0.042, (-0.080, 0.004, fz), col, mats["skin_warm"],
                      segs=10, parent=cuff, rot=(0, math.radians(102), 0))
    make_cylinder("Jeremy_PointFinger", 0.0095, 0.072, (-0.105, -0.002, 0.004), col, mats["skin_warm"],
                  segs=14, parent=cuff, rot=(0, math.radians(90), 0))

    # 4. Shadow Gobos (cast soft shadows from the sun without obstructing camera rays!)
    # Awning-stripe gobo bars drifting slowly overhead
    gobo_awning = make_empty("GOBO_Awning", col, loc=(0.0, 0.0, 2.55))
    for i in range(-6, 7):
        bar = make_box(f"GOBO_Stripe_{i+6}", (0.20, 2.2, 0.01), (i * 0.48, 0.0, 0.0),
                       col, mats["gobo_semi"], parent=gobo_awning, bevel=0.0)
        bar.visible_camera = False
        bar.visible_diffuse = False
        bar.visible_glossy = False

    # Broad Hand Shadow Gobo (S08, S42)
    gobo_hand = make_box("GOBO_Hand", (0.34, 0.24, 0.01), (-3.5, 0.5, 2.2), col, mats["gobo_semi"], bevel=0.0)
    gobo_hand.visible_camera = False
    gobo_hand.visible_diffuse = False
    gobo_hand.visible_glossy = False

    # Crowned-Head Child Shadow Gobo (S39 at 2:24.5!)
    gobo_child = make_empty("GOBO_Child", col, loc=(3.8, 0.3, 2.1))
    ch_head = make_cylinder("GOBO_ChildHead", 0.22, 0.01, (0, 0, 0), col, mats["gobo_semi"], segs=24, parent=gobo_child)
    ch_head.visible_camera = False
    ch_head.visible_diffuse = False
    ch_head.visible_glossy = False


# ---------------------------------------------------------------------------
# High-Key Sunlit Lighting, Cameras & Blender 5.3 Compositor
# ---------------------------------------------------------------------------
def build_lighting():
    col = get_or_create_collection("Lighting")

    # Bright Coastal Sky World (lavender-tinted pastel bounce so shadows NEVER go black!)
    world = bpy.data.worlds.new("World_SundaeBar")
    bpy.context.scene.world = world
    world.use_nodes = True
    nt = world.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    # Luminous soft sky-lavender fill -> rich sunlit contrast with lavender-tinted shadows (>=15% luma!)
    bg.inputs["Color"].default_value = (0.56, 0.65, 0.88, 1.0)
    bg.inputs["Strength"].default_value = 0.62
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])

    # Primary Warm Midday Sun (~5500K, 45° from screen-left & slightly behind — crisp sunny highlights & awning stripe shadows!)
    sun_d = bpy.data.lights.new("Light_Sun", 'SUN')
    sun_d.energy = 5.6
    sun_d.color = (1.0, 0.91, 0.74)
    sun_d.angle = math.radians(1.6)
    sun = bpy.data.objects.new("Light_Sun", sun_d)
    sun.location = (-3.0, 2.5, 4.5)
    sun.rotation_euler = (math.radians(52), math.radians(18), math.radians(-130))
    link_obj(sun, col)

    # Camera-side Soft White Bounce Card (fills character faces cleanly without washing out pastel contrast!)
    fill_d = bpy.data.lights.new("Light_CameraBounce", 'AREA')
    fill_d.shape = 'RECTANGLE'
    fill_d.size = 4.2
    fill_d.size_y = 1.6
    fill_d.energy = 32.0
    fill_d.color = (0.96, 0.94, 1.0)  # gentle lavender-white bounce
    if hasattr(fill_d, "specular_factor"):
        fill_d.specular_factor = 0.08
    fill = bpy.data.objects.new("Light_CameraBounce", fill_d)
    fill.location = (0.0, -2.4, 1.55)
    fill.rotation_euler = (math.radians(78), 0.0, 0.0)
    link_obj(fill, col)

    # Soft Overhead Skylight Strip along counter length
    top_d = bpy.data.lights.new("Light_CounterFill", 'AREA')
    top_d.shape = 'RECTANGLE'
    top_d.size = 3.8
    top_d.size_y = 0.9
    top_d.energy = 22.0
    top_d.color = (0.90, 0.95, 1.0)
    if hasattr(top_d, "specular_factor"):
        top_d.specular_factor = 0.10
    top = bpy.data.objects.new("Light_CounterFill", top_d)
    top.location = (0.0, -0.35, 1.88)
    top.rotation_euler = (math.radians(10), 0.0, 0.0)
    link_obj(top, col)


def look_at_quat(obj, target_vec):
    """Use QUATERNION rotation mode so camera moves NEVER suffer Euler 180-deg flip!"""
    obj.rotation_mode = 'QUATERNION'
    direction = Vector(target_vec) - obj.location
    obj.rotation_quaternion = direction.to_track_quat('-Z', 'Y')


def build_cameras():
    col = get_or_create_collection("Cameras")

    def add_cam(name, loc, target, lens=50.0, fstop=2.8, use_dof=True):
        cd = bpy.data.cameras.new(name)
        cd.lens = lens
        cd.clip_start = 0.02
        cd.clip_end = 100.0
        cd.dof.use_dof = use_dof
        cd.dof.focus_distance = max(0.05, (Vector(target) - Vector(loc)).length)
        cd.dof.aperture_fstop = fstop
        co = bpy.data.objects.new(name, cd)
        co.location = loc
        look_at_quat(co, target)
        link_obj(co, col)
        return co

    # Main animated hero camera (always QUATERNION!)
    cam_main = add_cam("CAM_MAIN", (1.42, -2.15, 1.46), (1.64, 0.24, 1.40), lens=35.0, fstop=4.0, use_dof=False)
    # Reference cameras for lookdev stills!
    add_cam("CAM_PIER", (1.35, -2.10, 1.45), (1.64, 0.24, 1.41), lens=38.0, fstop=5.6, use_dof=False)
    add_cam("CAM_MAP", (0.02, -4.35, 1.24), (0.02, 0.02, 1.15), lens=34.0, fstop=5.6, use_dof=False)
    add_cam("CAM_TRAVEL_TEST", (-1.70, -0.58, 1.15), (-1.70, -0.10, 1.11), lens=50.0, fstop=3.2, use_dof=True)
    add_cam("CAM_FLAME_TEST", (-1.70, -0.35, 1.15), (-1.70, -0.10, 1.14), lens=85.0, fstop=3.2, use_dof=True)
    add_cam("CAM_MATCH_TEST", (-1.60, -0.49, 1.02), (-1.57, -0.26, 0.92), lens=85.0, fstop=4.5, use_dof=True)
    add_cam("CAM_FANPOV_TEST", (-0.52, 0.08, 1.13), (-1.45, -0.10, 1.09), lens=35.0, fstop=4.0, use_dof=True)
    add_cam("CAM_BOARD_END", (1.55, -0.98, 1.38), (1.64, 0.24, 1.42), lens=42.0, fstop=5.6, use_dof=False)

    bpy.context.scene.camera = cam_main


def setup_render_and_compositor():
    scene = bpy.context.scene
    scene.render.engine = 'BLENDER_EEVEE'
    scene.render.resolution_x = 1920
    scene.render.resolution_y = 1080
    scene.render.resolution_percentage = 100
    scene.render.fps = 24
    scene.frame_start = 1
    scene.frame_end = 4320

    # Fast, crisp EEVEE settings (no heavy volumetrics, bright sunlit scene!)
    scene.eevee.taa_render_samples = 16
    scene.eevee.taa_samples = 12
    scene.eevee.use_raytracing = True
    scene.eevee.use_shadows = True

    # AgX Color Management for vibrant sunlit pastel cinema!
    scene.display_settings.display_device = 'sRGB'
    scene.view_settings.view_transform = 'AgX'
    for look_try in ["AgX - Punchy", "AgX - Medium High Contrast", "None"]:
        try:
            scene.view_settings.look = look_try
            break
        except Exception:
            pass
    scene.view_settings.exposure = -0.15

    # Subtle Fog Glow Bloom for the birthday candle flame & sunlight catchlights
    ng = bpy.data.node_groups.new("Bar6_Compositor", "CompositorNodeTree")
    ng.interface.new_socket(name="Image", in_out='OUTPUT', socket_type='NodeSocketColor')
    rl = ng.nodes.new("CompositorNodeRLayers")
    glare = ng.nodes.new("CompositorNodeGlare")
    for k, v in [("Type", "Fog Glow"), ("Quality", "High"), ("Threshold", 1.85), ("Strength", 0.20), ("Size", 0.50)]:
        if k in glare.inputs:
            try:
                glare.inputs[k].default_value = v
            except Exception:
                pass
    gout = ng.nodes.new("NodeGroupOutput")
    ng.links.new(rl.outputs["Image"], glare.inputs["Image"])
    ng.links.new(glare.outputs["Image"], gout.inputs["Image"])
    scene.compositing_node_group = ng


def build_ctrl_empty():
    col = get_or_create_collection("Controls")
    ctrl = make_empty("CTRL", col, loc=(0, 0, 0), size=0.1)
    defaults = {
        "wind": 0.0,
        "wind_az": 0.0,
        "flame": 1.0,
        "flame_blue": 0.0,
        "neon_open": 75.0,
        "fable_spread": 0.7,
        "astra_sail": 1.0,
        "astra_flap": 0.0,
    }
    for k, v in defaults.items():
        ctrl[k] = float(v)
    return ctrl


def build_all():
    clear_scene()

    mats = {
        # High-key coastal palette
        "counter_cream": make_pbr_mat("Mat_CounterCream", hex_to_linear("#F4EBDD"), roughness=0.35, coat=0.25, noise_scale=18.0, bump_strength=0.015),
        "counter_enamel": make_pbr_mat("Mat_CounterEnamel", hex_to_linear("#F8F1E5"), roughness=0.16, coat=0.85, coat_rough=0.06),
        "pier_wood": make_pbr_mat("Mat_PierWood", hex_to_linear("#C9B093"), roughness=0.72, noise_scale=14.0, bump_strength=0.08),
        "wood_white": make_pbr_mat("Mat_WoodWhite", hex_to_linear("#F9F6EE"), roughness=0.42, coat=0.15, noise_scale=16.0, bump_strength=0.03),
        "wood_stick": make_pbr_mat("Mat_WoodStick", hex_to_linear("#DFB885"), roughness=0.62, noise_scale=35.0, bump_strength=0.04),
        "butter_paint": make_pbr_mat("Mat_ButterPaint", hex_to_linear("#F7D774"), roughness=0.28, coat=0.45),
        "mint_paint": make_pbr_mat("Mat_MintPaint", hex_to_linear("#8ADAC0"), roughness=0.30, coat=0.40),
        "pink_enamel": make_pbr_mat("Mat_PinkEnamel", hex_to_linear("#F29E94"), roughness=0.16, coat=0.90, coat_rough=0.06),
        "fan_blade": make_pbr_mat("Mat_FanBlade", hex_to_linear("#D6EEE8"), metallic=0.35, roughness=0.24, coat=0.5),
        "chrome": make_pbr_mat("Mat_Chrome", (0.86, 0.88, 0.92, 1.0), metallic=0.95, roughness=0.14),
        "brass": make_pbr_mat("Mat_Brass", (0.88, 0.68, 0.24, 1.0), metallic=0.92, roughness=0.22),
        "gold_crown": make_pbr_mat("Mat_GoldCrown", hex_to_linear("#F6C744"), metallic=0.45, roughness=0.32, coat=0.35),
        "napkin_paper": make_pbr_mat("Mat_NapkinPaper", hex_to_linear("#FFFDF6"), roughness=0.82, subsurface=0.15, noise_scale=45.0, bump_strength=0.03),

        # Sundae materials (opaque butter ceramic coupe + creamy scoops)
        "coupe_butter": make_pbr_mat("Mat_CoupeButter", hex_to_linear("#F6D46B"), roughness=0.14, coat=0.95, coat_rough=0.05),
        "scoop_vanilla": make_pbr_mat("Mat_ScoopVanilla", hex_to_linear("#FFF5DD"), roughness=0.52, subsurface=0.25, noise_scale=60.0, bump_strength=0.06),
        "scoop_strawberry": make_pbr_mat("Mat_ScoopStrawberry", hex_to_linear("#F6A4B0"), roughness=0.50, subsurface=0.25, noise_scale=60.0, bump_strength=0.06),
        "scoop_pistachio": make_pbr_mat("Mat_ScoopPistachio", hex_to_linear("#BBE0A8"), roughness=0.52, subsurface=0.25, noise_scale=60.0, bump_strength=0.06),
        "whipped_cream": make_pbr_mat("Mat_WhippedCream", hex_to_linear("#FFFCF4"), roughness=0.26, coat=0.45, subsurface=0.20),
        "wick_char": make_pbr_mat("Mat_WickChar", (0.14, 0.12, 0.13, 1.0), roughness=0.88),
        "match_head": make_pbr_mat("Mat_MatchHead", hex_to_linear("#D6382C"), roughness=0.58, noise_scale=80.0, bump_strength=0.06),
        "striker_strip": make_pbr_mat("Mat_StrikerStrip", hex_to_linear("#8A5B4B"), roughness=0.82, noise_scale=90.0, bump_strength=0.10),

        # Characters
        "neon_vermilion": make_pbr_mat("Mat_NeonVermilion", hex_to_linear("#FF4B2B"), roughness=0.58, subsurface=0.12),
        "astra_cobalt": make_pbr_mat("Mat_AstraCobalt", hex_to_linear("#2457D6"), roughness=0.60, subsurface=0.08, noise_scale=40.0, bump_strength=0.025),
        "astra_white": make_pbr_mat("Mat_AstraWhite", hex_to_linear("#FAF8F2"), roughness=0.62, subsurface=0.18, noise_scale=40.0, bump_strength=0.02),
        "eye_bead": make_pbr_mat("Mat_EyeBead", (0.04, 0.045, 0.06, 1.0), roughness=0.06, coat=1.0, coat_rough=0.02),
        "eye_espresso": make_pbr_mat("Mat_EyeEspresso", (0.10, 0.06, 0.04, 1.0), roughness=0.16, coat=0.75),
        "eye_white": make_pbr_mat("Mat_EyeWhite", (0.98, 0.98, 1.0, 1.0), roughness=0.15, emission=(1.0, 1.0, 1.0), emission_strength=0.35),

        # Jeremy cuff & soft stylized hand
        "chambray": make_pbr_mat("Mat_Chambray", hex_to_linear("#6D8EB4"), roughness=0.78, noise_scale=70.0, bump_strength=0.05),
        "chambray_light": make_pbr_mat("Mat_ChambrayLight", hex_to_linear("#88A7C9"), roughness=0.72, noise_scale=70.0, bump_strength=0.04),
        "skin_warm": make_pbr_mat("Mat_SkinWarm", hex_to_linear("#E8B998"), roughness=0.52, subsurface=0.30),
        "gobo_semi": make_pbr_mat("Mat_GoboSemi", (0.35, 0.35, 0.45, 1.0), roughness=0.9, alpha=0.55),

        # Flame & Smoke
        "flame_outer": make_flame_mat("Mat_FlameOuter", is_inner=False),
        "flame_inner": make_flame_mat("Mat_FlameInner", is_inner=True),
        "match_flare": make_pbr_mat("Mat_MatchFlare", (1.0, 0.75, 0.25, 1.0), roughness=1.0, emission=(1.0, 0.46, 0.04), emission_strength=16.0, alpha=0.92),
        "smoke_ribbon": make_smoke_mat(),

        # 2D Image Textures
        "belt_stripes": make_image_mat("Mat_BeltStripes", os.path.join(TEX_DIR, "belt_stripes.png"), roughness=0.52, uv_scale=(5.5, 1.0), mapping_name="BeltScroll"),
        "awning_stripes": make_image_mat("Mat_AwningStripes", os.path.join(TEX_DIR, "awning_stripes.png"), roughness=0.72, uv_scale=(3.5, 1.0), subsurface=0.15),
        "seaside_backdrop": make_image_mat("Mat_SeasideBackdrop", os.path.join(TEX_DIR, "seaside_backdrop.png"), roughness=1.0, emission_strength=0.62),
        "board_a": make_image_mat("Mat_BoardA", pick_board_tex("tx_board_a.png"), roughness=0.78, emission_strength=0.10),
        "board_b": make_image_mat("Mat_BoardB", pick_board_tex("tx_board_b.png"), roughness=0.78, emission_strength=0.10),
        "fable_lemon": make_image_mat("Mat_FableLemon", os.path.join(TEX_DIR, "fable_lemon_paper.png"), roughness=0.62, subsurface=0.14),
        "neon_canopy": make_image_mat("Mat_NeonCanopy", os.path.join(TEX_DIR, "neon_canopy_paper.png"), roughness=0.58, subsurface=0.16),
        "straw_wrapper": make_image_mat("Mat_StrawWrapper", os.path.join(TEX_DIR, "straw_wrapper.png"), roughness=0.72, subsurface=0.12),
        "candle_stripes": make_image_mat("Mat_CandleStripes", os.path.join(TEX_DIR, "candle_stripes.png"), roughness=0.32, coat=0.35, subsurface=0.22),
        "matchbox_label": make_image_mat("Mat_MatchboxLabel", os.path.join(TEX_DIR, "matchbox_label.png"), roughness=0.65),
        "wafer": make_image_mat("Mat_Wafer", os.path.join(TEX_DIR, "wafer_grid.png"), roughness=0.76),
    }

    build_environment(mats)
    build_fans(mats)
    tray = build_sundae_tray(mats)
    build_neon_character(mats, tray)
    build_fable_character(mats, tray)
    build_astra_character(mats, tray)
    build_jeremy_and_gobos(mats)
    build_lighting()
    build_cameras()
    build_ctrl_empty()
    setup_render_and_compositor()

    os.makedirs(os.path.dirname(BLEND_OUT), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=BLEND_OUT)
    return {
        "saved": BLEND_OUT,
        "objects": len(bpy.data.objects),
        "materials": len(bpy.data.materials),
    }


if __name__ == "__main__":
    info = build_all()
    print("BUILD COMPLETE:", info)
