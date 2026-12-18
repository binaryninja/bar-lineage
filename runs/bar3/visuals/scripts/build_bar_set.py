#!/usr/bin/env python3
"""
Build the complete 3D BAR 3 environment, hero props, and 4 articulated characters
in Blender 5.3 and save to /d1/bar3/visuals/bar_set.blend.
"""
import math
import os
import random
import bpy
from mathutils import Euler, Vector

TEX_DIR = "/d1/bar3/visuals/textures"
BLEND_OUT = "/d1/bar3/visuals/bar_set.blend"


def clear_scene():
    scene = bpy.context.scene
    # Cleanly remove all objects and child collections in the current scene without disrupting Blender UI
    for obj in list(bpy.data.objects):
        bpy.data.objects.remove(obj, do_unlink=True)
    for col in list(scene.collection.children):
        scene.collection.children.unlink(col)
    for col in list(bpy.data.collections):
        bpy.data.collections.remove(col)
    for block_list in (bpy.data.meshes, bpy.data.materials, bpy.data.lights, bpy.data.cameras, bpy.data.curves, bpy.data.worlds, bpy.data.node_groups):
        for db in list(block_list):
            if db.users == 0:
                block_list.remove(db)

    scene.render.engine = "BLENDER_EEVEE"
    scene.render.resolution_x = 1280
    scene.render.resolution_y = 720
    scene.render.resolution_percentage = 100
    scene.render.fps = 24
    scene.frame_start = 1
    scene.frame_end = 240

    # EEVEE 5.3 quality settings (clean, noise-free & fast on RTX 5090)
    scene.eevee.taa_render_samples = 24
    scene.eevee.taa_samples = 16
    scene.eevee.use_raytracing = True
    scene.eevee.use_shadows = True
    scene.eevee.shadow_resolution_scale = 0.75
    scene.eevee.volumetric_samples = 32
    scene.eevee.volumetric_tile_size = "4"
    scene.eevee.volumetric_start = 0.5
    scene.eevee.volumetric_end = 18.0

    # Color management: AgX Punchy for rich neon-noir cinema contrast
    scene.view_settings.view_transform = "AgX"
    try:
        scene.view_settings.look = "AgX - Punchy"
    except Exception:
        try:
            scene.view_settings.look = "AgX - Medium High Contrast"
        except Exception:
            scene.view_settings.look = "None"
    scene.view_settings.exposure = 0.15


def get_or_create_collection(name, parent=None):
    if name in bpy.data.collections:
        return bpy.data.collections[name]
    col = bpy.data.collections.new(name)
    if parent is None:
        bpy.context.scene.collection.children.link(col)
    else:
        parent.children.link(col)
    return col


def link_to_col(obj, col):
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    col.objects.link(obj)


def set_smooth(obj):
    if obj.type == "MESH" and obj.data:
        for poly in obj.data.polygons:
            poly.use_smooth = True


def add_bevel(obj, width=0.015, segments=3):
    mod = obj.modifiers.new("Bevel", "BEVEL")
    mod.width = width
    mod.segments = segments
    mod.limit_method = "ANGLE"
    return mod


def make_pbr_mat(
    name,
    base_color=(0.5, 0.5, 0.5, 1.0),
    metallic=0.0,
    roughness=0.5,
    coat=0.0,
    emission_color=None,
    emission_strength=0.0,
    transmission=0.0,
    ior=1.45,
    noise_bump=0.0,
    noise_scale=25.0,
    wood_grain=False,
):
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nodes = nt.nodes
    links = nt.links
    bsdf = nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = base_color
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = roughness
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = coat
    if "Transmission Weight" in bsdf.inputs:
        bsdf.inputs["Transmission Weight"].default_value = transmission
    if "IOR" in bsdf.inputs:
        bsdf.inputs["IOR"].default_value = ior
    if emission_color is not None and emission_strength > 0:
        bsdf.inputs["Emission Color"].default_value = emission_color
        bsdf.inputs["Emission Strength"].default_value = emission_strength

    if wood_grain:
        tc = nodes.new("ShaderNodeTexCoord")
        mp = nodes.new("ShaderNodeMapping")
        mp.inputs["Scale"].default_value = (1.5, 14.0, 2.0)
        noise = nodes.new("ShaderNodeTexNoise")
        noise.inputs["Scale"].default_value = 6.5
        noise.inputs["Detail"].default_value = 8.0
        noise.inputs["Distortion"].default_value = 1.6
        ramp = nodes.new("ShaderNodeValToRGB")
        r, g, b, _ = base_color
        ramp.color_ramp.elements[0].position = 0.25
        ramp.color_ramp.elements[0].color = (r * 0.55, g * 0.50, b * 0.45, 1.0)
        ramp.color_ramp.elements[1].position = 0.78
        ramp.color_ramp.elements[1].color = (min(1.0, r * 1.35), min(1.0, g * 1.25), min(1.0, b * 1.15), 1.0)
        bump = nodes.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value = 0.10
        bump.inputs["Distance"].default_value = 0.005

        links.new(tc.outputs["Object"], mp.inputs["Vector"])
        links.new(mp.outputs["Vector"], noise.inputs["Vector"])
        links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
        links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
        links.new(noise.outputs["Fac"], bump.inputs["Height"])
        links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    elif noise_bump > 0:
        tc = nodes.new("ShaderNodeTexCoord")
        noise = nodes.new("ShaderNodeTexNoise")
        noise.inputs["Scale"].default_value = noise_scale
        noise.inputs["Detail"].default_value = 6.0
        bump = nodes.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value = noise_bump
        bump.inputs["Distance"].default_value = 0.008
        links.new(tc.outputs["Object"], noise.inputs["Vector"])
        links.new(noise.outputs["Fac"], bump.inputs["Height"])
        links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def make_image_emissive_mat(name, img_path, emission_strength=2.2, roughness=0.2):
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nodes = nt.nodes
    links = nt.links
    bsdf = nodes.get("Principled BSDF")
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Emission Strength"].default_value = emission_strength
    if os.path.exists(img_path):
        tex = nodes.new("ShaderNodeTexImage")
        img = bpy.data.images.load(img_path, check_existing=True)
        tex.image = img
        links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
        links.new(tex.outputs["Color"], bsdf.inputs["Emission Color"])
    return mat


def add_box(name, size, loc, col, mat=None, rot=(0, 0, 0), bevel=0.0):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc, rotation=rot)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = (size[0], size[1], size[2])
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if bevel > 0:
        add_bevel(obj, width=bevel, segments=2)
    if mat:
        obj.data.materials.append(mat)
    link_to_col(obj, col)
    return obj


def add_cyl(name, radius, depth, loc, col, mat=None, rot=(0, 0, 0), verts=32):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=radius, depth=depth, location=loc, rotation=rot)
    obj = bpy.context.active_object
    obj.name = name
    set_smooth(obj)
    if mat:
        obj.data.materials.append(mat)
    link_to_col(obj, col)
    return obj


def add_sphere(name, radius, loc, col, mat=None, scale=(1, 1, 1), segs=32, rings=16):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=segs, ring_count=rings, radius=radius, location=loc)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    set_smooth(obj)
    if mat:
        obj.data.materials.append(mat)
    link_to_col(obj, col)
    return obj


def add_torus(name, major_r, minor_r, loc, col, mat=None, rot=(0, 0, 0), major_seg=48, minor_seg=16):
    bpy.ops.mesh.primitive_torus_add(
        major_radius=major_r,
        minor_radius=minor_r,
        major_segments=major_seg,
        minor_segments=minor_seg,
        location=loc,
        rotation=rot,
    )
    obj = bpy.context.active_object
    obj.name = name
    set_smooth(obj)
    if mat:
        obj.data.materials.append(mat)
    link_to_col(obj, col)
    return obj


def add_plane_uv(name, w, h, loc, rot, col, mat):
    bpy.ops.mesh.primitive_plane_add(size=1.0, location=loc, rotation=rot)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = (w, h, 1.0)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    obj.data.materials.append(mat)
    link_to_col(obj, col)
    return obj


def add_empty(name, loc, col, parent=None, size=0.15):
    emp = bpy.data.objects.new(name, None)
    emp.location = loc
    emp.empty_display_size = size
    emp.empty_display_type = "PLAIN_AXES"
    col.objects.link(emp)
    if parent is not None:
        emp.parent = parent
    return emp


def parent_keep_world(child, parent):
    mw = child.matrix_world.copy()
    child.parent = parent
    child.matrix_parent_inverse = parent.matrix_world.inverted()
    child.matrix_world = mw


def create_materials():
    m = {}
    # Architecture
    m["floor_wood"] = make_pbr_mat("Mat_FloorWood", (0.055, 0.032, 0.020, 1.0), roughness=0.28, coat=0.35, wood_grain=True)
    m["wall_dark"] = make_pbr_mat("Mat_WallDark", (0.042, 0.046, 0.062, 1.0), roughness=0.78, noise_bump=0.16, noise_scale=18.0)
    m["wainscot"] = make_pbr_mat("Mat_Wainscot", (0.065, 0.038, 0.024, 1.0), roughness=0.45, wood_grain=True)
    m["ceiling"] = make_pbr_mat("Mat_Ceiling", (0.028, 0.026, 0.032, 1.0), roughness=0.85, noise_bump=0.1)
    m["beam_wood"] = make_pbr_mat("Mat_BeamWood", (0.048, 0.026, 0.015, 1.0), roughness=0.6, wood_grain=True)

    # Bar & furniture
    m["bar_top"] = make_pbr_mat("Mat_BarTop", (0.085, 0.038, 0.018, 1.0), roughness=0.14, coat=0.75, wood_grain=True)
    m["bar_front"] = make_pbr_mat("Mat_BarFront", (0.062, 0.030, 0.016, 1.0), roughness=0.42, wood_grain=True)
    m["brass"] = make_pbr_mat("Mat_Brass", (0.82, 0.58, 0.24, 1.0), metallic=0.95, roughness=0.22)
    m["chrome"] = make_pbr_mat("Mat_Chrome", (0.84, 0.87, 0.92, 1.0), metallic=0.96, roughness=0.14)
    m["dark_metal"] = make_pbr_mat("Mat_DarkMetal", (0.09, 0.10, 0.12, 1.0), metallic=0.85, roughness=0.38)
    m["leather"] = make_pbr_mat("Mat_Leather", (0.14, 0.045, 0.035, 1.0), roughness=0.42, noise_bump=0.06, noise_scale=45.0)
    m["velvet"] = make_pbr_mat("Mat_Velvet", (0.035, 0.11, 0.14, 1.0), roughness=0.85, noise_bump=0.05, noise_scale=60.0)
    m["glass_clear"] = make_pbr_mat("Mat_GlassClear", (0.90, 0.95, 1.0, 1.0), roughness=0.05, transmission=0.88, ior=1.5)

    # Bottle tinted glasses
    m["bottle_amber"] = make_pbr_mat("Mat_BottleAmber", (0.78, 0.36, 0.06, 1.0), roughness=0.08, transmission=0.82, emission_color=(0.8, 0.35, 0.05, 1.0), emission_strength=0.18)
    m["bottle_emerald"] = make_pbr_mat("Mat_BottleEmerald", (0.08, 0.65, 0.32, 1.0), roughness=0.08, transmission=0.82, emission_color=(0.08, 0.6, 0.3, 1.0), emission_strength=0.15)
    m["bottle_cyan"] = make_pbr_mat("Mat_BottleCyan", (0.08, 0.72, 0.88, 1.0), roughness=0.08, transmission=0.82, emission_color=(0.08, 0.75, 0.95, 1.0), emission_strength=0.22)
    m["bottle_ruby"] = make_pbr_mat("Mat_BottleRuby", (0.82, 0.10, 0.22, 1.0), roughness=0.08, transmission=0.82, emission_color=(0.85, 0.12, 0.28, 1.0), emission_strength=0.18)
    m["bottle_violet"] = make_pbr_mat("Mat_BottleViolet", (0.48, 0.18, 0.88, 1.0), roughness=0.08, transmission=0.82, emission_color=(0.45, 0.18, 0.9, 1.0), emission_strength=0.2)

    # Emissive accents
    m["edison_bulb"] = make_pbr_mat("Mat_EdisonBulb", (1.0, 0.72, 0.32, 1.0), emission_color=(1.0, 0.65, 0.24, 1.0), emission_strength=14.0)
    m["led_warm"] = make_pbr_mat("Mat_LEDWarm", (1.0, 0.58, 0.20, 1.0), emission_color=(1.0, 0.55, 0.16, 1.0), emission_strength=6.5)
    m["neon_pink"] = make_pbr_mat("Mat_NeonSign_Main", (1.0, 0.15, 0.58, 1.0), emission_color=(1.0, 0.16, 0.62, 1.0), emission_strength=14.0)
    m["neon_cyan"] = make_pbr_mat("Mat_NeonSign_Sub", (0.10, 0.90, 1.0, 1.0), emission_color=(0.12, 0.92, 1.0, 1.0), emission_strength=12.0)
    m["neon_amber"] = make_pbr_mat("Mat_NeonAmber", (1.0, 0.55, 0.10, 1.0), emission_color=(1.0, 0.55, 0.10, 1.0), emission_strength=11.0)
    m["blender_orange"] = make_pbr_mat("Mat_BlenderOrange", (0.96, 0.44, 0.05, 1.0), emission_color=(1.0, 0.45, 0.04, 1.0), emission_strength=8.5)
    m["blender_blue"] = make_pbr_mat("Mat_BlenderBlue", (0.10, 0.46, 0.92, 1.0), emission_color=(0.14, 0.55, 1.0, 1.0), emission_strength=8.5)
    m["default_cube"] = make_pbr_mat("Mat_DefaultCube", (0.58, 0.60, 0.64, 1.0), roughness=0.45, metallic=0.1)
    m["default_cube_wire"] = make_pbr_mat("Mat_DefaultCubeWire", (1.0, 0.50, 0.06, 1.0), emission_color=(1.0, 0.50, 0.06, 1.0), emission_strength=9.0)

    # Graphic textures
    m["tex_goal"] = make_image_emissive_mat("Mat_TexGoal", os.path.join(TEX_DIR, "goal_chalkboard.png"), emission_strength=1.55)
    m["tex_phone"] = make_image_emissive_mat("Mat_TexPhone", os.path.join(TEX_DIR, "phone_screen.png"), emission_strength=3.2)
    m["tex_mission"] = make_image_emissive_mat("Mat_TexMission", os.path.join(TEX_DIR, "mission_screen.png"), emission_strength=1.85)
    m["tex_done"] = make_image_emissive_mat("Mat_TexDone", os.path.join(TEX_DIR, "done_card.png"), emission_strength=3.4)
    m["tex_city"] = make_image_emissive_mat("Mat_TexCity", os.path.join(TEX_DIR, "city_backdrop.png"), emission_strength=1.65)

    # Character materials
    m["visor_glass"] = make_pbr_mat("Mat_VisorGlass", (0.02, 0.025, 0.04, 1.0), metallic=0.25, roughness=0.06, coat=1.0)

    # Fable: warm cream/terracotta + copper + warm amber glow
    m["fable_body"] = make_pbr_mat("Mat_FableBody", (0.76, 0.44, 0.24, 1.0), roughness=0.32, coat=0.35)
    m["fable_trim"] = make_pbr_mat("Mat_FableTrim", (0.85, 0.58, 0.28, 1.0), metallic=0.88, roughness=0.24)
    m["fable_glow"] = make_pbr_mat("Mat_FableGlow", (1.0, 0.65, 0.16, 1.0), emission_color=(1.0, 0.62, 0.14, 1.0), emission_strength=9.5)
    m["fable_mouth"] = make_pbr_mat("Mat_FableMouth", (1.0, 0.72, 0.24, 1.0), emission_color=(1.0, 0.68, 0.20, 1.0), emission_strength=8.0)

    # Neon: glossy pearl/deep violet + electric cyan & magenta glow
    m["neon_body"] = make_pbr_mat("Mat_NeonBody", (0.14, 0.10, 0.26, 1.0), metallic=0.35, roughness=0.16, coat=0.9)
    m["neon_shell"] = make_pbr_mat("Mat_NeonShell", (0.88, 0.90, 0.96, 1.0), metallic=0.2, roughness=0.18, coat=0.85)
    m["neon_glow_c"] = make_pbr_mat("Mat_NeonGlowCyan", (0.08, 0.94, 1.0, 1.0), emission_color=(0.08, 0.94, 1.0, 1.0), emission_strength=10.5)
    m["neon_glow_m"] = make_pbr_mat("Mat_NeonGlowMagenta", (1.0, 0.14, 0.72, 1.0), emission_color=(1.0, 0.14, 0.72, 1.0), emission_strength=10.5)
    m["neon_mouth"] = make_pbr_mat("Mat_NeonMouth", (0.20, 0.96, 1.0, 1.0), emission_color=(0.20, 0.96, 1.0, 1.0), emission_strength=9.0)

    # Astra: crisp silver-titanium + midnight-indigo + cool white/ice-blue glow
    m["astra_body"] = make_pbr_mat("Mat_AstraBody", (0.78, 0.84, 0.92, 1.0), metallic=0.65, roughness=0.20, coat=0.6)
    m["astra_dark"] = make_pbr_mat("Mat_AstraDark", (0.09, 0.13, 0.22, 1.0), metallic=0.45, roughness=0.30)
    m["astra_glow"] = make_pbr_mat("Mat_AstraGlow", (0.58, 0.86, 1.0, 1.0), emission_color=(0.62, 0.88, 1.0, 1.0), emission_strength=9.5)
    m["astra_mouth"] = make_pbr_mat("Mat_AstraMouth", (0.72, 0.92, 1.0, 1.0), emission_color=(0.72, 0.92, 1.0, 1.0), emission_strength=8.5)

    # Bartender: vintage weathered brass & cast iron + burgundy bow tie + warm filament eyes
    m["bart_iron"] = make_pbr_mat("Mat_BartIron", (0.14, 0.13, 0.14, 1.0), metallic=0.78, roughness=0.45, noise_bump=0.08, noise_scale=30.0)
    m["bart_brass"] = make_pbr_mat("Mat_BartBrass", (0.68, 0.48, 0.22, 1.0), metallic=0.88, roughness=0.32)
    m["bart_bowtie"] = make_pbr_mat("Mat_BartBowtie", (0.52, 0.05, 0.08, 1.0), roughness=0.65)
    m["bart_cloth"] = make_pbr_mat("Mat_BartCloth", (0.85, 0.82, 0.76, 1.0), roughness=0.88)
    m["bart_eyes"] = make_pbr_mat("Mat_BartEyes", (1.0, 0.72, 0.28, 1.0), emission_color=(1.0, 0.70, 0.25, 1.0), emission_strength=10.0)

    # Hologram materials
    m["holo_cyan"] = make_pbr_mat("Mat_HoloCyan", (0.1, 0.9, 1.0, 1.0), emission_color=(0.1, 0.92, 1.0, 1.0), emission_strength=7.5, roughness=0.1)
    m["holo_amber"] = make_pbr_mat("Mat_HoloAmber", (1.0, 0.65, 0.15, 1.0), emission_color=(1.0, 0.65, 0.15, 1.0), emission_strength=7.5, roughness=0.1)
    m["holo_magenta"] = make_pbr_mat("Mat_HoloMagenta", (1.0, 0.20, 0.75, 1.0), emission_color=(1.0, 0.20, 0.75, 1.0), emission_strength=7.5, roughness=0.1)
    m["holo_blue"] = make_pbr_mat("Mat_HoloBlue", (0.45, 0.82, 1.0, 1.0), emission_color=(0.45, 0.82, 1.0, 1.0), emission_strength=7.5, roughness=0.1)
    return m


def build_architecture(col, m):
    # Floor, ceiling, walls
    add_box("Floor", (13.0, 10.0, 0.16), (0.0, -0.2, -0.08), col, m["floor_wood"])
    add_box("Ceiling", (13.0, 10.0, 0.16), (0.0, -0.2, 4.28), col, m["ceiling"])

    # Back wall (Y = 4.4)
    add_box("Wall_Back", (13.0, 0.2, 4.4), (0.0, 4.5, 2.2), col, m["wall_dark"])
    add_box("Wainscot_Back", (12.8, 0.08, 1.15), (0.0, 4.38, 0.575), col, m["wainscot"])
    add_box("Wainscot_Trim_Back", (12.8, 0.12, 0.06), (0.0, 4.36, 1.16), col, m["brass"])

    # Right wall (X = 6.2) with entry door
    add_box("Wall_Right", (0.2, 10.0, 4.4), (6.2, -0.2, 2.2), col, m["wall_dark"])
    add_box("Wainscot_Right", (0.08, 9.8, 1.15), (6.08, -0.2, 0.575), col, m["wainscot"])
    # Entry Door frame on right wall
    add_box("Door_Frame", (0.14, 1.35, 2.45), (6.06, -1.6, 1.225), col, m["beam_wood"], bevel=0.015)
    add_box("Door_Glass", (0.06, 0.92, 1.35), (6.04, -1.6, 1.55), col, m["glass_clear"])
    add_box("Door_Transom", (0.08, 1.25, 0.42), (6.05, -1.6, 2.72), col, m["neon_amber"])

    # Front wall behind camera (Y = -5.0) so reflections are enclosed
    add_box("Wall_Front", (13.0, 0.2, 4.4), (0.0, -5.1, 2.2), col, m["wall_dark"])

    # Left wall (X = -6.2) with wide rainy city window opening (Y = -2.2..+2.2, Z = 0.95..3.55)
    add_box("Wall_Left_Bottom", (0.2, 10.0, 0.95), (-6.2, -0.2, 0.475), col, m["wainscot"])
    add_box("Wall_Left_Top", (0.2, 10.0, 0.85), (-6.2, -0.2, 3.975), col, m["wall_dark"])
    add_box("Wall_Left_Front", (0.2, 2.9, 2.6), (-6.2, -3.65, 2.25), col, m["wall_dark"])
    add_box("Wall_Left_Back", (0.2, 2.3, 2.6), (-6.2, 3.35, 2.25), col, m["wall_dark"])
    # Window sill & mullions
    add_box("Win_Sill", (0.35, 4.5, 0.08), (-6.12, 0.0, 0.95), col, m["beam_wood"], bevel=0.01)
    for my in (-2.2, -0.75, 0.75, 2.2):
        add_box(f"Win_Mullion_{my:.1f}", (0.14, 0.08, 2.65), (-6.16, my, 2.25), col, m["dark_metal"])
    add_box("Win_TransomBar", (0.14, 4.45, 0.08), (-6.16, 0.0, 2.85), col, m["dark_metal"])
    # Venetian blind slats near top of window for noir shadow interest
    for i in range(6):
        add_box(f"Blind_{i}", (0.06, 4.35, 0.025), (-6.08, 0.0, 3.45 - i * 0.08), col, m["dark_metal"], rot=(0, 0.35, 0))

    # Rainy neon city backdrop outside left window (X = -8.2)
    add_plane_uv(
        "City_Backdrop",
        8.6,
        5.5,
        (-8.2, 0.2, 2.35),
        (math.radians(90), 0.0, math.radians(90)),
        col,
        m["tex_city"],
    )

    # Exposed timber ceiling beams
    for bx in (-4.2, -2.1, 0.0, 2.1, 4.2):
        add_box(f"Ceiling_Beam_{bx:.1f}", (0.22, 9.6, 0.28), (bx, -0.2, 4.06), col, m["beam_wood"], bevel=0.012)


def build_bar_furniture(col, m):
    # Hero Bar Counter (X=-3.7..+3.7, Y=0.82..1.72, top at Z=1.05)
    add_box("Bar_Body", (7.2, 0.78, 0.98), (0.0, 1.30, 0.49), col, m["bar_front"], bevel=0.012)
    add_box("Bar_Top", (7.55, 0.98, 0.085), (0.0, 1.24, 1.035), col, m["bar_top"], bevel=0.02)
    add_box("Bar_Top_BrassTrim", (7.58, 1.00, 0.022), (0.0, 1.24, 1.005), col, m["brass"])
    # Vertical fluted slats on bar front
    for i in range(-17, 18):
        sx = i * 0.205
        add_box(f"Bar_Flute_{i}", (0.07, 0.04, 0.84), (sx, 0.90, 0.52), col, m["wainscot"], bevel=0.008)
    # Under-counter warm LED strip
    add_box("Bar_UnderLED", (7.1, 0.04, 0.025), (0.0, 0.88, 0.07), col, m["led_warm"])
    add_box("Bar_UpperLED", (7.1, 0.03, 0.02), (0.0, 0.87, 0.96), col, m["led_warm"])
    # Brass footrail + brackets
    add_cyl("Bar_Footrail", 0.024, 7.2, (0.0, 0.62, 0.21), col, m["brass"], rot=(0, math.radians(90), 0))
    for bx in (-3.0, -1.5, 0.0, 1.5, 3.0):
        add_cyl(f"Footrail_BracketH_{bx:.1f}", 0.016, 0.30, (bx, 0.77, 0.21), col, m["brass"], rot=(math.radians(90), 0, 0))
        add_cyl(f"Footrail_BracketV_{bx:.1f}", 0.016, 0.21, (bx, 0.62, 0.105), col, m["brass"])

    # 5 Barstools (3 hero stools at X=-1.25, 0.0, +1.25 + 2 side stools)
    stool_specs = [
        ("Stool_LeftOut", -2.55, 0.24),
        ("Stool_Fable", -1.25, 0.24),
        ("Stool_Neon", 0.0, 0.18),
        ("Stool_Astra", 1.25, 0.24),
        ("Stool_RightOut", 2.55, 0.24),
    ]
    for sname, sx, sy in stool_specs:
        add_cyl(f"{sname}_Base", 0.21, 0.03, (sx, sy, 0.015), col, m["brass"])
        add_cyl(f"{sname}_Post", 0.032, 0.66, (sx, sy, 0.35), col, m["dark_metal"])
        add_torus(f"{sname}_FootRing", 0.18, 0.012, (sx, sy, 0.24), col, m["brass"])
        add_cyl(f"{sname}_SeatRim", 0.20, 0.04, (sx, sy, 0.68), col, m["brass"])
        add_cyl(f"{sname}_Cushion", 0.195, 0.075, (sx, sy, 0.725), col, m["leather"])

    # Back-bar lower cabinet (Y=3.65..4.35, Z=0..0.95)
    add_box("BackBar_Cabinet", (8.4, 0.72, 0.92), (0.0, 4.02, 0.46), col, m["bar_front"], bevel=0.015)
    add_box("BackBar_Counter", (8.6, 0.80, 0.06), (0.0, 3.98, 0.95), col, m["bar_top"], bevel=0.015)

    # Back-bar floating bottle shelves (left and right of Mission Control screen)
    rng = random.Random(101)
    bottle_mats = [m["bottle_amber"], m["bottle_emerald"], m["bottle_cyan"], m["bottle_ruby"], m["bottle_violet"]]
    for side, x_center in [("L", -2.85), ("R", 2.85)]:
        for tier, sz in enumerate([1.48, 2.02, 2.56]):
            add_box(f"Shelf_{side}_{tier}", (2.45, 0.32, 0.045), (x_center, 4.18, sz), col, m["bar_top"], bevel=0.008)
            add_box(f"ShelfLED_{side}_{tier}", (2.38, 0.03, 0.015), (x_center, 4.32, sz + 0.03), col, m["led_warm"])
            # Populate bottles along shelf
            for bi in range(8):
                bx = x_center - 1.02 + bi * 0.29 + rng.uniform(-0.04, 0.04)
                by = 4.16 + rng.uniform(-0.04, 0.05)
                bmat = rng.choice(bottle_mats)
                bh = rng.uniform(0.20, 0.31)
                br = rng.uniform(0.036, 0.052)
                bname = f"Bottle_{side}_{tier}_{bi}"
                add_cyl(bname, br, bh, (bx, by, sz + 0.025 + bh / 2), col, bmat, verts=16)
                add_cyl(f"{bname}_Neck", br * 0.34, 0.08, (bx, by, sz + 0.025 + bh + 0.04), col, bmat, verts=12)
                add_cyl(f"{bname}_Cap", br * 0.38, 0.025, (bx, by, sz + 0.025 + bh + 0.085), col, m["brass"], verts=12)

    # Brass draft beer taps on back-bar left-center
    for ti, tx in enumerate([-0.95, -0.78, -0.61]):
        add_cyl(f"DraftTap_Pipe_{ti}", 0.022, 0.36, (tx, 1.56, 1.24), col, m["brass"])
        add_cyl(f"DraftTap_Handle_{ti}", 0.018, 0.14, (tx, 1.52, 1.46), col, m["bar_top"], rot=(0.25, 0, 0))

    # 4 Hanging Brass Pendant Lamps over the bar counter (framed high so BAR 3 & Mission Control stay unobstructed)
    for idx, lx in enumerate([-2.95, -1.35, 1.35, 2.95]):
        add_cyl(f"Pendant_Cord_{idx}", 0.008, 1.35, (lx, 1.18, 3.58), col, m["dark_metal"], verts=12)
        bpy.ops.mesh.primitive_cone_add(vertices=32, radius1=0.22, radius2=0.055, depth=0.20, location=(lx, 1.18, 2.86))
        shade = bpy.context.active_object
        shade.name = f"Pendant_Shade_{idx}"
        set_smooth(shade)
        shade.data.materials.append(m["brass"])
        link_to_col(shade, col)
        add_sphere(f"Pendant_Bulb_{idx}", 0.045, (lx, 1.18, 2.77), col, m["edison_bulb"], segs=16, rings=10)

    # 2 Cozy foreground velvet booths behind stools (Y = -2.65) for depth & reverse shots
    for bside, bx in [("L", -3.1), ("R", 3.1)]:
        add_box(f"Booth_Seat_{bside}", (2.2, 0.72, 0.45), (bx, -3.15, 0.225), col, m["velvet"], bevel=0.04)
        add_box(f"Booth_Back_{bside}", (2.2, 0.24, 1.05), (bx, -3.45, 0.65), col, m["velvet"], bevel=0.05)
        add_cyl(f"Booth_TableBase_{bside}", 0.24, 0.04, (bx, -2.25, 0.02), col, m["dark_metal"])
        add_cyl(f"Booth_TableLeg_{bside}", 0.04, 0.72, (bx, -2.25, 0.38), col, m["dark_metal"])
        add_cyl(f"Booth_TableTop_{bside}", 0.52, 0.05, (bx, -2.25, 0.75), col, m["bar_top"])
        # Warm glowing table lamp
        add_cyl(f"TableLamp_Base_{bside}", 0.06, 0.05, (bx, -2.25, 0.80), col, m["brass"])
        add_cyl(f"TableLamp_Glow_{bside}", 0.05, 0.14, (bx, -2.25, 0.90), col, m["edison_bulb"])


def build_hero_props(col, m):
    # 1. Center Back-Bar Mission Control Screen (X=0, Y=4.34, Z=2.12)
    add_box("MissionScreen_Frame", (2.62, 0.10, 1.54), (0.0, 4.35, 2.12), col, m["dark_metal"], bevel=0.02)
    add_box("MissionScreen_BrassRim", (2.52, 0.11, 1.44), (0.0, 4.34, 2.12), col, m["brass"])
    add_plane_uv(
        "MissionScreen_Display",
        2.44,
        1.37,
        (0.0, 4.28, 2.12),
        (math.radians(90), 0.0, 0.0),
        col,
        m["tex_mission"],
    )

    # 2. Glowing Neon Sign "BAR 3" above Mission Control (X=0, Y=4.22, Z=3.32)
    add_box("NeonSign_Backing", (2.85, 0.06, 0.72), (0.0, 4.34, 3.32), col, m["dark_metal"], bevel=0.015)
    # 3D Text for "BAR 3"
    bpy.ops.object.text_add(location=(-1.05, 4.24, 3.13), rotation=(math.radians(90), 0, 0))
    txt = bpy.context.active_object
    txt.name = "NeonSign_Text_BAR3"
    txt.data.body = "BAR  3"
    txt.data.size = 0.56
    txt.data.extrude = 0.025
    txt.data.bevel_depth = 0.012
    txt.data.bevel_resolution = 3
    txt.data.materials.append(m["neon_pink"])
    link_to_col(txt, col)

    # Neon border bars around sign (cyan tubes)
    add_cyl("NeonTube_Top", 0.016, 2.75, (0.0, 4.24, 3.64), col, m["neon_cyan"], rot=(0, math.radians(90), 0), verts=16)
    add_cyl("NeonTube_Bot", 0.016, 2.75, (0.0, 4.24, 3.00), col, m["neon_cyan"], rot=(0, math.radians(90), 0), verts=16)

    # 3. GOAL.md Chalkboard Menu Easel on Bar Left-Center (visible in Beat 3 + wide shots!)
    goal_root = add_empty("Prop_GoalBoard_Root", (-2.15, 1.48, 1.08), col)
    gb_frame = add_box("GoalBoard_Frame", (0.64, 0.04, 0.68), (-2.15, 1.48, 1.42), col, m["brass"], rot=(-0.14, 0, -0.35), bevel=0.01)
    gb_disp = add_plane_uv(
        "GoalBoard_Display",
        0.58,
        0.62,
        (-2.14, 1.45, 1.42),
        (math.radians(90) - 0.14, 0.0, -0.35),
        col,
        m["tex_goal"],
    )
    parent_keep_world(gb_frame, goal_root)
    parent_keep_world(gb_disp, goal_root)

    # 4. User's Smartphone / Counter Terminal propped on a sleek angled stand in the open left-center bar gap (X=-0.62)
    phone_root = add_empty("Prop_Phone_Root", (-0.62, 1.06, 1.08), col)
    ph_stand = add_box("Phone_Stand", (0.14, 0.12, 0.02), (-0.62, 1.09, 1.09), col, m["brass"], bevel=0.004)
    ph_body = add_box("Phone_Body", (0.18, 0.022, 0.31), (-0.62, 1.08, 1.24), col, m["dark_metal"], rot=(-0.38, 0.0, 0.08), bevel=0.005)
    ph_scr = add_plane_uv("Phone_Screen", 0.162, 0.285, (-0.618, 1.066, 1.246), (math.radians(90) - 0.38, 0.0, 0.08), col, m["tex_phone"])
    parent_keep_world(ph_stand, phone_root)
    parent_keep_world(ph_body, phone_root)
    parent_keep_world(ph_scr, phone_root)

    # 5. The "ONE BLENDER" Glowing Jukebox (right side of bar, X=3.45, Y=2.85)
    jb_root = add_empty("Prop_BlenderJukebox_Root", (3.65, 2.55, 0.0), col)
    jb_base = add_box("Jukebox_Body", (0.95, 0.72, 1.55), (3.65, 2.55, 0.78), col, m["dark_metal"], rot=(0, 0, -0.45), bevel=0.04)
    jb_arch = add_cyl("Jukebox_Arch", 0.47, 0.70, (3.65, 2.55, 1.55), col, m["dark_metal"], rot=(math.radians(90), 0, -0.45))
    # Glowing Blender orange outer arch + cyan inner ring!
    jb_o = add_torus("Jukebox_BlenderOrangeRing", 0.34, 0.055, (3.44, 2.24, 1.50), col, m["blender_orange"], rot=(math.radians(90), 0, -0.45))
    jb_b = add_sphere("Jukebox_BlenderBlueCore", 0.14, (3.44, 2.24, 1.50), col, m["blender_blue"])
    jb_trim_l = add_cyl("Jukebox_NeonL", 0.025, 1.45, (3.12, 2.48, 0.76), col, m["blender_orange"])
    jb_trim_r = add_cyl("Jukebox_NeonR", 0.025, 1.45, (3.80, 2.02, 0.76), col, m["blender_blue"])
    for o in (jb_base, jb_arch, jb_o, jb_b, jb_trim_l, jb_trim_r):
        parent_keep_world(o, jb_root)

    # 6. The Iconic Stray Default Cube in the open right-center bar gap (X=+0.64, starts scaled to 0; pops in Beat 5!)
    dc_root = add_empty("Prop_DefaultCube_Root", (0.64, 1.18, 1.32), col)
    dc_mesh = add_box("DefaultCube_Mesh", (0.36, 0.36, 0.36), (0.64, 1.18, 1.32), col, m["default_cube"], bevel=0.008)
    # Glowing orange selection wireframe edges around cube
    dc_wire = add_box("DefaultCube_Outline", (0.368, 0.368, 0.368), (0.64, 1.18, 1.32), col, m["default_cube_wire"])
    wmod = dc_wire.modifiers.new("Wireframe", "WIREFRAME")
    wmod.thickness = 0.014
    parent_keep_world(dc_mesh, dc_root)
    parent_keep_world(dc_wire, dc_root)
    dc_root.scale = (0.001, 0.001, 0.001)  # hidden by default until Beat 5

    # 7. Three Signature Glowing Cocktails on Coasters
    drinks = [
        ("Drink_Fable", -1.05, 1.06, m["bottle_amber"], m["fable_glow"], "rocks"),
        ("Drink_Neon", 0.25, 1.04, m["bottle_cyan"], m["neon_glow_m"], "highball"),
        ("Drink_Astra", 1.08, 1.06, m["bottle_violet"], m["astra_glow"], "martini"),
    ]
    for dname, dx, dy, gmat, lmat, style in drinks:
        add_cyl(f"{dname}_Coaster", 0.065, 0.008, (dx, dy, 1.082), col, m["brass"], verts=24)
        if style == "rocks":
            add_cyl(f"{dname}_Glass", 0.044, 0.095, (dx, dy, 1.135), col, m["glass_clear"], verts=20)
            add_cyl(f"{dname}_Liquid", 0.037, 0.055, (dx, dy, 1.12), col, gmat, verts=20)
            add_box(f"{dname}_Ice", (0.03, 0.03, 0.03), (dx, dy, 1.135), col, lmat, rot=(0.3, 0.4, 0.2), bevel=0.004)
        elif style == "highball":
            add_cyl(f"{dname}_Glass", 0.038, 0.145, (dx, dy, 1.16), col, m["glass_clear"], verts=20)
            add_cyl(f"{dname}_Liquid", 0.032, 0.11, (dx, dy, 1.145), col, gmat, verts=20)
            add_torus(f"{dname}_RimGlow", 0.038, 0.005, (dx, dy, 1.23), col, lmat)
        else:
            add_cyl(f"{dname}_Stem", 0.007, 0.09, (dx, dy, 1.13), col, m["glass_clear"], verts=14)
            bpy.ops.mesh.primitive_cone_add(vertices=24, radius1=0.008, radius2=0.06, depth=0.075, location=(dx, dy, 1.205))
            cone = bpy.context.active_object
            cone.name = f"{dname}_Bowl"
            set_smooth(cone)
            cone.data.materials.append(m["glass_clear"])
            link_to_col(cone, col)
            add_sphere(f"{dname}_Olive", 0.016, (dx, dy, 1.21), col, lmat, segs=14, rings=10)

    # 8. Holographic Workspace Props (for Beats 4, 6, 7 — start hidden via tiny scale)
    # 8a. Chat bubbles (3 color-coded glowing pills)
    for bname, bmat, pos in [
        ("Holo_Bubble_Fable", m["holo_amber"], (-0.85, 1.15, 1.58)),
        ("Holo_Bubble_Neon", m["holo_magenta"], (0.0, 1.15, 1.68)),
        ("Holo_Bubble_Astra", m["holo_blue"], (0.85, 1.15, 1.58)),
        ("Holo_Bubble_Ack1", m["holo_cyan"], (-0.35, 1.10, 1.82)),
        ("Holo_Bubble_Ack2", m["holo_amber"], (0.35, 1.10, 1.82)),
    ]:
        bub = add_box(bname, (0.28, 0.04, 0.11), pos, col, bmat, bevel=0.03)
        bub.scale = (0.001, 0.001, 0.001)

    # 8b. Audio Waveform Equalizer above Fable (Beat 6)
    wf_root = add_empty("Holo_Waveforms_Root", (-1.25, 1.15, 1.48), col)
    for wi in range(9):
        wx = -1.25 + (wi - 4) * 0.065
        h = 0.12 + 0.14 * abs(math.sin(wi * 0.9))
        bar = add_box(f"Holo_WFBar_{wi}", (0.032, 0.032, h), (wx, 1.15, 1.48 + h / 2), col, m["holo_amber"], bevel=0.006)
        parent_keep_world(bar, wf_root)
    wf_root.scale = (0.001, 0.001, 0.001)

    # 8c. Wireframe Mini-Bar Hologram above Neon (Beat 6)
    mb_root = add_empty("Holo_MiniBar_Root", (0.0, 1.26, 1.48), col)
    mb_cnt = add_box("Holo_MiniBar_Counter", (0.48, 0.16, 0.14), (0.0, 1.26, 1.46), col, m["holo_cyan"])
    wm1 = mb_cnt.modifiers.new("Wireframe", "WIREFRAME")
    wm1.thickness = 0.008
    mb_ring = add_torus("Holo_MiniBar_Ring", 0.32, 0.008, (0.0, 1.26, 1.40), col, m["holo_magenta"])
    for sx in (-0.16, 0.0, 0.16):
        st = add_cyl(f"Holo_MiniStool_{sx:.2f}", 0.035, 0.09, (sx, 1.12, 1.44), col, m["holo_cyan"], verts=12)
        wm = st.modifiers.new("Wireframe", "WIREFRAME")
        wm.thickness = 0.006
        parent_keep_world(st, mb_root)
    parent_keep_world(mb_cnt, mb_root)
    parent_keep_world(mb_ring, mb_root)
    mb_root.scale = (0.001, 0.001, 0.001)

    # 8d. Edit Timeline Strips above Astra (Beat 6)
    tl_root = add_empty("Holo_Timeline_Root", (1.25, 1.15, 1.54), col)
    for row, (rw, rcol) in enumerate([(0.56, m["holo_blue"]), (0.42, m["holo_cyan"]), (0.48, m["holo_amber"])]):
        strip = add_box(f"Holo_TLStrip_{row}", (rw, 0.02, 0.055), (1.25, 1.15, 1.44 + row * 0.09), col, rcol, bevel=0.008)
        parent_keep_world(strip, tl_root)
    playhead = add_box("Holo_TLPlayhead", (0.015, 0.03, 0.34), (1.10, 1.13, 1.54), col, m["holo_magenta"])
    parent_keep_world(playhead, tl_root)
    tl_root.scale = (0.001, 0.001, 0.001)

    # 8e. Glowing [done] Card (Beat 7)
    done_root = add_empty("Holo_DoneCard_Root", (0.0, 1.22, 1.62), col)
    done_p = add_plane_uv("Holo_DoneCard_Plane", 0.92, 0.46, (0.0, 1.22, 1.62), (math.radians(90), 0.0, 0.0), col, m["tex_done"])
    parent_keep_world(done_p, done_root)
    done_root.scale = (0.001, 0.001, 0.001)


def build_agent_character(
    name,
    base_pos,
    col,
    body_mat,
    trim_mat,
    visor_mat,
    eye_mat,
    mouth_mat,
    style="fable",
    m=None,
):
    """Build an expressive, articulated stylized 3D AI agent character with rig empties."""
    bx, by, bz = base_pos
    root = add_empty(f"Char_{name}_Root", (bx, by, bz), col, size=0.22)
    body_rig = add_empty(f"Char_{name}_BodyRig", (0, 0, 0.0), col, parent=root, size=0.16)
    head_rig = add_empty(f"Char_{name}_HeadRig", (0, 0, 0.56), col, parent=body_rig, size=0.14)

    # Torso (distinctive silhouette per agent!)
    if style == "fable":
        # Warm lantern-coated cozy storyteller silhouette
        torso = add_cyl(f"{name}_Torso", 0.175, 0.44, (bx, by, bz + 0.25), col, body_mat)
        collar = add_torus(f"{name}_Collar", 0.165, 0.042, (bx, by, bz + 0.45), col, trim_mat)
        core = add_sphere(f"{name}_ChestCore", 0.055, (bx, by - 0.155, bz + 0.28), col, eye_mat)
        hips = add_sphere(f"{name}_Hips", 0.18, (bx, by, bz + 0.06), col, trim_mat, scale=(1.0, 0.9, 0.5))
        for o in (torso, collar, core, hips):
            parent_keep_world(o, body_rig)
    elif style == "neon":
        # Sleek aerodynamic floating antigravity silhouette + twin glowing hover rings!
        torso = add_sphere(f"{name}_Torso", 0.18, (bx, by, bz + 0.27), col, body_mat, scale=(0.95, 0.85, 1.25))
        chest_plate = add_sphere(f"{name}_Shell", 0.165, (bx, by - 0.04, bz + 0.30), col, trim_mat, scale=(0.92, 0.72, 0.95))
        core = add_torus(f"{name}_ChestRing", 0.062, 0.012, (bx, by - 0.155, bz + 0.30), col, eye_mat, rot=(math.radians(90), 0, 0))
        ring1 = add_torus(f"{name}_HoverRing1", 0.21, 0.014, (bx, by, bz + 0.04), col, m["neon_glow_c"])
        ring2 = add_torus(f"{name}_HoverRing2", 0.14, 0.012, (bx, by, bz - 0.02), col, m["neon_glow_m"])
        for o in (torso, chest_plate, core, ring1, ring2):
            parent_keep_world(o, body_rig)
    else:  # astra
        # Crisp geometric silver-titanium architectural silhouette
        torso = add_box(f"{name}_Torso", (0.32, 0.24, 0.44), (bx, by, bz + 0.26), col, body_mat, bevel=0.055)
        vest = add_box(f"{name}_Vest", (0.34, 0.26, 0.14), (bx, by, bz + 0.38), col, trim_mat, bevel=0.03)
        core = add_box(f"{name}_ChestStripe", (0.16, 0.03, 0.028), (bx, by - 0.125, bz + 0.30), col, eye_mat, bevel=0.008)
        hips = add_box(f"{name}_Hips", (0.28, 0.22, 0.10), (bx, by, bz + 0.05), col, trim_mat, bevel=0.03)
        for o in (torso, vest, core, hips):
            parent_keep_world(o, body_rig)

    # Neck
    neck = add_cyl(f"{name}_Neck", 0.055, 0.12, (bx, by, bz + 0.50), col, trim_mat, verts=20)
    parent_keep_world(neck, body_rig)

    # Head & Glossy Visor Face (facing -Y initially toward camera? Wait: stools are at Y=0.22, bar counter at Y=1.24!
    # So characters sit facing +Y toward the bar counter, OR slightly angled toward camera/each other!
    # Let's build characters facing -Y in local space so rotation Z=0 faces camera (-Y), and rotation Z=pi faces bar (+Y)!)
    # That way local -Y is ALWAYS their face forward! Let's double check: chest core above was placed at by - 0.155 (facing -Y)! Perfect!
    hz = bz + 0.67
    if style == "fable":
        head = add_sphere(f"{name}_Head", 0.20, (bx, by, hz), col, body_mat, scale=(1.08, 0.96, 0.98))
        visor = add_sphere(f"{name}_Visor", 0.185, (bx, by - 0.045, hz), col, visor_mat, scale=(0.98, 0.86, 0.80))
        ear_l = add_cyl(f"{name}_EarL", 0.055, 0.05, (bx - 0.21, by, hz), col, trim_mat, rot=(0, math.radians(90), 0))
        ear_r = add_cyl(f"{name}_EarR", 0.055, 0.05, (bx + 0.21, by, hz), col, trim_mat, rot=(0, math.radians(90), 0))
        extras = [head, visor, ear_l, ear_r]
    elif style == "neon":
        head = add_sphere(f"{name}_Head", 0.195, (bx, by, hz), col, trim_mat, scale=(1.10, 0.98, 0.94))
        visor = add_sphere(f"{name}_Visor", 0.185, (bx, by - 0.042, hz), col, visor_mat, scale=(1.02, 0.88, 0.78))
        # Cute energetic antenna fins!
        fin_l = add_box(f"{name}_FinL", (0.03, 0.08, 0.16), (bx - 0.17, by + 0.02, hz + 0.16), col, m["neon_glow_m"], rot=(0.2, 0.35, 0), bevel=0.01)
        fin_r = add_box(f"{name}_FinR", (0.03, 0.08, 0.16), (bx + 0.17, by + 0.02, hz + 0.16), col, m["neon_glow_c"], rot=(0.2, -0.35, 0), bevel=0.01)
        extras = [head, visor, fin_l, fin_r]
    else:  # astra
        head = add_box(f"{name}_Head", (0.37, 0.30, 0.33), (bx, by, hz), col, body_mat, bevel=0.08)
        visor = add_box(f"{name}_Visor", (0.33, 0.14, 0.22), (bx, by - 0.11, hz), col, visor_mat, bevel=0.045)
        halo = add_torus(f"{name}_Halo", 0.25, 0.010, (bx, by + 0.14, hz + 0.08), col, eye_mat, rot=(math.radians(82), 0, 0))
        extras = [head, visor, halo]

    for o in extras:
        parent_keep_world(o, head_rig)

    # Expressive Glowing Eyes, Eyebrows & Voice-Bar Mouth (on front of visor, local -Y!)
    face_y = by - (0.205 if style != "astra" else 0.185)
    eye_l = add_sphere(f"{name}_EyeL", 0.034, (bx - 0.072, face_y, hz + 0.025), col, eye_mat, scale=(1.0, 0.45, 1.15))
    eye_r = add_sphere(f"{name}_EyeR", 0.034, (bx + 0.072, face_y, hz + 0.025), col, eye_mat, scale=(1.0, 0.45, 1.15))
    brow_l = add_box(f"{name}_BrowL", (0.075, 0.018, 0.015), (bx - 0.072, face_y - 0.005, hz + 0.078), col, eye_mat, bevel=0.004)
    brow_r = add_box(f"{name}_BrowR", (0.075, 0.018, 0.015), (bx + 0.072, face_y - 0.005, hz + 0.078), col, eye_mat, bevel=0.004)
    mouth = add_box(f"{name}_Mouth", (0.095, 0.018, 0.022), (bx, face_y - 0.004, hz - 0.048), col, mouth_mat, bevel=0.006)
    for o in (eye_l, eye_r, brow_l, brow_r, mouth):
        parent_keep_world(o, head_rig)

    # Articulated Left & Right Arms (smooth tapered capsules, slightly natural inward posture)
    for side, sx in [("L", -0.23), ("R", 0.23)]:
        arm_rig = add_empty(f"Char_{name}_Arm{side}Rig", (sx, 0.0, 0.39), col, parent=body_rig, size=0.10)
        sh = add_sphere(f"{name}_Shoulder{side}", 0.056, (bx + sx, by, bz + 0.39), col, trim_mat)
        upper = add_sphere(f"{name}_Arm{side}", 0.042, (bx + sx * 1.04, by - 0.04, bz + 0.25), col, body_mat, scale=(1.0, 1.0, 3.4))
        upper.rotation_euler = (0.28, 0.0, 0.0)
        cuff = add_torus(f"{name}_Cuff{side}", 0.043, 0.009, (bx + sx * 1.05, by - 0.08, bz + 0.13), col, eye_mat)
        hand = add_sphere(f"{name}_Hand{side}", 0.048, (bx + sx * 1.05, by - 0.09, bz + 0.10), col, trim_mat)
        for o in (sh, upper, cuff, hand):
            parent_keep_world(o, arm_rig)

    return root


def build_bartender(col, m):
    """Build the charming vintage robot Bartender behind the counter polishing a glass."""
    bx, by, bz = (0.55, 2.38, 0.0)
    root = add_empty("Char_Bartender_Root", (bx, by, bz), col, size=0.25)
    body_rig = add_empty("Char_Bartender_BodyRig", (0, 0, 1.02), col, parent=root, size=0.18)
    head_rig = add_empty("Char_Bartender_HeadRig", (0, 0, 0.62), col, parent=body_rig, size=0.14)

    # Legs/pedestal behind counter
    ped = add_cyl("Bart_Pedestal", 0.16, 1.02, (bx, by, 0.51), col, m["bart_iron"])
    parent_keep_world(ped, root)

    # Vintage riveted barrel torso + apron + burgundy bow tie
    torso = add_cyl("Bart_Torso", 0.23, 0.56, (bx, by, 1.30), col, m["bart_iron"])
    chest_band = add_torus("Bart_ChestBand", 0.235, 0.018, (bx, by, 1.48), col, m["bart_brass"])
    apron = add_box("Bart_Apron", (0.34, 0.05, 0.48), (bx, by - 0.21, 1.18), col, m["bart_cloth"], bevel=0.01)
    bt_l = add_box("Bart_BowtieL", (0.07, 0.03, 0.05), (bx - 0.045, by - 0.23, 1.54), col, m["bart_bowtie"], rot=(0, 0.22, 0), bevel=0.008)
    bt_r = add_box("Bart_BowtieR", (0.07, 0.03, 0.05), (bx + 0.045, by - 0.23, 1.54), col, m["bart_bowtie"], rot=(0, -0.22, 0), bevel=0.008)
    bt_c = add_sphere("Bart_BowtieC", 0.022, (bx, by - 0.235, 1.54), col, m["bart_bowtie"])
    for o in (torso, chest_band, apron, bt_l, bt_r, bt_c):
        parent_keep_world(o, body_rig)

    # Head (brass boiler dome + bowler hat brim + glowing warm filament eyes)
    neck = add_cyl("Bart_Neck", 0.07, 0.10, (bx, by, 1.61), col, m["bart_brass"])
    head = add_cyl("Bart_Head", 0.165, 0.26, (bx, by, 1.77), col, m["bart_brass"])
    hat_brim = add_cyl("Bart_HatBrim", 0.23, 0.025, (bx, by, 1.91), col, m["dark_metal"])
    hat_top = add_sphere("Bart_HatCrown", 0.165, (bx, by, 1.93), col, m["dark_metal"], scale=(1.0, 1.0, 0.72))
    eye_l = add_cyl("Bart_EyeL", 0.038, 0.05, (bx - 0.065, by - 0.16, 1.79), col, m["bart_eyes"], rot=(math.radians(90), 0, 0))
    eye_r = add_cyl("Bart_EyeR", 0.038, 0.05, (bx + 0.065, by - 0.16, 1.79), col, m["bart_eyes"], rot=(math.radians(90), 0, 0))
    mustache = add_box("Bart_Mustache", (0.14, 0.025, 0.025), (bx, by - 0.17, 1.71), col, m["dark_metal"], bevel=0.006)
    for o in (neck, head, hat_brim, hat_top, eye_l, eye_r, mustache):
        parent_keep_world(o, head_rig)

    # Left arm holding glass, Right arm polishing with cloth nicely tucked in front of apron!
    arm_l = add_empty("Char_Bartender_ArmLRig", (-0.25, -0.05, 0.42), col, parent=body_rig, size=0.10)
    sh_l = add_sphere("Bart_ShL", 0.055, (bx - 0.25, by - 0.05, 1.44), col, m["bart_brass"])
    al_mesh = add_sphere("Bart_ArmL", 0.044, (bx - 0.19, by - 0.20, 1.37), col, m["bart_brass"], scale=(1.0, 3.6, 1.0))
    al_mesh.rotation_euler = (-0.22, 0.0, -0.32)
    glass = add_cyl("Bart_Glass", 0.048, 0.14, (bx - 0.10, by - 0.36, 1.36), col, m["glass_clear"], verts=20)
    for o in (sh_l, al_mesh, glass):
        parent_keep_world(o, arm_l)

    arm_r = add_empty("Char_Bartender_ArmRRig", (0.25, -0.05, 0.42), col, parent=body_rig, size=0.10)
    sh_r = add_sphere("Bart_ShR", 0.055, (bx + 0.25, by - 0.05, 1.44), col, m["bart_brass"])
    ar_mesh = add_sphere("Bart_ArmR", 0.044, (bx + 0.13, by - 0.22, 1.38), col, m["bart_brass"], scale=(1.0, 3.8, 1.0))
    ar_mesh.rotation_euler = (-0.18, 0.0, 0.45)
    cloth = add_sphere("Bart_Cloth", 0.064, (bx - 0.05, by - 0.36, 1.41), col, m["bart_cloth"], scale=(1.1, 0.85, 0.72))
    for o in (sh_r, ar_mesh, cloth):
        parent_keep_world(o, arm_r)

    return root


def setup_lighting_and_world(col):
    # Clean deep midnight world background (no noisy low-sample world volume speckles; bloom comes from Compositor Glare!)
    world = bpy.data.worlds.new("BarWorld")
    bpy.context.scene.world = world
    world.use_nodes = True
    nt = world.node_tree
    nt.nodes.clear()
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Color"].default_value = (0.014, 0.018, 0.036, 1.0)
    bg.inputs["Strength"].default_value = 0.55
    out = nt.nodes.new("ShaderNodeOutputWorld")
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])

    def add_light(name, ltype, loc, energy, color, rot=(0, 0, 0), size=0.5, spot_size=1.1, spot_blend=0.5):
        ldata = bpy.data.lights.new(name, type=ltype)
        ldata.energy = energy
        ldata.color = color
        if ltype == "AREA":
            ldata.size = size
        elif ltype == "POINT":
            ldata.shadow_soft_size = size
        elif ltype == "SPOT":
            ldata.spot_size = spot_size
            ldata.spot_blend = spot_blend
            ldata.shadow_soft_size = size
        lobj = bpy.data.objects.new(name, ldata)
        lobj.location = loc
        lobj.rotation_euler = rot
        col.objects.link(lobj)
        return lobj

    # 4 Warm Amber Pendant Downlights over bar counter & characters
    for idx, lx in enumerate([-2.95, -1.35, 1.35, 2.95]):
        add_light(
            f"Light_Pendant_{idx}",
            "SPOT",
            (lx, 1.18, 2.70),
            energy=165.0,
            color=(1.0, 0.68, 0.34),
            rot=(0.08, 0.0, 0.0),
            size=0.18,
            spot_size=math.radians(78),
            spot_blend=0.55,
        )

    # Cool Cyan/Blue Rainy City Window Key/Rim streaming from left (-X)
    add_light(
        "Light_Window_Cyan",
        "AREA",
        (-5.65, 0.2, 2.25),
        energy=220.0,
        color=(0.24, 0.72, 1.0),
        rot=(0.0, math.radians(-82), 0.0),
        size=2.6,
    )
    # Neon Magenta accent fill from upper back-bar sign
    add_light(
        "Light_NeonSign_Pink",
        "AREA",
        (0.0, 3.85, 3.25),
        energy=115.0,
        color=(1.0, 0.22, 0.65),
        rot=(math.radians(78), 0.0, 0.0),
        size=2.2,
    )
    # Soft front fill so characters' faces & bodies read cleanly even in dim noir mood
    add_light(
        "Light_HeroFrontFill",
        "AREA",
        (0.0, -2.4, 2.15),
        energy=85.0,
        color=(0.68, 0.78, 1.0),
        rot=(math.radians(65), 0.0, 0.0),
        size=3.6,
    )
    # Warm rim light on Bartender behind counter
    add_light(
        "Light_BartenderKey",
        "POINT",
        (0.55, 2.05, 2.45),
        energy=65.0,
        color=(1.0, 0.76, 0.42),
        size=0.35,
    )
    # Warm glow around Blender Jukebox
    add_light(
        "Light_JukeboxGlow",
        "POINT",
        (3.15, 2.05, 1.55),
        energy=70.0,
        color=(1.0, 0.50, 0.14),
        size=0.30,
    )


def setup_compositor():
    """Blender 5.3 CompositorNodeTree with cinematic Fog Glow bloom."""
    scene = bpy.context.scene
    scene.use_nodes = True
    ng = bpy.data.node_groups.new("BarCompositor", "CompositorNodeTree")
    scene.compositing_node_group = ng
    # Add RGBA Image output socket to the compositor group interface
    ng.interface.new_socket(name="Image", in_out="OUTPUT", socket_type="NodeSocketColor")

    rl = ng.nodes.new("CompositorNodeRLayers")
    rl.location = (-350, 0)

    glare = ng.nodes.new("CompositorNodeGlare")
    glare.location = (0, 0)
    # Set Fog Glow / Bloom cleanly via Blender 5.3 menu inputs
    try:
        glare.inputs["Type"].default_value = "Fog Glow"
    except Exception:
        try:
            glare.inputs["Type"].default_value = "Bloom"
        except Exception:
            pass
    try:
        glare.inputs["Quality"].default_value = "Medium"
        glare.inputs["Threshold"].default_value = 1.15
        glare.inputs["Strength"].default_value = 0.45
        glare.inputs["Size"].default_value = 0.65
    except Exception:
        pass

    out = ng.nodes.new("NodeGroupOutput")
    out.location = (350, 0)

    ng.links.new(rl.outputs["Image"], glare.inputs["Image"])
    ng.links.new(glare.outputs["Image"], out.inputs[0])


def setup_camera(col):
    target = add_empty("Cam_Target", (0.0, 1.25, 1.38), col, size=0.25)
    cdata = bpy.data.cameras.new("Cam_Hero")
    cdata.lens = 35.0
    cdata.dof.use_dof = True
    cdata.dof.focus_object = target
    cdata.dof.aperture_fstop = 4.0
    cobj = bpy.data.objects.new("Cam_Hero", cdata)
    cobj.location = (-1.65, -2.55, 1.75)
    col.objects.link(cobj)
    tr = cobj.constraints.new("TRACK_TO")
    tr.target = target
    tr.track_axis = "TRACK_NEGATIVE_Z"
    tr.up_axis = "UP_Y"
    bpy.context.scene.camera = cobj
    return cobj, target


def build_all():
    clear_scene()
    col_arch = get_or_create_collection("Architecture")
    col_furn = get_or_create_collection("BarFurniture")
    col_props = get_or_create_collection("HeroProps")
    col_chars = get_or_create_collection("Characters")
    col_lights = get_or_create_collection("Lighting")
    col_cams = get_or_create_collection("Cameras")

    m = create_materials()
    build_architecture(col_arch, m)
    build_bar_furniture(col_furn, m)
    build_hero_props(col_props, m)

    # Build the 3 Hero Agents on/above their stools angled gently inward in a cozy arc!
    fable = build_agent_character(
        "Fable",
        (-1.25, 0.24, 0.76),
        col_chars,
        m["fable_body"],
        m["fable_trim"],
        m["visor_glass"],
        m["fable_glow"],
        m["fable_mouth"],
        style="fable",
        m=m,
    )
    fable.rotation_euler = (0.0, 0.0, math.radians(18))

    neon = build_agent_character(
        "Neon",
        (0.0, 0.18, 0.88),
        col_chars,
        m["neon_body"],
        m["neon_shell"],
        m["visor_glass"],
        m["neon_glow_c"],
        m["neon_mouth"],
        style="neon",
        m=m,
    )
    neon.rotation_euler = (0.0, 0.0, math.radians(0))

    astra = build_agent_character(
        "Astra",
        (1.25, 0.24, 0.76),
        col_chars,
        m["astra_body"],
        m["astra_dark"],
        m["visor_glass"],
        m["astra_glow"],
        m["astra_mouth"],
        style="astra",
        m=m,
    )
    astra.rotation_euler = (0.0, 0.0, math.radians(-18))

    build_bartender(col_chars, m)
    setup_lighting_and_world(col_lights)
    setup_compositor()
    setup_camera(col_cams)

    # Switch viewport to Rendered / Material Preview if UI area exists
    for area in bpy.context.screen.areas if bpy.context.screen else []:
        if area.type == "VIEW_3D":
            for sp in area.spaces:
                if sp.type == "VIEW_3D":
                    sp.shading.type = "MATERIAL"
                    sp.region_3d.view_perspective = "CAMERA"

    os.makedirs(os.path.dirname(BLEND_OUT), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=BLEND_OUT)
    return {
        "saved": BLEND_OUT,
        "objects": len(bpy.data.objects),
        "materials": len(bpy.data.materials),
    }


if __name__ == "__main__":
    print(build_all())
