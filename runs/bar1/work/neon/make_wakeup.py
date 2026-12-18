#!/usr/bin/env python3
"""Synthesize /d1/bar/.film/wakeup.wav: 6.0s mono 24 kHz neon-sign wake-up cue.

Timeline:
  0.00 - 0.55s : Low "building breathing" room hum before power hits
  0.55s        : Heavy wall breaker switch thunk
  0.60 - 1.50s : Transformer ballast charging up (60/120/180 Hz + faint coil whine)
  1.50 - 3.15s : Three neon gas-tube flicker/stutter ignition arcs
  3.15s        : Full sign catches with glassy resonance + crisp ionization sizzle
  3.15 - 4.00s : Warm glowing neon hum ("cold glass, neon hum")
  4.00 - 6.00s : Smoothly ducks under Neon's opening voice at 4.0s and fades cleanly
"""

import wave
from pathlib import Path
import numpy as np
from scipy.signal import butter, filtfilt

SR = 24000
DUR = 6.0
N = int(SR * DUR)
t = np.arange(N, dtype=np.float64) / SR
rng = np.random.default_rng(42)


def bandpass(sig, lo, hi, order=3):
    b, a = butter(order, [lo / (SR / 2), hi / (SR / 2)], btype="band")
    return filtfilt(b, a, sig)


def lowpass(sig, hi, order=3):
    b, a = butter(order, hi / (SR / 2), btype="low")
    return filtfilt(b, a, sig)


def highpass(sig, lo, order=3):
    b, a = butter(order, lo / (SR / 2), btype="high")
    return filtfilt(b, a, sig)


def add_at(buf, start_s, chunk):
    idx = int(round(start_s * SR))
    if idx < 0:
        chunk = chunk[-idx:]
        idx = 0
    end = min(len(buf), idx + len(chunk))
    if end > idx:
        buf[idx:end] += chunk[: end - idx]


audio = np.zeros(N, dtype=np.float64)

# 1) "Building breathing" sub-hum (0.00 - 3.4s): slow chest-like swell before the sign catches
breath_env = np.sin(np.pi * np.clip(t / 3.4, 0, 1)) ** 1.3
breath_mod = 0.65 + 0.35 * np.sin(2 * np.pi * 0.42 * t - 0.5)
room_hum = (
    0.055 * np.sin(2 * np.pi * 59.6 * t)
    + 0.032 * np.sin(2 * np.pi * 119.2 * t + 0.4)
    + 0.015 * lowpass(rng.normal(0, 1, N), 220)
) * breath_env * breath_mod
audio += room_hum

# 2) Heavy wall breaker switch thunk at 0.55s
sw_len = int(0.14 * SR)
ts = np.arange(sw_len) / SR
# Mechanical double-click (lever snap + contact latch 18ms later)
click1 = bandpass(rng.normal(0, 1, sw_len), 900, 4800) * np.exp(-ts * 140) * 0.42
thump = np.sin(2 * np.pi * (135 * np.exp(-ts * 22) + 42) * ts) * np.exp(-ts * 38) * 0.38
click2_env = np.where(ts >= 0.018, np.exp(-(ts - 0.018) * 180), 0.0)
click2 = bandpass(rng.normal(0, 1, sw_len), 1600, 6200) * click2_env * 0.32
add_at(audio, 0.55, click1 + thump + click2)

# 3) Ballast transformer charging & steady neon hum (0.58s -> 6.0s)
# Build flicker gate: charging ramp -> three stutter bursts -> full catch at 3.15s -> duck at 4.0s
gate = np.zeros(N, dtype=np.float64)
# Gentle ballast undercurrent after switch
after_sw = np.clip((t - 0.58) / 0.35, 0, 1)
gate += 0.22 * after_sw

# Flicker pulses before catching
flickers = [
    (1.48, 0.11, 0.72),
    (1.66, 0.06, 0.50),
    (2.08, 0.14, 0.85),
    (2.56, 0.09, 0.78),
    (2.74, 0.17, 0.92),
]
for start, dur, amp in flickers:
    seg = np.exp(-((t - (start + dur * 0.4)) / (dur * 0.55)) ** 4)
    gate = np.maximum(gate, amp * seg)

# Full ignition catch at 3.15s
catch_ramp = 1.0 / (1.0 + np.exp(-(t - 3.15) / 0.025))
# Subtle natural gas-tube shimmer once lit
shimmer = 1.0 + 0.04 * np.sin(2 * np.pi * 11.5 * t) + 0.025 * np.sin(2 * np.pi * 23.0 * t)
gate = np.maximum(gate, catch_ramp * shimmer)

# Smooth duck from 3.95s -> 4.35s so Neon's voice at 4.0s sits cleanly on top, then fade out by 6.0s
duck = 1.0 - 0.62 * (1.0 / (1.0 + np.exp(-(t - 4.10) / 0.12)))
fade_out = np.clip((6.0 - t) / 1.35, 0, 1) ** 1.4
master_env = gate * duck * fade_out

# Warm neon harmonic buzz (60 Hz mains + 120 Hz full-wave rectifier buzz + odd/even overtones)
phase_jitter = 0.002 * np.cumsum(lowpass(rng.normal(0, 1, N), 12))
buzz = (
    0.16 * np.sin(2 * np.pi * 60.0 * t + phase_jitter)
    + 0.24 * np.sin(2 * np.pi * 120.0 * t + 2 * phase_jitter + 0.3)
    + 0.11 * np.sin(2 * np.pi * 180.0 * t + 3 * phase_jitter)
    + 0.095 * np.sin(2 * np.pi * 240.0 * t + 4 * phase_jitter + 0.7)
    + 0.055 * np.sin(2 * np.pi * 360.0 * t)
    + 0.032 * np.sin(2 * np.pi * 480.0 * t)
    + 0.018 * np.sin(2 * np.pi * 600.0 * t)
)
# Delicate high-frequency glass/ballast sizzle
whine_freq = 3680.0 + 240.0 * (1.0 - np.exp(-np.maximum(t - 0.58, 0) * 1.4))
whine = 0.014 * np.sin(2 * np.pi * np.cumsum(whine_freq) / SR) * np.clip((t - 0.58) * 3, 0, 1)
tube_air = bandpass(rng.normal(0, 1, N), 2200, 6800) * 0.022

audio += (buzz + whine + tube_air) * master_env

# 4) Electric spark crackles at each flicker attempt and ignition catch
for start, dur, amp in flickers + [(3.15, 0.22, 1.15)]:
    clen = int((dur + 0.08) * SR)
    tc = np.arange(clen) / SR
    # Sharp ionization crackle + resonant tube ping
    crackle = bandpass(rng.normal(0, 1, clen), 1400, 8200) * np.exp(-tc * 34) * (0.28 * amp)
    pop = np.sin(2 * np.pi * 210 * np.exp(-tc * 15) * tc) * np.exp(-tc * 45) * (0.15 * amp)
    add_at(audio, start, crackle + pop)

# 5) "Cold glass" delicate harmonic chime right as the sign catches (3.16s)
glen = int(2.2 * SR)
tg = np.arange(glen) / SR
# Warm bar-glass overtones (D5 / A5 / F#6 gentle shimmer)
glass = (
    0.055 * np.sin(2 * np.pi * 587.33 * tg) * np.exp(-tg * 2.2)
    + 0.038 * np.sin(2 * np.pi * 880.00 * tg) * np.exp(-tg * 2.7)
    + 0.020 * np.sin(2 * np.pi * 1479.98 * tg) * np.exp(-tg * 3.6)
) * np.minimum(tg * 40, 1.0)
add_at(audio, 3.16, glass)

# Gentle high-pass to remove DC / sub-20Hz rumble + soft fade in/out edges
audio = highpass(audio, 28, order=2)
audio[: int(0.03 * SR)] *= np.linspace(0, 1, int(0.03 * SR))
audio[-int(0.15 * SR) :] *= np.linspace(1, 0, int(0.15 * SR))

# Normalize cleanly to match foley.wav headroom (~0.45 peak)
peak = float(np.max(np.abs(audio)))
if peak > 0:
    audio = audio * (0.45 / peak)

out_path = Path("/d1/bar/.film/wakeup.wav")
pcm = (np.clip(audio, -1.0, 1.0) * 32767).astype("<i2")
with wave.open(str(out_path), "wb") as w:
    w.setparams((1, 2, SR, N, "NONE", "not compressed"))
    w.writeframes(pcm.tobytes())

rms = float(np.sqrt(np.mean(audio**2)))
rms_voice = float(np.sqrt(np.mean(audio[int(4.2 * SR) :] ** 2)))
print(f"Wrote {out_path}: {N} frames ({N/SR:.2f}s), peak={np.max(np.abs(audio)):.3f}, rms={rms:.3f}, rms_under_voice={rms_voice:.3f}")
