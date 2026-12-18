#!/usr/bin/env python3
"""
Animate the entire 3-minute (4320 frames @ 24fps, frames 0..4319) BAR 3 film
in Blender 5.3, synced frame-accurately to:
  - /d1/bar3/script/timeline.json
  - /d1/bar3/script/mouth.json
Saves to /d1/bar3/visuals/bar_animated.blend.
"""
import json
import math
import os
import bpy

BASE_BLEND = "/d1/bar3/visuals/bar_set.blend"
ANIM_BLEND = "/d1/bar3/visuals/bar_animated.blend"
TIMELINE_PATH = "/d1/bar3/script/timeline.json"
MOUTH_PATH = "/d1/bar3/script/mouth.json"
PREVIEW_DIR = "/d1/bar3/visuals/previews"


def set_key(obj, data_path, frame, value=None):
    if value is not None:
        setattr(obj, data_path, value)
    obj.keyframe_insert(data_path=data_path, frame=frame)


def set_emission(mat_name, frame, strength):
    mat = bpy.data.materials.get(mat_name)
    if not mat or not mat.use_nodes:
        return
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    if not bsdf:
        return
    inp = bsdf.inputs.get("Emission Strength")
    if inp:
        inp.default_value = strength
        inp.keyframe_insert(data_path="default_value", frame=frame)


def set_light_energy(light_name, frame, energy):
    obj = bpy.data.objects.get(light_name)
    if obj and obj.data:
        obj.data.energy = energy
        obj.data.keyframe_insert(data_path="energy", frame=frame)


def key_cam(cam, tgt, frame, cloc, tloc, lens=35.0):
    cam.location = cloc
    cam.keyframe_insert(data_path="location", frame=frame)
    tgt.location = tloc
    tgt.keyframe_insert(data_path="location", frame=frame)
    cam.data.lens = lens
    cam.data.keyframe_insert(data_path="lens", frame=frame)


def key_pose(name, frame, head_rot=None, body_rot=None, body_z=None, arm_l=None, arm_r=None, root_z_rot=None):
    """Key expressive poses on an agent's rig empties."""
    if head_rot is not None:
        o = bpy.data.objects.get(f"Char_{name}_HeadRig")
        if o:
            o.rotation_euler = head_rot
            o.keyframe_insert(data_path="rotation_euler", frame=frame)
    if body_rot is not None:
        o = bpy.data.objects.get(f"Char_{name}_BodyRig")
        if o:
            o.rotation_euler = body_rot
            o.keyframe_insert(data_path="rotation_euler", frame=frame)
    if body_z is not None:
        o = bpy.data.objects.get(f"Char_{name}_BodyRig")
        if o:
            o.location.z = body_z
            o.keyframe_insert(data_path="location", index=2, frame=frame)
    if arm_l is not None:
        o = bpy.data.objects.get(f"Char_{name}_ArmLRig")
        if o:
            o.rotation_euler = arm_l
            o.keyframe_insert(data_path="rotation_euler", frame=frame)
    if arm_r is not None:
        o = bpy.data.objects.get(f"Char_{name}_ArmRRig")
        if o:
            o.rotation_euler = arm_r
            o.keyframe_insert(data_path="rotation_euler", frame=frame)
    if root_z_rot is not None:
        o = bpy.data.objects.get(f"Char_{name}_Root")
        if o:
            o.rotation_euler.z = root_z_rot
            o.keyframe_insert(data_path="rotation_euler", index=2, frame=frame)


def key_scale(obj_name, frame, s):
    o = bpy.data.objects.get(obj_name)
    if o:
        o.scale = (s, s, s) if isinstance(s, (int, float)) else s
        o.keyframe_insert(data_path="scale", frame=frame)


def key_loc(obj_name, frame, loc):
    o = bpy.data.objects.get(obj_name)
    if o:
        o.location = loc
        o.keyframe_insert(data_path="location", frame=frame)


def key_rot(obj_name, frame, rot):
    o = bpy.data.objects.get(obj_name)
    if o:
        o.rotation_euler = rot
        o.keyframe_insert(data_path="rotation_euler", frame=frame)


def animate_mouths_and_idle(mouth_data):
    """Drive visor mouths, subtle speaking head energy, blinks, hover bob, and bartender polishing."""
    total = 4320
    # 1. Lip-sync mouths every 2 frames (24fps -> 12 keys/sec, super smooth & responsive)
    char_mouth_map = [
        ("Fable", "Fable_Mouth", "Mat_FableMouth", 331),
        ("Neon", "Neon_Mouth", "Mat_NeonMouth", 497),
        ("Astra", "Astra_Mouth", "Mat_AstraMouth", 614),
    ]
    for cname, mobj_name, mmat_name, wake_frame in char_mouth_map:
        arr = mouth_data[cname]
        mobj = bpy.data.objects.get(mobj_name)
        for f in range(0, total, 2):
            v = arr[f] if f >= wake_frame else 0.0
            if mobj:
                # Open mouth vertically + slightly wider horizontally when loud
                mobj.scale = (1.0 + 0.32 * v, 1.0, 0.35 + 2.35 * v if f >= wake_frame else 0.25)
                mobj.keyframe_insert(data_path="scale", frame=f)
            if f >= wake_frame:
                set_emission(mmat_name, f, 4.5 + 8.5 * v)

    # Bartender eyes glow gently brighter when speaking!
    bart_arr = mouth_data["Bartender"]
    for f in range(0, total, 4):
        v = bart_arr[f]
        set_emission("Mat_BartEyes", f, 7.5 + 7.5 * v)

    # User's voice pulses the glowing Phone Screen on the bar counter in Beat 3!
    user_arr = mouth_data["User"]
    for f in range(0, total, 3):
        v = user_arr[f]
        if 1386 <= f <= 1600:
            set_emission("Mat_TexPhone", f, 3.6 + 6.5 * v)
        elif f < 1386:
            if f % 48 == 0:
                set_emission("Mat_TexPhone", f, 0.8 if f < 331 else 1.8)
        else:
            if f % 48 == 0:
                set_emission("Mat_TexPhone", f, 2.2)

    # 2. Natural blinking for awake agents (every ~3.5-5s)
    blink_specs = [
        ("Fable", 360, 108),
        ("Neon", 530, 82),
        ("Astra", 650, 126),
    ]
    for cname, start_f, period in blink_specs:
        el = bpy.data.objects.get(f"{cname}_EyeL")
        er = bpy.data.objects.get(f"{cname}_EyeR")
        if not el or not er:
            continue
        el.scale = (1.0, 1.0, 1.0)
        er.scale = (1.0, 1.0, 1.0)
        el.keyframe_insert(data_path="scale", frame=0)
        er.keyframe_insert(data_path="scale", frame=0)
        f = start_f
        while f < total - 24:
            for e in (el, er):
                e.scale.z = 1.0
                e.keyframe_insert(data_path="scale", index=2, frame=f - 2)
                e.scale.z = 0.08
                e.keyframe_insert(data_path="scale", index=2, frame=f)
                e.scale.z = 1.0
                e.keyframe_insert(data_path="scale", index=2, frame=f + 3)
            f += period

    # 3. Neon's signature antigravity hover bob + spinning hover rings (after boot at frame 497!)
    neon_body = bpy.data.objects.get("Char_Neon_BodyRig")
    ring1 = bpy.data.objects.get("Neon_HoverRing1")
    ring2 = bpy.data.objects.get("Neon_HoverRing2")
    if neon_body:
        # Powered down low on stool before frame 497
        neon_body.location.z = -0.10
        neon_body.keyframe_insert(data_path="location", index=2, frame=0)
        neon_body.location.z = -0.10
        neon_body.keyframe_insert(data_path="location", index=2, frame=496)
        # Excited pop-up on boot!
        neon_body.location.z = 0.14
        neon_body.keyframe_insert(data_path="location", index=2, frame=510)
        # Smooth continuous antigravity float (extra bouncy during excited lines!)
        for f in range(524, total, 12):
            excited = (538 <= f <= 620) or (1166 <= f <= 1240) or (1935 <= f <= 1975) or (2275 <= f <= 2320) or (3770 <= f <= 3810)
            sheepish = 3280 <= f <= 3330
            amp = 0.065 if excited else (0.015 if sheepish else 0.032)
            base_z = 0.09 if excited else (-0.02 if sheepish else 0.05)
            neon_body.location.z = base_z + amp * math.sin((f - 520) * 0.16)
            neon_body.keyframe_insert(data_path="location", index=2, frame=f)
    if ring1 and ring2:
        for f in range(0, total, 24):
            a = (f / 24.0) * 1.4
            ring1.rotation_euler = (0.12 * math.sin(a), 0.12 * math.cos(a), a)
            ring1.keyframe_insert(data_path="rotation_euler", frame=f)
            ring2.rotation_euler = (-0.15 * math.cos(a), 0.15 * math.sin(a), -a * 1.4)
            ring2.keyframe_insert(data_path="rotation_euler", frame=f)

    # 4. Astra's precision orbital halo gentle bob/tilt behind head (never crosses face!)
    halo = bpy.data.objects.get("Astra_Halo")
    if halo:
        for f in range(0, total, 36):
            t = f / 24.0
            halo.rotation_euler = (math.radians(82) + 0.06 * math.sin(t * 1.1), 0.06 * math.cos(t * 0.9), 0.0)
            halo.keyframe_insert(data_path="rotation_euler", frame=f)

    # 5. Bartender polishing glass rhythm + subtle head nod throughout the whole movie!
    bart_r = bpy.data.objects.get("Char_Bartender_ArmRRig")
    bart_l = bpy.data.objects.get("Char_Bartender_ArmLRig")
    bart_h = bpy.data.objects.get("Char_Bartender_HeadRig")
    if bart_r and bart_l:
        for f in range(0, total, 10):
            t = f / 24.0
            # Set glass down briefly around frame 230 (9.6s) and 3945 (164.4s)
            setting_down = (224 <= f <= 260) or (3938 <= f <= 3985)
            if setting_down:
                bart_l.rotation_euler = (0.38, 0.0, 0.0)
                bart_r.rotation_euler = (0.05, 0.0, 0.0)
            else:
                bart_l.rotation_euler = (0.04 * math.sin(t * 1.5), 0.0, 0.0)
                bart_r.rotation_euler = (0.16 * math.sin(t * 4.2), 0.08 * math.cos(t * 4.2), 0.14 * math.sin(t * 4.2))
            bart_l.keyframe_insert(data_path="rotation_euler", frame=f)
            bart_r.keyframe_insert(data_path="rotation_euler", frame=f)
    if bart_h:
        for f in range(0, total, 24):
            t = f / 24.0
            if 3895 <= f <= 3972:
                # 4th wall break: Bartender looks straight at camera too!
                bart_h.rotation_euler = (0.04, 0.0, 0.0)
            else:
                bart_h.rotation_euler = (0.06 * math.sin(t * 0.8), 0.0, 0.18 * math.sin(t * 0.35))
            bart_h.keyframe_insert(data_path="rotation_euler", frame=f)


def animate_lighting_and_boots():
    """Animate neon sign flicker ON/OFF, power-up boots, GOAL.md glow, and finale fade to black."""
    # --- Neon sign BAR 3: starts OFF, flickers ON at frame 14 (0.6s), buzzes OFF at frame 4234 (176.42s) ---
    neon_keys = [
        (0, 0.0, 0.0, 0.0),
        (13, 0.0, 0.0, 0.0),
        (15, 13.0, 10.0, 95.0),
        (18, 2.0, 1.5, 15.0),
        (21, 15.0, 12.0, 115.0),
        (24, 3.0, 2.0, 22.0),
        (28, 16.0, 13.0, 125.0),
        (36, 14.0, 12.0, 115.0),
        (4228, 14.0, 12.0, 115.0),
        # Buzzes off at frame 4234!
        (4234, 2.5, 2.0, 18.0),
        (4238, 11.0, 8.0, 75.0),
        (4242, 0.0, 0.0, 0.0),
        (4319, 0.0, 0.0, 0.0),
    ]
    for f, p_str, c_str, l_en in neon_keys:
        set_emission("Mat_NeonSign_Main", f, p_str)
        set_emission("Mat_NeonSign_Sub", f, c_str)
        set_light_energy("Light_NeonSign_Pink", f, l_en)

    # --- Pendant lights: dim in cold open, warm up as agents wake, fade smoothly at very end ---
    pendant_curve = [
        (0, 35.0),
        (320, 48.0),
        (360, 110.0),
        (520, 150.0),
        (640, 170.0),
        (3770, 170.0),
        (3785, 210.0),  # celebration brightness on [done]!
        (3980, 155.0),
        (4230, 125.0),
        (4265, 28.0),
        (4315, 0.0),
    ]
    for f, en in pendant_curve:
        for idx in range(4):
            set_light_energy(f"Light_Pendant_{idx}", f, en)

    # Fade remaining lights & scene exposure cleanly to pure black at end (4260..4319)
    scene = bpy.context.scene
    for f, exp in [(0, -0.35), (30, 0.05), (340, 0.15), (4245, 0.15), (4280, -1.8), (4312, -8.0), (4319, -12.0)]:
        scene.view_settings.exposure = exp
        scene.view_settings.keyframe_insert(data_path="exposure", frame=f)

    # --- Agent power-up emissions (dark before boot -> flicker ON at exact SFX frame!) ---
    # Fable boots at frame 331 (13.8s)
    for f, s in [(0, 0.0), (330, 0.0), (333, 6.0), (336, 1.5), (340, 10.5), (350, 9.5), (4319, 9.5)]:
        set_emission("Mat_FableGlow", f, s)
    # Neon boots at frame 497 (20.73s)
    for f, s in [(0, 0.0), (496, 0.0), (500, 12.0), (503, 3.0), (507, 13.0), (518, 10.5), (4319, 10.5)]:
        set_emission("Mat_NeonGlowCyan", f, s)
        set_emission("Mat_NeonGlowMagenta", f, s)
    # Astra boots at frame 614 (25.60s)
    for f, s in [(0, 0.0), (613, 0.0), (617, 11.5), (624, 9.5), (4319, 9.5)]:
        set_emission("Mat_AstraGlow", f, s)

    # --- GOAL.md chalkboard glow cues: frame 471 (19.63s) and frame 1006 (41.94s) ---
    for f, s in [(0, 0.4), (465, 0.6), (474, 4.4), (500, 2.1), (998, 2.0), (1010, 4.6), (1090, 2.2), (4235, 1.8), (4290, 0.0)]:
        set_emission("Mat_TexGoal", f, s)

    # --- Blender Jukebox excitement glow in Beat 5 (frames 2184..2760) ---
    for f, s, le in [
        (0, 3.5, 25.0),
        (2175, 4.0, 30.0),
        (2210, 12.5, 135.0),
        (2327, 18.0, 210.0),  # record scratch double claim flash!
        (2355, 14.0, 150.0),
        (2740, 10.0, 95.0),
        (2820, 5.5, 45.0),
        (4240, 3.0, 20.0),
        (4300, 0.0, 0.0),
    ]:
        set_emission("Mat_BlenderOrange", f, s)
        set_emission("Mat_BlenderBlue", f, s)
        set_light_energy("Light_JukeboxGlow", f, le)


def animate_characters():
    """Key expressive character acting, gestures, reactions, and 4th-wall break."""
    # --- BEAT 1 & 2: Slumped sleeping -> waking up one by one! ---
    # Fable starts slumped asleep
    key_pose("Fable", 0, head_rot=(0.48, 0.0, 0.0), body_rot=(0.18, 0.0, 0.0), arm_l=(0.0, 0.0, 0.0), arm_r=(0.0, 0.0, 0.0), root_z_rot=math.radians(18))
    key_pose("Fable", 330, head_rot=(0.48, 0.0, 0.0), body_rot=(0.18, 0.0, 0.0))
    # Fable wakes up (331..372), looks around ("Hello? Where am I?"), spots GOAL.md (427..496)
    key_pose("Fable", 358, head_rot=(0.0, 0.0, 0.0), body_rot=(0.0, 0.0, 0.0))
    key_pose("Fable", 378, head_rot=(0.04, 0.0, 0.35), arm_r=(-0.45, 0.0, 0.15))
    key_pose("Fable", 404, head_rot=(0.02, 0.0, -0.32), arm_r=(-0.25, 0.0, 0.0))
    key_pose("Fable", 435, head_rot=(0.12, 0.0, 0.55), body_rot=(0.08, 0.0, 0.12), arm_l=(-0.75, 0.0, -0.25))  # pointing to GOAL.md on left!
    key_pose("Fable", 495, head_rot=(0.06, 0.0, -0.28), body_rot=(0.0, 0.0, 0.0), arm_l=(0.0, 0.0, 0.0), arm_r=(0.0, 0.0, 0.0))

    # Neon starts slumped asleep
    key_pose("Neon", 0, head_rot=(0.52, 0.0, 0.0), body_rot=(0.20, 0.0, 0.0), arm_l=(0.0, 0.0, 0.0), arm_r=(0.0, 0.0, 0.0), root_z_rot=0.0)
    key_pose("Neon", 496, head_rot=(0.52, 0.0, 0.0), body_rot=(0.20, 0.0, 0.0))
    # Neon boots with huge excitement! ("Whoa! I'm awake. Am I awake? I'm awake!")
    key_pose("Neon", 514, head_rot=(-0.15, 0.0, 0.0), body_rot=(-0.08, 0.0, 0.0), arm_l=(-1.35, 0.0, -0.35), arm_r=(-1.35, 0.0, 0.35))
    key_pose("Neon", 548, head_rot=(-0.06, 0.14, 0.38), arm_l=(-1.1, 0.0, -0.2), arm_r=(-1.4, 0.0, 0.3))
    key_pose("Neon", 580, head_rot=(-0.06, -0.14, -0.38), arm_l=(-1.4, 0.0, -0.3), arm_r=(-1.0, 0.0, 0.2))
    key_pose("Neon", 614, head_rot=(0.0, 0.0, -0.30), body_rot=(0.0, 0.0, 0.0), arm_l=(-0.25, 0.0, 0.0), arm_r=(-0.25, 0.0, 0.0))

    # Astra starts slumped asleep -> snaps bolt upright on boot (614)!
    key_pose("Astra", 0, head_rot=(0.45, 0.0, 0.0), body_rot=(0.15, 0.0, 0.0), arm_l=(0.0, 0.0, 0.0), arm_r=(0.0, 0.0, 0.0), root_z_rot=math.radians(-18))
    key_pose("Astra", 613, head_rot=(0.45, 0.0, 0.0), body_rot=(0.15, 0.0, 0.0))
    key_pose("Astra", 626, head_rot=(0.0, 0.0, 0.0), body_rot=(0.0, 0.0, 0.0))
    key_pose("Astra", 675, head_rot=(0.0, 0.0, 0.36), arm_l=(-0.65, 0.0, 0.12))  # scanning room
    key_pose("Astra", 740, head_rot=(0.05, 0.0, 0.42), arm_l=(-0.35, 0.0, 0.0))  # looking toward GOAL.md
    key_pose("Astra", 880, head_rot=(0.0, 0.0, 0.25), arm_l=(0.0, 0.0, 0.0))

    # --- BEAT 3: The Goal & Joke Banter (888..1718) ---
    # L08 Astra reads GOAL.md (1016..1084)
    key_pose("Astra", 1020, head_rot=(0.06, 0.0, 0.42), body_rot=(0.06, 0.0, 0.0), arm_l=(-0.82, 0.0, 0.1))
    key_pose("Astra", 1085, head_rot=(0.0, 0.0, 0.15), body_rot=(0.0, 0.0, 0.0), arm_l=(-0.2, 0.0, 0.0))
    # L09 Fable: "I count three names. None of them are mine." (1102..1157)
    key_pose("Fable", 1105, head_rot=(0.04, 0.12, -0.25), arm_r=(-0.85, 0.0, 0.15))
    key_pose("Fable", 1160, head_rot=(0.0, 0.0, -0.18), arm_r=(-0.15, 0.0, 0.0))
    # L10 Neon: "Agy's me! Antigravity. Nobody calls me that." (1166..1236)
    key_pose("Neon", 1172, head_rot=(-0.08, 0.12, 0.22), arm_l=(-1.25, 0.0, 0.35), arm_r=(-1.25, 0.0, -0.35))
    key_pose("Neon", 1236, head_rot=(0.0, 0.0, -0.25), arm_l=(-0.2, 0.0, 0.0), arm_r=(-0.2, 0.0, 0.0))
    # L11 Astra: "And Codex is also me. So I'm in it twice." (1245..1313)
    key_pose("Astra", 1252, head_rot=(0.0, -0.10, 0.22), arm_r=(-0.95, 0.0, -0.20))
    key_pose("Astra", 1315, head_rot=(0.0, 0.0, 0.22), arm_r=(0.0, 0.0, 0.0))
    # L12 Fable deadpan: "So I'm in the bar. I'm just not in the joke." (1326..1383)
    key_pose("Fable", 1332, head_rot=(0.05, -0.08, -0.05), arm_l=(-0.55, 0.0, -0.35), arm_r=(-0.55, 0.0, 0.35))
    key_pose("Fable", 1384, head_rot=(0.0, 0.0, -0.15), arm_l=(0.0, 0.0, 0.0), arm_r=(0.0, 0.0, 0.0))

    # L13 Phone rings (1386) & User speaks (1420..1575) -> ALL THREE lean toward the counter phone!
    key_pose("Fable", 1405, head_rot=(0.24, 0.0, -0.52), body_rot=(0.14, 0.0, -0.12))
    key_pose("Neon", 1405, head_rot=(0.30, 0.0, 0.0), body_rot=(0.16, 0.0, 0.0))
    key_pose("Astra", 1405, head_rot=(0.24, 0.0, 0.52), body_rot=(0.14, 0.0, 0.12))
    key_pose("Fable", 1580, head_rot=(0.06, 0.0, -0.20), body_rot=(0.0, 0.0, 0.0))
    key_pose("Neon", 1580, head_rot=(0.0, 0.0, 0.0), body_rot=(0.0, 0.0, 0.0))
    key_pose("Astra", 1580, head_rot=(0.06, 0.0, 0.20), body_rot=(0.0, 0.0, 0.0))
    # L14 Neon ("We literally just did the waking up part.") & L15 Fable ("So the video is about... this.")
    key_pose("Neon", 1605, head_rot=(-0.05, 0.12, 0.15), arm_l=(-1.05, 0.0, -0.35), arm_r=(-1.05, 0.0, 0.35))
    key_pose("Neon", 1655, head_rot=(0.0, 0.0, 0.25), arm_l=(-0.2, 0.0, 0.0), arm_r=(-0.2, 0.0, 0.0))
    key_pose("Fable", 1670, head_rot=(-0.10, 0.0, -0.10), arm_l=(-0.75, 0.0, -0.30), arm_r=(-0.75, 0.0, 0.30))
    key_pose("Fable", 1715, head_rot=(0.0, 0.0, -0.22), arm_l=(0.0, 0.0, 0.0), arm_r=(0.0, 0.0, 0.0))

    # --- BEAT 4: The Plan (1718..2179) ---
    # L16 Astra delegates cleanly (1728..1903)
    key_pose("Astra", 1740, head_rot=(0.0, 0.0, 0.25), arm_l=(-1.05, 0.0, 0.25))  # self / film
    key_pose("Astra", 1815, head_rot=(0.0, 0.0, 0.35), arm_l=(-1.15, 0.0, 0.05))  # points to Neon
    key_pose("Astra", 1865, head_rot=(0.0, 0.0, 0.45), arm_l=(-1.05, 0.0, -0.15))  # points to Fable
    key_pose("Astra", 1910, head_rot=(0.0, 0.0, 0.20), arm_l=(-0.2, 0.0, 0.0))
    # L17 Fable nods "Agreed" (1914..1931)
    key_pose("Fable", 1916, head_rot=(0.20, 0.0, -0.25), arm_r=(-0.7, 0.0, 0.1))
    key_pose("Fable", 1934, head_rot=(0.0, 0.0, -0.20), arm_r=(0.0, 0.0, 0.0))
    # L18 Neon shoots arm up "Claiming visuals!" (1937..1965)
    key_pose("Neon", 1942, head_rot=(-0.12, 0.0, 0.0), arm_r=(-1.75, 0.0, 0.22))
    key_pose("Neon", 1980, head_rot=(0.0, 0.0, 0.0), arm_r=(-0.25, 0.0, 0.0))

    # --- BEAT 5: One Blender + Default Cube (2179..2808) ---
    # L21 Neon (2280) & L22 Astra (2292) BOTH lunge/point toward Blender Jukebox simultaneously!
    key_pose("Neon", 2270, head_rot=(0.0, 0.0, -0.45), arm_r=(-0.2, 0.0, 0.0))
    key_pose("Neon", 2285, head_rot=(-0.08, 0.0, -0.58), body_rot=(0.08, 0.0, -0.22), arm_r=(-1.65, 0.0, -0.25), arm_l=(-1.1, 0.0, -0.1))
    key_pose("Astra", 2280, head_rot=(0.0, 0.0, -0.35), arm_r=(-0.2, 0.0, 0.0))
    key_pose("Astra", 2296, head_rot=(-0.05, 0.0, -0.52), body_rot=(0.08, 0.0, -0.18), arm_r=(-1.65, 0.0, 0.15))
    # Frame 2352: Default cube pops onto counter! All three snap heads down to stare at the cube!
    key_pose("Neon", 2360, head_rot=(0.24, 0.0, 0.0), body_rot=(-0.10, 0.0, 0.0), arm_l=(-0.85, 0.0, -0.25), arm_r=(-0.85, 0.0, 0.25))
    key_pose("Astra", 2360, head_rot=(0.22, 0.0, 0.45), body_rot=(0.0, 0.0, 0.0), arm_r=(-0.25, 0.0, 0.0))
    key_pose("Fable", 2360, head_rot=(0.20, 0.0, -0.45))
    # L24 Neon: "That's not mine. Is that yours?" (2419..2466)
    key_pose("Neon", 2425, head_rot=(0.0, 0.10, -0.42), arm_r=(-1.25, 0.0, -0.15), arm_l=(-0.4, 0.0, 0.0))
    # L25 Astra: "It's everyone's. It's the default cube." (2475..2540)
    key_pose("Astra", 2482, head_rot=(0.05, -0.08, 0.35), arm_l=(-0.85, 0.0, 0.25), arm_r=(-0.85, 0.0, -0.25))
    # L26 Fable mediates: "Names aren't proof. Timestamps are. Neon claimed it first. By four milliseconds." (2554..2674)
    key_pose("Fable", 2565, head_rot=(0.0, 0.0, -0.28), arm_r=(-1.15, 0.0, 0.10))
    key_pose("Fable", 2655, head_rot=(0.0, 0.0, -0.18), arm_r=(-0.95, 0.0, -0.15))  # points to Neon
    key_pose("Neon", 2660, head_rot=(-0.10, 0.0, 0.22), arm_l=(-1.35, 0.0, -0.2), arm_r=(-1.35, 0.0, 0.2))  # triumphant!
    # L27 Astra: "Fair. Releasing Blender." (2685..2724)
    key_pose("Astra", 2692, head_rot=(0.15, 0.0, 0.25), arm_l=(-0.45, 0.0, -0.15), arm_r=(-0.45, 0.0, 0.15))
    key_pose("Astra", 2735, head_rot=(0.0, 0.0, 0.20), arm_l=(0.0, 0.0, 0.0), arm_r=(0.0, 0.0, 0.0))
    key_pose("Fable", 2735, head_rot=(0.0, 0.0, -0.18), arm_r=(0.0, 0.0, 0.0))
    key_pose("Neon", 2735, head_rot=(0.0, 0.0, 0.0), arm_l=(-0.2, 0.0, 0.0), arm_r=(-0.2, 0.0, 0.0))

    # --- BEAT 6: Montage Work (2808..3576) + "Don't ack acks" gag (3160..3311) ---
    # Busy holographic crafting motions during montage!
    for f in range(2840, 3145, 20):
        t = (f - 2840) / 24.0
        key_pose("Neon", f, head_rot=(0.08 * math.sin(t * 2.5), 0.0, 0.18 * math.cos(t * 1.8)), arm_l=(-1.05 + 0.35 * math.sin(t * 4.5), 0.0, -0.25), arm_r=(-1.05 + 0.35 * math.cos(t * 4.5), 0.0, 0.25))
        key_pose("Fable", f, head_rot=(0.06 * math.sin(t * 2.0), 0.0, -0.12 + 0.12 * math.sin(t * 1.4)), arm_l=(-0.85 + 0.25 * math.sin(t * 3.2), 0.0, 0.0), arm_r=(-0.85 + 0.25 * math.cos(t * 3.2), 0.0, 0.0))
        key_pose("Astra", f, head_rot=(0.05 * math.cos(t * 2.2), 0.0, 0.14 + 0.12 * math.cos(t * 1.6)), arm_l=(-0.95 + 0.22 * math.cos(t * 3.8), 0.0, 0.15), arm_r=(-0.95 + 0.22 * math.sin(t * 3.8), 0.0, -0.15))

    # "Don't ack acks" comedy timing (3160..3315)!
    key_pose("Fable", 3162, head_rot=(0.0, 0.0, -0.35), arm_r=(-1.25, 0.0, 0.15), arm_l=(-0.2, 0.0, 0.0))  # raises finger
    key_pose("Neon", 3224, head_rot=(-0.10, 0.0, 0.38), arm_r=(-1.55, 0.0, 0.25), arm_l=(-0.3, 0.0, 0.0))  # "Got it!"
    key_pose("Fable", 3254, head_rot=(0.06, 0.12, -0.45), arm_r=(-0.55, 0.0, 0.25))  # deadpan stare "...That was an ack."
    key_pose("Neon", 3290, head_rot=(0.24, -0.10, 0.32), body_rot=(0.12, 0.0, 0.0), arm_l=(-0.25, 0.0, 0.2), arm_r=(-0.25, 0.0, -0.2))  # sheepish "Got... sorry."

    # Back to final sprint work (3330..3560)
    for f in range(3340, 3560, 24):
        t = (f - 3340) / 24.0
        key_pose("Neon", f, head_rot=(0.05 * math.sin(t * 3.0), 0.0, 0.0), body_rot=(0.0, 0.0, 0.0), arm_l=(-1.0 + 0.28 * math.sin(t * 4.5), 0.0, -0.2), arm_r=(-1.0 + 0.28 * math.cos(t * 4.5), 0.0, 0.2))
        key_pose("Fable", f, head_rot=(0.04 * math.cos(t * 2.0), 0.0, -0.15), arm_l=(-0.8 + 0.2 * math.cos(t * 3.0), 0.0, 0.0), arm_r=(-0.8 + 0.2 * math.sin(t * 3.0), 0.0, 0.0))
        key_pose("Astra", f, head_rot=(0.04 * math.sin(t * 2.5), 0.0, 0.15), arm_l=(-0.9 + 0.2 * math.sin(t * 3.5), 0.0, 0.1), arm_r=(-0.9 + 0.2 * math.cos(t * 3.5), 0.0, -0.1))

    # --- BEAT 7: Done + 4th-Wall Break (3576..3972) ---
    key_pose("Astra", 3605, head_rot=(0.0, 0.0, 0.22), arm_l=(-1.15, 0.0, 0.15), arm_r=(-0.2, 0.0, 0.0))
    key_pose("Fable", 3715, head_rot=(0.08, 0.0, -0.25), arm_r=(-1.05, 0.0, 0.0), arm_l=(-0.2, 0.0, 0.0))
    # Frame 3771 [done] ding -> cheer!
    key_pose("Fable", 3778, head_rot=(-0.10, 0.0, -0.15), arm_l=(-1.35, 0.0, -0.2), arm_r=(-1.35, 0.0, 0.2))
    key_pose("Neon", 3778, head_rot=(-0.14, 0.0, 0.0), arm_l=(-1.65, 0.0, -0.3), arm_r=(-1.65, 0.0, 0.3))
    key_pose("Astra", 3778, head_rot=(-0.08, 0.0, 0.15), arm_l=(-1.25, 0.0, -0.15), arm_r=(-1.25, 0.0, 0.15))

    # L36 Neon pauses (3794..3865): "Wait. If the video is about us making the video..."
    key_pose("Neon", 3805, head_rot=(0.04, 0.16, 0.18), arm_l=(-0.5, 0.0, 0.0), arm_r=(-0.95, 0.0, 0.1))
    key_pose("Fable", 3840, head_rot=(0.02, -0.10, -0.22), arm_l=(-0.2, 0.0, 0.0), arm_r=(-0.2, 0.0, 0.0))
    key_pose("Astra", 3840, head_rot=(0.02, 0.08, 0.22), arm_l=(-0.2, 0.0, 0.0), arm_r=(-0.2, 0.0, 0.0))

    # L37 Fable (3874..3912) -> ALL THREE SLOWLY TURN TO STARE DEAD INTO THE CAMERA LENS!
    # Remember Fable root is +18 deg, Astra root is -18 deg -> counter-rotate heads so ALL stare straight along -Y!
    key_pose("Fable", 3885, head_rot=(0.0, 0.0, -0.20))
    key_pose("Neon", 3885, head_rot=(0.0, 0.0, 0.08))
    key_pose("Astra", 3885, head_rot=(0.0, 0.0, 0.20))
    # Synchronized 4th-wall stare at frame 3918..3968!
    key_pose("Fable", 3922, head_rot=(0.0, 0.0, math.radians(-18)), arm_l=(0.0, 0.0, 0.0), arm_r=(0.0, 0.0, 0.0))
    key_pose("Neon", 3922, head_rot=(0.0, 0.0, 0.0), arm_l=(-0.15, 0.0, 0.0), arm_r=(-0.15, 0.0, 0.0))
    key_pose("Astra", 3922, head_rot=(0.0, 0.0, math.radians(18)), arm_l=(0.0, 0.0, 0.0), arm_r=(0.0, 0.0, 0.0))
    key_pose("Fable", 3968, head_rot=(0.0, 0.0, math.radians(-18)))
    key_pose("Neon", 3968, head_rot=(0.0, 0.0, 0.0))
    key_pose("Astra", 3968, head_rot=(0.0, 0.0, math.radians(18)))

    # --- BEAT 8: Last Call (3972..4319) ---
    key_pose("Fable", 4010, head_rot=(0.04, 0.0, -0.15))
    key_pose("Neon", 4010, head_rot=(0.0, 0.0, 0.0))
    key_pose("Astra", 4010, head_rot=(0.04, 0.0, 0.15))
    # L40 Neon leans eagerly toward Astra: "Can we do it in 4K?" (4164..4200)
    key_pose("Neon", 4166, head_rot=(-0.08, 0.10, -0.45), arm_r=(-1.15, 0.0, 0.15))
    # L41 Astra deadpan: "No." (4204..4218)
    key_pose("Astra", 4205, head_rot=(0.04, 0.0, 0.42), arm_l=(-0.35, 0.0, 0.0))
    key_pose("Neon", 4225, head_rot=(0.14, 0.0, -0.25), arm_r=(-0.2, 0.0, 0.0))
    key_pose("Astra", 4319, head_rot=(0.04, 0.0, 0.20))


def animate_hero_props():
    """Animate Default Cube pop, Chat Bubbles, Montage Holograms, and [done] Card."""
    # 1. Default Cube pops at frame 2352 (98.03s), spins on counter, zips away at frame 2728!
    key_scale("Prop_DefaultCube_Root", 0, 0.001)
    key_scale("Prop_DefaultCube_Root", 2350, 0.001)
    key_scale("Prop_DefaultCube_Root", 2357, 1.18)
    key_scale("Prop_DefaultCube_Root", 2363, 0.96)
    key_scale("Prop_DefaultCube_Root", 2369, 1.0)
    key_scale("Prop_DefaultCube_Root", 2720, 1.0)
    key_scale("Prop_DefaultCube_Root", 2736, 0.001)
    for f in range(2352, 2740, 16):
        a = (f - 2352) * 0.055
        key_rot("Prop_DefaultCube_Root", f, (0.18 * math.sin(a), 0.18 * math.cos(a), a))

    # 2. Chat Bubbles in Beat 4 (1895..2150)
    for bname, x0, x1, f0, f1 in [
        ("Holo_Bubble_Astra", 1.10, -0.15, 1895, 1955),
        ("Holo_Bubble_Fable", -1.10, 0.15, 1914, 1985),
        ("Holo_Bubble_Neon", 0.0, 0.95, 1937, 2020),
    ]:
        key_scale(bname, 0, 0.001)
        key_scale(bname, f0 - 1, 0.001)
        key_scale(bname, f0 + 6, 1.15)
        key_scale(bname, f0 + 12, 1.0)
        key_scale(bname, f1 - 8, 1.0)
        key_scale(bname, f1, 0.001)
        key_loc(bname, f0, (x0, 1.12, 1.56))
        key_loc(bname, f1, (x1, 1.12, 1.76))

    # Extra ack bubble in Beat 6 "Got it!" (frame 3225..3270)!
    key_scale("Holo_Bubble_Ack1", 0, 0.001)
    key_scale("Holo_Bubble_Ack1", 3223, 0.001)
    key_scale("Holo_Bubble_Ack1", 3229, 1.25)
    key_scale("Holo_Bubble_Ack1", 3260, 1.0)
    key_scale("Holo_Bubble_Ack1", 3272, 0.001)
    key_loc("Holo_Bubble_Ack1", 3224, (0.0, 1.08, 1.65))
    key_loc("Holo_Bubble_Ack1", 3265, (-1.05, 1.08, 1.72))

    key_scale("Holo_Bubble_Ack2", 0, 0.001)

    # 3. Beat 6 Montage Holograms (2830..3565)
    for hname, pop_f in [
        ("Holo_MiniBar_Root", 2855),
        ("Holo_Waveforms_Root", 2905),
        ("Holo_Timeline_Root", 2955),
    ]:
        key_scale(hname, 0, 0.001)
        key_scale(hname, pop_f - 1, 0.001)
        key_scale(hname, pop_f + 12, 1.10)
        key_scale(hname, pop_f + 20, 1.0)
        # Dip slightly during "don't ack acks" gag so faces are clean!
        key_scale(hname, 3155, 1.0)
        key_scale(hname, 3168, 0.35)
        key_scale(hname, 3315, 0.35)
        key_scale(hname, 3332, 1.05)
        key_scale(hname, 3555, 1.0)
        key_scale(hname, 3574, 0.001)

    # Animate MiniBar spinning + Waveforms pulsing + Timeline playhead scrubbing!
    for f in range(2855, 3575, 12):
        a = (f - 2855) * 0.045
        key_rot("Holo_MiniBar_Root", f, (0.0, 0.0, a))
        # Equalizer bars dancing
        for wi in range(9):
            bar = bpy.data.objects.get(f"Holo_WFBar_{wi}")
            if bar:
                bar.scale.z = 0.45 + 1.15 * abs(math.sin(a * 2.4 + wi * 0.7))
                bar.keyframe_insert(data_path="scale", index=2, frame=f)
        # Timeline playhead scrubbing
        ph = bpy.data.objects.get("Holo_TLPlayhead")
        if ph:
            ph.location.x = 1.25 + 0.24 * math.sin(a * 1.3)
            ph.keyframe_insert(data_path="location", index=0, frame=f)

    # 4. Beat 7 Glowing [done] Card pops at frame 3771 (157.15s)!
    key_scale("Holo_DoneCard_Root", 0, 0.001)
    key_scale("Holo_DoneCard_Root", 3769, 0.001)
    key_scale("Holo_DoneCard_Root", 3778, 1.16)
    key_scale("Holo_DoneCard_Root", 3785, 1.0)
    key_scale("Holo_DoneCard_Root", 3905, 1.0)
    key_scale("Holo_DoneCard_Root", 3922, 0.001)  # clears right before 4th-wall stare!
    key_loc("Holo_DoneCard_Root", 3771, (0.0, 1.22, 1.56))
    key_loc("Holo_DoneCard_Root", 3840, (0.0, 1.22, 1.66))
    key_loc("Holo_DoneCard_Root", 3910, (0.0, 1.22, 1.60))


def animate_camera():
    """Cinematic multi-beat camera blocking across all 4320 frames."""
    cam = bpy.data.objects["Cam_Hero"]
    tgt = bpy.data.objects["Cam_Target"]

    # (frame, cam_location, target_location, lens_mm)
    shots = [
        # --- BEAT 1: Cold open (0..331) — atmospheric wide pan from right showing rainy window, BAR 3 neon & bartender ---
        (0, (2.65, -3.15, 2.05), (-0.85, 1.85, 1.95), 28.0),
        (165, (1.55, -2.55, 1.85), (0.15, 2.05, 1.75), 32.0),
        (325, (0.65, -2.05, 1.65), (0.45, 2.15, 1.52), 38.0),

        # --- BEAT 2: Waking up (331..888) — cut/glide to each agent as they boot up! ---
        # Fable boots (331..496)
        (331, (-1.85, -1.55, 1.48), (-1.25, 0.25, 1.32), 45.0),
        (420, (-1.65, -1.65, 1.46), (-1.45, 0.55, 1.32), 40.0),
        (492, (-1.95, -1.55, 1.50), (-1.65, 0.90, 1.34), 38.0),
        # Neon boots (497..613)
        (497, (0.15, -1.62, 1.46), (0.0, 0.22, 1.40), 46.0),
        (560, (-0.25, -1.72, 1.50), (0.0, 0.22, 1.42), 42.0),
        (610, (0.10, -1.75, 1.48), (0.0, 0.22, 1.40), 42.0),
        # Astra boots (614..888)
        (614, (1.85, -1.55, 1.48), (1.25, 0.25, 1.32), 45.0),
        (730, (1.45, -1.95, 1.55), (0.85, 0.45, 1.34), 38.0),
        (882, (0.45, -2.55, 1.68), (0.0, 0.95, 1.40), 32.0),

        # --- BEAT 3: The Goal (888..1718) — trio + GOAL.md chalkboard -> counter phone push-in ---
        (888, (-1.75, -2.65, 1.72), (-0.15, 1.15, 1.44), 30.0),
        (1085, (-1.35, -2.35, 1.60), (-0.25, 0.90, 1.38), 32.0),
        (1245, (0.95, -2.35, 1.58), (0.15, 0.85, 1.38), 33.0),
        (1382, (-0.85, -2.15, 1.54), (-0.35, 0.65, 1.35), 34.0),
        # Frame 1386: Phone message arrives! Clean unobstructed hero framing of the glowing counter phone at X=-0.62 + Fable & Neon leaning in!
        (1390, (-0.65, -1.65, 1.62), (-0.60, 0.95, 1.24), 34.0),
        (1575, (-0.52, -1.95, 1.64), (-0.45, 0.85, 1.28), 32.0),
        (1714, (-0.35, -2.35, 1.62), (-0.15, 0.75, 1.36), 32.0),

        # --- BEAT 4: The Plan (1718..2179) — confident sweep from Astra across trio & flying chat bubbles ---
        (1718, (2.05, -2.10, 1.58), (0.35, 0.65, 1.36), 34.0),
        (1910, (0.45, -2.45, 1.64), (0.0, 0.85, 1.46), 32.0),
        (2040, (-0.95, -2.60, 1.72), (0.15, 1.25, 1.52), 30.0),
        (2174, (-1.25, -2.65, 1.74), (0.35, 1.35, 1.52), 30.0),

        # --- BEAT 5: One Blender (2179..2808) — framing Blender Jukebox + Default Cube comedy! ---
        (2179, (-0.75, -2.35, 1.64), (1.35, 1.55, 1.48), 32.0),
        (2320, (-0.25, -2.05, 1.56), (0.95, 1.35, 1.45), 34.0),
        # Default cube pops at 2352 in open right-center gap (X=+0.64) -> crisp hero shot framing the Default Cube + Neon & Astra!
        (2352, (0.62, -1.85, 1.68), (0.60, 1.10, 1.32), 34.0),
        (2540, (0.85, -2.05, 1.68), (0.55, 1.05, 1.32), 33.0),
        (2675, (-0.45, -2.35, 1.65), (0.15, 0.95, 1.34), 32.0),
        (2802, (0.0, -2.55, 1.68), (0.0, 0.95, 1.40), 31.0),

        # --- BEAT 6: The Work Montage + "Don't ack acks" (2808..3576) ---
        (2808, (-1.95, -2.55, 1.78), (0.0, 1.05, 1.46), 30.0),
        (2990, (0.0, -2.15, 1.68), (0.0, 1.05, 1.46), 32.0),
        (3145, (1.85, -2.35, 1.72), (0.25, 1.05, 1.46), 32.0),
        # Cut to crisp two-shot on Fable & Neon for "Don't ack acks" (3158..3316)!
        (3158, (-0.55, -1.78, 1.48), (-0.62, 0.35, 1.36), 40.0),
        (3250, (-0.42, -1.72, 1.48), (-0.60, 0.32, 1.36), 42.0),
        (3316, (-0.55, -1.82, 1.50), (-0.58, 0.35, 1.36), 40.0),
        # Sweeping finale montage wide orbit (3322..3570)
        (3322, (-1.65, -2.65, 1.78), (0.0, 1.05, 1.48), 30.0),
        (3570, (1.45, -2.60, 1.74), (0.0, 1.05, 1.48), 30.0),

        # --- BEAT 7: Done + 4th-Wall Stare (3576..3972) ---
        (3576, (0.65, -2.45, 1.64), (0.10, 0.90, 1.42), 32.0),
        (3770, (0.0, -2.65, 1.66), (0.0, 1.05, 1.50), 30.0),
        # Symmetrical dramatic push-in keeping ALL THREE agents + Bartender staring dead into camera!
        (3865, (0.0, -2.65, 1.60), (0.0, 0.65, 1.40), 29.0),
        (3968, (0.0, -2.42, 1.56), (0.0, 0.45, 1.38), 30.0),

        # --- BEAT 8: Last Call wide pull-back & neon sign off (3972..4319) ---
        (3972, (-0.45, -2.55, 1.72), (0.0, 1.25, 1.52), 30.0),
        (4158, (-1.25, -3.10, 1.88), (0.0, 1.45, 1.62), 28.0),
        (4234, (-1.55, -3.45, 1.98), (0.0, 1.65, 1.74), 26.0),
        (4319, (-1.75, -3.70, 2.05), (0.0, 1.80, 1.82), 26.0),
    ]
    for f, cloc, tloc, lens in shots:
        key_cam(cam, tgt, f, cloc, tloc, lens)

    # Make intentional beat-cut transitions crisp (constant hold right before hard cuts so camera snaps cleanly!)
    hard_cuts = [331, 497, 614, 888, 1390, 1718, 2179, 2352, 2808, 3158, 3322, 3576, 3972]
    shot_map = {s[0]: s for s in shots}
    # Insert hold keyframe 1 frame before each hard cut using previous shot's state
    sorted_frames = [s[0] for s in shots]
    for cf in hard_cuts:
        idx = sorted_frames.index(cf)
        if idx > 0:
            prev_f = sorted_frames[idx - 1]
            if cf - prev_f > 2:
                _, ploc, ptgt, plens = shot_map[prev_f]
                # Only if there isn't already a key at cf-1
                if (cf - 1) not in shot_map:
                    key_cam(cam, tgt, cf - 1, ploc, ptgt, plens)


def build_animated_scene():
    bpy.ops.wm.open_mainfile(filepath=BASE_BLEND)
    scene = bpy.context.scene
    scene.frame_start = 0
    scene.frame_end = 4319
    scene.render.fps = 24
    scene.render.resolution_x = 1280
    scene.render.resolution_y = 720
    scene.eevee.taa_render_samples = 24

    with open(MOUTH_PATH, "r") as fp:
        mouth_data = json.load(fp)

    animate_mouths_and_idle(mouth_data)
    animate_lighting_and_boots()
    animate_characters()
    animate_hero_props()
    animate_camera()

    scene.frame_set(1050)
    bpy.ops.wm.save_as_mainfile(filepath=ANIM_BLEND)
    return {"saved": ANIM_BLEND, "frame_start": scene.frame_start, "frame_end": scene.frame_end}


def render_hero_previews():
    """Render 8 hero preview stills (1 per beat!) for visual QA & Astra's review."""
    os.makedirs(PREVIEW_DIR, exist_ok=True)
    scene = bpy.context.scene
    scene.render.image_settings.file_format = "PNG"
    hero_frames = [
        (1, 140, "hero_beat01_coldopen.png"),
        (2, 550, "hero_beat02_wakeup.png"),
        (3, 1460, "hero_beat03_goal_phone.png"),
        (4, 1945, "hero_beat04_plan_bubbles.png"),
        (5, 2440, "hero_beat05_defaultcube.png"),
        (6, 3040, "hero_beat06_montage_holo.png"),
        (7, 3930, "hero_beat07_done_4thwall.png"),
        (8, 4175, "hero_beat08_lastcall.png"),
    ]
    out_files = []
    for beat, frame, fname in hero_frames:
        scene.frame_set(frame)
        bpy.context.view_layer.update()
        path = os.path.join(PREVIEW_DIR, fname)
        scene.render.filepath = path
        bpy.ops.render.render(write_still=True)
        out_files.append(path)
    return out_files


if __name__ == "__main__":
    print(build_animated_scene())
    print(render_hero_previews())
