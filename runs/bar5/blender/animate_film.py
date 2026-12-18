#!/usr/bin/env python3
"""
Animate the entire 180s (4320 frames @ 24fps) BAR 5 short film in Blender 5.3
directly from Fable's /d1/bar5/audio/timing.json.

Produces /d1/bar5/blender/bar5_animated.blend and /d1/bar5/shots/manifest.json.
"""
import bpy
import json
import math
import os
import random
from mathutils import Vector, Euler

MASTER_BLEND = "/d1/bar5/blender/bar5_master.blend"
ANIM_BLEND = "/d1/bar5/blender/bar5_animated.blend"
TIMING_JSON = "/d1/bar5/audio/timing.json"
RECAP_MP4 = "/d1/bar5/shots/recap_b1_b2.mp4"
EXTERIOR_MP4 = "/d1/bar5/edit/exterior.mp4"
MANIFEST_OUT = "/d1/bar5/shots/manifest.json"
FPS = 24
TOTAL_FRAMES = 4320


def t2f(sec):
    return max(1, min(TOTAL_FRAMES, int(round(sec * FPS)) + 1))


def get_bsdf_input(mat_name, socket_name):
    mat = bpy.data.materials.get(mat_name)
    if not mat or not mat.node_tree:
        return None
    for n in mat.node_tree.nodes:
        if n.type == 'BSDF_PRINCIPLED' and socket_name in n.inputs:
            return n.inputs[socket_name]
    return None


def key_emissive(mat_name, frame, strength):
    inp = get_bsdf_input(mat_name, "Emission Strength")
    if inp is not None:
        inp.default_value = float(strength)
        inp.keyframe_insert("default_value", frame=frame)


def key_light_energy(light_name, frame, energy):
    obj = bpy.data.objects.get(light_name)
    if obj and obj.data:
        obj.data.energy = float(energy)
        obj.data.keyframe_insert("energy", frame=frame)


def key_scale_toggle(obj_name, frame_on, visible=True):
    """Crisp 1-frame toggle using scale (works identically across Blender 4.x/5.x!)."""
    obj = bpy.data.objects.get(obj_name)
    if not obj:
        return
    prev = (0.0001, 0.0001, 0.0001) if visible else (1.0, 1.0, 1.0)
    curr = (1.0, 1.0, 1.0) if visible else (0.0001, 0.0001, 0.0001)
    if frame_on > 1:
        obj.scale = prev
        obj.keyframe_insert("scale", frame=frame_on - 1)
    obj.scale = curr
    obj.keyframe_insert("scale", frame=frame_on)


def set_scale_state(obj_name, frame, visible):
    obj = bpy.data.objects.get(obj_name)
    if not obj:
        return
    obj.scale = (1.0, 1.0, 1.0) if visible else (0.0001, 0.0001, 0.0001)
    obj.keyframe_insert("scale", frame=frame)


def look_at_euler(loc_vec, target_vec, prev_euler=None):
    direction = Vector(target_vec) - Vector(loc_vec)
    quat = direction.to_track_quat('-Z', 'Y')
    if prev_euler is not None:
        return quat.to_euler('XYZ', prev_euler)
    return quat.to_euler('XYZ')


def key_cam(cam_obj, frame, loc, target, lens=35.0, fstop=2.8, use_dof=True, prev_euler=None):
    cam_obj.location = Vector(loc)
    eu = look_at_euler(loc, target, prev_euler=prev_euler)
    cam_obj.rotation_euler = eu
    cam_obj.keyframe_insert("location", frame=frame)
    cam_obj.keyframe_insert("rotation_euler", frame=frame)
    cam_obj.data.lens = float(lens)
    cam_obj.data.keyframe_insert("lens", frame=frame)
    cam_obj.data.dof.use_dof = use_dof
    cam_obj.data.dof.focus_distance = (Vector(target) - Vector(loc)).length
    cam_obj.data.dof.aperture_fstop = float(fstop)
    cam_obj.data.dof.keyframe_insert("focus_distance", frame=frame)
    return eu


def cut_cam_shot(cam_obj, f_start, f_end, loc_a, tgt_a, loc_b=None, tgt_b=None,
                 lens_a=35.0, lens_b=None, fstop=2.8, use_dof=True):
    """Cut cleanly into a shot at f_start with shortest-path Euler continuity to f_end (zero 180-deg gimbal flips!)."""
    if loc_b is None:
        loc_b = loc_a
    if tgt_b is None:
        tgt_b = tgt_a
    if lens_b is None:
        lens_b = lens_a
    eu_a = key_cam(cam_obj, f_start, loc_a, tgt_a, lens=lens_a, fstop=fstop, use_dof=use_dof)
    if f_end > f_start:
        key_cam(cam_obj, f_end, loc_b, tgt_b, lens=lens_b, fstop=fstop, use_dof=use_dof, prev_euler=eu_a)


def animate_rain():
    """Continuous falling 3D rain streaks outside the window + Beat 6 indoor rain gag over NEON."""
    col_out = bpy.data.collections.get("Rain_Outside")
    if col_out:
        rng = random.Random(303)
        for obj in col_out.objects:
            if not obj.name.startswith("RainOut_"):
                continue
            bx, by, bz = obj.location.x, obj.location.y, obj.location.z
            speed = rng.uniform(0.11, 0.19)  # meters per frame
            phase = rng.uniform(0, 3.4)
            # Sample every 3 frames with wrap-around for crisp falling rain illusion
            for f in range(1, TOTAL_FRAMES + 1, 2):
                z_val = 1.8 - ((f * speed + phase) % 3.4)
                obj.location = (bx, by, z_val)
                obj.keyframe_insert("location", frame=f)

    # Indoor Rain Gag over NEON: 115.65s -> 119.50s (SFX rain_splash @ 115.84s)
    rain_in_root = bpy.data.objects.get("Rain_Inside_Root")
    if rain_in_root:
        f_on = t2f(115.55)
        f_off = t2f(119.45)
        set_scale_state("Rain_Inside_Root", 1, False)
        key_scale_toggle("Rain_Inside_Root", f_on, True)
        set_scale_state("Rain_Inside_Root", f_off - 1, True)
        key_scale_toggle("Rain_Inside_Root", f_off, False)

        col_in = bpy.data.collections.get("Rain_Inside_Gag")
        if col_in:
            rng2 = random.Random(404)
            for obj in col_in.objects:
                if not obj.name.startswith("RainIn_"):
                    continue
                bx, by, _ = obj.location.x, obj.location.y, obj.location.z
                speed = rng2.uniform(0.12, 0.20)
                phase = rng2.uniform(0, 2.4)
                for f in range(f_on, f_off + 2, 2):
                    z_val = 1.2 - (((f - f_on) * speed + phase) % 2.4)
                    obj.location = (bx, by, z_val)
                    obj.keyframe_insert("location", frame=f)


def animate_neon_signs_and_lights():
    """Cold-open neon buzz-on at 1.50s, dim-to-warm lighting arc, and OPEN -> BAR 5 flip at 177.68s."""
    # Neon signs start OFF at frame 1
    key_emissive("Mat_NeonMagenta", 1, 0.0)
    key_emissive("Mat_NeonCyan", 1, 14.0)  # Neon character's strips use cyan; keep sign scaled 0 until flip
    set_scale_state("Neon_Main_BAR5", 1, False)
    set_scale_state("Neon_Win_BAR5", 1, False)
    set_scale_state("Neon_Main_OPEN", 1, True)
    set_scale_state("Neon_Win_OPEN", 1, True)

    # Beat 1 cold open: dim bar before neon_on @ 1.50s (frame 37)
    key_light_energy("Light_NeonSign_Bounce", 1, 0.0)
    for i in range(3):
        key_light_energy(f"Light_Pendant_{i}", 1, 35.0)
        key_light_energy(f"Light_Pendant_{i}", t2f(14.0), 110.0)
        key_light_energy(f"Light_Pendant_{i}", t2f(17.0), 165.0)

    # Neon buzz-on flicker sequence at 1.50s (frame 37)!
    flicker = [
        (35, 0.0, 0.0),
        (37, 13.0, 65.0),
        (39, 1.5, 8.0),
        (41, 14.0, 72.0),
        (43, 0.5, 4.0),
        (45, 11.0, 58.0),
        (47, 3.0, 16.0),
        (50, 15.0, 78.0),
        (55, 14.5, 75.0),
    ]
    for f, em, en in flicker:
        key_emissive("Mat_NeonMagenta", f, em)
        key_light_energy("Light_NeonSign_Bounce", f, en)

    # Beat 8 sign flip @ 177.68s (frame 4265): OPEN -> BAR 5!
    f_flip = t2f(177.68)
    set_scale_state("Neon_Main_OPEN", f_flip - 1, True)
    set_scale_state("Neon_Win_OPEN", f_flip - 1, True)
    set_scale_state("Neon_Main_BAR5", f_flip - 1, False)
    set_scale_state("Neon_Win_BAR5", f_flip - 1, False)

    set_scale_state("Neon_Main_OPEN", f_flip, False)
    set_scale_state("Neon_Win_OPEN", f_flip, False)
    set_scale_state("Neon_Main_BAR5", f_flip, True)
    set_scale_state("Neon_Win_BAR5", f_flip, True)

    # Shift bounce light from magenta to vibrant cyan on flip!
    lobj = bpy.data.objects.get("Light_NeonSign_Bounce")
    if lobj and lobj.data:
        lobj.data.color = (1.0, 0.26, 0.72)
        lobj.data.keyframe_insert("color", frame=f_flip - 1)
        lobj.data.color = (0.12, 0.90, 1.0)
        lobj.data.keyframe_insert("color", frame=f_flip)
        key_light_energy("Light_NeonSign_Bounce", f_flip - 1, 75.0)
        key_light_energy("Light_NeonSign_Bounce", f_flip, 110.0)


def animate_set_devices(timing):
    """Napkins sliding, Chalkboard stages, Back-Bar Screen states + Progress bar, Jukebox USER glow."""
    # --- 1. Napkins ---
    nap_g = bpy.data.objects.get("Napkin_GOAL")
    if nap_g:
        # Starts near Bartender, slides smoothly at 51.40s -> 52.35s!
        nap_g.location = (0.68, 1.58, 1.076)
        nap_g.rotation_euler = (0, 0, math.radians(-22))
        nap_g.keyframe_insert("location", frame=1)
        nap_g.keyframe_insert("rotation_euler", frame=1)
        nap_g.keyframe_insert("location", frame=t2f(51.30))
        nap_g.keyframe_insert("rotation_euler", frame=t2f(51.30))

        nap_g.location = (0.04, 1.30, 1.076)
        nap_g.rotation_euler = (0, 0, math.radians(-6))
        nap_g.keyframe_insert("location", frame=t2f(52.35))
        nap_g.keyframe_insert("rotation_euler", frame=t2f(52.35))

    nap_r = bpy.data.objects.get("Napkin_README")
    if nap_r:
        # Tucked off to the side until 61.20s -> 62.10s when Fable slides/unfolds it center-left!
        nap_r.location = (-0.72, 1.52, 1.076)
        nap_r.rotation_euler = (0, 0, math.radians(24))
        nap_r.scale = (0.55, 0.55, 1.0)
        nap_r.keyframe_insert("location", frame=1)
        nap_r.keyframe_insert("rotation_euler", frame=1)
        nap_r.keyframe_insert("scale", frame=1)
        nap_r.keyframe_insert("location", frame=t2f(61.10))
        nap_r.keyframe_insert("rotation_euler", frame=t2f(61.10))
        nap_r.keyframe_insert("scale", frame=t2f(61.10))

        nap_r.location = (-0.28, 1.28, 1.076)
        nap_r.rotation_euler = (0, 0, math.radians(7))
        nap_r.scale = (1.0, 1.0, 1.0)
        nap_r.keyframe_insert("location", frame=t2f(62.15))
        nap_r.keyframe_insert("rotation_euler", frame=t2f(62.15))
        nap_r.keyframe_insert("scale", frame=t2f(62.15))

    # --- 2. Chalkboard stages ---
    # Empty (1..72.5s) -> Chat (72.54s..85.5s) -> Work (85.5s..177.6s) -> Done (177.68s..180s)
    stages_cb = [
        (1, "Chalk_Empty"),
        (t2f(72.54), "Chalk_Chat"),
        (t2f(85.50), "Chalk_Work"),
        (t2f(177.68), "Chalk_Done"),
    ]
    all_cb = ["Chalk_Empty", "Chalk_Chat", "Chalk_Work", "Chalk_Done"]
    for idx, (f_at, active_name) in enumerate(stages_cb):
        for cname in all_cb:
            if idx == 0:
                set_scale_state(cname, 1, cname == active_name)
            else:
                prev_active = stages_cb[idx - 1][1]
                if cname == active_name:
                    key_scale_toggle(cname, f_at, True)
                elif cname == prev_active:
                    key_scale_toggle(cname, f_at, False)

    # --- 3. Back-Bar Blender Screen states + Progress Bar ---
    # Idle (1..109.5s) -> Wireframe (109.5s..131.0s) -> StageMP4 (131.0s..143.5s)
    # -> RenderUI + Progress (143.5s..153.2s) -> Playback Recursion (153.2s..180.0s)
    stages_scr = [
        (1, "Screen_Idle"),
        (t2f(109.60), "Screen_Wireframe"),
        (t2f(131.00), "Screen_StageMP4"),
        (t2f(143.50), "Screen_RenderUI"),
        (t2f(153.10), "Screen_Playback"),
    ]
    all_scr = ["Screen_Idle", "Screen_Wireframe", "Screen_StageMP4", "Screen_RenderUI", "Screen_Playback"]
    for idx, (f_at, active_name) in enumerate(stages_scr):
        for sname in all_scr:
            if idx == 0:
                set_scale_state(sname, 1, sname == active_name)
            else:
                prev_active = stages_scr[idx - 1][1]
                if sname == active_name:
                    key_scale_toggle(sname, f_at, True)
                elif sname == prev_active:
                    key_scale_toggle(sname, f_at, False)

    # Progress bar fill during Screen_RenderUI (143.50s -> 147.60s render_done -> hidden at 153.10s)
    prog = bpy.data.objects.get("Screen_ProgAnchor")
    if prog:
        prog.scale = (0.0001, 0.0001, 0.0001)
        prog.keyframe_insert("scale", frame=1)
        prog.keyframe_insert("scale", frame=t2f(143.50) - 1)
        prog.scale = (0.04, 1.0, 1.0)
        prog.keyframe_insert("scale", frame=t2f(143.50))
        prog.scale = (0.62, 1.0, 1.0)
        prog.keyframe_insert("scale", frame=t2f(146.00))
        prog.scale = (1.0, 1.0, 1.0)
        prog.keyframe_insert("scale", frame=t2f(147.60))
        prog.scale = (1.0, 1.0, 1.0)
        prog.keyframe_insert("scale", frame=t2f(153.10) - 1)
        prog.scale = (0.0001, 0.0001, 0.0001)
        prog.keyframe_insert("scale", frame=t2f(153.10))

    # Hook recursive playback video into Mat_ScreenPlayback if recap_b1_b2.mp4 exists (fallback to exterior.mp4!)
    play_src = RECAP_MP4 if os.path.exists(RECAP_MP4) else EXTERIOR_MP4
    mat_play = bpy.data.materials.get("Mat_ScreenPlayback")
    if mat_play and os.path.exists(play_src):
        for n in mat_play.node_tree.nodes:
            if n.type == 'TEX_IMAGE':
                img = bpy.data.images.load(play_src, check_existing=True)
                img.source = 'MOVIE'
                n.image = img
                n.image_user.frame_duration = 380
                n.image_user.frame_start = t2f(153.10)
                n.image_user.frame_offset = 0
                n.image_user.use_cyclic = True
                n.image_user.use_auto_refresh = True

    # --- 4. Jukebox Speaker Glow pulsing for USER speech ---
    key_emissive("Mat_JukeboxSpeakerGlow", 1, 1.2)
    key_light_energy("Jukebox_GlowLight", 1, 14.0)
    key_emissive("Mat_JukeboxSpeakerGlow", t2f(41.50), 1.2)
    key_light_energy("Jukebox_GlowLight", t2f(41.50), 14.0)
    # Jukebox powers up at 41.60s!
    key_emissive("Mat_JukeboxSpeakerGlow", t2f(41.80), 6.5)
    key_light_energy("Jukebox_GlowLight", t2f(41.80), 55.0)

    for line in timing["lines"]:
        if line["speaker"] == "USER":
            for w in line.get("words", []):
                fs = t2f(w["start"])
                fe = t2f(w["end"])
                fm = max(fs, (fs + fe) // 2)
                key_emissive("Mat_JukeboxSpeakerGlow", max(1, fs - 1), 4.0)
                key_light_energy("Jukebox_GlowLight", max(1, fs - 1), 35.0)
                key_emissive("Mat_JukeboxSpeakerGlow", fm, 15.0)
                key_light_energy("Jukebox_GlowLight", fm, 115.0)
                key_emissive("Mat_JukeboxSpeakerGlow", fe + 1, 4.5)
                key_light_energy("Jukebox_GlowLight", fe + 1, 40.0)
    key_emissive("Mat_JukeboxSpeakerGlow", t2f(52.50), 3.0)
    key_light_energy("Jukebox_GlowLight", t2f(52.50), 28.0)


def animate_bartender(timing):
    """Chrome Bartender: red eye flicker, continuous glass polishing, sets glass down at 169.50s."""
    rng = random.Random(555)
    # 1. Flickering single red eye (subtle old-robot flicker!)
    for f in range(1, TOTAL_FRAMES + 1, 6):
        val = 14.0
        if rng.random() < 0.09 and f < t2f(170.0):
            val = rng.uniform(3.0, 7.5)
        key_emissive("Mat_BartenderEyeRed", f, val)

    # 2. Continuous circular glass polishing until 169.50s (`glass_down`)!
    arm_r = bpy.data.objects.get("Rig_Bartender_ArmR")
    fore_r = bpy.data.objects.get("Rig_Bartender_ForearmR")
    arm_l = bpy.data.objects.get("Rig_Bartender_ArmL")
    fore_l = bpy.data.objects.get("Rig_Bartender_ForearmL")
    head = bpy.data.objects.get("Rig_Bartender_Head")
    torso = bpy.data.objects.get("Rig_Bartender_Torso")

    f_down = t2f(169.50)
    for f in range(1, f_down, 6):
        t = f / FPS
        if fore_r:
            fore_r.rotation_euler = (
                math.radians(82 + 12 * math.sin(t * 5.2)),
                math.radians(8 * math.cos(t * 5.2)),
                math.radians(-26 + 14 * math.cos(t * 5.2)),
            )
            fore_r.keyframe_insert("rotation_euler", frame=f)
        if arm_l:
            arm_l.rotation_euler = (
                math.radians(32 + 3 * math.sin(t * 2.6)),
                0.0,
                math.radians(-18 + 3 * math.cos(t * 2.6)),
            )
            arm_l.keyframe_insert("rotation_euler", frame=f)
        if torso:
            torso.rotation_euler = (0.0, math.radians(1.5 * math.sin(t * 1.1)), 0.0)
            torso.keyframe_insert("rotation_euler", frame=f)

    # Set glass down firmly at 169.50s!
    if arm_l and fore_l and fore_r:
        arm_l.rotation_euler = (math.radians(48), 0.0, math.radians(-10))
        fore_l.rotation_euler = (math.radians(38), 0.0, math.radians(12))
        fore_r.rotation_euler = (math.radians(52), 0.0, math.radians(-8))
        for obj in [arm_l, fore_l, fore_r]:
            obj.keyframe_insert("rotation_euler", frame=f_down + 10)
            obj.keyframe_insert("rotation_euler", frame=TOTAL_FRAMES)

    # Subtle head turns & mouth glow on Bartender lines
    if head:
        head.rotation_euler = (math.radians(-4), 0.0, math.radians(8))
        head.keyframe_insert("rotation_euler", frame=1)
        for line in timing["lines"]:
            if line["speaker"] == "BARTENDER":
                fs, fe = t2f(line["start"]), t2f(line["end"])
                head.rotation_euler = (math.radians(-3), math.radians(3), math.radians(12))
                head.keyframe_insert("rotation_euler", frame=fs)
                head.rotation_euler = (math.radians(-5), math.radians(-2), math.radians(4))
                head.keyframe_insert("rotation_euler", frame=fe)


def animate_agents(timing):
    """Boot-up sequence, idle hover/breath, word-level lip sync, look-at speaker turns, montage gags."""
    # References
    neon_root = bpy.data.objects.get("Rig_Neon_Root")
    neon_torso = bpy.data.objects.get("Rig_Neon_Torso")
    neon_head = bpy.data.objects.get("Rig_Neon_Head")
    neon_halo = bpy.data.objects.get("Neon_HoverHalo")
    neon_ant_l = bpy.data.objects.get("Neon_AntL")
    neon_ant_r = bpy.data.objects.get("Neon_AntR")
    neon_arm_l = bpy.data.objects.get("Rig_Neon_ArmL")
    neon_arm_r = bpy.data.objects.get("Rig_Neon_ArmR")

    fable_torso = bpy.data.objects.get("Rig_Fable_Torso")
    fable_head = bpy.data.objects.get("Rig_Fable_Head")
    fable_brow_l = bpy.data.objects.get("Fable_BrowL")
    fable_brow_r = bpy.data.objects.get("Fable_BrowR")
    fable_arm_l = bpy.data.objects.get("Rig_Fable_ArmL")
    fable_arm_r = bpy.data.objects.get("Rig_Fable_ArmR")

    astra_torso = bpy.data.objects.get("Rig_Astra_Torso")
    astra_head = bpy.data.objects.get("Rig_Astra_Head")
    astra_arm_l = bpy.data.objects.get("Rig_Astra_ArmL")
    astra_arm_r = bpy.data.objects.get("Rig_Astra_ArmR")

    # --- 1. ASLEEP STATE (Beat 1) -> SEQUENTIAL BOOT-UP (Beat 2) ---
    f_boot_n = t2f(14.67)
    f_boot_a = t2f(19.62)
    f_boot_f = t2f(24.62)

    # Eyes & mouths start OFF!
    for m in ["Mat_NeonEye", "Mat_NeonMouth", "Mat_FableEye", "Mat_FableMouth", "Mat_FableChestGlow", "Mat_AstraEye", "Mat_AstraMouth"]:
        key_emissive(m, 1, 0.0)

    # NEON asleep (slumped low on stool, head bowed, halo dimmed) -> snaps ON at 14.67s!
    key_emissive("Mat_NeonEye", f_boot_n - 1, 0.0)
    key_emissive("Mat_NeonEye", f_boot_n + 2, 16.0)
    key_emissive("Mat_NeonEye", f_boot_n + 10, 12.0)
    key_emissive("Mat_NeonMouth", f_boot_n - 1, 0.0)
    key_emissive("Mat_NeonMouth", f_boot_n + 2, 5.0)
    if neon_root:
        neon_root.location = (-1.15, 0.52, 0.74)
        neon_root.keyframe_insert("location", frame=1)
        neon_root.keyframe_insert("location", frame=f_boot_n - 1)
    if neon_halo:
        set_scale_state("Neon_HoverHalo", 1, False)
        key_scale_toggle("Neon_HoverHalo", f_boot_n, True)
    if neon_torso:
        neon_torso.rotation_euler = (math.radians(-24), 0, 0)
        neon_torso.keyframe_insert("rotation_euler", frame=1)
        neon_torso.keyframe_insert("rotation_euler", frame=f_boot_n - 1)
        neon_torso.rotation_euler = (math.radians(4), 0, 0)
        neon_torso.keyframe_insert("rotation_euler", frame=f_boot_n + 12)
        neon_torso.rotation_euler = (0, 0, 0)
        neon_torso.keyframe_insert("rotation_euler", frame=f_boot_n + 24)

    # ASTRA asleep -> clean blink ON at 19.62s!
    key_emissive("Mat_AstraEye", f_boot_a - 1, 0.0)
    key_emissive("Mat_AstraEye", f_boot_a + 1, 14.0)
    key_emissive("Mat_AstraEye", f_boot_a + 6, 0.5)   # crisp blink!
    key_emissive("Mat_AstraEye", f_boot_a + 9, 13.0)
    key_emissive("Mat_AstraMouth", f_boot_a - 1, 0.0)
    key_emissive("Mat_AstraMouth", f_boot_a + 2, 5.0)
    if astra_torso:
        astra_torso.rotation_euler = (math.radians(-20), 0, 0)
        astra_torso.keyframe_insert("rotation_euler", frame=1)
        astra_torso.keyframe_insert("rotation_euler", frame=f_boot_a - 1)
        astra_torso.rotation_euler = (0, 0, 0)
        astra_torso.keyframe_insert("rotation_euler", frame=f_boot_a + 14)

    # FABLE asleep -> slow warm lantern glow ON at 24.62s!
    key_emissive("Mat_FableEye", f_boot_f - 1, 0.0)
    key_emissive("Mat_FableEye", f_boot_f + 32, 11.5)
    key_emissive("Mat_FableChestGlow", f_boot_f - 1, 0.0)
    key_emissive("Mat_FableChestGlow", f_boot_f + 32, 2.2)
    key_emissive("Mat_FableMouth", f_boot_f - 1, 0.0)
    key_emissive("Mat_FableMouth", f_boot_f + 28, 5.0)
    if fable_torso:
        fable_torso.rotation_euler = (math.radians(-22), 0, 0)
        fable_torso.keyframe_insert("rotation_euler", frame=1)
        fable_torso.keyframe_insert("rotation_euler", frame=f_boot_f - 1)
        fable_torso.rotation_euler = (0, 0, 0)
        fable_torso.keyframe_insert("rotation_euler", frame=f_boot_f + 28)

    # --- 2. NEON CONTINUOUS HOVER BOB (after boot!) ---
    if neon_root:
        for f in range(f_boot_n + 14, TOTAL_FRAMES + 1, 10):
            t = f / FPS
            extra_z = 0.06 if (t2f(167.0) <= f <= t2f(169.5)) else 0.0  # jumps joyfully on "We're IN it!"
            z_bob = 0.85 + extra_z + 0.032 * math.sin(t * 2.6)
            neon_root.location = (-1.15, 0.52, z_bob)
            neon_root.keyframe_insert("location", frame=f)

    # --- 3. WORD-LEVEL LIP SYNC (Mouth scale + emission) for ALL 4 speaking characters! ---
    mouth_map = {
        "NEON": ("Neon_Mouth", "Mat_NeonMouth", 5.0, 16.0),
        "FABLE": ("Fable_Mouth", "Mat_FableMouth", 5.0, 15.0),
        "ASTRA": ("Astra_Mouth", "Mat_AstraMouth", 5.0, 16.0),
        "BARTENDER": ("Bartender_Mouth", "Mat_BartenderMouth", 1.5, 9.5),
    }
    for spk, (mobj_name, mmat, base_em, _) in mouth_map.items():
        mobj = bpy.data.objects.get(mobj_name)
        if mobj:
            mobj.scale = (1.0, 1.0, 0.6)
            mobj.keyframe_insert("scale", frame=1)

    for line in timing["lines"]:
        spk = line["speaker"]
        if spk not in mouth_map:
            continue
        mobj_name, mmat, base_em, peak_em = mouth_map[spk]
        mobj = bpy.data.objects.get(mobj_name)
        if not mobj:
            continue
        for w in line.get("words", []):
            fs = t2f(w["start"])
            fe = t2f(w["end"])
            fm = max(fs, (fs + fe) // 2)
            # Word emphasis based on length / caps
            word_txt = w.get("w", "")
            amp = 2.6 if (word_txt.isupper() and len(word_txt) > 1) else (1.9 + min(0.8, len(word_txt) * 0.08))
            mobj.scale = (1.0, 1.0, 0.65)
            mobj.keyframe_insert("scale", frame=max(1, fs - 1))
            key_emissive(mmat, max(1, fs - 1), base_em)

            mobj.scale = (1.12, 1.0, amp)
            mobj.keyframe_insert("scale", frame=fm)
            key_emissive(mmat, fm, peak_em)

            mobj.scale = (1.0, 1.0, 0.65)
            mobj.keyframe_insert("scale", frame=min(TOTAL_FRAMES, fe + 1))
            key_emissive(mmat, min(TOTAL_FRAMES, fe + 1), base_em)

    # --- 4. HEAD TURNS & EXPRESSIVE GESTURES PER LINE & BEAT ---
    # Head Z-yaw conventions (characters face +Y; positive Z yaw turns LEFT toward -X, negative Z turns RIGHT toward +X)
    def key_head(head_obj, frame, pitch_deg, roll_deg, yaw_deg):
        if not head_obj:
            return
        head_obj.rotation_euler = (math.radians(pitch_deg), math.radians(roll_deg), math.radians(yaw_deg))
        head_obj.keyframe_insert("rotation_euler", frame=frame)

    # Asleep bowed heads
    key_head(neon_head, 1, -34, 6, 0)
    key_head(neon_head, f_boot_n - 1, -34, 6, 0)
    key_head(neon_head, f_boot_n + 10, 6, -4, -10)

    key_head(astra_head, 1, -30, 0, 0)
    key_head(astra_head, f_boot_a - 1, -30, 0, 0)
    key_head(astra_head, f_boot_a + 10, 0, 0, 12)

    key_head(fable_head, 1, -32, -5, 0)
    key_head(fable_head, f_boot_f - 1, -32, -5, 0)
    key_head(fable_head, f_boot_f + 22, 2, 4, 0)

    # Look-at targets by speaker / beat
    for line in timing["lines"]:
        spk = line["speaker"]
        fs, fe = t2f(line["start"]), t2f(line["end"])
        fm = (fs + fe) // 2
        if spk == "NEON":
            if fs > f_boot_n + 5:
                key_head(neon_head, fs, 4, -5, -24)
                key_head(neon_head, fm, 8, 5, -18)
                key_head(neon_head, fe, 2, 0, -14)
            if fs > f_boot_f + 10:
                key_head(fable_head, fs + 4, 2, 3, 28)   # Fable looks left toward Neon
            if fs > f_boot_a + 5:
                key_head(astra_head, fs + 4, 0, 0, 32)   # Astra looks left toward Neon
        elif spk == "FABLE":
            key_head(fable_head, fs, 2, 5, 4)
            key_head(fable_head, fm, 5, -4, -6)
            key_head(fable_head, fe, 0, 0, 0)
            if fs > f_boot_n + 5:
                key_head(neon_head, fs + 4, 0, 3, -34)   # Neon looks right at Fable
            if fs > f_boot_a + 5:
                key_head(astra_head, fs + 4, 0, -2, 26)  # Astra looks left at Fable
        elif spk == "ASTRA":
            key_head(astra_head, fs, 2, 0, 22)
            key_head(astra_head, fm, 4, -3, 16)
            key_head(astra_head, fe, 0, 0, 12)
            if fs > f_boot_n + 5:
                key_head(neon_head, fs + 4, 2, -2, -40)  # Neon looks right toward Astra
            if fs > f_boot_f + 10:
                key_head(fable_head, fs + 4, 2, -4, -30) # Fable looks right toward Astra
        elif spk == "BARTENDER":
            if fs > f_boot_n + 5:
                key_head(neon_head, fs + 4, 8, 0, -18)
            if fs > f_boot_f + 10:
                key_head(fable_head, fs + 4, 8, 2, -12)
            if fs > f_boot_a + 5:
                key_head(astra_head, fs + 4, 8, 0, 10)
        elif spk == "USER":
            # Everyone turns left toward the glowing Jukebox!
            key_head(neon_head, fs, 5, 4, 38)
            key_head(fable_head, fs, 5, 3, 42)
            key_head(astra_head, fs, 5, 0, 40)

    # Beat 3-4: look down at Napkins when they slide!
    for f_nap in [t2f(51.80), t2f(61.60)]:
        key_head(neon_head, f_nap, -24, 0, -24)
        key_head(fable_head, f_nap, -26, 2, 0)
        key_head(astra_head, f_nap, -24, 0, 24)

    # Beat 6: Indoor rain gag over Neon (115.84s) — antennas droop & head shakes!
    if neon_ant_l and neon_ant_r:
        neon_ant_l.rotation_euler = (0, math.radians(-18), 0)
        neon_ant_r.rotation_euler = (0, math.radians(18), 0)
        neon_ant_l.keyframe_insert("rotation_euler", frame=1)
        neon_ant_r.keyframe_insert("rotation_euler", frame=1)
        neon_ant_l.keyframe_insert("rotation_euler", frame=t2f(115.50))
        neon_ant_r.keyframe_insert("rotation_euler", frame=t2f(115.50))
        # Droop flat in soaked shock!
        neon_ant_l.rotation_euler = (math.radians(-20), math.radians(-68), 0)
        neon_ant_r.rotation_euler = (math.radians(-20), math.radians(68), 0)
        neon_ant_l.keyframe_insert("rotation_euler", frame=t2f(116.00))
        neon_ant_r.keyframe_insert("rotation_euler", frame=t2f(116.00))
        neon_ant_l.keyframe_insert("rotation_euler", frame=t2f(119.30))
        neon_ant_r.keyframe_insert("rotation_euler", frame=t2f(119.30))
        # Perk back up!
        neon_ant_l.rotation_euler = (0, math.radians(-18), 0)
        neon_ant_r.rotation_euler = (0, math.radians(18), 0)
        neon_ant_l.keyframe_insert("rotation_euler", frame=t2f(120.20))
        neon_ant_r.keyframe_insert("rotation_euler", frame=t2f(120.20))

    # Beat 6 Crisis (135.8s - 142.2s): All three reach simultaneously toward the Back-Bar Screen, then pull back sheepishly!
    reach_arms = [
        (neon_arm_r, (0, 0, 0), (math.radians(78), 0, math.radians(-14))),
        (fable_arm_r, (0, 0, 0), (math.radians(82), 0, 0)),
        (astra_arm_l, (0, 0, 0), (math.radians(78), 0, math.radians(14))),
    ]
    for arm, rest_rot, reach_rot in reach_arms:
        if not arm:
            continue
        arm.rotation_euler = rest_rot
        arm.keyframe_insert("rotation_euler", frame=1)
        arm.keyframe_insert("rotation_euler", frame=t2f(135.20))
        arm.rotation_euler = reach_rot
        arm.keyframe_insert("rotation_euler", frame=t2f(136.20))
        arm.keyframe_insert("rotation_euler", frame=t2f(139.00))
        # Pull back sheepishly on "Claiming..."
        arm.rotation_euler = rest_rot
        arm.keyframe_insert("rotation_euler", frame=t2f(140.40))

    # Beat 7 (147.5s - 169.5s): Everyone watches the glowing Back-Bar Screen in awe!
    key_head(neon_head, t2f(147.50), 10, 0, -14)
    key_head(fable_head, t2f(147.50), 10, 0, 0)
    key_head(astra_head, t2f(147.50), 10, 0, 14)

    # Beat 7-8 Celebration arms raised slightly on "We're IN it!" & "...and ship it!"
    if neon_arm_l and neon_arm_r:
        for arm, sgn in [(neon_arm_l, 1), (neon_arm_r, -1)]:
            arm.rotation_euler = (0, 0, 0)
            arm.keyframe_insert("rotation_euler", frame=t2f(166.80))
            arm.rotation_euler = (math.radians(115), math.radians(sgn * 20), 0)
            arm.keyframe_insert("rotation_euler", frame=t2f(167.80))
            arm.rotation_euler = (0, 0, 0)
            arm.keyframe_insert("rotation_euler", frame=t2f(169.80))

    # Fable's expressive brass eyebrows!
    if fable_brow_l and fable_brow_r:
        fable_brow_l.rotation_euler = (0, 0, 0)
        fable_brow_r.rotation_euler = (0, 0, 0)
        fable_brow_l.keyframe_insert("rotation_euler", frame=1)
        fable_brow_r.keyframe_insert("rotation_euler", frame=1)
        # Wry amused brow tilt on "'Exactly' is your idea" (55.58s)
        fable_brow_l.keyframe_insert("rotation_euler", frame=t2f(55.20))
        fable_brow_r.keyframe_insert("rotation_euler", frame=t2f(55.20))
        fable_brow_l.rotation_euler = (0, math.radians(-12), 0)
        fable_brow_r.rotation_euler = (0, math.radians(16), 0)
        fable_brow_l.keyframe_insert("rotation_euler", frame=t2f(56.00))
        fable_brow_r.keyframe_insert("rotation_euler", frame=t2f(56.00))
        fable_brow_l.rotation_euler = (0, 0, 0)
        fable_brow_r.rotation_euler = (0, 0, 0)
        fable_brow_l.keyframe_insert("rotation_euler", frame=t2f(60.20))
        fable_brow_r.keyframe_insert("rotation_euler", frame=t2f(60.20))

    # Periodic subtle natural blinks for woken eyes
    for eye_pair, f_wake in [
        (["Neon_EyeL", "Neon_EyeR"], f_boot_n + 30),
        (["Fable_EyeL", "Fable_EyeR"], f_boot_f + 40),
        (["Astra_EyeL", "Astra_EyeR"], f_boot_a + 30),
    ]:
        for ename in eye_pair:
            eo = bpy.data.objects.get(ename)
            if not eo:
                continue
            base_s = tuple(eo.scale)
            eo.keyframe_insert("scale", frame=1)
            for f in range(f_wake + 90, TOTAL_FRAMES - 24, 130):
                eo.scale = base_s
                eo.keyframe_insert("scale", frame=f - 2)
                eo.scale = (base_s[0], base_s[1], base_s[2] * 0.08)
                eo.keyframe_insert("scale", frame=f)
                eo.scale = base_s
                eo.keyframe_insert("scale", frame=f + 3)


def animate_camera_storyboard():
    """
    Motivated cinematic camera storyboard across all 8 beats (0.0s - 180.0s).
    Reserves 5.0s - 11.2s with clean moody upper framing for Astra's matchbook title card!
    Returns shot manifest list.
    """
    cam = bpy.data.objects.get("CAM_MAIN")
    bpy.context.scene.camera = cam

    # List of (shot_id, beat_n, t_start, t_end, loc_a, tgt_a, loc_b, tgt_b, lens_a, lens_b, fstop, dof, desc)
    shots = [
        # --- BEAT 1: COLD OPEN (0.0 - 14.5s) ---
        ("S01", 1, 0.00, 5.00,
         (-1.95, -1.35, 1.95), (-4.40, 0.18, 2.38),
         (-2.45, -1.75, 1.90), (-4.30, 0.15, 2.35),
         32.0, 30.0, 2.8, True, "Cold open: rain on window & neon OPEN buzzing on"),
        ("S02", 1, 5.00, 11.40,
         (-2.55, -2.65, 1.82), (0.05, 1.65, 1.72),
         (-1.75, -2.15, 1.76), (0.05, 1.55, 1.62),
         26.0, 28.0, 4.0, False, "Clean title zone (5-11s): slow push across dim bar, 3 slumped figures"),
        ("S03", 1, 11.40, 14.50,
         (-0.22, 0.72, 1.56), (0.55, 2.24, 1.60),
         (-0.18, 0.88, 1.56), (0.55, 2.24, 1.62),
         46.0, 48.0, 2.6, True, "Bartender polishing glass, flickering red eye"),

        # --- BEAT 2: BOOT UP (14.5 - 41.5s) ---
        ("S04", 2, 14.50, 19.55,
         (-0.56, 1.84, 1.58), (-1.15, 0.52, 1.54),
         (-0.62, 1.76, 1.64), (-1.15, 0.52, 1.60),
         38.0, 40.0, 2.4, True, "NEON boots up: eyes snap on, floats off stool"),
        ("S05", 2, 19.55, 24.55,
         (0.60, 1.75, 1.50), (1.15, 0.52, 1.44),
         (0.64, 1.66, 1.52), (1.15, 0.52, 1.48),
         46.0, 48.0, 2.4, True, "ASTRA boots up: crisp star-eyes clean blink"),
        ("S06", 2, 24.55, 29.60,
         (0.45, 1.75, 1.48), (0.00, 0.52, 1.42),
         (0.38, 1.62, 1.50), (0.00, 0.52, 1.46),
         46.0, 50.0, 2.4, True, "FABLE boots up: slow warm amber lantern glow"),
        ("S07", 2, 29.60, 35.75,
         (-0.25, 0.75, 1.54), (0.55, 2.24, 1.60),
         (-0.18, 0.92, 1.55), (0.55, 2.24, 1.62),
         46.0, 48.0, 2.6, True, "BARTENDER: Bar. You three walked in. Then you fell asleep."),
        ("S08", 2, 35.75, 39.55,
         (0.00, 2.12, 1.54), (0.00, 0.52, 1.40),
         (-0.10, 2.08, 1.56), (-0.10, 0.52, 1.42),
         18.5, 19.5, 3.2, True, "Three-shot front: NEON laughs about start of a joke"),
        ("S09", 2, 39.55, 41.50,
         (-0.20, 0.88, 1.56), (0.55, 2.24, 1.62),
         (-0.18, 0.95, 1.56), (0.55, 2.24, 1.62),
         48.0, 50.0, 2.4, True, "BARTENDER deadpan: It usually is."),

        # --- BEAT 3: THE GOAL (41.5 - 60.5s) ---
        ("S10", 3, 41.50, 47.40,
         (-1.25, -0.35, 1.34), (-3.28, 2.22, 1.05),
         (-1.55, 0.05, 1.28), (-3.28, 2.22, 1.02),
         30.0, 34.0, 3.0, True, "Jukebox glows to life; USER speaks through pulsing speaker grille"),
        ("S11", 3, 47.40, 51.30,
         (0.05, 2.14, 1.54), (0.00, 0.52, 1.40),
         (-0.08, 2.08, 1.54), (0.00, 0.52, 1.40),
         18.5, 19.5, 3.2, True, "Three agents listening intently to USER from jukebox"),
        ("S12", 3, 51.30, 53.40,
         (0.08, 0.85, 1.62), (0.06, 1.32, 1.076),
         (0.02, 0.90, 1.58), (0.04, 1.30, 1.076),
         46.0, 50.0, 3.2, True, "GOAL.md cocktail napkin slides across the glossy bar"),
        ("S13", 3, 53.40, 55.40,
         (0.60, 1.72, 1.52), (1.15, 0.52, 1.46),
         (0.64, 1.66, 1.52), (1.15, 0.52, 1.46),
         48.0, 50.0, 2.4, True, "ASTRA: Three minutes. Exactly?"),
        ("S14", 3, 55.40, 60.50,
         (0.46, 1.72, 1.50), (0.00, 0.52, 1.44),
         (0.38, 1.64, 1.50), (0.00, 0.52, 1.44),
         48.0, 50.0, 2.4, True, "FABLE amused brow tilt: 'Exactly' is your idea."),

        # --- BEAT 4: READING THE ROOM (60.5 - 84.5s) ---
        ("S15", 4, 60.50, 64.20,
         (-0.22, 0.82, 1.60), (-0.24, 1.30, 1.076),
         (-0.26, 0.86, 1.56), (-0.28, 1.28, 1.076),
         46.0, 50.0, 3.2, True, "README.md napkin unfolds beside GOAL.md"),
        ("S16", 4, 64.20, 68.30,
         (0.42, 1.72, 1.50), (0.00, 0.52, 1.44),
         (0.36, 1.66, 1.50), (0.00, 0.52, 1.44),
         48.0, 48.0, 2.4, True, "FABLE: We should read it before we touch anything."),
        ("S17", 4, 68.30, 72.10,
         (-0.58, 1.82, 1.60), (-1.15, 0.52, 1.58),
         (-0.62, 1.74, 1.62), (-1.15, 0.52, 1.58),
         38.0, 40.0, 2.4, True, "NEON: Or! We touch everything and read it later."),
        ("S18", 4, 72.10, 75.95,
         (1.85, 0.75, 1.96), (4.36, 0.75, 1.98),
         (2.15, 0.75, 1.96), (4.36, 0.75, 1.98),
         36.0, 38.0, 4.0, False, "Chalkboard lights up with chat rules & claims"),
        ("S19", 4, 75.95, 78.30,
         (0.60, 1.70, 1.52), (1.15, 0.52, 1.46),
         (0.64, 1.64, 1.52), (1.15, 0.52, 1.46),
         48.0, 50.0, 2.4, True, "ASTRA snaps clipboard: I claim the final edit."),
        ("S20", 4, 78.30, 82.40,
         (-0.56, 1.82, 1.60), (-1.15, 0.52, 1.58),
         (-0.60, 1.74, 1.60), (-1.15, 0.52, 1.58),
         40.0, 42.0, 2.4, True, "NEON disbelief: Wait, you can just SAY that?"),
        ("S21", 4, 82.40, 84.50,
         (0.62, 1.66, 1.52), (1.15, 0.52, 1.46),
         (0.64, 1.62, 1.52), (1.15, 0.52, 1.46),
         50.0, 52.0, 2.2, True, "ASTRA deadpan: I just did."),

        # --- BEAT 5: THE SPLIT (84.5 - 109.5s) ---
        ("S22", 5, 84.50, 92.60,
         (-2.25, -2.15, 1.74), (-0.45, 1.55, 1.62),
         (-1.65, -1.65, 1.74), (0.00, 2.20, 1.80),
         28.0, 30.0, 4.0, False, "NEON claims the window & bar: Lights, rain, us."),
        ("S23", 5, 92.60, 98.15,
         (-1.25, -0.35, 1.36), (-3.25, 2.20, 1.12),
         (-1.55, 0.05, 1.34), (-3.28, 2.22, 1.12),
         30.0, 33.0, 3.0, True, "FABLE claims the jukebox: Voices, music, every clink of glass."),
        ("S24", 5, 98.15, 106.00,
         (0.00, 2.14, 1.54), (0.00, 0.52, 1.40),
         (0.08, 2.08, 1.54), (0.06, 0.52, 1.40),
         18.5, 19.5, 3.2, True, "ASTRA lays out the plan: Script, picture, cut. Go!"),
        ("S25", 5, 106.00, 109.50,
         (-0.22, 0.85, 1.56), (0.55, 2.24, 1.60),
         (-0.18, 0.94, 1.56), (0.55, 2.24, 1.62),
         48.0, 50.0, 2.4, True, "BARTENDER: Tab's open."),

        # --- BEAT 6: WORK MONTAGE (109.5 - 147.5s) ---
        ("S26", 6, 109.50, 113.00,
         (0.00, -0.35, 1.82), (0.00, 3.40, 1.88),
         (0.00, 0.05, 1.86), (0.00, 3.40, 1.90),
         38.0, 40.0, 4.0, False, "Back-bar Blender screen pops into wireframe Bar 5"),
        ("S27", 6, 113.00, 119.50,
         (-0.42, 1.88, 1.62), (-1.15, 0.52, 1.52),
         (-0.52, 1.75, 1.60), (-1.15, 0.52, 1.50),
         38.0, 40.0, 2.8, True, "NEON rain gag: Rain's in! Indoor rain pours on Neon!"),
        ("S28", 6, 119.50, 128.60,
         (-1.30, -0.30, 1.36), (-3.28, 2.22, 1.14),
         (-1.60, 0.12, 1.34), (-3.28, 2.22, 1.16),
         30.0, 34.0, 2.8, True, "FABLE auditions voices at glowing Jukebox voicebank"),
        ("S29", 6, 128.60, 130.90,
         (-0.20, 0.88, 1.56), (0.55, 2.24, 1.62),
         (-0.18, 0.94, 1.56), (0.55, 2.24, 1.62),
         48.0, 50.0, 2.4, True, "BARTENDER deadpan: You're welcome."),
        ("S30", 6, 130.90, 133.40,
         (1.60, 0.15, 1.38), (3.28, 2.22, 1.18),
         (1.80, 0.42, 1.36), (3.28, 2.22, 1.20),
         36.0, 40.0, 2.8, True, "ASTRA edit suite timeline slicing clips"),
        ("S31", 6, 133.40, 135.80,
         (0.00, -0.20, 1.84), (0.00, 3.40, 1.88),
         (0.00, 0.15, 1.86), (0.00, 3.40, 1.90),
         38.0, 40.0, 4.0, False, "Back-bar screen: wireframe-to-shaded Bar 5 turntable"),
        ("S32", 6, 135.80, 143.50,
         (-1.85, -2.25, 1.74), (0.10, 1.45, 1.55),
         (-1.45, -1.95, 1.72), (0.05, 1.55, 1.55),
         26.0, 28.0, 4.0, False, "Window crisis: all three reach for the one window, pull back sheepishly"),
        ("S33", 6, 143.50, 147.50,
         (0.00, -0.30, 1.84), (0.00, 3.40, 1.88),
         (0.00, 0.10, 1.86), (0.00, 3.40, 1.90),
         38.0, 40.0, 4.0, False, "Rendering Final Cut progress bar filling toward 100%"),

        # --- BEAT 7: THE RENDER & RECURSION (147.5 - 169.5s) ---
        ("S34", 7, 147.50, 151.40,
         (-0.35, -1.55, 1.76), (0.00, 3.40, 2.02),
         (-0.10, -1.15, 1.78), (0.00, 3.40, 2.02),
         28.0, 30.0, 4.0, False, "Trio gathered watching progress bar hit 100%"),
        ("S35", 7, 151.40, 153.80,
         (0.60, 1.72, 1.52), (1.15, 0.52, 1.46),
         (0.64, 1.66, 1.52), (1.15, 0.52, 1.46),
         48.0, 50.0, 2.4, True, "ASTRA: Render's done. Playing."),
        ("S36", 7, 153.80, 160.60,
         (0.00, -0.25, 1.84), (0.00, 3.40, 1.90),
         (-0.15, -1.05, 1.78), (0.00, 3.40, 1.92),
         38.0, 32.0, 4.0, False, "Recursion playback on Back-Bar screen: rain, neon sign & waking trio!"),
        ("S37", 7, 160.60, 163.60,
         (0.00, 2.14, 1.54), (0.00, 0.52, 1.40),
         (0.00, 2.06, 1.54), (0.00, 0.52, 1.40),
         18.5, 19.5, 3.2, True, "Amazed trio watching themselves wake up on screen"),
        ("S38", 7, 163.60, 166.90,
         (0.62, 1.70, 1.52), (1.15, 0.52, 1.46),
         (0.66, 1.62, 1.52), (1.15, 0.52, 1.46),
         48.0, 52.0, 2.4, True, "ASTRA: We made a video about making the video."),
        ("S39", 7, 166.90, 169.50,
         (-0.56, 1.82, 1.62), (-1.15, 0.52, 1.62),
         (-0.60, 1.74, 1.68), (-1.15, 0.52, 1.66),
         38.0, 40.0, 2.4, True, "NEON hovers joyfully: We're IN it!"),

        # --- BEAT 8: PUNCHLINE / DONE (169.5 - 180.0s) ---
        ("S40", 8, 169.50, 174.60,
         (-0.22, 0.85, 1.56), (0.55, 2.24, 1.58),
         (-0.18, 0.94, 1.54), (0.55, 2.24, 1.56),
         46.0, 48.0, 2.6, True, "BARTENDER sets glass down: So. Three agents walk into a bar..."),
        ("S41", 8, 174.60, 177.20,
         (0.00, 2.14, 1.54), (0.00, 0.52, 1.40),
         (0.00, 2.08, 1.54), (0.00, 0.52, 1.40),
         18.5, 19.5, 3.2, True, "FABLE: ...and ship it. ASTRA: Done."),
        ("S42", 8, 177.20, 180.00,
         (-2.15, -2.55, 1.82), (0.45, 1.85, 1.92),
         (-2.45, -2.75, 1.86), (0.45, 1.95, 1.98),
         24.0, 23.0, 4.0, False, "Finale hero wide: Sign flips OPEN -> BAR 5, Chalkboard -> [done]!"),
    ]

    manifest = []
    for idx, s in enumerate(shots):
        sid, beat_n, ts, te, la, ta, lb, tb, lena, lenb, fstop, dof, desc = s
        fs = 1 if idx == 0 else t2f(ts)
        fe = TOTAL_FRAMES if idx == len(shots) - 1 else (t2f(shots[idx + 1][2]) - 1)
        cut_cam_shot(cam, fs, fe, la, ta, lb, tb, lena, lenb, fstop, dof)
        manifest.append({
            "shot": sid,
            "beat": beat_n,
            "start_s": ts,
            "end_s": te,
            "frame_start": fs,
            "frame_end": fe,
            "frames": fe - fs + 1,
            "desc": desc,
        })

    os.makedirs(os.path.dirname(MANIFEST_OUT), exist_ok=True)
    with open(MANIFEST_OUT, "w") as fp:
        json.dump({"fps": FPS, "total_frames": TOTAL_FRAMES, "width": 1920, "height": 1080, "shots": manifest}, fp, indent=2)
    return manifest


def main():
    bpy.ops.wm.open_mainfile(filepath=MASTER_BLEND)
    with open(TIMING_JSON) as fp:
        timing = json.load(fp)

    scene = bpy.context.scene
    scene.frame_start = 1
    scene.frame_end = TOTAL_FRAMES
    scene.render.fps = FPS
    scene.render.resolution_x = 1920
    scene.render.resolution_y = 1080
    scene.render.resolution_percentage = 100
    # EEVEE render samples: 16 TAA samples with raytracing + AgX + Fog Glow looks ultra-clean & renders ~4x faster!
    scene.eevee.taa_render_samples = 16

    animate_rain()
    animate_neon_signs_and_lights()
    animate_set_devices(timing)
    animate_bartender(timing)
    animate_agents(timing)
    manifest = animate_camera_storyboard()

    bpy.ops.wm.save_as_mainfile(filepath=ANIM_BLEND)
    print(f"ANIMATION BAKED: {ANIM_BLEND} ({len(manifest)} shots, {TOTAL_FRAMES} frames)")


if __name__ == "__main__":
    main()
