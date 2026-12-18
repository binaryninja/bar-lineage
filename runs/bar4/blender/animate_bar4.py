#!/usr/bin/env python3
"""
Animate the full 180.000s (4320 frames @ 24fps) Bar 4 film inside Blender 5.3.
Loads /d1/bar4/blender/bar4_master.blend, ingests /d1/bar4/audio/timings.json and
/d1/bar4/audio/glow_curves.json, keyframes real audio-driven lip-sync, voice glows,
pendant wake-up flickers, character acting, props (LED ticker, Kitchen Blender spin,
Jukebox vinyl, Bartender glass slide, retractable Playback Screen), and full
cinematic camera choreography including the 125.75s camera-crash gag!
Saves /d1/bar4/blender/bar4_animated.blend.
"""
import json
import math
import os
import bpy
from mathutils import Vector, Euler

MASTER_BLEND = "/d1/bar4/blender/bar4_master.blend"
ANIM_BLEND = "/d1/bar4/blender/bar4_animated.blend"
TIMINGS_PATH = "/d1/bar4/audio/timings.json"
GLOW_PATH = "/d1/bar4/audio/glow_curves.json"

FPS = 24
TOTAL_FRAMES = 4320  # 180.000 seconds exactly!


def sec_to_f(sec):
    return max(1, min(TOTAL_FRAMES, int(round(sec * FPS)) + 1))


def set_key_prop(datablock, data_path, frame, value, index=-1, interp='BEZIER'):
    if index >= 0:
        prop = getattr(datablock, data_path)
        prop[index] = value
        datablock.keyframe_insert(data_path=data_path, frame=frame, index=index)
    else:
        setattr(datablock, data_path, value)
        datablock.keyframe_insert(data_path=data_path, frame=frame)


def set_node_input_key(node, input_name, frame, value):
    inp = node.inputs[input_name]
    inp.default_value = value
    inp.keyframe_insert(data_path="default_value", frame=frame)


def set_light_energy(light_name, frame, energy):
    obj = bpy.data.objects[light_name]
    obj.data.energy = energy
    obj.data.keyframe_insert(data_path="energy", frame=frame)


def set_mat_emission(mat_name, frame, strength):
    mat = bpy.data.materials[mat_name]
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Emission Strength"].default_value = strength
    bsdf.inputs["Emission Strength"].keyframe_insert(data_path="default_value", frame=frame)


def smoothstep(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3.0 - 2.0 * t)


def lerp(a, b, t):
    return a + (b - a) * t


def lerp_vec(v1, v2, t):
    return (lerp(v1[0], v2[0], t), lerp(v1[1], v2[1], t), lerp(v1[2], v2[2], t))


def animate_all():
    if os.path.exists(MASTER_BLEND):
        bpy.ops.wm.open_mainfile(filepath=MASTER_BLEND)

    with open(TIMINGS_PATH) as f:
        timings = json.load(f)
    with open(GLOW_PATH) as f:
        glow_data = json.load(f)

    curves = glow_data["curves"]
    scene = bpy.context.scene
    scene.frame_start = 1
    scene.frame_end = TOTAL_FRAMES
    scene.render.fps = FPS

    # Optimize EEVEE 5.3 render settings for crisp, fast 1080p24 animation
    scene.render.resolution_x = 1920
    scene.render.resolution_y = 1080
    scene.render.resolution_percentage = 100
    scene.eevee.taa_render_samples = 16
    scene.eevee.use_raytracing = True
    scene.eevee.use_shadows = True

    def env_at(speaker, frame):
        arr = curves.get(speaker, [])
        idx = frame - 1
        if 0 <= idx < len(arr):
            return float(arr[idx])
        return 0.0

    # Grab key objects
    cam = bpy.data.objects["Cam_Master"]
    tgt = bpy.data.objects["Cam_Target"]
    # Disable Track-To constraint so we have 100% deterministic control over both Aim AND Dutch Roll!
    for c in list(cam.constraints):
        cam.constraints.remove(c)

    neon_root = bpy.data.objects["Char_Neon_Root"]
    neon_head = bpy.data.objects["Neon_Head"]
    neon_mouth = bpy.data.objects["Neon_Mouth"]
    neon_halo = bpy.data.objects["Neon_Halo"]
    neon_eye_l = bpy.data.objects["Neon_Eye_L"]
    neon_eye_r = bpy.data.objects["Neon_Eye_R"]
    neon_hand_l = bpy.data.objects["Neon_Hand_L"]
    neon_hand_r = bpy.data.objects["Neon_Hand_R"]

    fable_root = bpy.data.objects["Char_Fable_Root"]
    fable_head = bpy.data.objects["Fable_Head"]
    fable_mouth = bpy.data.objects["Fable_Mouth"]
    fable_core = bpy.data.objects["Fable_Core"]
    fable_eye_l = bpy.data.objects["Fable_Eye_L"]
    fable_eye_r = bpy.data.objects["Fable_Eye_R"]
    fable_brow_l = bpy.data.objects["Fable_Brow_L"]
    fable_brow_r = bpy.data.objects["Fable_Brow_R"]
    fable_hand_l = bpy.data.objects["Fable_Hand_L"]
    fable_hand_r = bpy.data.objects["Fable_Hand_R"]

    astra_root = bpy.data.objects["Char_Astra_Root"]
    astra_head = bpy.data.objects["Astra_Head"]
    astra_mouth = bpy.data.objects["Astra_Mouth"]
    astra_orbit = bpy.data.objects["Astra_Orbit_Rig"]
    astra_eye_l = bpy.data.objects["Astra_Eye_L"]
    astra_eye_r = bpy.data.objects["Astra_Eye_R"]
    astra_hand_l = bpy.data.objects["Astra_Hand_L"]
    astra_hand_r = bpy.data.objects["Astra_Hand_R"]

    bart_root = bpy.data.objects["Char_Bartender_Root"]
    bart_hand_l = bpy.data.objects["Bartender_Hand_L"]
    bart_hand_r = bpy.data.objects["Bartender_Hand_R"]
    goal_glass = bpy.data.objects["Goal_Glass_Root"]

    blades_rig = bpy.data.objects["Blender_Blades_Rig"]
    swirl_rig = bpy.data.objects["Blender_Swirl_Rig"]
    juke_vinyl = bpy.data.objects["Jukebox_Vinyl"]
    screen_root = bpy.data.objects["Playback_Screen_Root"]

    # Materials with dynamic emission / UV scroll
    ticker_mapping = bpy.data.materials["Mat_LED_Ticker"].node_tree.nodes["Mapping"]
    bsdf_neon_pink = bpy.data.materials["Neon_Tube_Pink"].node_tree.nodes["Principled BSDF"]
    bsdf_neon_cyan = bpy.data.materials["Neon_Tube_Cyan"].node_tree.nodes["Principled BSDF"]
    bsdf_fable_core = bpy.data.materials["Fable_Core_Flame"].node_tree.nodes["Principled BSDF"]
    bsdf_fable_glass = bpy.data.materials["Fable_Lantern_Glass"].node_tree.nodes["Principled BSDF"]
    bsdf_astra_eye = bpy.data.materials["Astra_Eye_Glow"].node_tree.nodes["Principled BSDF"]
    bsdf_open_pink = bpy.data.materials["Mat_Neon_OPEN_Pink"].node_tree.nodes["Principled BSDF"]
    bsdf_open_cyan = bpy.data.materials["Mat_Neon_OPEN_Cyan"].node_tree.nodes["Principled BSDF"]
    bsdf_bulb_neon = bpy.data.materials["Mat_Bulb_Neon"].node_tree.nodes["Principled BSDF"]
    bsdf_bulb_fable = bpy.data.materials["Mat_Bulb_Fable"].node_tree.nodes["Principled BSDF"]
    bsdf_bulb_astra = bpy.data.materials["Mat_Bulb_Astra"].node_tree.nodes["Principled BSDF"]
    bsdf_screen = bpy.data.materials["Mat_Playback_Screen"].node_tree.nodes["Principled BSDF"]

    # -----------------------------------------------------------------------
    # 1. Camera Shot List (start_sec, end_sec, loc0, loc1, tgt0, tgt1, lens0, lens1, roll0, roll1)
    # -----------------------------------------------------------------------
    SHOTS = [
        # BEAT 1: Cold open — Neon OPEN sign clicks & buzzes on, then atmospheric reveal of dark stools
        (0.0, 6.6, (-2.55, 0.90, 2.15), (-2.90, 0.90, 2.18), (-4.78, 0.90, 2.18), (-4.78, 0.90, 2.18), 34.0, 38.0, 0.0, 0.0),
        (6.6, 11.8, (-1.15, -3.15, 1.55), (0.35, -3.10, 1.62), (-0.45, 0.55, 1.38), (0.0, 0.65, 1.42), 28.0, 27.0, 0.0, 0.0),

        # BEAT 2: Waking up — One by one lights flicker on!
        # L03 Neon wakes (11.84s)
        (11.8, 18.2, (-1.35, -1.75, 1.58), (-1.22, -1.48, 1.58), (-1.14, 0.22, 1.54), (-1.14, 0.22, 1.55), 44.0, 48.0, 0.0, 0.0),
        # L04 Fable wakes (18.24s)
        (18.2, 25.7, (-0.12, -1.72, 1.52), (0.04, -1.46, 1.52), (0.0, 0.22, 1.48), (0.0, 0.22, 1.48), 44.0, 48.0, 0.0, 0.0),
        # L05 Astra wakes (25.79s)
        (25.7, 31.8, (1.38, -1.72, 1.60), (1.24, -1.48, 1.60), (1.14, 0.22, 1.56), (1.14, 0.22, 1.56), 44.0, 48.0, 0.0, 0.0),
        # L06 Neon: "Neon! I make things glow."
        (31.8, 34.8, (-1.25, -1.52, 1.56), (-1.32, -1.42, 1.58), (-1.14, 0.22, 1.55), (-1.14, 0.22, 1.55), 46.0, 50.0, 0.0, 0.0),
        # L07 Fable: "Fable. I tell the story."
        (34.8, 38.0, (0.08, -1.55, 1.50), (-0.05, -1.45, 1.50), (0.0, 0.22, 1.48), (0.0, 0.22, 1.48), 46.0, 49.0, 0.0, 0.0),
        # L08-L09 Bartender + Goal Glass slide (40.29s)
        (38.0, 47.7, (-0.52, -1.35, 1.62), (-0.54, -0.78, 1.56), (-0.54, 2.15, 1.48), (-0.42, 1.85, 1.40), 38.0, 44.0, 0.0, 0.0),
        # L10-L12 Pause, they look at each other ("That's us." / "Recursive" / "Terminates")
        (47.7, 55.4, (0.0, -3.25, 1.64), (0.0, -2.92, 1.62), (0.0, 0.85, 1.42), (0.0, 0.75, 1.42), 26.0, 29.0, 0.0, 0.0),

        # BEAT 3: The Rules (55.4s - 85.5s)
        # L13 Chalkboard reveal & gentle push-in
        (55.4, 63.9, (-2.65, 2.90, 1.92), (-3.05, 3.08, 1.92), (-4.80, 3.25, 1.92), (-4.80, 3.25, 1.92), 31.0, 37.0, 0.0, 0.0),
        # L14a Hero reveal of THE BLENDER!
        (63.9, 67.2, (2.35, -0.25, 1.44), (2.72, 0.35, 1.42), (3.68, 1.68, 1.32), (3.68, 1.68, 1.36), 36.0, 44.0, 0.0, 0.0),
        # L14b All three reach toward Blender & FREEZE + Blender whirrs (70.04s)
        (67.2, 71.3, (-0.15, -3.28, 1.64), (0.35, -3.15, 1.62), (0.45, 0.85, 1.42), (0.75, 0.95, 1.42), 25.0, 26.0, 0.0, 0.0),
        # L15 Astra lays down the law
        (71.3, 75.5, (1.28, -1.55, 1.58), (1.18, -1.42, 1.58), (1.14, 0.22, 1.56), (1.14, 0.22, 1.56), 46.0, 50.0, 0.0, 0.0),
        # L16 ElevenLabs Jukebox reveal + plaque tilt
        (75.5, 80.7, (2.35, -1.35, 1.05), (2.68, -1.08, 1.24), (4.35, -0.15, 0.95), (4.35, -0.15, 1.12), 33.0, 38.0, 0.0, 0.0),
        # L17-L18 "So... cache everything." / ALL: "Cache everything."
        (80.7, 85.8, (-0.25, -2.95, 1.60), (0.0, -2.75, 1.58), (-0.15, 0.65, 1.44), (0.0, 0.55, 1.44), 28.0, 31.0, 0.0, 0.0),

        # BEAT 4: Dividing the Work (85.8s - 109.6s)
        # LED Ticker glide -> Astra
        (85.8, 88.2, (-0.35, -1.75, 2.38), (0.55, -1.75, 2.38), (-0.25, 4.18, 2.84), (0.45, 4.18, 2.84), 36.0, 38.0, 0.0, 0.0),
        # L19 Astra: "I've already claimed it."
        (88.2, 91.7, (1.25, -1.58, 1.58), (1.15, -1.44, 1.58), (1.14, 0.22, 1.56), (1.14, 0.22, 1.56), 46.0, 50.0, 0.0, 0.0),
        # L20-L21 Neon: "Of course you have. I'll take the visuals..."
        (91.7, 99.0, (-1.28, -1.68, 1.58), (-0.85, -2.15, 1.62), (-1.12, 0.22, 1.54), (-0.55, 0.55, 1.48), 44.0, 34.0, 0.0, 0.0),
        # L22 Fable: "Then I've got the script and the sound... right now."
        (99.0, 106.2, (-0.05, -1.62, 1.50), (0.02, -1.35, 1.50), (0.0, 0.22, 1.48), (0.0, 0.22, 1.48), 45.0, 52.0, 0.0, 0.0),
        # L23 Astra: "Please don't make it longer than three minutes."
        (106.2, 109.6, (1.28, -1.52, 1.58), (1.20, -1.42, 1.58), (1.14, 0.22, 1.56), (1.14, 0.22, 1.56), 48.0, 52.0, 0.0, 0.0),

        # BEAT 5: Montage & THE CRASH (109.6s - 145.0s)
        # L24 Neon: "Claiming Blender!" -> smash to spinning Kitchen Blender!
        (109.6, 112.4, (-1.15, -1.65, 1.58), (-0.95, -1.55, 1.60), (-1.10, 0.22, 1.54), (-1.10, 0.22, 1.54), 42.0, 46.0, 0.0, 0.0),
        (112.4, 114.4, (2.68, 0.35, 1.44), (2.92, 0.72, 1.46), (3.68, 1.68, 1.44), (3.68, 1.68, 1.46), 44.0, 52.0, 0.0, 0.0),
        # Underlying coverage during Astra's tape reel (114-119) & trim bench (119.25-123.25)
        (114.4, 119.2, (0.05, -1.58, 1.50), (-0.10, -1.45, 1.52), (0.0, 0.22, 1.48), (0.0, 0.22, 1.48), 44.0, 48.0, 0.0, 0.0),
        (119.2, 123.5, (1.25, -1.60, 1.58), (1.05, -1.50, 1.60), (1.10, 0.22, 1.56), (1.10, 0.22, 1.56), 44.0, 48.0, 0.0, 0.0),
        # L27 Neon: "Done Blender!" (123.5 - 125.75)
        (123.5, 125.75, (-0.35, -2.85, 1.60), (-0.20, -2.65, 1.62), (0.0, 0.65, 1.45), (0.15, 0.65, 1.45), 28.0, 30.0, 0.0, 0.0),
        # CRASH AT 125.75s! Camera violently tumbles sideways/low!
        (125.75, 126.35, (-0.20, -2.65, 1.62), (1.75, -1.95, 0.55), (0.15, 0.65, 1.45), (-0.15, 0.55, 1.52), 30.0, 24.0, 0.0, 0.78),
        # L28-L30 Hilariously crooked camera stays fallen on the floor while they argue & laugh!
        (126.35, 135.8, (1.75, -1.95, 0.55), (1.68, -1.90, 0.58), (-0.15, 0.55, 1.52), (-0.10, 0.55, 1.50), 24.0, 25.0, 0.78, 0.74),
        # L31a "Fine. We fix it together." -> Camera smoothly picked back up and leveled!
        (135.8, 137.8, (1.68, -1.90, 0.58), (0.0, -3.05, 1.62), (-0.10, 0.55, 1.50), (0.0, 0.75, 1.44), 25.0, 28.0, 0.74, 0.0),
        # L31b "Neon, lights. Fable, the cue. I'll cut on the beat."
        (137.8, 145.0, (0.0, -3.05, 1.62), (0.0, -2.75, 1.60), (0.0, 0.75, 1.44), (0.0, 0.75, 1.44), 28.0, 31.0, 0.0, 0.0),

        # BEAT 6: Playback (145.0s - 164.0s)
        # Screen descends & powers ON (145.03s)! Slight off-center low-wide so center pendant does NOT block title!
        (145.0, 148.0, (-0.65, -3.30, 1.42), (-0.52, -3.15, 1.40), (0.0, 1.55, 2.05), (0.0, 1.65, 2.15), 25.0, 27.0, 0.0, 0.0),
        # L32 Neon: "It glows." (reaction bathed in screen glow!)
        (148.0, 150.6, (-1.28, -1.62, 1.48), (-1.22, -1.52, 1.48), (-1.14, 0.22, 1.58), (-1.14, 0.22, 1.60), 46.0, 49.0, 0.0, 0.0),
        # L33 Fable: "It has an ending."
        (150.6, 153.6, (0.05, -1.58, 1.45), (-0.02, -1.48, 1.45), (0.0, 0.22, 1.52), (0.0, 0.22, 1.52), 46.0, 49.0, 0.0, 0.0),
        # L34 Astra: "One hundred and eighty seconds. Verified."
        (153.6, 159.2, (1.26, -1.60, 1.50), (1.18, -1.48, 1.52), (1.14, 0.22, 1.58), (1.14, 0.22, 1.58), 46.0, 50.0, 0.0, 0.0),
        # L35 Bartender: "Not bad for your first night." (warm wide shot with screen glowing above!)
        (159.2, 164.2, (-0.58, -3.28, 1.44), (-0.42, -3.35, 1.48), (0.0, 1.35, 1.72), (0.0, 1.35, 1.75), 25.0, 24.0, 0.0, 0.0),

        # BEAT 7: Punchline & Sign-Off (164.2s - 180.0s)
        # Slow wistful pull-back over the cozy bar (164.2 - 172.8)
        (164.2, 172.8, (-0.42, -3.35, 1.48), (0.0, -3.65, 1.68), (0.0, 1.35, 1.75), (0.0, 1.15, 1.55), 24.0, 22.0, 0.0, 0.0),
        # Cut to Neon OPEN sign in rainy window -> clicks OFF at 174.6s, rain lingers to 180.0s!
        (172.8, 180.1, (-2.65, 0.90, 2.15), (-2.45, 0.90, 2.12), (-4.78, 0.90, 2.18), (-4.78, 0.90, 2.18), 36.0, 32.0, 0.0, 0.0),
    ]

    def eval_camera(t):
        for s0, s1, l0, l1, t0, t1, f0, f1, r0, r1 in SHOTS:
            if s0 <= t <= s1:
                u = smoothstep((t - s0) / max(1e-5, (s1 - s0)))
                return (
                    lerp_vec(l0, l1, u),
                    lerp_vec(t0, t1, u),
                    lerp(f0, f1, u),
                    lerp(r0, r1, u),
                )
        last = SHOTS[-1]
        return last[3], last[5], last[7], last[9]

    # -----------------------------------------------------------------------
    # 2. Helper functions for timed lighting & props
    # -----------------------------------------------------------------------
    def neon_open_power(t):
        # Clicks on at 0.8s (two clicks then steady hum), clicks off at 174.6s!
        if t < 0.80:
            return 0.0
        elif t < 1.05:
            return 0.75  # click 1 flash
        elif t < 1.35:
            return 0.05  # dark gap
        elif t < 1.60:
            return 0.88  # click 2 flash
        elif t < 1.80:
            return 0.15  # brief dip
        elif t < 2.20:
            return lerp(0.15, 1.0, (t - 1.80) / 0.40)  # hums up!
        elif t < 174.55:
            # Tiny living neon buzz flicker
            return 1.0 + 0.03 * math.sin(t * 27.0)
        elif t < 174.85:
            return 0.35 if int(t * 24) % 2 == 0 else 0.0  # sputter off
        else:
            return 0.0

    def pendant_boot(t, boot_t):
        if t < boot_t:
            return 0.0
        dt = t - boot_t
        if dt < 0.12:
            return 0.85
        elif dt < 0.22:
            return 0.12
        elif dt < 0.38:
            return 1.0
        elif t > 175.0:
            return max(0.15, lerp(1.0, 0.15, (t - 175.0) / 3.0))
        return 1.0

    def blink_scale(t, offset, period=4.2):
        phase = (t + offset) % period
        if phase < 0.07:
            return 0.12
        elif phase < 0.14:
            return lerp(0.12, 1.0, (phase - 0.07) / 0.07)
        return 1.0

    # -----------------------------------------------------------------------
    # 3. Frame-by-frame deterministic bake (super fast in Python, 100% glitch-free!)
    # -----------------------------------------------------------------------
    # Track cumulative rotation angles for spinning parts (vinyl & blender blades)
    vinyl_angle = 0.0
    blades_angle = 0.0
    swirl_angle = 0.0
    ticker_x = 0.0
    dt = 1.0 / FPS

    # Step size: keyframe camera, lip-sync, acting, lights cleanly!
    # Every 2 frames for smooth curves + exact every-frame for crisp lip-sync & cuts!
    # Actually 4320 frames in Python takes ~2.5 seconds total — let's keyframe cleanly on every 2nd frame
    # AND exact cut boundaries so F-curves stay light, fast, and silky smooth!
    cut_frames = set()
    for s0, s1, *_ in SHOTS:
        f0 = sec_to_f(s0)
        cut_frames.add(f0)
        if f0 > 1:
            cut_frames.add(f0 - 1)
    # Also force key frames around sharp SFX events
    for ev_t in (0.8, 1.05, 1.35, 1.6, 1.8, 11.84, 18.24, 25.79, 40.29, 70.04, 125.75, 126.35, 145.03, 174.6):
        fe = sec_to_f(ev_t)
        for df in (-2, -1, 0, 1, 2):
            if 1 <= fe + df <= TOTAL_FRAMES:
                cut_frames.add(fe + df)

    for frame in range(1, TOTAL_FRAMES + 1):
        t = (frame - 1) / float(FPS)

        # Accumulate continuous rotations every single frame
        music_playing = (t < 125.75) or (132.5 <= t <= 178.5)
        if music_playing:
            vinyl_angle += dt * 3.5

        blender_fast = (70.0 <= t <= 72.6) or (111.0 <= t <= 125.75)
        blender_speed = 28.0 if blender_fast else (0.0 if (125.75 <= t < 135.5) else 2.2)
        blades_angle += dt * blender_speed
        swirl_angle += dt * (9.5 if blender_fast else (0.0 if (125.75 <= t < 135.5) else 1.4))

        ticker_speed = 0.38 if (109.5 <= t <= 125.75) else 0.11
        ticker_x += dt * ticker_speed

        # Evaluate audio envelopes
        en = env_at("neon", frame)
        ef = env_at("fable", frame)
        ea = env_at("astra", frame)
        eb = env_at("bartender", frame)

        # Only insert keyframes every 2 frames OR on cut/event frames (halves fcurve memory, indistinguishable at 24fps!)
        is_key = (frame % 2 == 1) or (frame in cut_frames) or (frame == TOTAL_FRAMES)
        if not is_key:
            continue

        # --- CAMERA ---
        cloc, tloc, lens, roll = eval_camera(t)
        cam.location = cloc
        tgt.location = tloc
        direction = (Vector(tloc) - Vector(cloc)).normalized()
        q = direction.to_track_quat('-Z', 'Y')
        eul = q.to_euler('XYZ')
        if abs(roll) > 1e-5:
            # Apply local roll around camera view axis (-Z)
            eul.rotate_axis('Z', roll)
        cam.rotation_euler = eul
        cam.data.lens = lens
        cam.keyframe_insert(data_path="location", frame=frame)
        cam.keyframe_insert(data_path="rotation_euler", frame=frame)
        cam.data.keyframe_insert(data_path="lens", frame=frame)
        tgt.keyframe_insert(data_path="location", frame=frame)

        # --- LIGHTS & SIGN POWER ---
        op = neon_open_power(t)
        bsdf_open_pink.inputs["Emission Strength"].default_value = 14.0 * op
        bsdf_open_cyan.inputs["Emission Strength"].default_value = 14.0 * op
        bsdf_open_pink.inputs["Emission Strength"].keyframe_insert("default_value", frame=frame)
        bsdf_open_cyan.inputs["Emission Strength"].keyframe_insert("default_value", frame=frame)
        set_light_energy("Light_Neon_OPEN", frame, 125.0 * op)

        # Room wake-up & Beat 4 ("the lights") + Beat 5 ("Neon, lights.") surges!
        light_surge = 1.0
        if 96.3 <= t <= 97.6:
            light_surge = 1.35 + 0.2 * math.sin((t - 96.3) * 10.0)
        elif 138.8 <= t <= 140.5:
            light_surge = 1.45
        elif 125.75 <= t < 135.5:
            light_surge = 0.72  # slight dramatic dim during crash argument!
        elif 146.0 <= t <= 163.5:
            light_surge = 0.55  # cozy cinema dim while Playback Screen shines!

        pn = pendant_boot(t, 11.843)
        pf = pendant_boot(t, 18.244)
        pa = pendant_boot(t, 25.789)

        set_light_energy("Light_Pendant_Neon", frame, 145.0 * pn * light_surge)
        set_light_energy("Light_Pendant_Fable", frame, 145.0 * pf * light_surge)
        set_light_energy("Light_Pendant_Astra", frame, 145.0 * pa * light_surge)

        bsdf_bulb_neon.inputs["Emission Strength"].default_value = 18.0 * pn
        bsdf_bulb_fable.inputs["Emission Strength"].default_value = 18.0 * pf
        bsdf_bulb_astra.inputs["Emission Strength"].default_value = 18.0 * pa
        bsdf_bulb_neon.inputs["Emission Strength"].keyframe_insert("default_value", frame=frame)
        bsdf_bulb_fable.inputs["Emission Strength"].keyframe_insert("default_value", frame=frame)
        bsdf_bulb_astra.inputs["Emission Strength"].keyframe_insert("default_value", frame=frame)

        # Back-bar warm glow fades in once Bartender arrives (~36s)
        bb_mult = smoothstep((t - 12.0) / 14.0) * (0.65 if (146.0 <= t <= 163.5) else 1.0)
        if t > 174.6:
            bb_mult *= max(0.12, 1.0 - (t - 174.6) / 3.5)
        set_light_energy("Light_BackBar_Warm", frame, 145.0 * max(0.18, bb_mult) * light_surge)
        set_light_energy("Light_Front_Fill", frame, 68.0 * max(0.15, pn) * light_surge)

        # Blender spot brightens when Blender is featured or spinning
        bl_energy = 260.0 if (63.8 <= t <= 72.5 or 110.5 <= t <= 125.75) else 175.0
        set_light_energy("Light_Blender_Spot", frame, bl_energy * max(0.25, pn))
        set_light_energy("Light_Blender_Core", frame, (14.0 if blender_fast else 6.5) * max(0.2, pn))

        # --- RETRACTABLE CINEMA PLAYBACK SCREEN (Beat 6: 145.03s -> 164.0s) ---
        if t < 145.0:
            scr_z = 4.15
            scr_em = 0.02
            pb_en = 0.0
        elif t < 147.0:
            u = smoothstep((t - 145.0) / 2.0)
            scr_z = lerp(4.15, 2.52, u)
            scr_em = lerp(0.02, 1.15, smoothstep((t - 145.5) / 1.5))
            pb_en = lerp(0.0, 145.0, smoothstep((t - 145.5) / 1.5))
        elif t < 174.6:
            scr_z = 2.52
            # Gentle cinema projector flicker!
            flick = 1.0 + 0.06 * math.sin(t * 7.3) + 0.04 * math.sin(t * 13.7)
            scr_em = 1.15 * flick
            pb_en = 145.0 * flick
        else:
            scr_z = 2.52
            fade_out = max(0.0, 1.0 - (t - 174.6) / 1.5)
            scr_em = 1.15 * fade_out
            pb_en = 145.0 * fade_out

        screen_root.location.z = scr_z
        screen_root.keyframe_insert(data_path="location", index=2, frame=frame)
        bsdf_screen.inputs["Emission Strength"].default_value = scr_em
        bsdf_screen.inputs["Emission Strength"].keyframe_insert("default_value", frame=frame)
        set_light_energy("Light_Playback_Glow", frame, pb_en)

        # --- HERO PROPS ANIMATION ---
        # LED Ticker smooth scroll
        ticker_mapping.inputs["Location"].default_value[0] = ticker_x
        ticker_mapping.inputs["Location"].keyframe_insert("default_value", index=0, frame=frame)

        # Jukebox Vinyl & Kitchen Blender Blades/Swirl
        juke_vinyl.rotation_euler = (math.pi / 2.0, vinyl_angle, 0.0)
        juke_vinyl.keyframe_insert(data_path="rotation_euler", frame=frame)

        blades_rig.rotation_euler.z = blades_angle
        blades_rig.keyframe_insert(data_path="rotation_euler", index=2, frame=frame)
        swirl_rig.rotation_euler.z = swirl_angle
        swirl_rig.location.z = 1.47 + 0.022 * math.sin(t * (12.0 if blender_fast else 2.6))
        swirl_rig.keyframe_insert(data_path="rotation_euler", index=2, frame=frame)
        swirl_rig.keyframe_insert(data_path="location", index=2, frame=frame)

        # --- BARTENDER ACTING & GOAL GLASS SLIDE (40.29s) ---
        # Glass slides from Y=1.62 to Y=1.06 right around 40.0s..40.55s!
        if t < 39.95:
            gy = 1.62
        elif t < 40.55:
            gy = lerp(1.62, 1.06, smoothstep((t - 39.95) / 0.60))
        else:
            gy = 1.06
        goal_glass.location.y = gy
        goal_glass.keyframe_insert(data_path="location", index=1, frame=frame)

        # Bartender polishing glass rhythmically, then raising a toast at 159.5-164.0s!
        if 39.8 <= t <= 41.0:
            # Hand pushes the Goal Glass forward!
            push_u = math.sin(min(1.0, (t - 39.8) / 1.2) * math.pi)
            bart_hand_r.location = (0.28 * (1 - push_u) + 0.56 * push_u, -0.34 - 0.55 * push_u, 1.24)
        elif 159.5 <= t <= 165.0:
            # Celebratory toast raise!
            toast_u = smoothstep(min(1.0, (t - 159.5) / 0.8))
            bart_hand_l.location = (-0.14, -0.38, 1.32 + 0.24 * toast_u)
            bart_hand_r.location = (0.12, -0.34, 1.34)
        else:
            # Gentle circular polishing motion
            bart_hand_l.location = (-0.14, -0.32, 1.32 + 0.015 * math.sin(t * 2.5))
            bart_hand_r.location = (
                -0.10 + 0.045 * math.cos(t * 4.5),
                -0.35 + 0.03 * math.sin(t * 4.5),
                1.38 + 0.02 * math.sin(t * 4.5),
            )
        bart_hand_l.keyframe_insert(data_path="location", frame=frame)
        bart_hand_r.keyframe_insert(data_path="location", frame=frame)

        # Subtle bartender body bob when speaking
        bart_root.location.z = 0.02 * eb * math.sin(t * 9.0)
        bart_root.keyframe_insert(data_path="location", index=2, frame=frame)

        # --- CHARACTER 1: NEON (Anti-gravity hover, lip-sync, glow, acting) ---
        neon_alive = pn
        hover_z = 0.92 + (0.032 * math.sin(t * 2.4) if neon_alive > 0.2 else -0.04)
        if 12.8 <= t <= 14.2:
            # Startled float-up gasp on wake!
            hover_z += 0.07 * math.sin((t - 12.8) / 1.4 * math.pi)
        elif 133.5 <= t <= 135.5:
            # Laugh bounce!
            hover_z += 0.04 * abs(math.sin(t * 10.0))
        neon_root.location.z = hover_z

        # Body yaw: look at Bartender (38-47), reach toward Blender (67.2-71.2), shrink sideways on Crash (127-133), look up at screen (146-163)
        n_yaw = 0.32
        n_head_yaw = 0.0
        n_head_pitch = 0.0
        if 14.0 <= t <= 18.0:
            n_head_yaw = 0.38 * math.sin((t - 14.0) * 1.8)  # looking around curiously!
        elif 38.0 <= t <= 47.6:
            n_yaw = 0.72  # turned toward Bartender
        elif 47.6 <= t <= 51.0:
            n_yaw = 0.48
            n_head_yaw = 0.30  # looking at Fable & Astra ("...That's us.")
        elif 67.2 <= t <= 71.2:
            n_yaw = 0.65  # reaching right toward THE BLENDER!
            n_head_yaw = 0.25
        elif 126.2 <= t <= 133.5:
            n_yaw = 0.10
            n_head_pitch = -0.22  # looking sheepishly down at fallen camera ("...Nobody.")
            n_head_yaw = -0.18
        elif 146.5 <= t <= 163.5:
            n_yaw = 0.55
            n_head_pitch = 0.26  # gazing warmly up at glowing Playback Screen!

        neon_root.rotation_euler.z = n_yaw
        neon_head.rotation_euler = (
            n_head_pitch + 0.08 * en * math.sin(t * 11.0),
            0.05 * math.sin(t * 1.9) * neon_alive,
            n_head_yaw + 0.06 * en * math.cos(t * 7.0),
        )
        neon_halo.rotation_euler = (0.22 + 0.08 * math.sin(t * 2.1), -0.18 + 0.08 * math.cos(t * 1.7), t * 0.9)

        # Neon hands acting
        nh_l = [-0.28, -0.14, 0.30 + 0.06 * en * math.sin(t * 9.0)]
        nh_r = [0.28, -0.14, 0.30 + 0.06 * en * math.cos(t * 8.0)]
        if 32.0 <= t <= 34.8 or 94.0 <= t <= 98.5 or 123.8 <= t <= 125.6 or 138.8 <= t <= 140.4:
            # Proud enthusiastic hands raised!
            nh_l = [-0.34, -0.20, 0.52 + 0.04 * math.sin(t * 8.0)]
            nh_r = [0.34, -0.20, 0.52 + 0.04 * math.cos(t * 8.0)]
        elif 67.5 <= t <= 71.1:
            # Reaching RIGHT toward THE BLENDER — then frozen!
            ru = smoothstep(min(1.0, (t - 67.5) / 0.7))
            nh_r = [0.28 + 0.32 * ru, -0.14 + 0.12 * ru, 0.30 + 0.22 * ru]

        neon_hand_l.location = nh_l
        neon_hand_r.location = nh_r
        neon_mouth.scale = (1.0 + 0.22 * en, 1.0, 0.45 + 1.95 * en)
        b_n = blink_scale(t, 0.4, 3.8)
        neon_eye_l.scale = (1.15, 0.45, 0.85 * b_n)
        neon_eye_r.scale = (1.15, 0.45, 0.85 * b_n)

        # Neon voice-reactive tube glow!
        n_glow = (7.2 + 9.5 * en) * neon_alive
        if 33.4 <= t <= 34.7:
            n_glow *= 1.55  # "I make things GLOW!"
        bsdf_neon_pink.inputs["Emission Strength"].default_value = n_glow
        bsdf_neon_cyan.inputs["Emission Strength"].default_value = n_glow * 1.08
        bsdf_neon_pink.inputs["Emission Strength"].keyframe_insert("default_value", frame=frame)
        bsdf_neon_cyan.inputs["Emission Strength"].keyframe_insert("default_value", frame=frame)
        set_light_energy("Light_Neon_Voice", frame, (14.0 + 48.0 * en) * neon_alive)

        for obj in (neon_root, neon_head, neon_halo, neon_hand_l, neon_hand_r, neon_mouth, neon_eye_l, neon_eye_r):
            obj.keyframe_insert("location", frame=frame)
            obj.keyframe_insert("rotation_euler", frame=frame)
            obj.keyframe_insert("scale", frame=frame)

        # --- CHARACTER 2: FABLE (Warm lantern storytelling, spectacles, flame pulse) ---
        fable_alive = pf
        f_yaw = 0.0
        f_head_yaw = 0.0
        f_head_pitch = 0.0
        if 38.0 <= t <= 47.6:
            f_yaw = -0.58  # turned toward Bartender (left-back)
        elif 47.6 <= t <= 52.5:
            f_head_yaw = 0.22 * math.sin((t - 47.6) * 2.0)  # glancing between Neon & Astra
        elif 67.2 <= t <= 71.2:
            f_yaw = 0.55  # reaching right toward THE BLENDER!
            f_head_yaw = 0.28
        elif 102.5 <= t <= 105.8:
            f_head_pitch = -0.05  # wry glance straight at camera ("writing this line... right now.")
            f_head_yaw = 0.0
        elif 126.2 <= t <= 133.8:
            f_head_pitch = -0.20  # looking down wryly at fallen camera ("Names are not proof.")
            f_head_yaw = 0.16
        elif 146.5 <= t <= 163.5:
            f_yaw = 0.18
            f_head_pitch = 0.28  # gazing warmly up at Playback Screen!

        fable_root.location.z = 0.84 + (0.03 * abs(math.sin(t * 9.5)) if (133.5 <= t <= 135.5) else 0.0)
        fable_root.rotation_euler.z = f_yaw
        fable_head.rotation_euler = (
            f_head_pitch + 0.07 * ef * math.sin(t * 9.0),
            0.05 * math.sin(t * 1.4) * fable_alive + (0.10 if 103.5 <= t <= 105.5 else 0.0),
            f_head_yaw + 0.05 * ef * math.cos(t * 6.0),
        )
        # Eyebrow expressiveness (lifts on speech & deadpan on "Names are not proof")
        brow_z = 0.242 + 0.014 * ef + (0.015 if 131.8 <= t <= 133.8 else 0.0)
        fable_brow_l.location.z = brow_z
        fable_brow_r.location.z = brow_z + (0.008 if 102.5 <= t <= 105.8 else 0.0)

        fh_l = [-0.25, -0.15, 0.28 + 0.05 * ef * math.sin(t * 7.5)]
        fh_r = [0.25, -0.15, 0.28 + 0.05 * ef * math.cos(t * 6.5)]
        if 67.5 <= t <= 71.1:
            ru = smoothstep(min(1.0, (t - 67.5) / 0.7))
            fh_r = [0.25 + 0.34 * ru, -0.15 + 0.12 * ru, 0.28 + 0.22 * ru]
        elif 140.5 <= t <= 142.0:
            fh_r = [0.28, -0.22, 0.48]  # "Fable, the cue!"

        fable_hand_l.location = fh_l
        fable_hand_r.location = fh_r
        fable_mouth.scale = (1.0 + 0.18 * ef, 1.0, 0.50 + 1.65 * ef)
        fable_core.scale = (0.85 + 0.18 * ef, 0.85 + 0.18 * ef, 1.35 + 0.35 * ef + 0.06 * math.sin(t * 13.0))
        b_f = blink_scale(t, 1.7, 4.5)
        fable_eye_l.scale = (1.0, 0.5, 1.0 * b_f)
        fable_eye_r.scale = (1.0, 0.5, 1.0 * b_f)

        bsdf_fable_core.inputs["Emission Strength"].default_value = (10.0 + 14.0 * ef) * fable_alive
        bsdf_fable_glass.inputs["Emission Strength"].default_value = (1.9 + 2.0 * ef) * fable_alive
        bsdf_fable_core.inputs["Emission Strength"].keyframe_insert("default_value", frame=frame)
        bsdf_fable_glass.inputs["Emission Strength"].keyframe_insert("default_value", frame=frame)
        set_light_energy("Light_Fable_Voice", frame, (14.0 + 44.0 * ef) * fable_alive)

        for obj in (fable_root, fable_head, fable_brow_l, fable_brow_r, fable_hand_l, fable_hand_r, fable_mouth, fable_core, fable_eye_l, fable_eye_r):
            obj.keyframe_insert("location", frame=frame)
            obj.keyframe_insert("rotation_euler", frame=frame)
            obj.keyframe_insert("scale", frame=frame)

        # --- CHARACTER 3: ASTRA (Composed silver-blue architect, orbiting gold star) ---
        astra_alive = pa
        a_yaw = -0.32
        a_head_yaw = 0.0
        a_head_pitch = 0.0
        if 38.0 <= t <= 47.6:
            a_yaw = -0.82  # turned toward Bartender
        elif 47.6 <= t <= 55.3:
            a_yaw = -0.45
            a_head_yaw = -0.22  # looking toward Fable & Neon ("As long as it terminates.")
        elif 67.2 <= t <= 71.2:
            a_yaw = 0.35  # reaching right toward THE BLENDER!
            a_head_yaw = 0.22
        elif 106.2 <= t <= 109.2:
            a_head_yaw = -0.28  # dry glance at Fable ("Please don't make it longer than 3 min")
        elif 126.2 <= t <= 133.5:
            a_yaw = -0.22
            a_head_pitch = -0.18  # staring down at fallen camera ("...Who moved the camera?")
            a_head_yaw = -0.28  # glaring at Neon!
        elif 146.5 <= t <= 163.5:
            a_yaw = -0.52
            a_head_pitch = 0.25  # gazing up at Playback Screen ("180 seconds. Verified.")

        astra_root.location.z = 0.85 + (0.025 * abs(math.sin(t * 9.0)) if (133.5 <= t <= 135.5) else 0.0)
        astra_root.rotation_euler.z = a_yaw
        astra_head.rotation_euler = (
            a_head_pitch + 0.06 * ea * math.sin(t * 10.0),
            0.02 * math.sin(t * 1.2) * astra_alive,
            a_head_yaw + 0.04 * ea * math.cos(t * 6.5),
        )
        # Orbiting star spins faster during montage / speech!
        orbit_rate = 3.2 if (109.5 <= t <= 125.75) else 1.25
        astra_orbit.rotation_euler = (0.28, -0.20, t * orbit_rate * astra_alive)

        ah_l = [-0.25, -0.14, 0.30 + 0.05 * ea * math.sin(t * 8.0)]
        ah_r = [0.25, -0.14, 0.30 + 0.05 * ea * math.cos(t * 8.0)]
        if 67.5 <= t <= 71.1:
            ru = smoothstep(min(1.0, (t - 67.5) / 0.7))
            ah_r = [0.25 + 0.32 * ru, -0.14 + 0.10 * ru, 0.30 + 0.22 * ru]
        elif 71.3 <= t <= 75.0 or 136.5 <= t <= 143.8:
            # Crisp conductor / director gestures!
            ah_l = [-0.28, -0.24, 0.42 + 0.06 * math.sin(t * 6.0)]
            ah_r = [0.28, -0.24, 0.44 + 0.06 * math.cos(t * 6.0)]

        astra_hand_l.location = ah_l
        astra_hand_r.location = ah_r
        astra_mouth.scale = (1.0 + 0.20 * ea, 1.0, 0.55 + 1.85 * ea)
        b_a = blink_scale(t, 2.9, 4.9)
        astra_eye_l.scale = (1.0, 1.0, 1.0 * b_a)
        astra_eye_r.scale = (1.0, 1.0, 1.0 * b_a)

        bsdf_astra_eye.inputs["Emission Strength"].default_value = (8.0 + 8.5 * ea) * astra_alive
        bsdf_astra_eye.inputs["Emission Strength"].keyframe_insert("default_value", frame=frame)
        set_light_energy("Light_Astra_Voice", frame, (12.0 + 38.0 * ea) * astra_alive)

        for obj in (astra_root, astra_head, astra_orbit, astra_hand_l, astra_hand_r, astra_mouth, astra_eye_l, astra_eye_r):
            obj.keyframe_insert("location", frame=frame)
            obj.keyframe_insert("rotation_euler", frame=frame)
            obj.keyframe_insert("scale", frame=frame)

    # Set camera F-curve interpolation to LINEAR on exact cut transitions so cuts snap cleanly without whip-smear!
    if cam.animation_data and cam.animation_data.action:
        # Blender 5.x layered actions or legacy fcurves — handle both gracefully
        action = cam.animation_data.action
        fcurves = []
        if hasattr(action, "fcurves"):
            fcurves = list(action.fcurves)
        elif hasattr(action, "layers"):
            for layer in action.layers:
                for strip in layer.strips:
                    for bag in strip.channelbags:
                        fcurves.extend(bag.fcurves)
        for fc in fcurves:
            for kp in fc.keyframe_points:
                if int(round(kp.co[0])) in cut_frames:
                    kp.interpolation = 'LINEAR'

    # Set frame 1800 (mid-story) as preview frame in viewport, save animated blend!
    scene.frame_set(1800)
    bpy.ops.wm.save_as_mainfile(filepath=ANIM_BLEND)
    return {
        "saved": ANIM_BLEND,
        "frames": TOTAL_FRAMES,
        "fps": FPS,
        "shots": len(SHOTS),
    }


if __name__ == "__main__":
    res = animate_all()
    print("Animated Bar 4:", res)
