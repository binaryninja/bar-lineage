#!/usr/bin/env python3
"""
Animate all 49 shots (4,320 frames @ 24fps, 180.000s) of 'MAKE A WISH' in Blender 5.3.
- Loads /d1/bar6/blender/bar6_master.blend
- Encodes all 49 shots, Tray X travel, Fan 1/2/3 rotors & oscillation, Wind-Order Physics,
  Dual-Cone Gold/Blue Flame + Smoke Ribbon, Articulated Neon/Fable/Astra acting,
  Jeremy cuff/hand/match, Crown bob, Flyaway Napkin, Awning/Hand/Child gobos, and
  Quaternion-continuous Camera Choreography!
- Optionally syncs speaking micro-acting directly to /d1/bar6/audio/timings.json (or timing.json)
  whenever present!
- Saves /d1/bar6/blender/bar6_animated.blend and /d1/bar6/shots/manifest.json.
"""
import bpy
import json
import math
import os
from mathutils import Vector, Euler, Quaternion

MASTER_BLEND = "/d1/bar6/blender/bar6_master.blend"
ANIM_BLEND = "/d1/bar6/blender/bar6_animated.blend"
MANIFEST_OUT = "/d1/bar6/shots/manifest.json"
FPS = 24
TOTAL_FRAMES = 4320


def clamp(v, lo=0.0, hi=1.0):
    return max(lo, min(hi, v))


def lerp(a, b, t):
    return a + (b - a) * clamp(t, 0.0, 1.0)


def smoothstep(t):
    t = clamp(t, 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def ease_out(t):
    t = clamp(t, 0.0, 1.0)
    return 1.0 - (1.0 - t) ** 3


def ease_in_out(t):
    t = clamp(t, 0.0, 1.0)
    return 0.5 - 0.5 * math.cos(math.pi * t)


def t_to_f(sec):
    """One-based Blender frame index (0.0s -> f1, 180.0s -> f4320)."""
    return max(1, min(TOTAL_FRAMES, int(round(sec * FPS)) + 1))


def f_to_t(frame):
    """Exact time in seconds at frame start (f1 -> 0.0s)."""
    return (frame - 1) / float(FPS)


# ---------------------------------------------------------------------------
# Locked 49-Shot Table (incorporating all Codex review.iter1.md fixes!)
# ---------------------------------------------------------------------------
SHOTS = [
    # Beat 1: The Sundae Bar (0:00–0:10)
    ("S01", 1, 0.0, 5.0, "PIER", "Kiosk push-in on TX_Board_A"),
    ("S02", 1, 5.0, 10.0, "CRANE", "Crane down from board, sweep counter to sleeping sundae"),
    # Beat 2: Wake-up (0:10–0:26)
    ("S03", 2, 10.0, 12.5, "MATCH", "Matchbox macro + 5 spent matches + strike at 12.0s"),
    ("S04", 2, 12.5, 15.0, "FLAME", "Wick catches at 13.5s, warm glow wakes sleepers"),
    ("S05", 2, 15.0, 17.5, "NEON_CU", "Neon pops open at 15.2s"),
    ("S06", 2, 17.5, 20.0, "FABLE_CU", "Fable unfurls and sneezes sprinkles at 18.8s"),
    ("S07", 2, 20.0, 23.5, "ASTRA_CU", "Astra tips out of vanilla scoop with drip"),
    ("S08", 2, 23.5, 26.0, "THREE_HAND", "Three-shot + Jeremy hand shadow & cuff"),
    # Beat 3: The goal (0:26–0:42)
    ("S09", 3, 26.0, 30.0, "TRAY_BELT", "Jeremy slides tray onto belt, belt starts at 28.0s"),
    ("S10", 3, 30.0, 34.5, "THE_POINT", "Reverse over coupe, finger rack-focus to crown"),
    ("S11", 3, 34.5, 38.0, "MAP", "MAP #1: full counter, 3 fans, crown"),
    ("S12", 3, 38.0, 42.0, "FANPOV", "Low FAN_1 POV looming over approaching trio"),
    # Beat 4: First fan, Neon solo (0:42–0:58)
    ("S13", 4, 42.0, 46.0, "TRAVEL", "Astra ticks flap 3x; Neon hops to fan rim"),
    ("S14", 4, 46.0, 49.0, "NEON_FAN1", "Neon plants solo against FAN_1 and preens"),
    ("S15", 4, 49.0, 51.5, "FLAME", "Wind-order lesson #1: wrapper -> whistle -> lean"),
    ("S16", 4, 51.5, 53.5, "BLOWN_AWAY", "Gust 51.6s blows Neon into whipped cream"),
    ("S17", 4, 53.5, 58.0, "MOUSTACHE", "Neon cream moustache CU + Astra eyebrow flap"),
    # Beat 5: Collision (0:58–1:19)
    ("S18", 5, 58.0, 61.0, "MAP", "MAP #2: approaching pulsing FAN_2"),
    ("S19", 5, 61.0, 63.0, "NEON_DIVE", "Neon dives front-center ahead of Astra"),
    ("S20", 5, 63.0, 65.0, "FABLE_CU", "Fable hears whistle, tries to warn them"),
    ("S21", 5, 65.0, 67.0, "FIGHT_1", "Two-shot: Neon canopy collides with Astra sail"),
    ("S22", 5, 67.0, 69.0, "FIGHT_2", "Reverse two-shot: shoving match"),
    ("S23", 5, 69.0, 71.0, "SANDWICH", "Three-shot: Fable squeezed between them"),
    ("S24", 5, 71.0, 73.0, "FLINCH", "Fable CU: snap-shut flinch + sugar puff at 72.6s"),
    ("S25", 5, 73.0, 75.0, "FLAME", "Flame flattens to trembling blue bead at 75.0s"),
    ("S26", 5, 75.0, 79.0, "FREEZE", "Locked three-shot freeze mid-collision"),
    # Beat 6: Low point (1:19–1:32)
    ("S27", 6, 79.0, 92.0, "FLAME_LOW", "Locked-off 13s blue bead macro, whispered contrition"),
    # Beat 7: The turn (1:32–1:50)
    ("S28", 7, 92.0, 95.0, "WHISTLE", "Fable unfolds at 92.2s, clear whistle on G at 93.6s"),
    ("S29", 7, 95.0, 99.5, "FABLE_CU", "Fable demonstrates whistle + doesn't flinch at 99.0s"),
    ("S30", 7, 99.5, 103.0, "ASTRA_PLAN", "Astra sets shield flap cleanly at 35 deg"),
    ("S31", 7, 103.0, 107.0, "OVERLAP", "Two-shot: Neon tucks canopy rim behind Astra sail"),
    ("S32", 7, 107.0, 110.0, "FLAME_POCKET", "Still pocket: wrapper limp, flame regrows gold"),
    # Beat 8: The crossing (1:50–2:18)
    ("S33", 8, 110.0, 114.0, "MAP", "MAP #3: oscillating FAN_3 ahead"),
    ("S34", 8, 114.0, 116.0, "TRAVEL", "Swap 1: revolving-door rotation left"),
    ("S35", 8, 116.0, 118.5, "TRAVEL", "Swap 2: reverse rotation right"),
    ("S36", 8, 118.5, 123.0, "DANCING", "Tight three-shot: Neon 360 spin ('We're dancing!')"),
    ("S37", 8, 123.0, 138.0, "CROSSING", "Unbroken 15s orbiting take past FAN_3 (2:08.25) to crown"),
    # Beat 9: Arrival and reversal (2:18–2:36)
    ("S38", 9, 138.0, 141.5, "MAP", "MAP #4: belt stops at X=+1.55 under crown, celebration"),
    ("S39", 9, 141.5, 146.0, "CELEBRATE", "Three-shot celebration -> child crown shadow at 144.5s"),
    ("S40", 9, 146.0, 148.0, "INHALE", "Low behind coupe toward crown; inhale -> close ranks!"),
    ("S41", 9, 148.0, 151.0, "BLOCKED_BLOW", "Side three-shot: blow 148.2s blocked! Napkin flies!"),
    ("S42", 9, 151.0, 156.0, "REFRAME", "Higher 50mm: Jeremy cuff & gentle hand shadow"),
    # Beat 10: Letting go (2:36–2:49)
    ("S43", 10, 156.0, 159.0, "FABLE_LETGO", "Fable CU: folds gently flat & steps aside"),
    ("S44", 10, 159.0, 161.5, "ASTRA_LETGO", "Astra CU: sail lowers, flap folds, slides aside"),
    ("S45", 10, 161.5, 165.0, "NEON_ALONE", "Over flame to Neon alone still shielding"),
    ("S46", 10, 165.0, 169.0, "CANOPY_CLOSE", "Neon CU: slow canopy close 80->0 deg (166.5-168.8s)"),
    # Beat 11: The wish and coda (2:49–3:00)
    ("S47", 11, 169.0, 173.0, "THE_WISH", "Locked side shot: blow 171.4s, flame out 171.8s, smoke rises"),
    ("S48", 11, 173.0, 178.0, "CODA_DROWSE", "Three lean drowsing in sunlit smoke; tilt starts at 177.2s"),
    ("S49", 11, 178.0, 180.0, "FINAL_BOARD", "Tilt settles by 178.2s on TX_Board_B ('...and make a wish.')"),
]


# ---------------------------------------------------------------------------
# Piecewise Linear Evaluation Helpers
# ---------------------------------------------------------------------------
TRAY_X_KEYS = [
    (0.0, -1.70),
    (26.2, -1.70),
    (27.2, -1.60),
    (28.0, -1.60),
    (51.6, -0.80),
    (58.0, -0.58),
    (75.0, 0.00),
    (110.0, 0.25),
    (123.0, 0.55),
    (138.0, 1.55),
    (180.0, 1.55),
]


def eval_piecewise(t, keys):
    if t <= keys[0][0]:
        return keys[0][1]
    if t >= keys[-1][0]:
        return keys[-1][1]
    for i in range(len(keys) - 1):
        t0, v0 = keys[i]
        t1, v1 = keys[i + 1]
        if t0 <= t <= t1:
            if t1 == t0:
                return v1
            return v0 + (v1 - v0) * ((t - t0) / (t1 - t0))
    return keys[-1][1]


def load_dialogue_activity():
    """Load Fable's audio/timings.json (if available) to drive subtle speaking-beat bounces."""
    candidates = [
        "/d1/bar6/audio/dialogue/timings.json",
        "/d1/bar6/audio/timings.json",
        "/d1/bar6/audio/timing.json",
    ]
    spans = {"neon": [], "fable": [], "astra": [], "jeremy": []}
    used = None
    for p in candidates:
        if os.path.exists(p):
            used = p
            try:
                data = json.load(open(p))
                lines = data.get("lines") or data.get("dialogue") or (data if isinstance(data, list) else [])
                for ln in lines:
                    spk = str(ln.get("speaker", "")).strip().lower()
                    if spk in ("user", "jeremy"):
                        spk = "jeremy"
                    if spk not in spans:
                        continue
                    words = ln.get("words") or []
                    if words:
                        for w in words:
                            s = float(w.get("start", w.get("start_s", 0.0)))
                            e = float(w.get("end", w.get("end_s", s + 0.2)))
                            spans[spk].append((s, e))
                    else:
                        s = float(ln.get("start", ln.get("start_s", 0.0)))
                        e = float(ln.get("end", ln.get("end_s", s + 1.0)))
                        spans[spk].append((s, e))
            except Exception as exc:
                print("Warning reading timings json:", exc)
            break
    return spans, used


def is_speaking(t, spk_spans):
    for s, e in spk_spans:
        if s <= t <= e:
            mid = 0.5 * (s + e)
            half = max(0.05, 0.5 * (e - s))
            return 1.0 - abs(t - mid) / half
    return 0.0


# ---------------------------------------------------------------------------
# Wind, Flame, Fan & Character State Evaluator at exact time t (0..180s)
# ---------------------------------------------------------------------------
def eval_wind_and_flame(t):
    """
    Returns dict with:
      wind (0..1), wind_az (deg, 0=fan -Y, 90=child blow -X, -90=child inhale +X),
      wrapper_amp (0..1), fable_whistle (0..1),
      flame_scale (0..1.15), flame_blue (0..1), flame_lean_deg, flame_az_deg,
      flame_light_w, smoke_opacity (0..1)
    """
    wind = 0.06
    wind_az = 0.0
    wrapper_amp = 0.08
    fable_whistle = 0.0

    # Key fan gust centers (where gust hits flame at t_g; wrapper starts t_g-0.8, whistle t_g-0.4!)
    # Fan 1 gusts
    fan_gusts = [
        (50.4, 0.45, True),   # S15 lesson #1
        (51.6, 0.95, True),   # S16 Neon blown away!
        # Fan 2 pulses (every 2.14s during collision, then 4.28s during low point!)
        (59.6, 0.55, True),
        (61.8, 0.62, True),
        (64.0, 0.68, True),   # S20 Fable hears
        (66.2, 0.72, True),
        (68.4, 0.72, True),
        (70.5, 0.75, True),
        (72.6, 0.78, False),  # Fable flinches & shuts!
        (78.2, 0.52, False),  # S26 freeze pulse (no whistle!)
        (82.5, 0.56, False),  # S27 pulse 1 (no whistle!)
        (86.8, 0.56, False),  # S27 pulse 2 (no whistle!)
        # Beat 7 turn (Fable open again at 92.2!)
        (94.0, 0.52, True),   # S28 clear whistle at 93.6!
        (99.0, 0.55, True),   # S29 gust on "blows"!
        # Beat 8 crossing (Fan 3 oscillating, every bar = 2.14s!)
        (115.0, 0.60, True),  # S34 Swap 1
        (118.0, 0.60, True),  # S35 Swap 2
        (121.0, 0.62, True),  # S36 Dancing
    ]
    # Add 7 bar gusts during unbroken S37 crossing (123.0..138.0)
    for k in range(7):
        fan_gusts.append((124.2 + k * 2.14, 0.65, True))

    for tg, amp, allow_whistle in fan_gusts:
        # 1) Wrapper flutters starting at tg - 0.8s
        dt_w = t - (tg - 0.8)
        if -0.1 <= dt_w <= 1.2:
            env = math.exp(-((dt_w - 0.35) / 0.42) ** 2)
            wrapper_amp = max(wrapper_amp, amp * env)
        # 2) Fable top-fold whistle vibrates at tg - 0.4s (ONLY when Fable is open!)
        if allow_whistle and not (72.6 <= t < 92.2):
            dt_f = t - (tg - 0.4)
            if -0.15 <= dt_f <= 0.55:
                env = math.exp(-((dt_f - 0.12) / 0.18) ** 2)
                fable_whistle = max(fable_whistle, amp * env)
        # 3) Gust hits flame & characters at tg
        dt_g = t - tg
        if -0.15 <= dt_g <= 0.85:
            env = math.exp(-((dt_g - 0.15) / 0.28) ** 2)
            wind = max(wind, amp * env)

    # Fan 1 steady breeze while passing Fan 1 (45..54s)
    if 45.0 <= t <= 54.0:
        wind = max(wind, 0.32)

    # Fan 3 oscillation azimuth during Beat 8 (110..138s)
    if 110.0 <= t <= 138.0:
        wind_az = 40.0 * math.sin(2.0 * math.pi * (t - 110.0) / 4.28)

    # S32 Still Pocket proof: wrapper goes completely limp at 107.0..110.0
    if 107.0 <= t <= 110.2:
        wrapper_amp = 0.02
        wind = 0.04

    # Child's breaths (exempt from fan whistle!)
    # 1) First inhale (146.0..147.4, pulling toward crown +X => az=-90)
    if 146.0 <= t <= 147.8:
        env = math.sin(math.pi * clamp((t - 146.0) / 1.6))
        wind = max(wind, 0.45 * env)
        wrapper_amp = max(wrapper_amp, 0.75 * env)
        wind_az = -90.0
    # 2) First blocked blow (148.2..149.6, from crown toward -X => az=+90)
    if 148.0 <= t <= 149.8:
        env = math.sin(math.pi * clamp((t - 148.1) / 1.4))
        wind = max(wind, 1.0 * env)
        wrapper_amp = max(wrapper_amp, 1.0 * env)
        wind_az = 90.0
    # 3) Final birthday wish inhale (170.9..171.35) & blow-out (171.4..172.3)
    if 170.85 <= t <= 171.38:
        env = math.sin(math.pi * clamp((t - 170.85) / 0.50))
        wind = max(wind, 0.48 * env)
        wrapper_amp = max(wrapper_amp, 0.65 * env)
        wind_az = -90.0
    elif 171.38 < t <= 172.5:
        env = math.sin(math.pi * clamp((t - 171.38) / 0.95))
        wind = max(wind, 1.0 * env)
        wrapper_amp = max(wrapper_amp, 0.95 * env)
        wind_az = 90.0

    # --- Flame state across all 11 beats ---
    flame_scale = 0.0
    flame_blue = 0.0
    if t < 13.45:
        flame_scale = 0.0
    elif t < 14.0:
        # Wick catches at 13.5s with joyful 1.15 overshoot -> 1.0!
        u = (t - 13.45) / 0.55
        flame_scale = 1.15 * math.sin(min(1.0, u * 1.4) * math.pi * 0.5) if u < 0.6 else lerp(1.15, 1.0, (u - 0.6) / 0.4)
    elif t < 51.5:
        flame_scale = 1.0
    elif t < 53.4:
        # S16 dip when Neon gets blown away
        u = clamp((t - 51.6) / 1.8)
        dip = math.sin(math.pi * u)
        flame_scale = 1.0 - 0.30 * dip
    elif t < 73.1:
        flame_scale = 1.0
    elif t < 75.0:
        # S25: Fable's flinch puff flattens & shrinks flame to trembling BLUE BEAD at 75.0s!
        u = ease_in_out((t - 73.1) / 1.9)
        flame_scale = lerp(1.0, 0.28, u)
        flame_blue = u
    elif t < 107.5:
        # Low point & turn: trembling blue bead (dips extra low on S27 pulses!)
        wobble = 0.045 * math.sin(t * 17.0) + 0.025 * math.cos(t * 29.0)
        dip = 0.0
        for tp in (78.2, 82.5, 86.8, 94.0):
            if abs(t - tp) < 0.5:
                dip = max(dip, 0.11 * math.exp(-((t - tp) / 0.22) ** 2))
        flame_scale = max(0.14, 0.29 + wobble - dip)
        flame_blue = 1.0
    elif t < 109.5:
        # S32: Flame regrows triumphantly from blue bead back to warm gold (107.5..109.5)!
        u = ease_out((t - 107.5) / 2.0)
        flame_scale = lerp(0.28, 1.04, u)
        flame_blue = 1.0 - u
    elif t < 171.68:
        # Healthy golden flame through crossing, arrival, blocked blow, and letting go!
        flame_scale = 1.0 + 0.03 * math.sin(t * 11.0)
        flame_blue = 0.0
    elif t < 171.85:
        # S47: Flame goes out at exactly 2:51.8 (f4124)!
        u = (t - 171.68) / 0.17
        flame_scale = lerp(1.0, 0.0, u)
        flame_blue = u * 0.6
    else:
        flame_scale = 0.0

    # Flame lean driven by wind (except when shielded by the overlap pocket!)
    shielded = (
        (46.0 <= t <= 49.5)  # Neon solo lee working
        or (107.0 <= t <= 138.0)  # Overlap pocket + crossing!
        or (147.0 <= t <= 156.0)  # Blocked blow wall!
    )
    eff_wind = wind * (0.14 if shielded else 1.0)
    if 73.1 <= t <= 74.2:
        eff_wind = 1.1  # dramatic 65-deg flatten from Fable's flinch puff!
    flame_lean = eff_wind * 52.0 + 4.0 * math.sin(t * 9.5)

    # Flame point light energy (calibrated for miniature 5cm scale!)
    flame_light_w = 0.36 * clamp(flame_scale, 0.0, 1.2) * (0.18 if flame_blue > 0.7 else 1.0)

    # Sunlit smoke ribbon opacity (rises cleanly right after flame-out at 171.8s!)
    smoke_opacity = 0.0
    if t >= 171.8:
        smoke_opacity = clamp((t - 171.8) / 0.5) * 0.92

    return {
        "wind": wind,
        "wind_az": wind_az,
        "wrapper_amp": wrapper_amp,
        "fable_whistle": fable_whistle,
        "flame_scale": flame_scale,
        "flame_blue": flame_blue,
        "flame_lean": flame_lean,
        "flame_light_w": flame_light_w,
        "smoke_opacity": smoke_opacity,
    }


def eval_characters(t, wf, spk_spans):
    """Compute exact poses (local tray coords, open/spread/sail/flap, lid scale, acting tilt) for Neon, Fable, Astra."""
    # Speaking bounce signals
    sp_n = is_speaking(t, spk_spans["neon"])
    sp_f = is_speaking(t, spk_spans["fable"])
    sp_a = is_speaking(t, spk_spans["astra"])

    # Defaults (awake around the sundae!)
    n_pos = Vector((-0.072, -0.008, 0.145))
    f_pos = Vector((0.014, 0.048, 0.156))
    a_pos = Vector((0.064, -0.022, 0.158))

    n_rot = Vector((0.0, 0.0, 0.18))   # facing slightly inward/camera
    f_rot = Vector((0.0, 0.0, 0.0))
    a_rot = Vector((0.0, 0.0, -0.22))

    neon_open = 76.0      # deg (0=closed, 80=wide open)
    fable_spread = 0.65   # 0..1
    astra_sail = 1.0      # 0..1
    astra_flap = 0.0      # 0..1

    n_lid = 0.02
    f_lid = 0.02
    a_lid = 0.02
    n_moust = 0.0         # cream moustache scale (0 or 1)
    a_drip_z = 0.022      # vanilla drip height on Astra bow
    a_drip_vis = 0.0
    sneeze_t = 0.0
    puff_t = 0.0
    n_squash = 1.0
    a_mast_tilt = 0.0

    # --- Beat 1 & 2: Asleep -> Wake-up (0..26s) ---
    if t < 15.2:
        # Neon asleep leaning on wafer, canopy shut, lids closed
        n_pos = Vector((-0.070, 0.004, 0.140))
        n_rot = Vector((0.0, math.radians(-22), 0.15))
        neon_open = 4.0
        n_lid = 1.0
    elif t < 15.6:
        # Neon pops open 0 -> 85 -> 80 deg with bouncy stem!
        u = (t - 15.2) / 0.4
        neon_open = lerp(4.0, 86.0, min(1.0, u * 1.4)) if u < 0.7 else lerp(86.0, 80.0, (u - 0.7) / 0.3)
        n_rot = Vector((0.0, math.radians(lerp(-22, 6, ease_out(u))), 0.18))
        n_squash = 1.0 + 0.18 * math.sin(u * math.pi)
        n_lid = lerp(1.0, 0.02, min(1.0, u * 2.0))
    elif t < 26.0:
        neon_open = 78.0 + 3.0 * math.sin(t * 4.0)

    if t < 17.6:
        # Fable closed flat on cream swirl, asleep
        f_pos = Vector((0.008, 0.032, 0.150))
        f_rot = Vector((math.radians(68), 0.0, 0.15))
        fable_spread = 0.02
        f_lid = 1.0
    elif t < 18.5:
        # Fable unfurls & rises end-over-end onto coupe rim!
        u = ease_out((t - 17.6) / 0.9)
        f_pos = Vector((lerp(0.008, 0.014, u), lerp(0.032, 0.048, u), lerp(0.150, 0.156, u) + 0.015 * math.sin(u * math.pi)))
        f_rot = Vector((math.radians(lerp(68, 0, u)), 0.0, lerp(0.15, 0.0, u)))
        fable_spread = lerp(0.02, 0.65, u)
        f_lid = lerp(1.0, 0.02, min(1.0, u * 1.8))
    elif 18.75 <= t <= 19.35:
        # Fable sneezes sprinkles at 18.8s!
        u = (t - 18.75) / 0.60
        fable_spread = 0.20 if u < 0.35 else lerp(0.20, 0.65, (u - 0.35) / 0.65)
        f_rot = Vector((math.radians(-18 * math.sin(u * math.pi)), 0, 0))
        sneeze_t = clamp((t - 18.80) / 0.45)

    if t < 20.2:
        # Astra half-sunk in vanilla scoop, sail folded, asleep
        a_pos = Vector((0.052, -0.024, 0.132))
        a_rot = Vector((math.radians(-65), 0.0, -0.20))
        astra_sail = 0.02
        a_lid = 1.0
    elif t < 21.1:
        # Astra tips up out of vanilla scoop!
        u = ease_out((t - 20.2) / 0.9)
        a_pos = Vector((lerp(0.052, 0.064, u), -0.022, lerp(0.132, 0.158, u)))
        a_rot = Vector((math.radians(lerp(-65, 0, u)), 0.0, -0.22))
        astra_sail = ease_out(u)
        a_lid = lerp(1.0, 0.02, min(1.0, u * 1.8))
        a_drip_vis = 1.0
        a_drip_z = lerp(0.024, 0.012, u)
    elif t < 23.0:
        a_drip_vis = 1.0
        a_drip_z = lerp(0.012, -0.008, clamp((t - 21.1) / 1.6))
        a_mast_tilt = math.radians(-12.0)  # skeptical tilt!

    # S08: All three lean back looking up at Jeremy's hand shadow (23.3..26.0)
    if 23.3 <= t <= 26.0:
        u = math.sin(math.pi * clamp((t - 23.3) / 2.7))
        n_rot.x += math.radians(-12 * u)
        f_rot.x += math.radians(-12 * u)
        a_rot.x += math.radians(-12 * u)

    # --- Beat 3: The Goal (26..42s) ---
    if 36.2 <= t <= 38.0:
        # Neon pops proudly on "Easy!"
        neon_open = 82.0
        n_pos.z += 0.010 * abs(math.sin((t - 36.2) * 8.0))
    if 39.2 <= t <= 42.0:
        # S12 FAN POV: Fable shrinks pleats to 0.3 on "Those are fans."
        fable_spread = 0.30
        if t >= 40.8:
            # Neon cheerfully bumps Fable on "So are you!"
            bump = math.sin(math.pi * clamp((t - 40.8) / 0.7))
            n_pos.x += 0.022 * bump
            n_rot.y += math.radians(12 * bump)

    # --- Beat 4: First fan, Neon solo (42..58s) ---
    if 42.0 <= t < 46.0:
        # S13: Astra ticks flap 3x toward fans; Neon hops to fan-side rim!
        u = (t - 42.0) / 4.0
        if 43.2 <= t <= 45.4:
            astra_flap = 0.55 * abs(math.sin((t - 43.2) * math.pi * 1.4))
        hop_u = clamp((t - 43.5) / 2.3)
        n_pos = Vector((lerp(-0.072, -0.012, hop_u), lerp(-0.008, 0.056, hop_u), 0.152 + 0.026 * abs(math.sin(hop_u * 3 * math.pi))))
        n_rot.z = lerp(0.18, math.radians(165), hop_u)  # turning to face FAN_1 (+Y)!
    elif 46.0 <= t < 51.5:
        # S14-S15: Neon plants solo facing FAN_1 & preens with 30-deg twirl
        n_pos = Vector((-0.012, 0.056, 0.152))
        n_rot.z = math.radians(165) + 0.52 * math.sin((t - 46.0) * 3.5)
        neon_open = 80.0
        f_pos = Vector((0.052, 0.036, 0.156))
    elif 51.5 <= t < 53.5:
        # S16: Gust at 51.6s blows Neon backward into the whipped cream!
        u = clamp((t - 51.6) / 1.2)
        if u < 1.0:
            arc = math.sin(math.pi * u)
            n_pos = Vector((lerp(-0.012, -0.024, u), lerp(0.056, -0.022, u), lerp(0.152, 0.142, u) + 0.085 * arc))
            n_rot = Vector((math.radians(-42 * arc), math.radians(24 * arc), lerp(math.radians(165), 0.12, u)))
            neon_open = 86.0
        else:
            # Splat into cream at 52.8s!
            n_pos = Vector((-0.024, -0.022, 0.136))
            n_squash = 0.76
            neon_open = 62.0
        # Astra flips flap shut over own face!
        astra_flap = 0.95
        f_pos = Vector((0.052, 0.036, 0.156))
    elif 53.5 <= t < 58.0:
        # S17: Neon pops up wearing whipped-cream moustache! Astra flicks eyebrow on "Noted."
        u = ease_out(clamp((t - 53.6) / 0.45))
        n_pos = Vector((-0.024, -0.022, lerp(0.136, 0.150, u)))
        n_rot = Vector((0.0, math.radians(-6), 0.08))
        neon_open = 55.0 if t < 56.8 else lerp(55.0, 34.0, (t - 56.8) / 1.2)
        n_moust = 1.0
        if 56.2 <= t <= 57.3:
            astra_flap = 0.65 * math.sin(math.pi * clamp((t - 56.2) / 0.8))
        f_pos = Vector((0.054, 0.032, 0.156))

    # --- Beat 5: Collision (58..79s) ---
    elif 58.0 <= t < 61.0:
        # S18: Astra slides to fan side with flap out! Neon still moustached in cream
        u = ease_out((t - 58.0) / 2.2)
        a_pos = Vector((lerp(0.064, 0.015, u), lerp(-0.022, 0.054, u), 0.158))
        astra_flap = lerp(0.0, 0.85, u)
        n_pos = Vector((-0.032, -0.018, 0.148))
        n_moust = 1.0
        f_pos = Vector((-0.062, 0.028, 0.156))
    elif 61.0 <= t < 65.0:
        # S19-S20: Neon hops out of cream right in front of Astra! Fable listens wide open (0.9)
        u = ease_out(clamp((t - 61.1) / 1.1))
        n_pos = Vector((lerp(-0.032, -0.008, u), lerp(-0.018, 0.050, u), 0.152 + 0.035 * math.sin(u * math.pi)))
        neon_open = 80.0
        n_moust = 1.0
        a_pos = Vector((0.018, 0.054, 0.158))
        astra_flap = 0.85
        f_pos = Vector((-0.062, 0.026, 0.156))
        fable_spread = 0.90
    elif 65.0 <= t < 69.0:
        # S21-S22: Edge fight! Neon & Astra collide and shove back & forth!
        shove = math.sin((t - 65.0) * 6.5)
        n_pos = Vector((-0.012 + 0.014 * shove, 0.048, 0.152))
        a_pos = Vector((0.016 + 0.014 * shove, 0.052, 0.158))
        n_rot = Vector((0, math.radians(14 * shove), 0.15 * shove))
        a_rot = Vector((0, math.radians(-12 * shove), -0.18 * shove))
        a_mast_tilt = math.radians(16 * shove)
        neon_open = 80.0
        astra_flap = 0.95
        n_moust = 1.0
        f_pos = Vector((-0.056, 0.024, 0.156))
        fable_spread = 0.90
    elif 69.0 <= t < 71.0:
        # S23: Fable steps between them and gets squeezed!
        u = ease_out((t - 69.0) / 1.4)
        f_pos = Vector((lerp(-0.056, 0.002, u), lerp(0.024, 0.046, u), 0.156))
        fable_spread = lerp(0.90, 0.38, u)
        n_pos = Vector((-0.026, 0.044, 0.152))
        a_pos = Vector((0.028, 0.046, 0.158))
        n_moust = 1.0
        astra_flap = 0.85
    elif 71.0 <= t < 73.0:
        # S24: THE FLINCH at 72.6s! Fable snaps pleats 0.38 -> 0.0 in 2 frames, firing sugar puff!
        n_pos = Vector((-0.030, 0.044, 0.152))
        a_pos = Vector((0.032, 0.046, 0.158))
        f_pos = Vector((0.002, 0.046, 0.156))
        n_moust = 1.0
        astra_flap = 0.85
        if t < 72.58:
            fable_spread = 0.40
        else:
            u = clamp((t - 72.58) / 0.10)
            fable_spread = lerp(0.40, 0.01, u)
            f_rot.x = math.radians(-14 * math.sin(u * math.pi))
            puff_t = clamp((t - 72.60) / 0.45)
    elif 73.0 <= t < 79.0:
        # S25-S26: Frozen mid-collision around the shrinking blue bead!
        n_pos = Vector((-0.034, 0.042, 0.150))
        f_pos = Vector((0.002, 0.048, 0.156))
        a_pos = Vector((0.036, 0.044, 0.158))
        n_rot = Vector((0, math.radians(10), 0.22))
        a_rot = Vector((0, math.radians(-8), -0.25))
        neon_open = 74.0
        fable_spread = 0.01
        astra_flap = 0.70
        n_moust = 0.75

    # --- Beat 6: Low point (79..92s) ---
    elif 79.0 <= t < 92.0:
        # S27: Slowly untangle by millimetres; wince on pulses 82.5 & 86.8; lower canopy/sail from 89s
        u = (t - 79.0) / 13.0
        n_pos = Vector((lerp(-0.042, -0.064, u), lerp(0.040, 0.018, u), 0.148))
        f_pos = Vector((0.002, 0.052, 0.156))
        a_pos = Vector((lerp(0.042, 0.064, u), lerp(0.040, 0.018, u), 0.158))
        fable_spread = 0.02
        # Wince on gusts
        wince = 0.0
        for tp in (82.5, 86.8):
            if abs(t - tp) < 0.45:
                wince = max(wince, math.exp(-((t - tp) / 0.18) ** 2))
        n_rot.x = math.radians(-9 * wince)
        f_rot.x = math.radians(-9 * wince)
        a_rot.x = math.radians(-9 * wince)
        if t >= 89.0:
            cu = clamp((t - 89.0) / 3.0)
            neon_open = lerp(70.0, 42.0, cu)
            astra_sail = lerp(1.0, 0.65, cu)
            astra_flap = lerp(0.55, 0.15, cu)
        else:
            neon_open = 70.0
            astra_flap = 0.55

    # --- Beat 7: The turn (92..110s) ---
    elif 92.0 <= t < 99.5:
        # S28-S29: Fable deliberately unfolds at 92.2..93.0, sings whistle at 93.6 & 98.6, doesn't flinch!
        n_pos = Vector((-0.064, 0.018, 0.148))
        f_pos = Vector((0.004, 0.052, 0.156))
        a_pos = Vector((0.064, 0.018, 0.158))
        fu = ease_out(clamp((t - 92.2) / 0.8))
        fable_spread = lerp(0.02, 0.82, fu)
        neon_open = 48.0
        astra_sail = 0.78
        if t >= 93.6:
            # Neon turns head toward Fable on the whistle!
            n_rot.z = lerp(0.18, -0.35, clamp((t - 93.6) / 0.5))
    elif 99.5 <= t < 103.0:
        # S30: Astra sets flap cleanly at 35 deg toward FAN_2!
        n_pos = Vector((-0.064, 0.018, 0.148))
        f_pos = Vector((0.008, 0.054, 0.156))
        u = ease_out(clamp((t - 100.5) / 1.4))
        a_pos = Vector((lerp(0.064, 0.034, u), lerp(0.018, 0.048, u), 0.158))
        astra_sail = lerp(0.78, 1.0, u)
        astra_flap = lerp(0.15, 0.88, clamp((t - 101.2) / 0.8))
        fable_spread = 0.82
        neon_open = 46.0
    elif 103.0 <= t < 110.0:
        # S31-S32: Neon hesitates, then tucks canopy rim neatly BEHIND Astra's sail -> STILL POCKET!
        u = ease_in_out(clamp((t - 104.2) / 2.2))
        n_pos = Vector((lerp(-0.064, -0.026, u), lerp(0.018, 0.042, u), 0.148))
        neon_open = lerp(46.0, 72.0, u)
        a_pos = Vector((0.032, 0.050, 0.158))
        astra_sail = 1.0
        astra_flap = 0.90
        f_pos = Vector((-0.052, 0.022, 0.156)) if t >= 106.5 else Vector((0.008, 0.054, 0.156))
        fable_spread = 0.85

    # --- Beat 8: The crossing (110..138s) — Revolving-door overlapped formation! ---
    elif 110.0 <= t < 138.0:
        # Compute continuous alternating rotation angle tracking FAN_3's oscillation!
        # Start on fan side (+Y = 90 deg), smoothly swinging +-55 deg around candle axis (R = 0.056m)
        if t < 114.0:
            base_ang = math.radians(90.0)
        elif t < 117.0:
            # S34 Swap 1: rotate 120 deg left on wrapper warning!
            u = ease_in_out(clamp((t - 114.2) / 0.9))
            base_ang = math.radians(lerp(90.0, 145.0, u))
        elif t < 120.0:
            # S35 Swap 2: reverse swing right!
            u = ease_in_out(clamp((t - 117.2) / 0.9))
            base_ang = math.radians(lerp(145.0, 45.0, u))
        elif t < 123.0:
            # S36: Dancing! Smooth rotation + Neon joyful 360-deg canopy spin!
            u = ease_in_out(clamp((t - 120.2) / 0.9))
            base_ang = math.radians(lerp(45.0, 130.0, u))
            if 120.8 <= t <= 121.6:
                n_rot.z += 2.0 * math.pi * ((t - 120.8) / 0.8)
            a_mast_tilt = math.radians(-10.0)
        else:
            # S37: 7 alternating revolving-door swings synchronized with FAN_3 (2.14s per bar)!
            base_ang = math.radians(90.0 + 62.0 * math.sin(2.0 * math.pi * (t - 123.0) / 4.28))

        R = 0.058
        # Overlapped tight formation: Astra leading edge, Neon tucked immediately behind, Fable third flank!
        ang_a = base_ang - math.radians(22)
        ang_n = base_ang + math.radians(24)
        ang_f = base_ang + math.radians(105)
        a_pos = Vector((R * math.cos(ang_a), R * math.sin(ang_a), 0.158))
        n_pos = Vector((R * math.cos(ang_n), R * math.sin(ang_n), 0.150))
        f_pos = Vector((R * math.cos(ang_f), R * math.sin(ang_f), 0.156))
        a_rot.z = ang_a - math.pi * 0.5
        n_rot.z += ang_n - math.pi * 0.5
        f_rot.z = ang_f - math.pi * 0.5
        neon_open = 74.0
        fable_spread = 0.85
        astra_sail = 1.0
        astra_flap = 0.92

    # --- Beat 9: Arrival and reversal (138..156s) ---
    elif 138.0 <= t < 146.0:
        # S38-S39: Joyful celebration hops around healthy flame -> freeze on child shadow at 144.5s!
        if t < 144.5:
            hop = abs(math.sin((t - 138.0) * 6.5))
            n_pos = Vector((-0.068, -0.010, 0.148 + 0.022 * hop))
            f_pos = Vector((0.008, 0.050, 0.156 + 0.018 * abs(math.sin((t - 138.2) * 6.5))))
            a_pos = Vector((0.064, -0.020, 0.158 + 0.016 * abs(math.sin((t - 138.4) * 6.5))))
            if t < 141.5:
                n_rot.z = (t - 138.0) * 4.5
                f_rot.y = (t - 138.0) * 2.2
            neon_open = 82.0
            fable_spread = 0.88
            astra_sail = 1.0
        else:
            # Freeze and look up at crowned shadow!
            n_pos = Vector((-0.068, -0.010, 0.148))
            f_pos = Vector((0.008, 0.050, 0.156))
            a_pos = Vector((0.064, -0.020, 0.158))
            n_rot.x = math.radians(-14)
            f_rot.x = math.radians(-14)
            a_rot.x = math.radians(-14)
            neon_open = 80.0
            fable_spread = 0.80
    elif 146.0 <= t < 156.0:
        # S40-S42: Snap into overlap wall on CROWN SIDE (+X) to block the child's blow!
        u = ease_out(clamp((t - 146.2) / 0.45))
        n_pos = Vector((lerp(-0.068, 0.048, u), lerp(-0.010, -0.018, u), 0.152))
        a_pos = Vector((lerp(0.064, 0.056, u), lerp(-0.020, 0.022, u), 0.158))
        f_pos = Vector((lerp(0.008, 0.036, u), lerp(0.050, 0.046, u), 0.156))
        # Face +X (toward crown)
        n_rot.z = lerp(0.18, math.radians(-85), u)
        a_rot.z = lerp(-0.22, math.radians(-90), u)
        f_rot.z = lerp(0.0, math.radians(-65), u)
        # Bow back slightly during the 148.2s blow!
        if 148.1 <= t <= 149.4:
            bow = math.sin(math.pi * clamp((t - 148.1) / 1.3))
            n_rot.y = math.radians(-14 * bow)
            a_rot.y = math.radians(-10 * bow)
            f_rot.y = math.radians(-12 * bow)
        neon_open = 80.0
        fable_spread = 0.85 if t < 153.0 else lerp(0.85, 0.55, (t - 153.0) / 3.0)  # droops listening to Jeremy!
        astra_sail = 1.0
        astra_flap = 0.92

    # --- Beat 10: Letting go (156..169s) ---
    elif 156.0 <= t < 169.0:
        # 1) Fable gently folds flat & steps aside (S43, 156.5..158.6)
        fu = ease_in_out(clamp((t - 156.6) / 1.5))
        fable_spread = lerp(0.55, 0.02, fu)
        f_pos = Vector((lerp(0.036, -0.054, fu), lerp(0.046, 0.036, fu), 0.154))
        f_rot = Vector((math.radians(lerp(0, 14, fu)), 0, lerp(math.radians(-65), 0.15, fu)))

        # 2) Astra lowers sail, folds flap, slides aside (S44, 159.2..161.2)
        au = ease_in_out(clamp((t - 159.2) / 1.6))
        astra_sail = lerp(1.0, 0.04, au)
        astra_flap = lerp(0.92, 0.0, au)
        a_pos = Vector((lerp(0.056, -0.058, au), lerp(0.022, -0.034, au), 0.156))
        a_rot.z = lerp(math.radians(-90), 0.28, au)

        # 3) Neon stands alone shielding through S45, then slowly closes canopy 80->0 deg (166.5..168.8)!
        if t < 166.5:
            n_pos = Vector((0.046, -0.008, 0.152))
            n_rot = Vector((math.radians(8 if t > 162.5 else 0), 0, math.radians(-85)))
            neon_open = 80.0
        else:
            nu = ease_in_out(clamp((t - 166.5) / 2.3))
            neon_open = lerp(80.0, 4.0, nu)
            # Eyes gently close and reopen mid-close
            n_lid = 0.85 * math.sin(math.pi * clamp((t - 167.0) / 1.2))
            step_u = ease_in_out(clamp((t - 167.8) / 1.0))
            n_pos = Vector((lerp(0.046, -0.052, step_u), lerp(-0.008, -0.004, step_u), 0.148))
            n_rot = Vector((0.0, 0.0, lerp(math.radians(-85), 0.25, step_u)))

    # --- Beat 11: The wish and coda (169..180s) ---
    elif t >= 169.0:
        # All three stand gently aside on the near-left rim while candle is open to crown!
        neon_open = 4.0
        fable_spread = 0.03
        astra_sail = 0.04
        astra_flap = 0.0
        n_pos = Vector((-0.052, -0.004, 0.146))
        a_pos = Vector((-0.058, -0.034, 0.156))
        f_pos = Vector((-0.056, 0.034, 0.154))
        n_rot = Vector((0.0, 0.0, 0.25))
        a_rot = Vector((0.0, 0.0, 0.28))
        f_rot = Vector((math.radians(10), 0.0, 0.15))

        if t >= 173.0:
            # S48: Drowsing together in the sunlit smoke; Neon droops onto Astra, eyelids close by 177.5s!
            du = ease_in_out(clamp((t - 173.5) / 3.8))
            n_pos = Vector((lerp(-0.052, -0.055, du), lerp(-0.004, -0.018, du), 0.146))
            n_rot = Vector((math.radians(lerp(0, 18, du)), math.radians(lerp(0, -14, du)), 0.25))
            f_rot = Vector((math.radians(lerp(10, 26, du)), 0.0, 0.15))
            lid_u = ease_in_out(clamp((t - 174.5) / 2.8))
            n_lid = lerp(0.02, 0.85, lid_u)
            f_lid = lerp(0.02, 0.85, lid_u)
            a_lid = lerp(0.02, 0.85, lid_u)

    # Subtle wind sway on awake characters + speaking-beat micro-bounce!
    if t >= 15.6:
        sway = wf["wind"] * 0.12 * math.sin(t * 14.0)
        n_rot.x += sway
        n_pos.z += 0.0035 * sp_n
        n_rot.y += math.radians(4.5 * sp_n)
    if t >= 18.5:
        f_pos.z += 0.0030 * sp_f
        f_rot.y += math.radians(3.5 * sp_f)
    if t >= 21.1:
        a_pos.z += 0.0025 * sp_a
        a_mast_tilt += math.radians(4.0 * sp_a)

    return {
        "n_pos": n_pos, "n_rot": n_rot, "neon_open": neon_open, "n_lid": n_lid, "n_moust": n_moust, "n_squash": n_squash,
        "f_pos": f_pos, "f_rot": f_rot, "fable_spread": fable_spread, "f_lid": f_lid, "sneeze_t": sneeze_t, "puff_t": puff_t,
        "a_pos": a_pos, "a_rot": a_rot, "astra_sail": astra_sail, "astra_flap": astra_flap, "a_lid": a_lid,
        "a_drip_vis": a_drip_vis, "a_drip_z": a_drip_z, "a_mast_tilt": a_mast_tilt,
    }


# ---------------------------------------------------------------------------
# Camera Pose Evaluator per Shot (loc, target, lens, fstop, use_dof, focus_dist)
# ---------------------------------------------------------------------------
def eval_camera(t, shot_id, shot_t0, shot_t1, tx):
    u = clamp((t - shot_t0) / max(0.001, shot_t1 - shot_t0))
    ty, tz = -0.10, 0.909  # Tray base world Y, Z
    wick = Vector((tx, ty, tz + 0.232))
    trio = Vector((tx, ty, tz + 0.185))

    lens = 50.0
    fstop = 3.2
    use_dof = True
    focus_override = None

    if shot_id == "S01":
        # Push-in on chalkboard TX_Board_A ('THE SUNDAE BAR / Neon, Fable & Astra walk into a bar...')
        e = ease_in_out(u)
        loc = Vector((lerp(1.05, 1.48, e), lerp(-2.75, -1.65, e), lerp(1.52, 1.48, e)))
        tgt = Vector((1.64, 0.24, 1.48))
        lens, fstop, use_dof = 36.0, 5.6, False
    elif shot_id == "S02":
        # Crane down from board & sweep screen-left past the 3 fans to the sleeping sundae!
        e = ease_in_out(u)
        loc = Vector((lerp(1.40, -1.70, e), lerp(-1.40, -0.68, e), lerp(1.38, 1.13, e)))
        tgt = Vector((lerp(1.50, -1.70, e), lerp(0.10, -0.10, e), lerp(1.30, 1.09, e)))
        lens, fstop, use_dof = lerp(38.0, 48.0, e), 4.0, True
    elif shot_id == "S03":
        # Matchbox macro + 5 spent matches + matchstick & delicate sulphur strike flare!
        loc = Vector((-1.60, -0.55, 1.04))
        tgt = Vector((-1.57, -0.26, 0.918))
        lens, fstop, use_dof = 75.0, 5.6, True
    elif shot_id in ("S04", "S15", "S25", "S32"):
        # CAM_FLAME macro: wick razor-sharp, faces soft behind, wrapper clearly visible!
        loc = Vector((tx - 0.01, ty - 0.28, tz + 0.245))
        tgt = Vector((tx - 0.005, ty, tz + 0.232))
        lens, fstop, use_dof = 85.0, 3.2, True
    elif shot_id == "S05":
        # Neon CU
        loc = Vector((tx - 0.06, ty - 0.34, tz + 0.218))
        tgt = Vector((tx - 0.065, ty - 0.005, tz + 0.210))
        lens, fstop = 85.0, 3.2
    elif shot_id in ("S06", "S20", "S24", "S29", "S43"):
        # Fable CU (offset cleanly to clear the birthday candle so Fable's eyes & pleats are 100% unobstructed!)
        if shot_id == "S06":
            loc = Vector((tx + 0.08, ty - 0.30, tz + 0.228))
            tgt = Vector((tx + 0.015, ty + 0.045, tz + 0.205))
        elif shot_id == "S20":
            loc = Vector((tx - 0.08, ty - 0.30, tz + 0.215))
            tgt = Vector((tx - 0.060, ty + 0.026, tz + 0.202))
        elif shot_id == "S24":
            loc = Vector((tx + 0.065, ty - 0.30, tz + 0.226))
            tgt = Vector((tx + 0.005, ty + 0.046, tz + 0.205))
        elif shot_id == "S29":
            loc = Vector((tx + 0.075, ty - 0.30, tz + 0.228))
            tgt = Vector((tx + 0.008, ty + 0.052, tz + 0.205))
        else:  # S43 Fable lets go
            loc = Vector((tx + 0.095, ty - 0.32, tz + 0.225))
            tgt = Vector((tx - 0.015, ty + 0.040, tz + 0.198))
        lens, fstop = 82.0, 3.5
    elif shot_id in ("S07", "S44"):
        # Astra CU
        ax = tx + (0.060 if shot_id == "S07" else 0.010)
        loc = Vector((ax + 0.03, ty - 0.34, tz + 0.200))
        tgt = Vector((ax, ty - 0.018, tz + 0.188))
        lens, fstop = 85.0, 3.2
    elif shot_id == "S08":
        # Three-shot + Jeremy hand shadow
        loc = Vector((tx, ty - 0.56, tz + 0.235))
        tgt = Vector((tx, ty, tz + 0.200))
        lens, fstop = 50.0, 3.5
    elif shot_id == "S09":
        # 50mm 3/4 as tray slides onto belt & starts rolling
        loc = Vector((tx + 0.18, ty - 0.58, tz + 0.24))
        tgt = Vector((tx, ty, tz + 0.17))
        lens, fstop = 50.0, 4.0
    elif shot_id == "S10":
        # Low reverse from behind coupe looking down counter past all 3 fans to far crown (crisp DoF!)
        loc = Vector((tx - 0.36, ty - 0.24, tz + 0.24))
        tgt = Vector((0.85, -0.05, 1.12))
        lens, fstop, use_dof = 36.0, 8.0, True
        # Gentle rack focus from near sundae/finger (0.45m) to far crown (3.2m) keeping counter readable!
        focus_override = lerp(0.55, 3.10, ease_in_out(clamp((t - 32.0) / 1.2)))
    elif shot_id in ("S11", "S18", "S33", "S38"):
        # CAM_MAP locked side-wide showing full counter, 3 fans, crown!
        loc = Vector((0.02, -4.35, 1.24))
        tgt = Vector((0.02, 0.02, 1.15))
        lens, fstop, use_dof = 34.0, 5.6, False
    elif shot_id == "S12":
        # CAM_FANPOV low just beside FAN_1 looking back at approaching tray!
        loc = Vector((-0.62, 0.05, 1.14))
        tgt = Vector((tx, ty, tz + 0.185))
        lens, fstop = 35.0, 4.0
    elif shot_id in ("S13", "S34", "S35"):
        # CAM_TRAVEL 50mm low 3/4 tracking tray
        loc = Vector((tx - 0.16, ty - 0.52, tz + 0.235))
        tgt = trio
        lens, fstop = 50.0, 3.2
    elif shot_id == "S14":
        # Frontal 3/4 from fan side as Neon plants solo against FAN_1
        loc = Vector((tx + 0.22, ty - 0.48, tz + 0.23))
        tgt = Vector((tx, ty + 0.02, tz + 0.20))
        lens, fstop = 50.0, 3.5
    elif shot_id == "S16":
        # Wider 50mm to capture Neon sailing backward into whipped cream!
        loc = Vector((tx + 0.14, ty - 0.62, tz + 0.25))
        tgt = Vector((tx - 0.01, ty, tz + 0.205))
        lens, fstop = 48.0, 4.0
    elif shot_id == "S17":
        # 85mm slightly-low CU looking right under Neon's canopy at her eyes & whipped-cream moustache!
        loc = Vector((tx - 0.03, ty - 0.35, tz + 0.192))
        tgt = Vector((tx - 0.022, ty - 0.020, tz + 0.210))
        lens, fstop = 85.0, 3.5
    elif shot_id == "S19":
        # Fast 15cm push as Neon dives in front of Astra
        loc = Vector((tx + 0.08, lerp(ty - 0.56, ty - 0.42, ease_out(u)), tz + 0.23))
        tgt = Vector((tx, ty + 0.03, tz + 0.20))
        lens, fstop = 50.0, 3.5
    elif shot_id == "S21":
        # Edge fight two-shot
        loc = Vector((tx - 0.10, ty - 0.42, tz + 0.225))
        tgt = Vector((tx + 0.005, ty + 0.04, tz + 0.205))
        lens, fstop = 55.0, 3.5
    elif shot_id == "S22":
        # Reverse two-shot
        loc = Vector((tx + 0.14, ty - 0.42, tz + 0.225))
        tgt = Vector((tx, ty + 0.04, tz + 0.205))
        lens, fstop = 55.0, 3.5
    elif shot_id in ("S23", "S26", "S30", "S39"):
        # Clean 50mm three-shot
        loc = Vector((tx, ty - 0.50, tz + 0.235))
        tgt = Vector((tx, ty + 0.01, tz + 0.200))
        lens, fstop = 50.0, 3.5
    elif shot_id == "S27":
        # Locked-off 13s FLAME macro on the trembling blue bead with all 3 soft faces behind!
        loc = Vector((tx, ty - 0.31, tz + 0.236))
        tgt = Vector((tx, ty, tz + 0.228))
        lens, fstop = 80.0, 3.0
    elif shot_id == "S28":
        # Slow 10cm push toward Fable as he deliberately unfolds & whistles!
        loc = Vector((tx + 0.02, lerp(ty - 0.50, ty - 0.38, ease_in_out(u)), tz + 0.225))
        tgt = Vector((tx, ty + 0.04, tz + 0.205))
        lens, fstop = 55.0, 3.2
    elif shot_id == "S31":
        # 85mm two-shot of Astra & Neon overlapping!
        loc = Vector((tx + 0.01, ty - 0.38, tz + 0.220))
        tgt = Vector((tx + 0.005, ty + 0.04, tz + 0.205))
        lens, fstop = 80.0, 3.5
    elif shot_id == "S36":
        # Tight 50mm three-shot for Neon's 360 spin ("We're dancing!")
        loc = Vector((tx - 0.06, ty - 0.44, tz + 0.230))
        tgt = Vector((tx, ty + 0.01, tz + 0.205))
        lens, fstop = 52.0, 3.2
    elif shot_id == "S37":
        # THE CROSSING — glorious 15s unbroken orbiting TRAVEL take past FAN_3 (2:08.25) as crown grows huge!
        # Smoothly orbits from front-left 3/4 (-30 deg) around camera-side toward rear-left (-115 deg -> looking toward +X crown!)
        e = ease_in_out(u)
        az = math.radians(lerp(-35.0, -72.0, e))
        dist = lerp(0.54, 0.44, e)
        loc = Vector((tx + dist * math.sin(az), ty - dist * math.cos(az), tz + lerp(0.24, 0.205, e)))
        tgt = Vector((lerp(tx, tx + 0.05, e), ty, tz + 0.195))
        lens, fstop = 50.0, 3.5
    elif shot_id == "S40":
        # Low behind coupe looking up toward big soft gold crown at top-right!
        loc = Vector((tx - 0.28, ty - 0.22, tz + 0.175))
        tgt = Vector((tx + 0.14, ty, tz + 0.220))
        lens, fstop = 38.0, 3.5
    elif shot_id == "S41":
        # 50mm side three-shot showing wall holding against blow + flyaway napkin + rolling sprinkles!
        loc = Vector((tx - 0.05, ty - 0.62, tz + 0.235))
        tgt = Vector((tx + 0.02, ty + 0.02, tz + 0.195))
        lens, fstop = 46.0, 4.0
    elif shot_id == "S42":
        # Higher 50mm as Jeremy's cuff & gentle hand shadow settle over them
        loc = Vector((tx - 0.14, ty - 0.56, tz + 0.34))
        tgt = Vector((tx, ty, tz + 0.195))
        lens, fstop = 50.0, 3.8
    elif shot_id == "S45":
        # 85mm over flame to Neon alone still shielding!
        loc = Vector((tx - 0.24, ty - 0.22, tz + 0.235))
        tgt = Vector((tx + 0.04, ty - 0.008, tz + 0.215))
        lens, fstop = 80.0, 3.2
    elif shot_id == "S46":
        # Locked 85mm CU on Neon as her canopy slowly closes 80->0 deg!
        loc = Vector((tx + 0.02, ty - 0.38, tz + 0.225))
        tgt = Vector((tx + 0.02, ty - 0.008, tz + 0.210))
        lens, fstop = 78.0, 3.2
    elif shot_id == "S47":
        # Locked 50mm side shot: coupe centered, three aside left, flame alone -> blown out -> sunlit smoke rises!
        loc = Vector((tx, ty - 0.58, tz + 0.255))
        tgt = Vector((tx + 0.03, ty, tz + 0.190))
        lens, fstop = 50.0, 4.0
    elif shot_id == "S48":
        # Bright warm three-shot drowsing in smoke; smooth tilt-up begins at 177.2s!
        tilt_u = ease_in_out(clamp((t - 177.2) / 1.0))  # continues seamlessly into S49!
        loc = Vector((lerp(tx - 0.03, 1.54, tilt_u), lerp(ty - 0.56, -1.18, tilt_u), lerp(tz + 0.235, 1.40, tilt_u)))
        tgt = Vector((lerp(tx - 0.03, 1.64, tilt_u), lerp(ty, 0.24, tilt_u), lerp(tz + 0.195, 1.48, tilt_u)))
        lens, fstop, use_dof = lerp(48.0, 42.0, tilt_u), lerp(3.8, 5.6, tilt_u), (tilt_u < 0.5)
    elif shot_id == "S49":
        # Settles cleanly by 178.2s on TX_Board_B ('THE SUNDAE BAR / ...and make a wish.') & holds rock-steady!
        tilt_u = ease_out(clamp((t - 177.2) / 1.0))  # reaches 1.0 exactly at t=178.2s!
        loc = Vector((lerp(tx - 0.03, 1.54, tilt_u), lerp(ty - 0.56, -1.18, tilt_u), lerp(tz + 0.235, 1.40, tilt_u)))
        tgt = Vector((lerp(tx - 0.03, 1.64, tilt_u), lerp(ty, 0.24, tilt_u), lerp(tz + 0.195, 1.48, tilt_u)))
        lens, fstop, use_dof = lerp(48.0, 42.0, tilt_u), 5.6, False
    else:
        loc = Vector((tx, ty - 0.55, tz + 0.23))
        tgt = trio

    focus_dist = focus_override if focus_override is not None else max(0.06, (tgt - loc).length)
    return loc, tgt, lens, fstop, use_dof, focus_dist


def find_shot_at(t):
    for sh in SHOTS:
        if sh[2] <= t < sh[3]:
            return sh
    return SHOTS[-1]


# ---------------------------------------------------------------------------
# Main Keyframe Baking Loop
# ---------------------------------------------------------------------------
def bake_all():
    bpy.ops.wm.open_mainfile(filepath=MASTER_BLEND)
    scene = bpy.context.scene
    scene.frame_start = 1
    scene.frame_end = TOTAL_FRAMES
    scene.render.fps = FPS

    # Ensure Astra's chalkboards are loaded if present in edit/
    for mat_name, fname in [("Mat_BoardA", "tx_board_a.png"), ("Mat_BoardB", "tx_board_b.png")]:
        edit_p = os.path.join("/d1/bar6/edit", fname)
        if os.path.exists(edit_p) and mat_name in bpy.data.materials:
            nt = bpy.data.materials[mat_name].node_tree
            tex = nt.nodes.get("ImageTex")
            if tex:
                tex.image = bpy.data.images.load(edit_p, check_existing=True)

    spk_spans, timings_path = load_dialogue_activity()
    print("Loaded timings from:", timings_path or "NONE (script default pacing)")

    # Grab scene objects
    cam = bpy.data.objects["CAM_MAIN"]
    cam.rotation_mode = 'QUATERNION'
    scene.camera = cam

    tray = bpy.data.objects["PR_Tray"]
    crown = bpy.data.objects["PR_Crown"]
    board_a = bpy.data.objects["PR_Board_FaceA"]
    board_b = bpy.data.objects["PR_Board_FaceB"]
    nap_fly = bpy.data.objects["PR_Napkin_Fly"]
    roll_sp = bpy.data.objects["FX_RollSprinkles"]

    # Fans
    fan_rotors = [bpy.data.objects[f"FAN_{i}_Rotor"] for i in (1, 2, 3)]
    fan3_head = bpy.data.objects["FAN_3_Head"]

    # Flame, Smoke & Wrapper
    flame_root = bpy.data.objects["FX_Flame_Root"]
    flame_light = bpy.data.objects["FX_Flame_Light"]
    smoke_obj = bpy.data.objects["FX_SmokeRibbon"]
    wrap_root = bpy.data.objects["PR_Wrapper_Root"]
    wrapper_obj = bpy.data.objects["PR_Wrapper"]
    wrap_wave = wrapper_obj.modifiers.get("Flutter")

    # Material nodes to keyframe
    belt_scroll = bpy.data.materials["Mat_BeltStripes"].node_tree.nodes["BeltScroll"]
    fo_nt = bpy.data.materials["Mat_FlameOuter"].node_tree
    fi_nt = bpy.data.materials["Mat_FlameInner"].node_tree
    smoke_op_node = bpy.data.materials["Mat_SmokeRibbon"].node_tree.nodes["SmokeOpacity"]

    # Characters
    n_mover = bpy.data.objects["CHAR_Neon_Mover"]
    n_body = bpy.data.objects["CHAR_Neon_Body"]
    n_wedges = [bpy.data.objects[f"Neon_WedgeHinge_{i}"] for i in range(8)]
    n_lids = [bpy.data.objects["Neon_Lid_L"], bpy.data.objects["Neon_Lid_R"]]
    n_moust = bpy.data.objects["Neon_Moustache"]

    f_mover = bpy.data.objects["CHAR_Fable_Mover"]
    f_body = bpy.data.objects["CHAR_Fable_Body"]
    f_pleats = [bpy.data.objects[f"Fable_PleatHinge_{i}"] for i in range(9)]
    f_sticks = [bpy.data.objects["Fable_StickHinge_L"], bpy.data.objects["Fable_StickHinge_R"]]
    f_lids = [bpy.data.objects["Fable_Lid_L"], bpy.data.objects["Fable_Lid_R"]]
    f_slit = bpy.data.objects["Fable_WhistleSlit"]
    sneeze_obj = bpy.data.objects["FX_SneezeSprinkles"]
    puff_obj = bpy.data.objects["FX_FlinchPuff"]

    a_mover = bpy.data.objects["CHAR_Astra_Mover"]
    a_body = bpy.data.objects["CHAR_Astra_Body"]
    a_mast = bpy.data.objects["Astra_MastPivot"]
    a_sail = bpy.data.objects["Astra_SailHinge"]
    a_flap = bpy.data.objects["Astra_FlapHinge"]
    a_lids = [bpy.data.objects["Astra_Lid_L"], bpy.data.objects["Astra_Lid_R"]]
    a_drip = bpy.data.objects["Astra_Drip"]

    # Jeremy, Match & Gobos
    match = bpy.data.objects["PR_Match"]
    mflare = bpy.data.objects["PR_MatchFlare"]
    mlight = bpy.data.objects["PR_MatchLight"]
    cuff = bpy.data.objects["CHAR_Jeremy_Cuff"]
    gobo_awn = bpy.data.objects["GOBO_Awning"]
    gobo_hand = bpy.data.objects["GOBO_Hand"]
    gobo_child = bpy.data.objects["GOBO_Child"]

    # Board swap cleanly while off-screen AFTER S38 MAP (frame 3410 -> Board B is a pure surprise in S49!)
    board_a.hide_render = False
    board_a.hide_viewport = False
    board_a.keyframe_insert("hide_render", frame=1)
    board_a.keyframe_insert("hide_viewport", frame=1)
    board_b.hide_render = True
    board_b.hide_viewport = True
    board_b.keyframe_insert("hide_render", frame=1)
    board_b.keyframe_insert("hide_viewport", frame=1)

    board_a.hide_render = True
    board_a.hide_viewport = True
    board_a.keyframe_insert("hide_render", frame=3410)
    board_a.keyframe_insert("hide_viewport", frame=3410)
    board_b.hide_render = False
    board_b.hide_viewport = False
    board_b.keyframe_insert("hide_render", frame=3410)
    board_b.keyframe_insert("hide_viewport", frame=3410)

    # Sample keyframes densely (every 2 frames + exact shot start/end + critical event frames!)
    # Dense sampling guarantees exact synchronization with zero spline overshoot!
    sample_frames = set(range(1, TOTAL_FRAMES + 1, 2))
    sample_frames.add(TOTAL_FRAMES)
    for sh in SHOTS:
        fs = t_to_f(sh[2])
        fe = min(TOTAL_FRAMES, t_to_f(sh[3]) - 1) if sh[3] < 180.0 else TOTAL_FRAMES
        sample_frames.add(fs)
        sample_frames.add(fe)
        if fs > 1:
            sample_frames.add(fs - 1)
    # Add full ones frames on fast hero moments (match strike, Neon pop, flinch, flame-out, S37 crossing)
    for r0, r1 in [(285, 375), (1230, 1290), (1735, 1810), (2953, 3312), (3550, 3625), (3990, 4160)]:
        for f in range(r0, r1 + 1):
            sample_frames.add(f)

    sorted_frames = sorted(sample_frames)
    prev_quat = None
    prev_shot_id = None

    # Accumulate fan rotor angles cleanly
    fan_ang = [0.0, 0.0, 0.0]
    prev_t = 0.0

    for f in sorted_frames:
        t = f_to_t(f)
        dt = max(0.0, t - prev_t)
        prev_t = t

        sh = find_shot_at(t)
        shot_id, beat, st0, st1 = sh[0], sh[1], sh[2], sh[3]

        # 1. Tray X & Belt Scroll
        tx = eval_piecewise(t, TRAY_X_KEYS)
        tray.location = (tx, -0.10, 0.909)
        tray.keyframe_insert("location", frame=f)

        # Belt texture scrolls proportionally to tray travel after 28.0s
        belt_x = max(0.0, tx + 1.60) * 1.45
        belt_scroll.inputs["Location"].default_value[0] = -belt_x
        belt_scroll.inputs["Location"].keyframe_insert("default_value", index=0, frame=f)

        # 2. Wind, Flame & Smoke
        wf = eval_wind_and_flame(t)

        # Flame scale & lean
        fsc = max(0.001, wf["flame_scale"])
        flame_root.scale = (fsc, fsc, fsc * (1.0 + 0.08 * math.sin(t * 23.0)))
        lean_rad = math.radians(wf["flame_lean"])
        az_rad = math.radians(wf["wind_az"])
        flame_root.rotation_euler = (lean_rad * math.cos(az_rad), lean_rad * math.sin(az_rad), 0.0)
        flame_root.keyframe_insert("scale", frame=f)
        flame_root.keyframe_insert("rotation_euler", frame=f)

        # Flame blue color mix & intensity
        fo_nt.nodes["BlueMix"].inputs["Factor"].default_value = wf["flame_blue"]
        fi_nt.nodes["BlueMix"].inputs["Factor"].default_value = wf["flame_blue"]
        fo_nt.nodes["BlueMix"].inputs["Factor"].keyframe_insert("default_value", frame=f)
        fi_nt.nodes["BlueMix"].inputs["Factor"].keyframe_insert("default_value", frame=f)

        fo_str = lerp(10.5, 11.5, wf["flame_blue"]) if wf["flame_scale"] > 0.02 else 0.0
        fi_str = lerp(15.0, 16.5, wf["flame_blue"]) if wf["flame_scale"] > 0.02 else 0.0
        fo_nt.nodes["FlameStrength"].outputs[0].default_value = fo_str
        fi_nt.nodes["FlameStrength"].outputs[0].default_value = fi_str
        fo_nt.nodes["FlameStrength"].outputs[0].keyframe_insert("default_value", frame=f)
        fi_nt.nodes["FlameStrength"].outputs[0].keyframe_insert("default_value", frame=f)

        flame_light.data.energy = wf["flame_light_w"]
        flame_light.data.color = (lerp(1.0, 0.35, wf["flame_blue"]), lerp(0.68, 0.65, wf["flame_blue"]), lerp(0.24, 1.0, wf["flame_blue"]))
        flame_light.data.keyframe_insert("energy", frame=f)
        flame_light.data.keyframe_insert("color", frame=f)

        # Sunlit Smoke Ribbon
        smoke_op_node.outputs[0].default_value = wf["smoke_opacity"]
        smoke_op_node.outputs[0].keyframe_insert("default_value", frame=f)
        if t >= 171.8:
            sm_grow = ease_out(clamp((t - 171.8) / 2.2))
            smoke_obj.scale = (1.0, 1.0, max(0.01, sm_grow))
            smoke_obj.rotation_euler = (0.0, 0.0, 0.25 * math.sin((t - 171.8) * 1.6))
        else:
            smoke_obj.scale = (0.001, 0.001, 0.001)
            smoke_obj.rotation_euler = (0, 0, 0)
        smoke_obj.keyframe_insert("scale", frame=f)
        smoke_obj.keyframe_insert("rotation_euler", frame=f)

        # Wind Telltale Straw Wrapper
        w_amp = wf["wrapper_amp"]
        wrap_root.rotation_euler = (
            math.radians(w_amp * 48.0 * math.cos(az_rad) + w_amp * 14.0 * math.sin(t * 28.0)),
            math.radians(w_amp * 42.0 * math.sin(az_rad)),
            0.0,
        )
        wrap_root.keyframe_insert("rotation_euler", frame=f)
        if wrap_wave:
            wrap_wave.height = 0.0015 + 0.009 * w_amp
            wrap_wave.keyframe_insert("height", frame=f)

        # 3. Three Desk Fans (rotors + FAN_2 pulses + FAN_3 ±40° oscillation!)
        r_speeds = [2.2 if t < 42 else 4.2, 2.0, 2.0]
        # Fan 2 pulses!
        if 58.0 <= t <= 99.0:
            r_speeds[1] = 0.8 + 4.5 * max(0.0, wf["wind"])
        if 110.0 <= t <= 140.0:
            r_speeds[2] = 4.6
        for i in range(3):
            fan_ang[i] += 2.0 * math.pi * r_speeds[i] * dt
            fan_rotors[i].rotation_euler = (0.0, fan_ang[i], 0.0)
            fan_rotors[i].keyframe_insert("rotation_euler", frame=f)
        # Fan 3 oscillates ±40° around Z!
        f3_yaw = math.radians(40.0 * math.sin(2.0 * math.pi * (t - 110.0) / 4.28)) if t >= 105.0 else 0.0
        fan3_head.rotation_euler = (0.0, 0.0, f3_yaw)
        fan3_head.keyframe_insert("rotation_euler", frame=f)

        # 4. Gold Crown bobbing & Awning Gobo gentle coastal breeze drift
        crown_hz = 2.6 if 110.0 <= t <= 142.0 else 1.4
        crown_amp = 0.024 if (3.0 <= t <= 4.5 or 34.0 <= t <= 145.0) else 0.008
        crown.location = (1.75, -0.10, 1.06 + crown_amp * abs(math.sin(t * math.pi * crown_hz)))
        crown.rotation_euler = (0.0, 0.0, math.radians(6.0 * math.sin(t * 2.1)))
        crown.keyframe_insert("location", frame=f)
        crown.keyframe_insert("rotation_euler", frame=f)

        gobo_awn.location = (0.14 * math.sin(t * 0.45), 0.0, 2.55)
        gobo_awn.keyframe_insert("location", frame=f)

        # 5. Flyaway Napkin & Rolling Sprinkles on S41 blocked blow (148.2s)!
        if t < 148.2:
            nap_fly.location = (1.32, 0.22, 0.975)
            nap_fly.rotation_euler = (math.radians(90), 0.0, 0.0)
            roll_sp.location = (1.55, -0.10, 0.912)
        else:
            nu = clamp((t - 148.2) / 1.8)
            nap_fly.location = (lerp(1.32, 0.55, nu), lerp(0.22, -0.18, nu), 0.975 + 0.24 * math.sin(math.pi * nu) + 0.12 * nu)
            nap_fly.rotation_euler = (math.radians(90 + 380 * nu), math.radians(240 * nu), math.radians(160 * nu))
            roll_sp.location = (lerp(1.55, 1.24, ease_out(nu)), -0.10, 0.912)
        nap_fly.keyframe_insert("location", frame=f)
        nap_fly.keyframe_insert("rotation_euler", frame=f)
        roll_sp.keyframe_insert("location", frame=f)

        # 6. Jeremy's Match, Chambray Cuff & Shadow Gobos
        # Match strike (S03: 10..12.5s) -> lights candle (S04: 12.5..14.5s) -> withdraws!
        if t < 11.7:
            match.location = (-1.54, -0.285, 0.922)
            match.rotation_euler = (0, math.radians(15), math.radians(12))
            mflare.scale = (0.001, 0.001, 0.001)
            mlight.data.energy = 0.0
        elif t < 12.5:
            # Strike scrape across striker strip at 12.0s!
            su = clamp((t - 11.7) / 0.55)
            match.location = (lerp(-1.54, -1.60, su), -0.282, lerp(0.922, 0.930, su))
            match.rotation_euler = (0, math.radians(15), math.radians(12))
            if t >= 11.96:
                fu = clamp((t - 11.96) / 0.35)
                sc = lerp(0.62, 0.36, fu)
                mflare.scale = (sc, sc, sc * 1.45)
                mlight.data.energy = lerp(0.85, 0.28, fu)
            else:
                mflare.scale = (0.001, 0.001, 0.001)
                mlight.data.energy = 0.0
        elif t < 14.6:
            # Bring lit match to wick at 13.0s, withdraw by 14.5s!
            if t < 13.5:
                mu = ease_out(clamp((t - 12.5) / 0.6))
                match.location = (lerp(-1.62, -1.692, mu), lerp(-0.20, -0.10, mu), lerp(1.18, 1.135, mu))
            else:
                mu = ease_in_out(clamp((t - 13.6) / 0.9))
                match.location = (lerp(-1.692, -1.52, mu), lerp(-0.10, -0.18, mu), lerp(1.135, 1.48, mu))
            match.rotation_euler = (0, math.radians(-18), math.radians(10))
            mflare.scale = (0.75, 0.75, 1.1)
            mlight.data.energy = 0.35
        else:
            match.location = (-1.54, -0.285, 3.20)
            mflare.scale = (0.001, 0.001, 0.001)
            mlight.data.energy = 0.0
        match.keyframe_insert("location", frame=f)
        match.keyframe_insert("rotation_euler", frame=f)
        mflare.keyframe_insert("scale", frame=f)
        mlight.data.keyframe_insert("energy", frame=f)

        # Jeremy Cuff & Gobos placement per shot
        cuff_loc = Vector((tx, -0.20, 3.20))  # parked off-screen!
        cuff_rot = Vector((0, 0, 0))
        gh_loc = Vector((-3.8, 0.5, 2.2))
        gc_loc = Vector((4.2, 0.3, 2.1))

        if 10.0 <= t < 12.5:
            # S03: Chambray cuff & brass button softly visible at screen-right, clear of macro lens!
            cuff_loc = Vector((-1.36, -0.22, 0.955))
            cuff_rot = Vector((0, math.radians(14), math.radians(-12)))
        elif 23.2 <= t < 26.0:
            # S08: Cuff enters top of frame + warm hand shadow!
            eu = ease_out(clamp((t - 23.2) / 0.8))
            cuff_loc = Vector((tx + 0.14, -0.14, lerp(1.48, 1.29, eu)))
            cuff_rot = Vector((0, math.radians(-22), math.radians(-10)))
            gh_loc = Vector((lerp(tx - 0.6, tx - 0.18, eu), 0.15, 2.05))
        elif 26.0 <= t < 28.0:
            # S09: Hand slides tray onto belt then withdraws
            su = clamp((t - 26.2) / 1.0)
            cuff_loc = Vector((tx + 0.18, -0.10, lerp(1.02, 1.38, clamp((t - 27.2) / 0.8))))
            cuff_rot = Vector((0, math.radians(-15), 0))
        elif 30.0 <= t < 34.5:
            # S10: Soft pointing finger enters right edge pointing down counter (+X)!
            cuff_loc = Vector((tx - 0.14, -0.04, 1.08))
            cuff_rot = Vector((0, math.radians(-8), math.radians(172)))
        elif 151.0 <= t < 156.0:
            # S42: Jeremy cuff & gentle hand shadow reframe!
            eu = ease_out(clamp((t - 151.2) / 1.0))
            cuff_loc = Vector((tx - 0.24, -0.16, lerp(1.52, 1.30, eu)))
            cuff_rot = Vector((0, math.radians(24), math.radians(165)))
            gh_loc = Vector((lerp(tx - 0.7, tx - 0.18, eu), 0.15, 2.05))

        if 144.5 <= t < 151.0:
            # S39-S41: Child crowned-head shadow slides gently over them!
            cu = ease_out(clamp((t - 144.5) / 1.2))
            gc_loc = Vector((lerp(tx + 0.55, tx + 0.08, cu), 0.08, 1.98))

        cuff.location = cuff_loc
        cuff.rotation_euler = cuff_rot
        cuff.keyframe_insert("location", frame=f)
        cuff.keyframe_insert("rotation_euler", frame=f)
        gobo_hand.location = gh_loc
        gobo_hand.keyframe_insert("location", frame=f)
        gobo_child.location = gc_loc
        gobo_child.keyframe_insert("location", frame=f)

        # 7. Articulated Paper Characters: NEON, FABLE, ASTRA!
        ch = eval_characters(t, wf, spk_spans)

        # Neon
        n_mover.location = ch["n_pos"]
        n_mover.keyframe_insert("location", frame=f)
        n_body.rotation_euler = ch["n_rot"]
        sq = ch["n_squash"]
        n_body.scale = (1.0 / math.sqrt(sq), 1.0 / math.sqrt(sq), sq)
        n_body.keyframe_insert("rotation_euler", frame=f)
        n_body.keyframe_insert("scale", frame=f)
        w_rad = math.radians(ch["neon_open"])
        for w in n_wedges:
            w.rotation_euler = (w_rad, 0.0, 0.0)
            w.keyframe_insert("rotation_euler", frame=f)
        for lid in n_lids:
            lid.scale = (1.0, 1.0, ch["n_lid"])
            lid.keyframe_insert("scale", frame=f)
        ms = max(0.001, ch["n_moust"])
        n_moust.scale = (ms, ms, ms)
        n_moust.keyframe_insert("scale", frame=f)

        # Fable
        f_mover.location = ch["f_pos"]
        f_mover.keyframe_insert("location", frame=f)
        f_body.rotation_euler = ch["f_rot"]
        f_body.keyframe_insert("rotation_euler", frame=f)
        sp = ch["fable_spread"]
        wh_vib = wf["fable_whistle"] * math.radians(4.5) * math.sin(t * 58.0)
        for i, ph in enumerate(f_pleats):
            ang = math.radians((i - 4) * 19.0 * sp) + (wh_vib if i == 4 else 0.0)
            ph.rotation_euler = (0.0, ang, 0.0)
            ph.keyframe_insert("rotation_euler", frame=f)
        f_sticks[0].rotation_euler = (0.0, math.radians(-80.0 * sp), 0.0)
        f_sticks[1].rotation_euler = (0.0, math.radians(80.0 * sp), 0.0)
        f_sticks[0].keyframe_insert("rotation_euler", frame=f)
        f_sticks[1].keyframe_insert("rotation_euler", frame=f)
        for lid in f_lids:
            lid.scale = (1.0, 1.0, ch["f_lid"])
            lid.keyframe_insert("scale", frame=f)
        # Whistle slit subtle scale pulse when whistling!
        ws = 1.0 + 0.55 * wf["fable_whistle"]
        f_slit.scale = (ws, ws, ws)
        f_slit.keyframe_insert("scale", frame=f)

        # Fable sneeze sprinkles (S06) & sugar flinch puff (S24)
        st = ch["sneeze_t"]
        if 0.001 < st < 0.99:
            sneeze_obj.location = (0.014 - 0.06 * st, 0.040 - 0.08 * st, 0.175 + 0.055 * math.sin(st * math.pi))
            sneeze_obj.scale = (0.4 + 1.1 * st, 0.4 + 1.1 * st, 0.4 + 1.1 * st)
        else:
            sneeze_obj.scale = (0.001, 0.001, 0.001)
        sneeze_obj.keyframe_insert("location", frame=f)
        sneeze_obj.keyframe_insert("scale", frame=f)

        pt = ch["puff_t"]
        if 0.001 < pt < 0.99:
            puff_obj.location = (lerp(0.002, 0.0, pt), lerp(0.044, -0.005, pt), 0.218)
            puff_obj.scale = (0.8 + 1.2 * pt, 0.8 + 0.8 * pt, 0.8 + 0.8 * pt)
        else:
            puff_obj.scale = (0.001, 0.001, 0.001)
        puff_obj.keyframe_insert("location", frame=f)
        puff_obj.keyframe_insert("scale", frame=f)

        # Astra
        a_mover.location = ch["a_pos"]
        a_mover.keyframe_insert("location", frame=f)
        a_body.rotation_euler = ch["a_rot"]
        a_body.keyframe_insert("rotation_euler", frame=f)
        a_mast.rotation_euler = (0.0, ch["a_mast_tilt"], 0.0)
        a_mast.keyframe_insert("rotation_euler", frame=f)
        a_sail.scale = (1.0, 1.0, max(0.04, ch["astra_sail"]))
        a_sail.keyframe_insert("scale", frame=f)
        # Flap hinges from flat folded (-88 deg) up to crisp 0 deg shield wall (angled 35 deg around Z)!
        a_flap.rotation_euler = (math.radians(lerp(-88.0, 0.0, ch["astra_flap"])), 0.0, math.radians(35.0 * ch["astra_flap"]))
        a_flap.keyframe_insert("rotation_euler", frame=f)
        for lid in a_lids:
            lid.scale = (1.0, 1.0, ch["a_lid"])
            lid.keyframe_insert("scale", frame=f)
        ds = max(0.001, ch["a_drip_vis"])
        a_drip.location = (-0.030, -0.014, ch["a_drip_z"])
        a_drip.scale = (ds, ds, ds)
        a_drip.keyframe_insert("location", frame=f)
        a_drip.keyframe_insert("scale", frame=f)

        # 8. Camera Choreography (QUATERNION hemisphere continuity — ZERO Euler wraps!)
        cloc, ctgt, clens, cfstop, cdof, cfdist = eval_camera(t, shot_id, st0, st1, tx)
        cam.location = cloc
        direction = ctgt - cloc
        q = direction.to_track_quat('-Z', 'Y')
        if prev_quat is not None and shot_id == prev_shot_id:
            if prev_quat.dot(q) < 0.0:
                q = -q
        prev_quat = q.copy()
        prev_shot_id = shot_id
        cam.rotation_quaternion = q
        cam.data.lens = clens
        cam.data.dof.use_dof = cdof
        cam.data.dof.aperture_fstop = cfstop
        cam.data.dof.focus_distance = cfdist

        cam.keyframe_insert("location", frame=f)
        cam.keyframe_insert("rotation_quaternion", frame=f)
        cam.data.keyframe_insert("lens", frame=f)
        cam.data.dof.keyframe_insert("use_dof", frame=f)
        cam.data.dof.keyframe_insert("aperture_fstop", frame=f)
        cam.data.dof.keyframe_insert("focus_distance", frame=f)

    # Set CONSTANT interpolation across shot cut boundaries on CAM_MAIN so cuts are razor-sharp (never 1-frame camera whips!)
    shot_end_frames = set()
    for sh in SHOTS[:-1]:
        fe = min(TOTAL_FRAMES, t_to_f(sh[3]) - 1)
        shot_end_frames.add(fe)

    def set_cut_constant(id_data):
        if not id_data.animation_data or not id_data.animation_data.action:
            return
        act = id_data.animation_data.action
        # Blender 5.3 layered actions support via layers/strips/channelbags OR legacy fcurves
        fcurves = []
        if hasattr(act, "layers"):
            for layer in act.layers:
                for strip in layer.strips:
                    for bag in getattr(strip, "channelbags", []):
                        fcurves.extend(bag.fcurves)
        elif hasattr(act, "fcurves"):
            fcurves.extend(act.fcurves)
        for fc in fcurves:
            for kp in fc.keyframe_points:
                if int(round(kp.co[0])) in shot_end_frames:
                    kp.interpolation = 'CONSTANT'

    set_cut_constant(cam)
    set_cut_constant(cam.data)

    # Build shots/manifest.json
    manifest_shots = []
    for sh in SHOTS:
        sid, beat, s0, s1, cam_type, desc = sh
        fs = t_to_f(s0)
        fe = min(TOTAL_FRAMES, t_to_f(s1) - 1) if s1 < 180.0 else TOTAL_FRAMES
        manifest_shots.append({
            "shot": sid,
            "beat": beat,
            "start_s": s0,
            "end_s": s1,
            "frame_start": fs,
            "frame_end": fe,
            "frames": fe - fs + 1,
            "cam_type": cam_type,
            "description": desc,
        })

    manifest = {
        "title": "MAKE A WISH",
        "fps": FPS,
        "resolution": [1920, 1080],
        "total_frames": TOTAL_FRAMES,
        "duration_s": 180.0,
        "timings_source": timings_path,
        "shots": manifest_shots,
    }
    os.makedirs(os.path.dirname(MANIFEST_OUT), exist_ok=True)
    with open(MANIFEST_OUT, "w") as fp:
        json.dump(manifest, fp, indent=2)

    bpy.ops.wm.save_as_mainfile(filepath=ANIM_BLEND)
    return {
        "saved": ANIM_BLEND,
        "manifest": MANIFEST_OUT,
        "shots": len(manifest_shots),
        "sampled_frames": len(sorted_frames),
        "timings_source": timings_path,
    }


if __name__ == "__main__":
    res = bake_all()
    print("BAKE COMPLETE:", res)
