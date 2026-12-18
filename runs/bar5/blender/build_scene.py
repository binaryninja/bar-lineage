"""Build the complete BAR 5 3D environment, 4 articulated characters, props, lights, and cameras in Blender 5.3."""
import bpy
import bmesh
import math
import os
import random
from mathutils import Vector, Euler

TEX_DIR = "/d1/bar5/blender/textures"
EDIT_DIR = "/d1/bar5/edit"
BLEND_OUT = "/d1/bar5/blender/bar5_master.blend"


def clear_scene():
    # Cleanly remove all existing objects, collections, and unused datablocks without resetting user preferences
    scene = bpy.context.scene
    for obj in list(bpy.data.objects):
        bpy.data.objects.remove(obj, do_unlink=True)
    for col in list(bpy.data.collections):
        bpy.data.collections.remove(col)
    for block_coll in [bpy.data.meshes, bpy.data.curves, bpy.data.lights, bpy.data.cameras,
                       bpy.data.materials, bpy.data.images, bpy.data.worlds, bpy.data.node_groups]:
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


def set_smooth(obj):
    if obj.type == 'MESH' and obj.data:
        mesh = obj.data
        mesh.polygons.foreach_set("use_smooth", [True] * len(mesh.polygons))
        mesh.update()


def add_bevel(obj, width=0.015, segments=2):
    mod = obj.modifiers.new("Bevel", 'BEVEL')
    mod.width = width
    mod.segments = segments
    mod.limit_method = 'ANGLE'
    mod.angle_limit = math.radians(30)
    return mod


# ---------------------------------------------------------------------------
# Materials
# ---------------------------------------------------------------------------
def make_pbr_mat(name, color=(0.5, 0.5, 0.5, 1.0), metallic=0.0, roughness=0.4,
                 coat=0.0, coat_rough=0.1, emission=None, emission_strength=0.0,
                 alpha=1.0, transmission=0.0, ior=1.45, noise_scale=0.0, bump_strength=0.0):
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
    if "Transmission Weight" in bsdf.inputs:
        bsdf.inputs["Transmission Weight"].default_value = transmission
    bsdf.inputs["IOR"].default_value = ior
    bsdf.inputs["Alpha"].default_value = alpha
    if emission is not None and "Emission Color" in bsdf.inputs:
        bsdf.inputs["Emission Color"].default_value = (*emission[:3], 1.0)
        bsdf.inputs["Emission Strength"].default_value = emission_strength
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    if noise_scale > 0.0:
        tex_coord = nt.nodes.new("ShaderNodeTexCoord")
        noise = nt.nodes.new("ShaderNodeTexNoise")
        noise.inputs["Scale"].default_value = noise_scale
        noise.inputs["Detail"].default_value = 6.0
        noise.inputs["Roughness"].default_value = 0.6
        nt.links.new(tex_coord.outputs["Object"], noise.inputs["Vector"])

        ramp = nt.nodes.new("ShaderNodeMapRange")
        ramp.inputs["From Min"].default_value = 0.25
        ramp.inputs["From Max"].default_value = 0.75
        ramp.inputs["To Min"].default_value = max(0.03, roughness - 0.12)
        ramp.inputs["To Max"].default_value = min(0.98, roughness + 0.14)
        nt.links.new(noise.outputs["Fac"], ramp.inputs["Value"])
        nt.links.new(ramp.outputs["Result"], bsdf.inputs["Roughness"])

        if bump_strength > 0.0:
            bump = nt.nodes.new("ShaderNodeBump")
            bump.inputs["Strength"].default_value = bump_strength
            bump.inputs["Distance"].default_value = 0.008
            nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])
            nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])

    return mat


def make_wood_mat(name, col_a=(0.08, 0.04, 0.02, 1.0), col_b=(0.035, 0.016, 0.008, 1.0),
                  roughness=0.22, coat=0.55, scale=4.0, bump_strength=0.06):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = roughness
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = coat
        bsdf.inputs["Coat Roughness"].default_value = 0.08

    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (scale, scale * 0.25, scale)
    wave = nt.nodes.new("ShaderNodeTexWave")
    wave.wave_type = 'BANDS'
    wave.inputs["Scale"].default_value = 2.5
    wave.inputs["Distortion"].default_value = 6.0
    wave.inputs["Detail"].default_value = 4.0

    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = 'RGBA'
    mix.inputs[6].default_value = col_a
    mix.inputs[7].default_value = col_b

    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = bump_strength
    bump.inputs["Distance"].default_value = 0.004

    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], wave.inputs["Vector"])
    nt.links.new(wave.outputs["Fac"], mix.inputs[0])
    nt.links.new(mix.outputs[2], bsdf.inputs["Base Color"])
    nt.links.new(wave.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def make_image_mat(name, filepath, emission_strength=0.0, roughness=0.45,
                   is_movie=False, frame_duration=144, use_cyclic=True, coat=0.0):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = roughness
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = coat
        bsdf.inputs["Coat Roughness"].default_value = 0.05

    tex = nt.nodes.new("ShaderNodeTexImage")
    if os.path.exists(filepath):
        img = bpy.data.images.load(filepath, check_existing=True)
        if is_movie:
            img.source = 'MOVIE'
            tex.image_user.frame_duration = frame_duration
            tex.image_user.frame_start = 1
            tex.image_user.frame_offset = 0
            tex.image_user.use_cyclic = use_cyclic
            tex.image_user.use_auto_refresh = True
        tex.image = img
    nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    if emission_strength > 0.0 and "Emission Color" in bsdf.inputs:
        nt.links.new(tex.outputs["Color"], bsdf.inputs["Emission Color"])
        bsdf.inputs["Emission Strength"].default_value = emission_strength
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def make_emissive_mat(name, color, strength=6.0):
    return make_pbr_mat(
        name,
        color=(color[0] * 0.25, color[1] * 0.25, color[2] * 0.25, 1.0),
        roughness=0.15,
        emission=color,
        emission_strength=strength,
    )


# ---------------------------------------------------------------------------
# Geometry Helpers
# ---------------------------------------------------------------------------
def create_box(name, size, loc, col, mat=None, rot=(0, 0, 0), bevel=0.01, parent=None):
    mesh = bpy.data.meshes.new(name + "_Mesh")
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=size, verts=bm.verts)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    obj.location = loc
    obj.rotation_euler = rot
    link_obj(obj, col)
    if mat:
        obj.data.materials.append(mat)
    if bevel > 0.0:
        add_bevel(obj, width=bevel, segments=2)
    if parent:
        obj.parent = parent
    return obj


def create_cylinder(name, radius, depth, loc, col, mat=None, rot=(0, 0, 0),
                    verts=28, parent=None, bevel=0.0):
    mesh = bpy.data.meshes.new(name + "_Mesh")
    bm = bmesh.new()
    bmesh.ops.create_cone(
        bm, cap_ends=True, cap_tris=False, segments=verts,
        radius1=radius, radius2=radius, depth=depth
    )
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    obj.location = loc
    obj.rotation_euler = rot
    link_obj(obj, col)
    if mat:
        obj.data.materials.append(mat)
    set_smooth(obj)
    if bevel > 0.0:
        add_bevel(obj, width=bevel, segments=2)
    if parent:
        obj.parent = parent
    return obj


def create_cone(name, r1, r2, depth, loc, col, mat=None, rot=(0, 0, 0), verts=28, parent=None):
    mesh = bpy.data.meshes.new(name + "_Mesh")
    bm = bmesh.new()
    bmesh.ops.create_cone(
        bm, cap_ends=True, cap_tris=False, segments=verts,
        radius1=r1, radius2=r2, depth=depth
    )
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    obj.location = loc
    obj.rotation_euler = rot
    link_obj(obj, col)
    if mat:
        obj.data.materials.append(mat)
    set_smooth(obj)
    if parent:
        obj.parent = parent
    return obj


def create_sphere(name, radius, loc, col, mat=None, scale=(1, 1, 1), segs=28, parent=None):
    mesh = bpy.data.meshes.new(name + "_Mesh")
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=segs, v_segments=segs // 2, radius=radius)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    obj.location = loc
    obj.scale = scale
    link_obj(obj, col)
    if mat:
        obj.data.materials.append(mat)
    set_smooth(obj)
    if parent:
        obj.parent = parent
    return obj


def create_torus(name, major_r, minor_r, loc, col, mat=None, rot=(0, 0, 0),
                 major_seg=36, minor_seg=14, parent=None):
    mesh = bpy.data.meshes.new(name + "_Mesh")
    bm = bmesh.new()
    for i in range(major_seg):
        a0 = 2.0 * math.pi * i / major_seg
        cx, cy = math.cos(a0) * major_r, math.sin(a0) * major_r
        for j in range(minor_seg):
            b0 = 2.0 * math.pi * j / minor_seg
            r = major_r + math.cos(b0) * minor_r
            x = math.cos(a0) * r
            y = math.sin(a0) * r
            z = math.sin(b0) * minor_r
            bm.verts.new((x, y, z))
    bm.verts.ensure_lookup_table()
    for i in range(major_seg):
        ni = (i + 1) % major_seg
        for j in range(minor_seg):
            nj = (j + 1) % minor_seg
            v0 = bm.verts[i * minor_seg + j]
            v1 = bm.verts[ni * minor_seg + j]
            v2 = bm.verts[ni * minor_seg + nj]
            v3 = bm.verts[i * minor_seg + nj]
            bm.faces.new((v0, v1, v2, v3))
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    obj.location = loc
    obj.rotation_euler = rot
    link_obj(obj, col)
    if mat:
        obj.data.materials.append(mat)
    set_smooth(obj)
    if parent:
        obj.parent = parent
    return obj


def create_uv_plane(name, width, height, loc, col, mat=None, rot=(0, 0, 0), parent=None):
    mesh = bpy.data.meshes.new(name + "_Mesh")
    hw, hh = width * 0.5, height * 0.5
    verts = [(-hw, -hh, 0.0), (hw, -hh, 0.0), (hw, hh, 0.0), (-hw, hh, 0.0)]
    faces = [(0, 1, 2, 3)]
    mesh.from_pydata(verts, [], faces)
    uv_layer = mesh.uv_layers.new(name="UVMap")
    uvs = [(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)]
    for loop_idx, uv in enumerate(uvs):
        uv_layer.data[loop_idx].uv = uv
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    obj.location = loc
    obj.rotation_euler = rot
    link_obj(obj, col)
    if mat:
        obj.data.materials.append(mat)
    if parent:
        obj.parent = parent
    return obj


def create_empty(name, loc, col, parent=None, rot=(0, 0, 0)):
    emp = bpy.data.objects.new(name, None)
    emp.empty_display_type = 'PLAIN_AXES'
    emp.empty_display_size = 0.15
    emp.location = loc
    emp.rotation_euler = rot
    link_obj(emp, col)
    if parent:
        emp.parent = parent
    return emp


def create_neon_text(name, text_str, size, loc, rot, col, mat, extrude=0.016, bevel=0.010, parent=None):
    curve = bpy.data.curves.new(name + "_Curve", type='FONT')
    curve.body = text_str
    curve.size = size
    curve.align_x = 'CENTER'
    curve.align_y = 'CENTER'
    curve.extrude = extrude
    curve.bevel_depth = bevel
    curve.bevel_resolution = 3
    curve.space_character = 1.15
    obj = bpy.data.objects.new(name, curve)
    obj.location = loc
    obj.rotation_euler = rot
    link_obj(obj, col)
    obj.data.materials.append(mat)
    if parent:
        obj.parent = parent
    return obj


def create_star_mesh(name, outer_r, inner_r, depth, loc, col, mat, parent=None, rot=(0, 0, 0)):
    """Crisp 4-point star mesh for Astra's signature star-point eyes."""
    mesh = bpy.data.meshes.new(name + "_Mesh")
    bm = bmesh.new()
    pts = []
    for i in range(8):
        ang = i * math.pi / 4.0
        r = outer_r if i % 2 == 0 else inner_r
        pts.append((math.cos(ang) * r, 0.0, math.sin(ang) * r))
    front = [bm.verts.new((x, -depth * 0.5, z)) for x, _, z in pts]
    back = [bm.verts.new((x, depth * 0.5, z)) for x, _, z in pts]
    bm.faces.new(front)
    bm.faces.new(list(reversed(back)))
    for i in range(8):
        ni = (i + 1) % 8
        bm.faces.new((front[i], front[ni], back[ni], back[i]))
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    obj.location = loc
    obj.rotation_euler = rot
    link_obj(obj, col)
    obj.data.materials.append(mat)
    if parent:
        obj.parent = parent
    return obj


# ---------------------------------------------------------------------------
# Environment & Props
# ---------------------------------------------------------------------------
def build_environment(mats):
    col_env = get_or_create_collection("Environment")
    col_props = get_or_create_collection("Props")

    # Floor (glossy dark walnut planks)
    create_box("Floor", (9.2, 7.6, 0.12), (0, -0.1, -0.06), col_env, mats["floor_wood"], bevel=0.0)
    # Ceiling & dark wood beams
    create_box("Ceiling", (9.2, 7.6, 0.15), (0, -0.1, 3.85), col_env, mats["dark_wall"], bevel=0.0)
    for y_b in [-2.6, -0.8, 1.0, 2.8]:
        create_box(f"Beam_Y{y_b}", (9.0, 0.22, 0.24), (0, y_b, 3.68), col_env, mats["mahogany"], bevel=0.01)

    # Walls: Back (+Y=3.6), Right (+X=4.5), Front (-Y=-3.8)
    create_box("Wall_Back", (9.2, 0.16, 4.0), (0, 3.62, 1.9), col_env, mats["brick_wall"], bevel=0.0)
    create_box("Wall_Right", (0.16, 7.6, 4.0), (4.52, -0.1, 1.9), col_env, mats["brick_wall"], bevel=0.0)
    create_box("Wall_Front", (9.2, 0.16, 4.0), (0, -3.82, 1.9), col_env, mats["dark_wall"], bevel=0.0)

    # Wainscoting on Back & Right walls
    create_box("Wainscot_Right", (0.08, 7.4, 1.1), (4.42, -0.1, 0.55), col_env, mats["mahogany"], bevel=0.01)
    create_box("Wainscot_Rail_R", (0.12, 7.4, 0.06), (4.40, -0.1, 1.12), col_env, mats["brass"], bevel=0.008)

    # Left Wall with Large Rain Window Opening (X=-4.5, opening Y=-1.8..+2.1, Z=0.85..3.25)
    create_box("Wall_Left_Bottom", (0.18, 7.6, 0.88), (-4.52, -0.1, 0.44), col_env, mats["mahogany"], bevel=0.01)
    create_box("Wall_Left_Top", (0.18, 7.6, 0.65), (-4.52, -0.1, 3.57), col_env, mats["dark_wall"], bevel=0.0)
    create_box("Wall_Left_BackPillar", (0.22, 1.65, 3.8), (-4.50, 2.88, 1.9), col_env, mats["brick_wall"], bevel=0.01)
    create_box("Wall_Left_FrontPillar", (0.22, 2.05, 3.8), (-4.50, -2.82, 1.9), col_env, mats["brick_wall"], bevel=0.01)

    # Window Frame & Mullions
    create_box("Win_Sill", (0.34, 4.0, 0.08), (-4.46, 0.15, 0.88), col_env, mats["mahogany"], bevel=0.012)
    for y_m in [-1.75, -0.48, 0.78, 2.04]:
        create_box(f"Win_MullionV_{y_m}", (0.12, 0.07, 2.42), (-4.48, y_m, 2.08), col_env, mats["dark_metal"], bevel=0.006)
    for z_m in [0.92, 2.15, 3.24]:
        create_box(f"Win_MullionH_{z_m}", (0.12, 3.9, 0.07), (-4.48, 0.15, z_m), col_env, mats["dark_metal"], bevel=0.006)

    # Wet Glass Window Pane (subtle reflective rain-droplet glass)
    win_glass = create_uv_plane(
        "Window_Glass", 3.9, 2.38, (-4.49, 0.15, 2.08), col_env, mats["wet_glass"],
        rot=(math.pi / 2, 0, math.pi / 2)
    )
    win_glass.visible_shadow = False

    # Distant Midnight City Backdrop outside the left window
    create_uv_plane(
        "City_Backdrop", 13.0, 6.2, (-10.2, 0.2, 2.2), col_env, mats["city_backdrop"],
        rot=(math.pi / 2, 0, math.pi / 2)
    )

    # Animated 3D Rain Streaks Outside Window
    col_rain_out = get_or_create_collection("Rain_Outside", col_env)
    rng = random.Random(77)
    rain_root_out = create_empty("Rain_Outside_Root", (-5.0, 0.15, 2.2), col_rain_out)
    for i in range(95):
        rx = rng.uniform(-0.85, 0.28)
        ry = rng.uniform(-2.4, 2.4)
        rz = rng.uniform(-1.6, 1.8)
        length = rng.uniform(0.18, 0.36)
        drop = create_cylinder(
            f"RainOut_{i:02d}", 0.0035, length, (rx, ry, rz),
            col_rain_out, mats["rain_streak"], rot=(0.08, 0.06, 0.0), verts=6, parent=rain_root_out
        )
        drop.visible_shadow = False

    # Hidden Indoor Rain Gag above NEON (Beat 6: "Okay the rain is TOO in.")
    col_rain_in = get_or_create_collection("Rain_Inside_Gag", col_env)
    rain_root_in = create_empty("Rain_Inside_Root", (-1.15, 0.52, 2.2), col_rain_in)
    for i in range(60):
        rx = rng.uniform(-0.65, 0.65)
        ry = rng.uniform(-0.55, 0.55)
        rz = rng.uniform(-1.2, 1.2)
        length = rng.uniform(0.14, 0.28)
        drop = create_cylinder(
            f"RainIn_{i:02d}", 0.0038, length, (rx, ry, rz),
            col_rain_in, mats["rain_streak_bright"], rot=(0.0, 0.0, 0.0), verts=6, parent=rain_root_in
        )
        drop.visible_shadow = False
    rain_root_in.scale = (0.0001, 0.0001, 0.0001)  # hidden until Beat 6 gag

    # --- HERO BAR COUNTER ---
    # Counter top (glossy walnut)
    create_box("Bar_Top", (5.6, 0.78, 0.075), (0.0, 1.45, 1.035), col_env, mats["bar_walnut"], bevel=0.022)
    # Bar body
    create_box("Bar_Body", (5.42, 0.62, 1.00), (0.0, 1.48, 0.50), col_env, mats["mahogany"], bevel=0.01)
    # Fluted decorative front ribs + brass trim
    for i in range(-12, 13):
        create_box(f"Bar_Rib_{i}", (0.045, 0.035, 0.88), (i * 0.21, 1.16, 0.52), col_env, mats["mahogany_dark"], bevel=0.006)
    create_box("Bar_BrassTrim_Top", (5.46, 0.03, 0.025), (0.0, 1.15, 0.96), col_env, mats["brass"], bevel=0.005)
    create_box("Bar_BrassTrim_Bot", (5.46, 0.04, 0.08), (0.0, 1.15, 0.04), col_env, mats["brass"], bevel=0.006)
    # Under-counter warm amber LED glow strip
    create_box("Bar_UnderGlow", (5.2, 0.02, 0.018), (0.0, 1.14, 0.985), col_env, mats["amber_strip"], bevel=0.0)
    # Brass footrail
    create_cylinder("Bar_Footrail", 0.022, 5.2, (0.0, 0.98, 0.22), col_env, mats["brass"], rot=(0, math.pi / 2, 0))
    for fx in [-2.1, -0.7, 0.7, 2.1]:
        create_cylinder(f"FootBracket_{fx}", 0.016, 0.22, (fx, 1.07, 0.22), col_env, mats["brass"], rot=(math.pi / 2, 0, 0))
        create_cylinder(f"FootPost_{fx}", 0.016, 0.22, (fx, 0.98, 0.11), col_env, mats["brass"])

    # --- BACK BAR CREDENZA, BOTTLE SHELVES & HERO SCREEN ---
    create_box("BackBar_Credenza", (5.8, 0.68, 0.94), (0.0, 3.22, 0.47), col_env, mats["mahogany"], bevel=0.012)
    create_box("BackBar_Top", (5.9, 0.72, 0.05), (0.0, 3.22, 0.965), col_env, mats["bar_walnut"], bevel=0.01)

    # Illuminated Bottle Shelves flanking the center Back-Bar Screen
    bottle_mats = [mats["glass_amber"], mats["glass_emerald"], mats["glass_ruby"],
                   mats["glass_cobalt"], mats["glass_cyan"], mats["glass_gold"]]
    rng_b = random.Random(2026)
    for side_idx, sx in enumerate([-2.12, 2.12]):
        # Shelf backing frame
        create_box(f"Shelf_Back_{side_idx}", (1.35, 0.05, 1.65), (sx, 3.46, 1.90), col_env, mats["mahogany_dark"], bevel=0.008)
        for tier_z in [1.28, 1.78, 2.28]:
            create_box(f"Shelf_{side_idx}_{tier_z}", (1.30, 0.26, 0.032), (sx, 3.34, tier_z), col_env, mats["mahogany"], bevel=0.005)
            create_box(f"ShelfLight_{side_idx}_{tier_z}", (1.22, 0.02, 0.012), (sx, 3.43, tier_z + 0.025), col_env, mats["amber_strip"], bevel=0.0)
            # Populate 6 varied bottles per shelf
            for bi in range(6):
                bx = sx - 0.50 + bi * 0.20 + rng_b.uniform(-0.02, 0.02)
                by = 3.31 + rng_b.uniform(-0.03, 0.03)
                bh = rng_b.uniform(0.20, 0.30)
                br = rng_b.uniform(0.032, 0.044)
                bmat = rng_b.choice(bottle_mats)
                create_cylinder(f"BottleB_{side_idx}_{tier_z}_{bi}", br, bh * 0.65, (bx, by, tier_z + 0.016 + bh * 0.325), col_props, bmat, verts=16)
                create_cone(f"BottleS_{side_idx}_{tier_z}_{bi}", br, br * 0.36, bh * 0.18, (bx, by, tier_z + 0.016 + bh * 0.74), col_props, bmat, verts=16)
                create_cylinder(f"BottleN_{side_idx}_{tier_z}_{bi}", br * 0.36, bh * 0.22, (bx, by, tier_z + 0.016 + bh * 0.94), col_props, bmat, verts=14)
                create_cylinder(f"BottleC_{side_idx}_{tier_z}_{bi}", br * 0.42, 0.028, (bx, by, tier_z + 0.016 + bh * 1.06), col_props, mats["brass"], verts=14)

    # --- BACK-BAR WINDOW / SCREEN ("THE BLENDER WINDOW", 16:9: 2.56m x 1.44m) ---
    scr_root = create_empty("BackBar_Screen_Root", (0.0, 3.44, 1.98), col_props)
    # Outer metallic bezel
    create_box("Screen_Bezel", (2.68, 0.08, 1.56), (0, 0.03, 0), col_props, mats["dark_metal"], bevel=0.012, parent=scr_root)
    create_box("Screen_BrassTrim", (2.72, 0.04, 1.60), (0, 0.05, 0), col_props, mats["brass"], bevel=0.008, parent=scr_root)
    # 4 Switchable screen planes facing -Y (rotated +90 deg X)
    scr_rot = (math.pi / 2, 0, 0)
    s_idle = create_uv_plane("Screen_Idle", 2.56, 1.44, (0, -0.015, 0), col_props, mats["screen_idle"], rot=scr_rot, parent=scr_root)
    s_wire = create_uv_plane("Screen_Wireframe", 2.56, 1.44, (0, -0.017, 0), col_props, mats["screen_wireframe"], rot=scr_rot, parent=scr_root)
    s_stage = create_uv_plane("Screen_StageMP4", 2.56, 1.44, (0, -0.019, 0), col_props, mats["screen_stage_mp4"], rot=scr_rot, parent=scr_root)
    s_prog = create_uv_plane("Screen_RenderUI", 2.56, 1.44, (0, -0.021, 0), col_props, mats["screen_render_ui"], rot=scr_rot, parent=scr_root)
    s_play = create_uv_plane("Screen_Playback", 2.56, 1.44, (0, -0.023, 0), col_props, mats["screen_playback"], rot=scr_rot, parent=scr_root)
    # Animated 3D progress bar fill right over Screen_RenderUI (left-anchored at X=-0.92..+0.92, Z=-0.065)
    prog_anchor = create_empty("Screen_ProgAnchor", (-0.91, -0.030, -0.072), col_props, parent=scr_root)
    create_box("Screen_ProgFill", (1.82, 0.012, 0.092), (0.91, 0, 0), col_props, mats["neon_cyan"], bevel=0.004, parent=prog_anchor)
    # Default state: Idle visible, others scaled to 0
    for hidden_obj in [s_wire, s_stage, s_prog, s_play, prog_anchor]:
        hidden_obj.scale = (0.0001, 0.0001, 0.0001)

    # --- DUAL SWITCHABLE NEON SIGNS ("OPEN" <-> "BAR 5") ---
    # 1. Main Back-Bar Sign above screen
    sign_main = create_empty("NeonSign_Main_Root", (0.0, 3.36, 3.06), col_props)
    create_box("NeonSign_BackPlate", (2.15, 0.05, 0.62), (0, 0.04, 0), col_props, mats["dark_metal"], bevel=0.012, parent=sign_main)
    create_neon_text("Neon_Main_OPEN", "OPEN", 0.44, (0, -0.02, -0.02), (math.pi / 2, 0, 0), col_props, mats["neon_magenta"], parent=sign_main)
    bar5_main = create_neon_text("Neon_Main_BAR5", "BAR 5", 0.44, (0, -0.02, -0.02), (math.pi / 2, 0, 0), col_props, mats["neon_cyan"], parent=sign_main)
    bar5_main.scale = (0.0001, 0.0001, 0.0001)

    # 2. Window Neon Sign inside left rainy window (facing +X into the room, reflected in wet glass!)
    sign_win = create_empty("NeonSign_Window_Root", (-4.28, 0.15, 2.52), col_props, rot=(0, 0, math.pi / 2))
    create_box("NeonWin_Frame", (1.28, 0.04, 0.42), (0, 0.03, 0), col_props, mats["dark_metal"], bevel=0.008, parent=sign_win)
    create_neon_text("Neon_Win_OPEN", "OPEN", 0.30, (0, -0.015, -0.01), (math.pi / 2, 0, 0), col_props, mats["neon_magenta"], parent=sign_win)
    bar5_win = create_neon_text("Neon_Win_BAR5", "BAR 5", 0.30, (0, -0.015, -0.01), (math.pi / 2, 0, 0), col_props, mats["neon_cyan"], parent=sign_win)
    bar5_win.scale = (0.0001, 0.0001, 0.0001)

    # --- JUKEBOX (= ELEVENLABS / FABLE'S CORNER, Left-Back, facing +X/-Y into room) ---
    jk_root = create_empty("Jukebox_Root", (-3.28, 2.22, 0.0), col_props, rot=(0, 0, math.radians(38)))
    create_box("Jukebox_Base", (0.94, 0.62, 1.38), (0, 0, 0.69), col_props, mats["mahogany"], bevel=0.035, parent=jk_root)
    # Rounded arch top
    create_cylinder("Jukebox_Arch", 0.47, 0.60, (0, 0, 1.38), col_props, mats["mahogany"], rot=(math.pi / 2, 0, 0), verts=32, parent=jk_root)
    # Glowing neon arch tube framing the jukebox!
    create_torus("Jukebox_NeonArch_Amber", 0.45, 0.028, (0, -0.31, 1.38), col_props, mats["neon_amber"], rot=(math.pi / 2, 0, 0), parent=jk_root)
    create_box("Jukebox_SideTubeL", (0.04, 0.04, 1.25), (-0.45, -0.31, 0.72), col_props, mats["neon_magenta"], bevel=0.012, parent=jk_root)
    create_box("Jukebox_SideTubeR", (0.04, 0.04, 1.25), (0.45, -0.31, 0.72), col_props, mats["neon_magenta"], bevel=0.012, parent=jk_root)
    # Voicebank Screen playing Astra's edit/voicebank.mp4 (neatly framed inside the glowing arch!)
    create_uv_plane("Jukebox_Screen", 0.62, 0.35, (0, -0.322, 1.38), col_props, mats["voicebank_mp4"], rot=(math.pi / 2, 0, 0), parent=jk_root)
    # Lower glowing brass Speaker Grille (pulses when USER speaks in Beat 3!)
    create_box("Jukebox_SpeakerBacking", (0.68, 0.03, 0.56), (0, -0.318, 0.52), col_props, mats["jukebox_speaker_glow"], bevel=0.01, parent=jk_root)
    for gi in range(-4, 5):
        create_box(f"Jukebox_GrilleBar_{gi}", (0.022, 0.03, 0.54), (gi * 0.072, -0.334, 0.52), col_props, mats["brass"], bevel=0.004, parent=jk_root)
    # Dedicated speaker glow point light
    jk_ldata = bpy.data.lights.new("Jukebox_GlowLight", type='POINT')
    jk_ldata.energy = 25.0
    jk_ldata.color = (1.0, 0.72, 0.30)
    jk_ldata.shadow_soft_size = 0.25
    jk_lobj = bpy.data.objects.new("Jukebox_GlowLight", jk_ldata)
    jk_lobj.location = (0, -0.55, 0.75)
    link_obj(jk_lobj, col_props)
    jk_lobj.parent = jk_root

    # --- CHALKBOARD (= MISSION CONTROL / CHAT LOG, Right Wall facing -X into room) ---
    cb_root = create_empty("Chalkboard_Root", (4.36, 0.75, 1.98), col_props, rot=(0, 0, -math.pi / 2))
    create_box("Chalk_Frame", (1.92, 0.06, 1.24), (0, 0.03, 0), col_props, mats["mahogany"], bevel=0.015, parent=cb_root)
    create_box("Chalk_Ledge", (1.90, 0.10, 0.04), (0, -0.04, -0.60), col_props, mats["mahogany"], bevel=0.008, parent=cb_root)
    cb_rot = (math.pi / 2, 0, 0)
    c_empty = create_uv_plane("Chalk_Empty", 1.78, 1.11, (0, -0.010, 0), col_props, mats["chalk_empty"], rot=cb_rot, parent=cb_root)
    c_chat = create_uv_plane("Chalk_Chat", 1.78, 1.11, (0, -0.012, 0), col_props, mats["chalk_chat"], rot=cb_rot, parent=cb_root)
    c_work = create_uv_plane("Chalk_Work", 1.78, 1.11, (0, -0.014, 0), col_props, mats["chalk_work"], rot=cb_rot, parent=cb_root)
    c_done = create_uv_plane("Chalk_Done", 1.78, 1.11, (0, -0.016, 0), col_props, mats["chalk_done"], rot=cb_rot, parent=cb_root)
    for ho in [c_chat, c_work, c_done]:
        ho.scale = (0.0001, 0.0001, 0.0001)

    # --- ASTRA'S EDITING DESK (Right-Back Corner facing -X/-Y into room) ---
    ed_root = create_empty("EditDesk_Root", (3.28, 2.22, 0.0), col_props, rot=(0, 0, math.radians(-38)))
    create_box("EditDesk_Top", (1.15, 0.62, 0.045), (0, 0, 0.78), col_props, mats["bar_walnut"], bevel=0.01, parent=ed_root)
    for lx in [-0.50, 0.50]:
        for ly in [-0.25, 0.25]:
            create_cylinder(f"EditDesk_Leg_{lx}_{ly}", 0.022, 0.78, (lx, ly, 0.39), col_props, mats["dark_metal"], parent=ed_root)
    # Monitor playing Astra's edit/timeline.mp4!
    create_box("EditMon_Stand", (0.14, 0.14, 0.24), (0, 0.12, 0.92), col_props, mats["dark_metal"], bevel=0.008, parent=ed_root)
    create_box("EditMon_Bezel", (0.94, 0.04, 0.55), (0, 0.10, 1.24), col_props, mats["dark_metal"], bevel=0.01, parent=ed_root)
    create_uv_plane("EditMon_Screen", 0.88, 0.495, (0, 0.075, 1.24), col_props, mats["timeline_mp4"], rot=(math.pi / 2, 0, 0), parent=ed_root)
    # Mini glowing edit keypad
    create_box("EditDesk_Keypad", (0.38, 0.18, 0.022), (0, -0.14, 0.815), col_props, mats["dark_metal"], bevel=0.005, parent=ed_root)
    create_box("EditDesk_KeyGlow", (0.34, 0.02, 0.008), (0, -0.07, 0.828), col_props, mats["astra_blue"], bevel=0.0, parent=ed_root)

    # --- 3 BARSTOOLS (X = -1.15, 0.0, +1.15, Y = 0.52) ---
    for idx, sx in enumerate([-1.15, 0.0, 1.15]):
        st = create_empty(f"Barstool_{idx}", (sx, 0.52, 0.0), col_props)
        create_cylinder(f"Stool_Base_{idx}", 0.22, 0.03, (0, 0, 0.015), col_props, mats["brass"], parent=st)
        create_cylinder(f"Stool_Stem_{idx}", 0.032, 0.68, (0, 0, 0.36), col_props, mats["dark_metal"], parent=st)
        create_torus(f"Stool_Footring_{idx}", 0.18, 0.012, (0, 0, 0.24), col_props, mats["brass"], parent=st)
        create_cylinder(f"Stool_Seat_{idx}", 0.20, 0.075, (0, 0, 0.71), col_props, mats["leather"], bevel=0.022, parent=st)

    # --- 3 HANGING BRASS EDISON PENDANT LAMPS ---
    for idx, px in enumerate([-1.35, 0.0, 1.35]):
        p_root = create_empty(f"Pendant_{idx}", (px, 1.45, 2.48), col_props)
        create_cylinder(f"Pend_Cord_{idx}", 0.008, 1.35, (0, 0, 0.68), col_props, mats["dark_metal"], parent=p_root)
        create_cone(f"Pend_Shade_{idx}", 0.19, 0.055, 0.16, (0, 0, 0.0), col_props, mats["brass"], parent=p_root)
        create_sphere(f"Pend_Bulb_{idx}", 0.042, (0, 0, -0.05), col_props, mats["edison_bulb"], scale=(0.85, 0.85, 1.25), parent=p_root)

    # --- BAR COUNTER PROPS: NAPKINS + DRINKS ---
    # Napkin 1: GOAL.md (starts near Bartender, slides in Beat 3!)
    nap_goal = create_uv_plane(
        "Napkin_GOAL", 0.24, 0.24, (0.62, 1.56, 1.076), col_props, mats["napkin_goal"],
        rot=(0, 0, math.radians(-14))
    )
    nap_goal.scale = (1.0, 1.0, 1.0)

    # Napkin 2: README.md (beside Fable, lifts in Beat 4!)
    nap_readme = create_uv_plane(
        "Napkin_README", 0.24, 0.24, (-0.36, 1.30, 1.076), col_props, mats["napkin_readme"],
        rot=(0, 0, math.radians(10))
    )

    # 3 Signature Glowing Drinks on coasters
    drink_specs = [
        ("Drink_Neon", -1.48, 1.36, mats["neon_cyan"]),
        ("Drink_Fable", 0.34, 1.42, mats["neon_amber"]),
        ("Drink_Astra", 1.46, 1.36, mats["astra_blue"]),
    ]
    for dname, dx, dy, dmat in drink_specs:
        dr = create_empty(dname + "_Root", (dx, dy, 1.074), col_props)
        create_cylinder(dname + "_Coaster", 0.055, 0.006, (0, 0, 0.003), col_props, mats["brass"], parent=dr)
        create_cylinder(dname + "_Glass", 0.038, 0.105, (0, 0, 0.058), col_props, mats["clear_glass"], parent=dr)
        create_cylinder(dname + "_Liquid", 0.032, 0.068, (0, 0, 0.044), col_props, dmat, parent=dr)


# ---------------------------------------------------------------------------
# Characters (4 Expressive Articulated Robot Rigs)
# ---------------------------------------------------------------------------
def build_neon(mats):
    col = get_or_create_collection("Char_NEON")
    root = create_empty("Rig_Neon_Root", (-1.15, 0.52, 0.84), col, rot=(0, 0, math.radians(-18)))

    # Floating cyan hover halo under seat!
    create_torus("Neon_HoverHalo", 0.17, 0.012, (0, 0, -0.05), col, mats["neon_cyan"], parent=root)

    # Torso pivot
    torso = create_empty("Rig_Neon_Torso", (0, 0, 0.02), col, parent=root)
    create_cone("Neon_Pelvis", 0.13, 0.16, 0.14, (0, 0, 0.08), col, mats["dark_metal"], parent=torso)
    create_cone("Neon_Chest", 0.14, 0.21, 0.36, (0, 0, 0.32), col, mats["neon_shell"], parent=torso)
    # Signature magenta & cyan neon tube accents on shoulders & chest
    create_torus("Neon_CollarTube", 0.135, 0.012, (0, 0, 0.50), col, mats["neon_magenta"], parent=torso)
    create_box("Neon_ChestStrip", (0.035, 0.04, 0.24), (0, 0.185, 0.33), col, mats["neon_cyan"], bevel=0.008, parent=torso)
    create_box("Neon_BackFin", (0.04, 0.10, 0.24), (0, -0.17, 0.36), col, mats["neon_magenta"], bevel=0.01, parent=torso)

    # Neck & Head
    head = create_empty("Rig_Neon_Head", (0, 0, 0.56), col, parent=torso)
    create_cylinder("Neon_Neck", 0.055, 0.10, (0, 0, 0.02), col, mats["dark_metal"], parent=head)
    # Sleek rounded retro-futuristic helmet
    create_sphere("Neon_Helmet", 0.165, (0, -0.01, 0.17), col, mats["neon_shell"], scale=(1.04, 1.12, 0.94), parent=head)
    # Glossy dark visor facing +Y
    create_sphere("Neon_Visor", 0.155, (0, 0.042, 0.17), col, mats["visor_dark"], scale=(0.98, 0.95, 0.78), parent=head)
    # Glowing cyan visor rim
    create_torus("Neon_VisorRim", 0.145, 0.009, (0, 0.095, 0.17), col, mats["neon_magenta"], rot=(math.pi / 2, 0, 0), parent=head)

    # Expressive Glowing Cyan Eyes + Mouth Equalizer (facing +Y)
    create_sphere("Neon_EyeL", 0.032, (-0.055, 0.185, 0.195), col, mats["neon_eye"], scale=(1.15, 0.35, 1.25), parent=head)
    create_sphere("Neon_EyeR", 0.032, (0.055, 0.185, 0.195), col, mats["neon_eye"], scale=(1.15, 0.35, 1.25), parent=head)
    create_box("Neon_Mouth", (0.075, 0.014, 0.018), (0, 0.188, 0.125), col, mats["neon_mouth"], bevel=0.005, parent=head)

    # Twin Expressive Antenna Fins (perk up / droop!)
    for side, sx in [("L", -0.145), ("R", 0.145)]:
        ant = create_empty(f"Neon_Ant{side}", (sx, -0.02, 0.25), col, parent=head, rot=(0, math.radians(18 if side == "R" else -18), 0))
        create_cone(f"Neon_AntMesh{side}", 0.016, 0.006, 0.18, (0, 0, 0.09), col, mats["dark_metal"], parent=ant)
        create_sphere(f"Neon_AntTip{side}", 0.018, (0, 0, 0.185), col, mats["neon_cyan"], parent=ant)

    # Articulated Arms (Shoulder -> Forearm)
    for side, sx in [("L", -0.23), ("R", 0.23)]:
        sh = create_empty(f"Rig_Neon_Arm{side}", (sx, 0.02, 0.44), col, parent=torso)
        create_sphere(f"Neon_ShJoint{side}", 0.055, (0, 0, 0), col, mats["dark_metal"], parent=sh)
        create_cylinder(f"Neon_UpperArm{side}", 0.038, 0.24, (0, 0, -0.13), col, mats["neon_shell"], parent=sh)
        el = create_empty(f"Rig_Neon_Forearm{side}", (0, 0, -0.26), col, parent=sh, rot=(math.radians(65), 0, 0))
        create_sphere(f"Neon_ElJoint{side}", 0.040, (0, 0, 0), col, mats["neon_cyan"], parent=el)
        create_cylinder(f"Neon_ForeMesh{side}", 0.034, 0.23, (0, 0, -0.12), col, mats["neon_shell"], parent=el)
        create_sphere(f"Neon_Hand{side}", 0.042, (0, 0, -0.25), col, mats["dark_metal"], scale=(0.9, 1.2, 0.7), parent=el)

    return root


def build_fable(mats):
    col = get_or_create_collection("Char_FABLE")
    root = create_empty("Rig_Fable_Root", (0.0, 0.52, 0.75), col, rot=(0, 0, 0))

    torso = create_empty("Rig_Fable_Torso", (0, 0, 0.02), col, parent=root)
    # Rounded warm vintage copper/terracotta storyteller body
    create_sphere("Fable_Body", 0.21, (0, 0, 0.26), col, mats["fable_terracotta"], scale=(1.05, 0.92, 1.22), parent=torso)
    create_torus("Fable_Collar", 0.14, 0.022, (0, 0, 0.49), col, mats["brass"], parent=torso)
    # Glowing vintage chest speaker grille (gentle glow + brass bars so lantern eyes lead!)
    create_cylinder("Fable_ChestGrille", 0.082, 0.025, (0, 0.175, 0.30), col, mats["fable_chest_glow"], rot=(math.pi / 2, 0, 0), parent=torso)
    create_torus("Fable_ChestRim", 0.088, 0.012, (0, 0.185, 0.30), col, mats["brass"], rot=(math.pi / 2, 0, 0), parent=torso)
    for bi in [-0.042, -0.014, 0.014, 0.042]:
        create_box(f"Fable_GrilleBar_{bi}", (0.145, 0.012, 0.010), (0, 0.192, 0.30 + bi), col, mats["brass"], bevel=0.002, parent=torso)

    # Head: rounded vintage CRT / brass bezel with lantern-like glowing eyes + articulated brows!
    head = create_empty("Rig_Fable_Head", (0, 0, 0.54), col, parent=torso)
    create_cylinder("Fable_Neck", 0.058, 0.09, (0, 0, 0.03), col, mats["brass"], parent=head)
    create_box("Fable_HeadShell", (0.31, 0.27, 0.26), (0, 0, 0.18), col, mats["fable_terracotta"], bevel=0.055, parent=head)
    create_box("Fable_FacePlate", (0.25, 0.03, 0.19), (0, 0.132, 0.18), col, mats["visor_dark"], bevel=0.025, parent=head)
    create_box("Fable_BrassBezel", (0.27, 0.025, 0.21), (0, 0.122, 0.18), col, mats["brass"], bevel=0.02, parent=head)
    # Cozy studio ear-cups
    for side, sx in [("L", -0.17), ("R", 0.17)]:
        create_cylinder(f"Fable_EarCup{side}", 0.068, 0.045, (sx, 0.0, 0.18), col, mats["brass"], rot=(0, math.pi / 2, 0), parent=head)
        create_cylinder(f"Fable_EarPad{side}", 0.055, 0.025, (sx * 0.94, 0.0, 0.18), col, mats["leather"], rot=(0, math.pi / 2, 0), parent=head)

    # Warm Lantern-like Amber Eyes + Articulated Brass Eyebrows + Mouth
    create_sphere("Fable_EyeL", 0.038, (-0.058, 0.150, 0.200), col, mats["fable_eye"], scale=(1.0, 0.45, 1.0), parent=head)
    create_sphere("Fable_EyeR", 0.038, (0.058, 0.150, 0.200), col, mats["fable_eye"], scale=(1.0, 0.45, 1.0), parent=head)
    create_box("Fable_BrowL", (0.072, 0.018, 0.014), (-0.058, 0.156, 0.245), col, mats["brass"], bevel=0.004, parent=head)
    create_box("Fable_BrowR", (0.072, 0.018, 0.014), (0.058, 0.156, 0.245), col, mats["brass"], bevel=0.004, parent=head)
    create_box("Fable_Mouth", (0.070, 0.014, 0.016), (0, 0.150, 0.125), col, mats["fable_mouth"], bevel=0.005, parent=head)

    # Articulated Arms + Leather Notebook in Left Hand!
    for side, sx in [("L", -0.235), ("R", 0.235)]:
        sh = create_empty(f"Rig_Fable_Arm{side}", (sx, 0.02, 0.41), col, parent=torso)
        create_sphere(f"Fable_ShJoint{side}", 0.056, (0, 0, 0), col, mats["brass"], parent=sh)
        create_cylinder(f"Fable_UpperArm{side}", 0.040, 0.22, (0, 0, -0.12), col, mats["fable_cream"], parent=sh)
        el = create_empty(f"Rig_Fable_Forearm{side}", (0, 0, -0.24), col, parent=sh, rot=(math.radians(70), 0, 0))
        create_sphere(f"Fable_ElJoint{side}", 0.040, (0, 0, 0), col, mats["brass"], parent=el)
        create_cylinder(f"Fable_ForeMesh{side}", 0.036, 0.21, (0, 0, -0.11), col, mats["fable_terracotta"], parent=el)
        hand = create_sphere(f"Fable_Hand{side}", 0.044, (0, 0, -0.23), col, mats["brass"], parent=el)
        if side == "L":
            # Fable's signature Notebook!
            nb = create_box("Fable_Notebook", (0.14, 0.18, 0.024), (0.02, 0.02, -0.02), col, mats["leather"], bevel=0.005, parent=hand)
            create_box("Fable_NotebookPages", (0.132, 0.172, 0.016), (0.004, 0.0, 0.0), col, mats["fable_cream"], bevel=0.002, parent=nb)

    return root


def build_astra(mats):
    col = get_or_create_collection("Char_ASTRA")
    root = create_empty("Rig_Astra_Root", (1.15, 0.52, 0.75), col, rot=(0, 0, math.radians(18)))

    torso = create_empty("Rig_Astra_Torso", (0, 0, 0.02), col, parent=root)
    # Crisp angular white/ice-blue architectural chassis
    create_box("Astra_Chest", (0.34, 0.22, 0.42), (0, 0, 0.28), col, mats["astra_white"], bevel=0.022, parent=torso)
    create_box("Astra_PauldronL", (0.10, 0.20, 0.08), (-0.21, 0, 0.46), col, mats["astra_slate"], bevel=0.012, parent=torso)
    create_box("Astra_PauldronR", (0.10, 0.20, 0.08), (0.21, 0, 0.46), col, mats["astra_slate"], bevel=0.012, parent=torso)
    create_box("Astra_ChestBar", (0.18, 0.02, 0.024), (0, 0.112, 0.36), col, mats["astra_blue"], bevel=0.004, parent=torso)

    # Angular Faceted Head with Crisp Star-Point Eyes!
    head = create_empty("Rig_Astra_Head", (0, 0, 0.54), col, parent=torso)
    create_cylinder("Astra_Neck", 0.052, 0.10, (0, 0, 0.03), col, mats["astra_slate"], verts=8, parent=head)
    create_box("Astra_HeadShell", (0.26, 0.24, 0.29), (0, 0, 0.20), col, mats["astra_white"], bevel=0.028, parent=head)
    create_box("Astra_FaceScreen", (0.21, 0.025, 0.20), (0, 0.115, 0.20), col, mats["visor_dark"], bevel=0.012, parent=head)
    create_box("Astra_CrownTrim", (0.22, 0.03, 0.018), (0, 0.115, 0.325), col, mats["astra_blue"], bevel=0.004, parent=head)

    # Signature 4-Point Star-Point Ice-Blue Eyes + Clean Status-Bar Mouth!
    create_star_mesh("Astra_EyeL", 0.044, 0.014, 0.012, (-0.052, 0.132, 0.220), col, mats["astra_eye"], parent=head)
    create_star_mesh("Astra_EyeR", 0.044, 0.014, 0.012, (0.052, 0.132, 0.220), col, mats["astra_eye"], parent=head)
    create_box("Astra_Mouth", (0.082, 0.012, 0.014), (0, 0.132, 0.145), col, mats["astra_mouth"], bevel=0.003, parent=head)

    # Articulated Arms + Glowing Clipboard in Right Hand!
    for side, sx in [("L", -0.23), ("R", 0.23)]:
        sh = create_empty(f"Rig_Astra_Arm{side}", (sx, 0.02, 0.43), col, parent=torso)
        create_box(f"Astra_ShJoint{side}", (0.08, 0.08, 0.08), (0, 0, 0), col, mats["astra_slate"], bevel=0.015, parent=sh)
        create_box(f"Astra_UpperArm{side}", (0.068, 0.068, 0.23), (0, 0, -0.13), col, mats["astra_white"], bevel=0.012, parent=sh)
        el = create_empty(f"Rig_Astra_Forearm{side}", (0, 0, -0.25), col, parent=sh, rot=(math.radians(72), 0, 0))
        create_box(f"Astra_ElJoint{side}", (0.064, 0.064, 0.064), (0, 0, 0), col, mats["astra_blue"], bevel=0.012, parent=el)
        create_box(f"Astra_ForeMesh{side}", (0.060, 0.060, 0.22), (0, 0, -0.12), col, mats["astra_white"], bevel=0.010, parent=el)
        hand = create_box(f"Astra_Hand{side}", (0.065, 0.075, 0.05), (0, 0, -0.24), col, mats["astra_slate"], bevel=0.01, parent=el)
        if side == "R":
            # Astra's signature Clipboard!
            cb = create_box("Astra_Clipboard", (0.17, 0.23, 0.014), (-0.02, 0.04, -0.02), col, mats["astra_slate"], bevel=0.004, parent=hand)
            create_box("Astra_ClipScreen", (0.145, 0.19, 0.006), (0, -0.01, 0.008), col, mats["astra_blue"], bevel=0.002, parent=cb)
            create_box("Astra_ClipTop", (0.07, 0.025, 0.022), (0, 0.095, 0.008), col, mats["brass"], bevel=0.003, parent=cb)

    return root


def build_bartender(mats):
    col = get_or_create_collection("Char_BARTENDER")
    # Standing behind bar counter facing -Y (toward the three agents!)
    root = create_empty("Rig_Bartender_Root", (0.55, 2.24, 0.0), col, rot=(0, 0, math.pi))

    # Lower pedestal / apron column behind bar
    create_cylinder("Bartender_Lower", 0.20, 0.95, (0, 0, 0.48), col, mats["dark_metal"], parent=root)

    torso = create_empty("Rig_Bartender_Torso", (0, 0, 0.96), col, parent=root)
    # Broad retro weathered chrome shoulders & barrel chest
    create_cone("Bartender_Chest", 0.19, 0.25, 0.52, (0, 0, 0.26), col, mats["chrome_aged"], parent=torso)
    create_box("Bartender_ApronPlate", (0.28, 0.04, 0.38), (0, 0.21, 0.18), col, mats["dark_metal"], bevel=0.01, parent=torso)
    # Dapper crimson bow-tie!
    create_cone("Bartender_BowL", 0.04, 0.008, 0.06, (-0.032, 0.235, 0.46), col, mats["bartender_red_tie"], rot=(0, math.pi / 2, 0), parent=torso)
    create_cone("Bartender_BowR", 0.04, 0.008, 0.06, (0.032, 0.235, 0.46), col, mats["bartender_red_tie"], rot=(0, -math.pi / 2, 0), parent=torso)
    create_sphere("Bartender_BowC", 0.018, (0, 0.24, 0.46), col, mats["bartender_red_tie"], parent=torso)

    # Head: old cylindrical chrome dome with ONE flickering red eye + one dark shuttered socket
    head = create_empty("Rig_Bartender_Head", (0, 0, 0.55), col, parent=torso)
    create_cylinder("Bartender_Neck", 0.075, 0.10, (0, 0, 0.03), col, mats["dark_metal"], parent=head)
    create_cylinder("Bartender_Skull", 0.145, 0.24, (0, 0, 0.19), col, mats["chrome_aged"], parent=head)
    create_sphere("Bartender_Dome", 0.145, (0, 0, 0.31), col, mats["chrome_aged"], scale=(1.0, 1.0, 0.55), parent=head)
    # Rivet band
    create_torus("Bartender_Band", 0.148, 0.010, (0, 0, 0.27), col, mats["brass"], parent=head)

    # Right socket (viewer's left): glowing flickering red lens eye!
    create_cylinder("Bartender_EyeBezelR", 0.044, 0.04, (0.055, 0.135, 0.21), col, mats["brass"], rot=(math.pi / 2, 0, 0), parent=head)
    create_sphere("Bartender_EyeRed", 0.032, (0.055, 0.155, 0.21), col, mats["bartender_eye_red"], scale=(1.0, 0.55, 1.0), parent=head)
    # Left socket: dead dark shuttered optic!
    create_cylinder("Bartender_EyeBezelL", 0.044, 0.04, (-0.055, 0.135, 0.21), col, mats["dark_metal"], rot=(math.pi / 2, 0, 0), parent=head)
    create_sphere("Bartender_EyeDead", 0.030, (-0.055, 0.150, 0.21), col, mats["visor_dark"], scale=(1.0, 0.4, 1.0), parent=head)
    # Vintage mouth speaker grille
    create_box("Bartender_Mouth", (0.11, 0.025, 0.036), (0, 0.142, 0.11), col, mats["bartender_mouth"], bevel=0.005, parent=head)

    # Articulated Arms holding Glass (Left) and Polishing Rag (Right)!
    sh_l = create_empty("Rig_Bartender_ArmL", (-0.28, 0.06, 0.44), col, parent=torso, rot=(math.radians(32), 0, math.radians(-18)))
    create_sphere("Bart_ShL", 0.065, (0, 0, 0), col, mats["dark_metal"], parent=sh_l)
    create_cylinder("Bart_UpL", 0.044, 0.28, (0, 0, -0.14), col, mats["chrome_aged"], parent=sh_l)
    el_l = create_empty("Rig_Bartender_ForearmL", (0, 0, -0.28), col, parent=sh_l, rot=(math.radians(78), 0, math.radians(22)))
    create_cylinder("Bart_FoL", 0.038, 0.26, (0, 0, -0.13), col, mats["chrome_aged"], parent=el_l)
    hand_l = create_sphere("Bart_HandL", 0.048, (0, 0, -0.27), col, mats["dark_metal"], parent=el_l)
    # The glass he polishes forever!
    glass_root = create_empty("Bartender_Glass_Root", (0.04, 0.06, -0.02), col, parent=hand_l, rot=(math.radians(-105), 0, 0))
    create_cylinder("Bartender_Glass", 0.044, 0.125, (0, 0, 0.062), col, mats["clear_glass"], parent=glass_root)

    sh_r = create_empty("Rig_Bartender_ArmR", (0.28, 0.06, 0.44), col, parent=torso, rot=(math.radians(36), 0, math.radians(22)))
    create_sphere("Bart_ShR", 0.065, (0, 0, 0), col, mats["dark_metal"], parent=sh_r)
    create_cylinder("Bart_UpR", 0.044, 0.28, (0, 0, -0.14), col, mats["chrome_aged"], parent=sh_r)
    el_r = create_empty("Rig_Bartender_ForearmR", (0, 0, -0.28), col, parent=sh_r, rot=(math.radians(82), 0, math.radians(-26)))
    create_cylinder("Bart_FoR", 0.038, 0.26, (0, 0, -0.13), col, mats["chrome_aged"], parent=el_r)
    hand_r = create_sphere("Bart_HandR", 0.048, (0, 0, -0.27), col, mats["dark_metal"], parent=el_r)
    # White polishing cloth!
    create_box("Bartender_Rag", (0.14, 0.14, 0.03), (-0.02, 0.04, -0.02), col, mats["cloth_white"], bevel=0.012, parent=hand_r)

    return root


# ---------------------------------------------------------------------------
# Lighting, Atmosphere, Cameras & Render Setup
# ---------------------------------------------------------------------------
def build_lighting():
    col = get_or_create_collection("Lighting")

    # Deep dark midnight world
    world = bpy.data.worlds.new("Bar5_World")
    bpy.context.scene.world = world
    world.use_nodes = True
    nt = world.node_tree
    bg = nt.nodes.get("Background")
    if bg:
        bg.inputs["Color"].default_value = (0.008, 0.013, 0.026, 1.0)
        bg.inputs["Strength"].default_value = 0.55

    # Bounded subtle volumetric haze box inside the bar room
    vol_mat = bpy.data.materials.new("Bar_Haze_Volume")
    vol_mat.use_nodes = True
    vnt = vol_mat.node_tree
    vnt.nodes.clear()
    vout = vnt.nodes.new("ShaderNodeOutputMaterial")
    pvol = vnt.nodes.new("ShaderNodeVolumePrincipled")
    pvol.inputs["Color"].default_value = (0.68, 0.78, 0.92, 1.0)
    pvol.inputs["Density"].default_value = 0.009
    pvol.inputs["Anisotropy"].default_value = 0.55
    vnt.links.new(pvol.outputs["Volume"], vout.inputs["Volume"])
    haze = create_box("Room_Haze", (8.8, 7.2, 3.6), (0, -0.1, 1.85), col, vol_mat, bevel=0.0)
    haze.display_type = 'WIRE'

    def add_light(name, ltype, loc, rot, energy, color, size=0.5, spot_deg=65, blend=0.45, spec_fac=1.0):
        ld = bpy.data.lights.new(name, type=ltype)
        ld.energy = energy
        ld.color = color
        if hasattr(ld, "specular_factor"):
            ld.specular_factor = spec_fac
        if ltype == 'AREA':
            ld.size = size
        elif ltype == 'SPOT':
            ld.spot_size = math.radians(spot_deg)
            ld.spot_blend = blend
            ld.shadow_soft_size = size
        elif ltype == 'POINT':
            ld.shadow_soft_size = size
        lo = bpy.data.objects.new(name, ld)
        lo.location = loc
        lo.rotation_euler = rot
        link_obj(lo, col)
        return lo

    # 3 Warm Tungsten Pendant Spots over the bar counter
    for idx, lx in enumerate([-1.35, 0.0, 1.35]):
        add_light(
            f"Light_Pendant_{idx}", 'SPOT', (lx, 1.45, 2.38), (0, 0, 0),
            energy=160.0, color=(1.0, 0.68, 0.34), size=0.14, spot_deg=78, blend=0.55, spec_fac=0.8
        )

    # Cool Cyan-Blue Streetlight / Rain-Window Key-Rim raking from left window
    add_light(
        "Light_Window_Cool", 'AREA', (-4.15, 0.25, 2.25), (0, math.radians(-82), math.radians(-8)),
        energy=185.0, color=(0.28, 0.68, 1.0), size=2.4, spec_fac=0.18
    )

    # Soft Magenta/Cyan Neon Sign Fill bouncing off bar & characters (low spec so no flat rectangle reflection!)
    add_light(
        "Light_NeonSign_Bounce", 'AREA', (0.0, 2.85, 2.95), (math.radians(65), 0, 0),
        energy=75.0, color=(1.0, 0.26, 0.72), size=1.8, spec_fac=0.05
    )

    # Warm Back-Bar Bottle Shelf Glow (gives gorgeous silhouette separation behind Bartender & trio)
    add_light(
        "Light_Shelf_L", 'POINT', (-2.12, 3.05, 1.85), (0, 0, 0),
        energy=65.0, color=(1.0, 0.62, 0.22), size=0.35, spec_fac=0.45
    )
    add_light(
        "Light_Shelf_R", 'POINT', (2.12, 3.05, 1.85), (0, 0, 0),
        energy=65.0, color=(1.0, 0.62, 0.22), size=0.35, spec_fac=0.45
    )

    # Warm Sconce Light on Right Chalkboard
    add_light(
        "Light_Chalkboard", 'SPOT', (3.15, 0.75, 2.75), (0, math.radians(-52), 0),
        energy=130.0, color=(1.0, 0.86, 0.68), size=0.25, spot_deg=76, blend=0.55, spec_fac=0.15
    )

    # Soft Front Fill from Bar Counter Reflection (keeps character faces readable even in low-key noir)
    add_light(
        "Light_BarFront_Fill", 'AREA', (0.0, -0.95, 1.85), (math.radians(72), 0, 0),
        energy=62.0, color=(0.55, 0.68, 0.92), size=2.6, spec_fac=0.06
    )

    # Dedicated Soft Spotlight on the Napkin area
    add_light(
        "Light_Napkin_Spot", 'SPOT', (0.0, 1.25, 2.20), (0, 0, 0),
        energy=60.0, color=(1.0, 0.88, 0.70), size=0.12, spot_deg=44, blend=0.6, spec_fac=0.3
    )


def look_at(obj, target_vec):
    direction = Vector(target_vec) - obj.location
    rot_quat = direction.to_track_quat('-Z', 'Y')
    obj.rotation_euler = rot_quat.to_euler()


def build_cameras():
    col = get_or_create_collection("Cameras")

    def add_cam(name, loc, target, lens=35.0, fstop=2.8, use_dof=False):
        cd = bpy.data.cameras.new(name)
        cd.lens = lens
        cd.clip_start = 0.05
        cd.clip_end = 100.0
        if use_dof:
            cd.dof.use_dof = True
            cd.dof.focus_distance = (Vector(target) - Vector(loc)).length
            cd.dof.aperture_fstop = fstop
        co = bpy.data.objects.new(name, cd)
        co.location = loc
        look_at(co, target)
        link_obj(co, col)
        return co

    # Main active hero camera we can animate OR switch between named reference cameras!
    cam_main = add_cam("CAM_MAIN", (-2.65, -2.35, 1.72), (0.0, 1.45, 1.55), lens=32.0, fstop=2.8, use_dof=True)
    # Reference cameras for every key angle in the beat sheet:
    add_cam("CAM_COLD_WINDOW", (-2.15, -1.35, 1.92), (-4.4, 0.25, 2.28), lens=32.0, fstop=2.8, use_dof=True)
    add_cam("CAM_WIDE", (-2.35, -2.55, 1.78), (0.10, 1.55, 1.52), lens=26.0, fstop=4.0, use_dof=False)
    add_cam("CAM_THREE_FRONT", (0.0, 2.02, 1.50), (0.0, 0.52, 1.38), lens=21.5, fstop=3.2, use_dof=True)
    add_cam("CAM_THREE_BACK", (0.0, -1.85, 1.68), (0.0, 1.85, 1.58), lens=30.0, fstop=3.5, use_dof=False)
    add_cam("CAM_NEON_CU", (-0.60, 1.75, 1.58), (-1.15, 0.52, 1.52), lens=48.0, fstop=2.4, use_dof=True)
    add_cam("CAM_FABLE_CU", (0.48, 1.72, 1.50), (0.0, 0.52, 1.44), lens=48.0, fstop=2.4, use_dof=True)
    add_cam("CAM_ASTRA_CU", (0.58, 1.72, 1.52), (1.15, 0.52, 1.46), lens=48.0, fstop=2.4, use_dof=True)
    add_cam("CAM_BARTENDER_CU", (-0.25, 0.72, 1.54), (0.55, 2.24, 1.60), lens=46.0, fstop=2.6, use_dof=True)
    add_cam("CAM_JUKEBOX", (-1.55, 0.05, 1.36), (-3.28, 2.22, 1.12), lens=34.0, fstop=3.2, use_dof=True)
    add_cam("CAM_NAPKIN", (-0.08, 0.85, 1.62), (0.0, 1.30, 1.075), lens=48.0, fstop=3.2, use_dof=True)
    add_cam("CAM_CHALKBOARD", (1.85, 0.75, 1.96), (4.36, 0.75, 1.98), lens=36.0, fstop=4.0, use_dof=False)
    add_cam("CAM_EDITDESK", (1.65, 0.15, 1.36), (3.28, 2.22, 1.12), lens=36.0, fstop=3.2, use_dof=True)
    add_cam("CAM_SCREEN_FOCUS", (0.0, -0.35, 1.72), (0.0, 3.40, 1.96), lens=34.0, fstop=4.0, use_dof=False)
    add_cam("CAM_SIGN_FINALE", (0.0, -1.95, 1.85), (0.0, 3.30, 2.30), lens=28.0, fstop=3.5, use_dof=False)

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

    # EEVEE Next quality (fast & gorgeous on RTX 5090!)
    scene.eevee.taa_render_samples = 24
    scene.eevee.taa_samples = 16
    scene.eevee.use_raytracing = True
    scene.eevee.use_shadows = True
    if hasattr(scene.eevee, "volumetric_samples"):
        scene.eevee.volumetric_samples = 32
    if hasattr(scene.eevee, "volumetric_tile_size"):
        scene.eevee.volumetric_tile_size = '4'

    # AgX Color Management
    scene.display_settings.display_device = 'sRGB'
    scene.view_settings.view_transform = 'AgX'
    try:
        scene.view_settings.look = 'AgX - Punchy'
    except Exception:
        try:
            scene.view_settings.look = 'AgX - Medium High Contrast'
        except Exception:
            scene.view_settings.look = 'None'
    scene.view_settings.exposure = 0.25

    # Blender 5.3 Compositor Node Group with Fog Glow Bloom for neon & glowing eyes!
    ng = bpy.data.node_groups.new("Bar5_Compositor", "CompositorNodeTree")
    ng.interface.new_socket(name="Image", in_out='OUTPUT', socket_type='NodeSocketColor')
    rl = ng.nodes.new("CompositorNodeRLayers")
    glare = ng.nodes.new("CompositorNodeGlare")
    # Blender 5.3 uses node inputs for Glare parameters (Title Case menu strings!)
    glare_defaults = {
        "Type": "Fog Glow",
        "Quality": "High",
        "Threshold": 1.1,
        "Strength": 0.36,
        "Size": 0.65,
    }
    for k, v in glare_defaults.items():
        if k in glare.inputs:
            try:
                glare.inputs[k].default_value = v
            except Exception:
                pass

    gout = ng.nodes.new("NodeGroupOutput")
    ng.links.new(rl.outputs["Image"], glare.inputs["Image"])
    ng.links.new(glare.outputs["Image"], gout.inputs["Image"])

    scene.compositing_node_group = ng


def build_all():
    clear_scene()

    # Create rich material library
    mats = {
        "floor_wood": make_wood_mat("Mat_FloorWood", (0.055, 0.032, 0.020, 1.0), (0.022, 0.012, 0.008, 1.0), roughness=0.26, coat=0.50, scale=6.0),
        "bar_walnut": make_wood_mat("Mat_BarWalnut", (0.085, 0.042, 0.020, 1.0), (0.052, 0.025, 0.012, 1.0), roughness=0.14, coat=0.85, scale=1.8, bump_strength=0.015),
        "mahogany": make_wood_mat("Mat_Mahogany", (0.075, 0.028, 0.016, 1.0), (0.032, 0.011, 0.006, 1.0), roughness=0.35, coat=0.25, scale=5.0),
        "mahogany_dark": make_pbr_mat("Mat_MahoganyDark", (0.035, 0.016, 0.010, 1.0), roughness=0.42, noise_scale=12.0, bump_strength=0.05),
        "brick_wall": make_pbr_mat("Mat_BrickWall", (0.065, 0.032, 0.028, 1.0), roughness=0.82, noise_scale=18.0, bump_strength=0.22),
        "dark_wall": make_pbr_mat("Mat_DarkWall", (0.025, 0.028, 0.036, 1.0), roughness=0.85, noise_scale=10.0, bump_strength=0.08),
        "dark_metal": make_pbr_mat("Mat_DarkMetal", (0.06, 0.065, 0.075, 1.0), metallic=0.88, roughness=0.32, noise_scale=25.0),
        "brass": make_pbr_mat("Mat_Brass", (0.78, 0.56, 0.22, 1.0), metallic=0.95, roughness=0.24, noise_scale=30.0, bump_strength=0.02),
        "chrome_aged": make_pbr_mat("Mat_ChromeAged", (0.76, 0.78, 0.82, 1.0), metallic=0.96, roughness=0.22, noise_scale=22.0, bump_strength=0.04),
        "leather": make_pbr_mat("Mat_Leather", (0.14, 0.045, 0.032, 1.0), roughness=0.45, coat=0.18, noise_scale=35.0, bump_strength=0.08),
        "cloth_white": make_pbr_mat("Mat_ClothWhite", (0.85, 0.83, 0.78, 1.0), roughness=0.88, noise_scale=40.0, bump_strength=0.12),
        "visor_dark": make_pbr_mat("Mat_VisorDark", (0.012, 0.015, 0.022, 1.0), metallic=0.15, roughness=0.06, coat=1.0, coat_rough=0.02),
        "clear_glass": make_pbr_mat("Mat_ClearGlass", (0.92, 0.96, 1.0, 1.0), roughness=0.04, transmission=0.92, ior=1.50, alpha=0.38),
        "wet_glass": make_pbr_mat("Mat_WetGlass", (0.72, 0.86, 1.0, 1.0), roughness=0.08, transmission=0.85, ior=1.48, alpha=0.25, noise_scale=22.0, bump_strength=0.16),

        # Colored bottle glasses (slightly luminous backlit feel)
        "glass_amber": make_pbr_mat("Mat_GlassAmber", (0.78, 0.34, 0.04, 1.0), roughness=0.08, coat=0.9, emission=(0.75, 0.28, 0.02), emission_strength=0.45),
        "glass_emerald": make_pbr_mat("Mat_GlassEmerald", (0.06, 0.52, 0.22, 1.0), roughness=0.08, coat=0.9, emission=(0.04, 0.45, 0.16), emission_strength=0.40),
        "glass_ruby": make_pbr_mat("Mat_GlassRuby", (0.68, 0.05, 0.12, 1.0), roughness=0.08, coat=0.9, emission=(0.65, 0.05, 0.12), emission_strength=0.42),
        "glass_cobalt": make_pbr_mat("Mat_GlassCobalt", (0.08, 0.22, 0.78, 1.0), roughness=0.08, coat=0.9, emission=(0.08, 0.22, 0.75), emission_strength=0.45),
        "glass_cyan": make_pbr_mat("Mat_GlassCyan", (0.06, 0.65, 0.75, 1.0), roughness=0.08, coat=0.9, emission=(0.05, 0.62, 0.72), emission_strength=0.48),
        "glass_gold": make_pbr_mat("Mat_GlassGold", (0.85, 0.62, 0.12, 1.0), roughness=0.08, coat=0.9, emission=(0.82, 0.55, 0.08), emission_strength=0.45),

        # Character body paints
        "neon_shell": make_pbr_mat("Mat_NeonShell", (0.86, 0.88, 0.94, 1.0), metallic=0.18, roughness=0.18, coat=0.85),
        "fable_terracotta": make_pbr_mat("Mat_FableTerracotta", (0.62, 0.24, 0.11, 1.0), metallic=0.22, roughness=0.30, coat=0.45),
        "fable_cream": make_pbr_mat("Mat_FableCream", (0.88, 0.80, 0.66, 1.0), metallic=0.05, roughness=0.32, coat=0.35),
        "astra_white": make_pbr_mat("Mat_AstraWhite", (0.88, 0.92, 0.98, 1.0), metallic=0.15, roughness=0.16, coat=0.75),
        "astra_slate": make_pbr_mat("Mat_AstraSlate", (0.14, 0.18, 0.26, 1.0), metallic=0.72, roughness=0.26),
        "bartender_red_tie": make_pbr_mat("Mat_BartTie", (0.42, 0.04, 0.06, 1.0), roughness=0.65),

        # Dedicated animatable emissive materials!
        "neon_magenta": make_emissive_mat("Mat_NeonMagenta", (1.0, 0.12, 0.58), strength=14.0),
        "neon_cyan": make_emissive_mat("Mat_NeonCyan", (0.04, 0.92, 1.0), strength=14.0),
        "neon_amber": make_emissive_mat("Mat_NeonAmber", (1.0, 0.56, 0.12), strength=9.0),
        "astra_blue": make_emissive_mat("Mat_AstraBlue", (0.38, 0.78, 1.0), strength=10.0),
        "amber_strip": make_emissive_mat("Mat_AmberStrip", (1.0, 0.55, 0.15), strength=5.0),
        "edison_bulb": make_emissive_mat("Mat_EdisonBulb", (1.0, 0.68, 0.25), strength=18.0),
        "jukebox_speaker_glow": make_emissive_mat("Mat_JukeboxSpeakerGlow", (1.0, 0.64, 0.18), strength=3.5),
        "rain_streak": make_emissive_mat("Mat_RainStreak", (0.55, 0.80, 1.0), strength=2.4),
        "rain_streak_bright": make_emissive_mat("Mat_RainStreakBright", (0.65, 0.90, 1.0), strength=3.6),

        # Dedicated per-character eye & mouth emissives (so we can animate boot-up & talk sync cleanly!)
        "neon_eye": make_emissive_mat("Mat_NeonEye", (0.05, 0.96, 1.0), strength=12.0),
        "neon_mouth": make_emissive_mat("Mat_NeonMouth", (1.0, 0.20, 0.72), strength=6.0),
        "fable_eye": make_emissive_mat("Mat_FableEye", (1.0, 0.62, 0.14), strength=11.0),
        "fable_chest_glow": make_emissive_mat("Mat_FableChestGlow", (1.0, 0.56, 0.12), strength=2.2),
        "fable_mouth": make_emissive_mat("Mat_FableMouth", (1.0, 0.70, 0.22), strength=5.0),
        "astra_eye": make_emissive_mat("Mat_AstraEye", (0.55, 0.88, 1.0), strength=13.0),
        "astra_mouth": make_emissive_mat("Mat_AstraMouth", (0.55, 0.88, 1.0), strength=5.0),
        "bartender_eye_red": make_emissive_mat("Mat_BartenderEyeRed", (1.0, 0.08, 0.05), strength=14.0),
        "bartender_mouth": make_emissive_mat("Mat_BartenderMouth", (0.85, 0.22, 0.10), strength=1.5),

        # Image & Movie Textures!
        "city_backdrop": make_image_mat("Mat_CityBackdrop", os.path.join(TEX_DIR, "city_backdrop.png"), emission_strength=1.25, roughness=1.0),
        "napkin_goal": make_image_mat("Mat_NapkinGoal", os.path.join(EDIT_DIR, "goal_napkin.jpg"), emission_strength=0.06, roughness=0.82),
        "napkin_readme": make_image_mat("Mat_NapkinReadme", os.path.join(EDIT_DIR, "readme_napkin.jpg"), emission_strength=0.06, roughness=0.82),
        "chalk_empty": make_image_mat("Mat_ChalkEmpty", os.path.join(TEX_DIR, "chalk_empty.png"), emission_strength=0.18, roughness=0.86),
        "chalk_chat": make_image_mat("Mat_ChalkChat", os.path.join(TEX_DIR, "chalk_chat.png"), emission_strength=0.45, roughness=0.86),
        "chalk_work": make_image_mat("Mat_ChalkWork", os.path.join(TEX_DIR, "chalk_work.png"), emission_strength=0.48, roughness=0.86),
        "chalk_done": make_image_mat("Mat_ChalkDone", os.path.join(TEX_DIR, "chalk_done.png"), emission_strength=0.75, roughness=0.86),
        "screen_idle": make_image_mat("Mat_ScreenIdle", os.path.join(TEX_DIR, "screen_idle.png"), emission_strength=0.35, roughness=0.12, coat=0.9),
        "screen_wireframe": make_image_mat("Mat_ScreenWireframe", os.path.join(TEX_DIR, "screen_wireframe.png"), emission_strength=1.1, roughness=0.12, coat=0.9),
        "screen_stage_mp4": make_image_mat("Mat_ScreenStageMP4", os.path.join(EDIT_DIR, "stage.mp4"), emission_strength=1.35, roughness=0.12, is_movie=True, frame_duration=240, use_cyclic=True, coat=0.9),
        "screen_render_ui": make_image_mat("Mat_ScreenRenderUI", os.path.join(TEX_DIR, "screen_render_ui.png"), emission_strength=1.15, roughness=0.12, coat=0.9),
        "screen_playback": make_image_mat("Mat_ScreenPlayback", os.path.join(TEX_DIR, "screen_idle.png"), emission_strength=1.45, roughness=0.10, coat=0.9),
        "voicebank_mp4": make_image_mat("Mat_VoicebankMP4", os.path.join(EDIT_DIR, "voicebank.mp4"), emission_strength=1.5, roughness=0.15, is_movie=True, frame_duration=144, use_cyclic=True, coat=0.8),
        "timeline_mp4": make_image_mat("Mat_TimelineMP4", os.path.join(EDIT_DIR, "timeline.mp4"), emission_strength=1.5, roughness=0.15, is_movie=True, frame_duration=144, use_cyclic=True, coat=0.8),
    }

    build_environment(mats)
    build_neon(mats)
    build_fable(mats)
    build_astra(mats)
    build_bartender(mats)
    build_lighting()
    build_cameras()
    setup_render_and_compositor()

    # Save master blend file!
    os.makedirs(os.path.dirname(BLEND_OUT), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=BLEND_OUT)
    return {"saved": BLEND_OUT, "objects": len(bpy.data.objects), "materials": len(bpy.data.materials)}


if __name__ == "__main__":
    info = build_all()
    print("BUILD COMPLETE:", info)
