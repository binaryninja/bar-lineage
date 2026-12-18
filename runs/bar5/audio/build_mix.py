#!/usr/bin/env python3
"""Fable's audio assembly: places dialogue/SFX/music on the 180 s timeline and writes
  audio/mix_180s.wav          48 kHz stereo master (loudness-normalised ~ -16 LUFS)
  audio/stems/{dialogue,music,sfx}.wav   same timeline, un-normalised, for Astra's final mix
  audio/timing.json           every line: scene, speaker, text, start, end, words[{w,start,end}]
  audio/captions.srt          one cue per line (audio tags removed)
No API calls: only uses cached files. Run: python3 audio/build_mix.py"""
import json, os, re, subprocess
import numpy as np

SR = 48000
DUR = 180.0
HERE = os.path.dirname(os.path.abspath(__file__))
P = lambda *a: os.path.join(HERE, *a)
USER_TAKE = os.environ.get("USER_TAKE", "jeremy")
VOICE2NAME = {"IxmWj8KacluVygnBAbPh": "NEON", "lCRGRkL8hSvyCK0gosFc": "FABLE",
              "vJz7FP0ctNmfalcl89rt": "ASTRA", "kFgmwvB57Ns26OqJ9WBN": "BARTENDER"}

def load(path):
    raw = subprocess.run(["ffmpeg", "-v", "quiet", "-i", path, "-ac", "2", "-ar", str(SR),
                          "-f", "f32le", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, 2).copy()

def db(x): return 10 ** (x / 20)

N = int(DUR * SR)
os.makedirs(P("stems"), exist_ok=True)
dia, mus, sfx = (np.zeros((N, 2), np.float32) for _ in range(3))

def place(buf, clip, t, gain=1.0, pan=0.0, fade_in=0.0, fade_out=0.0):
    clip = clip * gain
    if pan:
        clip = clip * np.array([min(1, 1 - pan), min(1, 1 + pan)], np.float32)
    n = len(clip)
    if fade_in: k = min(n, int(fade_in * SR)); clip[:k] *= np.linspace(0, 1, k)[:, None]
    if fade_out: k = min(n, int(fade_out * SR)); clip[n - k:] *= np.linspace(1, 0, k)[:, None]
    s = int(t * SR)
    if s >= N: return
    e = min(N, s + n)
    buf[s:e] += clip[: e - s]

# ---------------- dialogue ----------------
SCENE_AT = {"A": 15.5, "USER": 43.3, "B": 52.8, "C": 61.5, "D": 85.5,
            "E1": 113.0, "E2": 123.0, "E3": 136.0, "F": 151.5, "G": 170.0}
TAG = re.compile(r"\[[^\]]*\]")

def jukebox(clip):
    """Make the USER line sound like it comes out of an old jukebox speaker."""
    tmp_in, tmp_out = P("stems", "_user_in.wav"), P("stems", "_user_out.wav")
    import wave
    with wave.open(tmp_in, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((np.clip(clip, -1, 1) * 32767).astype("<i2").tobytes())
    subprocess.run(["ffmpeg", "-v", "quiet", "-y", "-i", tmp_in, "-af",
                    "highpass=f=250,lowpass=f=4200,equalizer=f=1500:t=q:w=1:g=4,"
                    "aecho=0.8:0.5:18:0.18,acompressor=threshold=-18dB:ratio=3", tmp_out], check=True)
    out = load(tmp_out); os.remove(tmp_in); os.remove(tmp_out)
    return out

lines = []
for scene, t0 in SCENE_AT.items():
    base = P("dialogue", f"USER_{USER_TAKE}" if scene == "USER" else scene)
    meta = json.load(open(base + ".json"))
    clip = load(base + ".mp3")
    if scene == "USER":
        clip = jukebox(clip) * 1.1
        place(dia, clip, t0, pan=-0.35)   # jukebox sits screen-left
        segs = [{"start_time_seconds": 0.0, "end_time_seconds": len(clip) / SR,
                 "character_start_index": 0, "character_end_index": len(meta["alignment"]["characters"]),
                 "speaker": "USER"}]
    else:
        place(dia, clip, t0)
        segs = meta["voice_segments"]
        for s in segs: s["speaker"] = VOICE2NAME[s["voice_id"]]
    al = meta["alignment"]
    chars, cs, ce = al["characters"], al["character_start_times_seconds"], al["character_end_times_seconds"]
    for s in segs:
        a, b = s["character_start_index"], s["character_end_index"]
        raw = "".join(chars[a:b])
        # words, skipping [tags]
        words, cur, depth = [], None, 0
        for i in range(a, b):
            c = chars[i]
            if c == "[": depth += 1
            if depth or c.isspace():
                if cur: words.append(cur); cur = None
            else:
                if cur is None: cur = {"w": "", "start": round(t0 + cs[i], 3)}
                cur["w"] += c; cur["end"] = round(t0 + ce[i], 3)
            if c == "]": depth -= 1
        if cur: words.append(cur)
        text = re.sub(r"\s+", " ", TAG.sub("", raw)).strip()
        if not words: continue
        lines.append({"scene": scene, "speaker": s["speaker"], "text": text,
                      "start": words[0]["start"], "end": words[-1]["end"], "words": words})
lines.sort(key=lambda l: l["start"])

# ---------------- SFX ----------------
seg = {l["text"][:18]: l for l in lines}
def line_start(prefix):
    for l in lines:
        if l["text"].startswith(prefix): return l["start"]
    raise KeyError(prefix)
def word_time(word):
    for l in lines:
        for w in l["words"]:
            if w["w"].strip(".,!?\"'").upper() == word.upper(): return w["start"]
    raise KeyError(word)

S = lambda n: load(P("sfx", n + ".mp3"))
rain = S("rain_room")
t = 0.0
while t < DUR:   # loop rain with crossfades
    place(sfx, rain, max(0, t - 1.0), gain=db(-2), fade_in=1.0 if t else 0.0, fade_out=1.0)
    t += len(rain) / SR - 1.0
place(sfx, rain[: int(17 * SR)], 0.0, gain=db(1), fade_in=0.3, fade_out=4.0)  # rain up front in the cold open
EVENTS = [  # (name, time, gain_db, pan)
    ("neon_on", 1.5, -8, 0.3), ("glass_polish", 4.0, -14, 0.1), ("glass_polish", 9.5, -16, 0.1),
    ("boot_neon", line_start("Whoa") - 1.4, -9, -0.3),
    ("boot_astra", line_start("Systems") - 1.0, -9, 0.3),
    ("boot_fable", line_start("Mm.") - 2.3, -9, 0.0),
    ("servo", line_start("Bar.") - 0.9, -14, 0.0), ("servo", line_start("Walked") - 0.6, -15, -0.3),
    ("jukebox_on", 41.6, -8, -0.35), ("napkin_slide", 51.4, -10, 0.0),
    ("napkin_slide", line_start("There's a second") - 0.3, -11, 0.05),
    ("chalk", line_start("\"One line") + 0.2, -13, 0.4), ("chalk", line_start("I claim the final") + 0.1, -12, 0.4),
    ("servo", line_start("Fine.") - 0.6, -15, -0.3),
    ("whoosh", 109.6, -10, 0.0), ("typing", 110.4, -14, 0.3),
    ("rain_splash", word_time("TOO") - 0.2, -9, -0.4), ("jukebox_flip", 119.6, -11, -0.35),
    ("typing", 131.0, -14, 0.3), ("whoosh", 133.9, -11, 0.0), ("whoosh", 145.5, -10, 0.0),
    ("render_done", 147.6, -9, 0.0),
    ("glass_down", line_start("So. Three") - 0.5, -7, 0.1),
    ("sign_flip", line_start("Done") + 0.8, -9, 0.3),
]
for n, tt, g, pan in EVENTS:
    place(sfx, S(n), tt, gain=db(g), pan=pan)

# ---------------- music ----------------
score, ending = load(P("music", "score.mp3")), load(P("music", "ending.mp3"))
score = score[: int(149.6 * SR)]
place(mus, score, 0.0, fade_in=2.0, fade_out=2.5)
place(mus, ending, 148.4, fade_in=0.6)

# duck music under dialogue (smoothed envelope)
env = np.abs(dia).max(axis=1)
hop = SR // 100
frames = env[: len(env) // hop * hop].reshape(-1, hop).max(axis=1)
active = (frames > db(-38)).astype(np.float32)
k = 60  # 0.6 s hold
active = np.convolve(active, np.ones(k), "same") > 0
g = np.where(active, db(-12), 1.0).astype(np.float32)
sm = np.zeros_like(g)
for i in range(len(g)):   # attack 0.15 s / release 0.6 s
    prev = sm[i - 1] if i else g[0]
    a = 0.15 if g[i] < prev else 0.035
    sm[i] = prev + (g[i] - prev) * a
gain = np.repeat(sm, hop)
gain = np.pad(gain, (0, N - len(gain)), constant_values=1.0)
mus *= (gain * db(-3))[:, None]

# end fade
fade = np.ones(N, np.float32); k = int(1.5 * SR); fade[-k:] = np.linspace(1, 0, k)
for b in (dia, mus, sfx): b *= fade[:, None]

# ---------------- write ----------------
import wave
def write(path, buf):
    with wave.open(path, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((np.clip(buf, -1, 1) * 32767).astype("<i2").tobytes())
os.makedirs(P("stems"), exist_ok=True)
write(P("stems", "dialogue.wav"), dia); write(P("stems", "music.wav"), mus); write(P("stems", "sfx.wav"), sfx)
write(P("stems", "_premix.wav"), (dia + mus + sfx) * 0.8)
subprocess.run(["ffmpeg", "-v", "quiet", "-y", "-i", P("stems", "_premix.wav"), "-af",
                "loudnorm=I=-16:TP=-1.5:LRA=11", "-ar", str(SR), "-c:a", "pcm_s16le",
                "-t", str(DUR), P("mix_180s.wav")], check=True)
os.remove(P("stems", "_premix.wav"))

json.dump({"duration": DUR, "fps": 24, "user_take": USER_TAKE, "scene_offsets": SCENE_AT,
           "beats": [{"n": 1, "name": "Cold open", "start": 0, "end": 14.5},
                     {"n": 2, "name": "Boot up", "start": 14.5, "end": 41.5},
                     {"n": 3, "name": "The goal", "start": 41.5, "end": 60.5},
                     {"n": 4, "name": "Reading the room", "start": 60.5, "end": 84.5},
                     {"n": 5, "name": "The split", "start": 84.5, "end": 109.5},
                     {"n": 6, "name": "Work montage", "start": 109.5, "end": 147.5},
                     {"n": 7, "name": "The render", "start": 147.5, "end": 169.5},
                     {"n": 8, "name": "Punchline / done", "start": 169.5, "end": 180}],
           "sfx": [{"name": n, "t": round(tt, 3)} for n, tt, _, _ in EVENTS],
           "lines": lines}, open(P("timing.json"), "w"), indent=1)

def ts(x):
    ms = int(round(x * 1000)); h, ms = divmod(ms, 3600000); m, ms = divmod(ms, 60000); s, ms = divmod(ms, 1000)
    return f"{h:02}:{m:02}:{s:02},{ms:03}"
with open(P("captions.srt"), "w") as f:
    for i, l in enumerate(lines, 1):
        who = l["speaker"].title()
        nxt = lines[i]["start"] - 0.04 if i < len(lines) else DUR
        end = max(l["end"], min(l["end"] + 0.25, nxt))
        txt = re.sub(r"\b([A-Z]{2,})\b", lambda m: m.group(1) if m.group(1) in ("README",) else f"<i>{m.group(1).lower()}</i>", l["text"])
        f.write(f"{i}\n{ts(l['start'])} --> {ts(end)}\n{who}: {txt}\n\n")
print(f"{len(lines)} lines; wrote mix_180s.wav, stems/, timing.json, captions.srt")
