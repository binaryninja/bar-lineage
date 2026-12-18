#!/usr/bin/env python3
"""Per-character mouth/visor amplitude per 24 fps frame (0..1), from the placed dialogue clips.
Output: script/mouth.json  {"fps":24, "frames":4320, "Fable":[...], "Neon":[...], ...}"""
import json, os, subprocess
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SR, FPS, LENGTH = 48000, 24, 180.0
NF = int(FPS * LENGTH)
tl = json.load(open(os.path.join(ROOT, 'script', 'timeline.json')))
man = json.load(open(os.path.join(ROOT, 'audio', 'cache', 'manifest.json')))
tracks = {}
for l in tl['lines']:
    sp = 'Bartender' if l['speaker'] == 'Narrator' else l['speaker']
    buf = tracks.setdefault(sp, np.zeros(int(SR * LENGTH), np.float32))
    raw = subprocess.check_output(['ffmpeg', '-v', 'error', '-i', os.path.join(ROOT, man[l['id']]['mp3']),
                                   '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'])
    x = np.frombuffer(raw, np.float32)
    i = int(l['start'] * SR)
    x = x[:len(buf) - i]
    buf[i:i + len(x)] += x
out = {'fps': FPS, 'frames': NF, 'note': 'value per frame 0..1; smooth already applied (attack 1 frame, release ~3 frames)'}
hop = SR // FPS
for sp, buf in tracks.items():
    rms = np.sqrt(np.mean(buf[:NF * hop].reshape(NF, hop) ** 2, axis=1))
    db = 20 * np.log10(rms + 1e-9)
    v = np.clip((db + 45) / 30, 0, 1)  # -45 dBFS -> 0, -15 dBFS -> 1
    sm, cur = np.zeros_like(v), 0.0
    for k, a in enumerate(v):
        cur = a if a > cur else cur * 0.6 + a * 0.4
        sm[k] = cur
    out[sp] = [round(float(a), 3) for a in sm]
json.dump(out, open(os.path.join(ROOT, 'script', 'mouth.json'), 'w'))
print({sp: round(float(np.mean(np.array(out[sp]) > 0.1)), 3) for sp in tracks})
