#!/usr/bin/env python3
"""Place voiced lines on the film timeline -> timings.json + dialogue stem (48k stereo, 180 s).
Rule: speech (first non-tag char) starts at max(target, prev_end + GAP). Warn when a line overruns its shot."""
import json, re, subprocess, numpy as np, pathlib
SR, DUR, GAP = 48000, 180.0, 0.06
lines = json.load(open("lines_lock.json"))
shots = {}
for m in re.finditer(r"\*\*(S\d+) · (\d+):(\d+\.\d) *[–-] *(\d+):(\d+\.\d)", open("/d1/bar6/notes/script.md").read()):
    shots[m.group(1)] = (int(m.group(2))*60+float(m.group(3)), int(m.group(4))*60+float(m.group(5)))
PAN = {"Neon": -0.25, "Fable": 0.0, "Astra": 0.25, "Jeremy": 0.1}
GAIN = {"Neon": 1.0, "Fable": 1.0, "Astra": 1.0, "Jeremy": 1.0}
def load(p, tempo=1.0):
    af = ["-af", f"rubberband=tempo={tempo:.4f}:transients=crisp"] if tempo != 1.0 else []
    raw = subprocess.run(["ffmpeg","-v","error","-i",p,*af,"-ac","1","-ar",str(SR),"-f","f32le","-"],capture_output=True).stdout
    return np.frombuffer(raw, np.float32)
stem = np.zeros((int(SR*DUR)+SR, 2), np.float32)
out, prev_end, warn = [], -1, []
order = sorted(lines, key=lambda x: x["target"])
for k, L in enumerate(order):
    j = json.load(open(f"takes/{L['id']}.json")); a = j["alignment"]
    ch, st, en = a["characters"], a["character_start_times_seconds"], a["character_end_times_seconds"]
    words, cur, inb = [], None, False
    for i, c in enumerate(ch):
        if c == "[": inb = True; continue
        if c == "]": inb = False; continue
        if inb: continue
        if c.isspace():
            if cur: words.append(cur); cur = None
            continue
        if cur is None: cur = {"w": "", "start": st[i], "end": en[i]}
        cur["w"] += c; cur["end"] = en[i]
    if cur: words.append(cur)
    words = [w for w in words if re.search(r"[A-Za-z]", w["w"])]
    start = max(L["target"], prev_end + GAP)
    # deadline: next line's target (same or next shot) or this shot's end
    nxt = order[k+1]["target"] if k+1 < len(order) else DUR
    deadline = min(nxt, shots[L["shot"]][1] + 0.5) - GAP
    dur = words[-1]["end"] - words[0]["start"]
    tempo = 1.0
    if dur > deadline - start: tempo = min(1.12, dur / max(0.05, deadline - start))
    if tempo > 1.0:
        for w in words: w["start"] /= tempo; w["end"] /= tempo
    s0 = words[0]["start"]
    offset = start - s0                      # film time of take t=0
    y = load(f"takes/{L['id']}.mp3", tempo)
    # trim take to [max(0,s0-0.6), last word end + 0.35] to drop dead air but keep breaths/tag sounds
    a0 = max(0.0, s0 - 0.6); a1 = min(len(y)/SR, words[-1]["end"] + 0.35)
    seg = y[int(a0*SR):int(a1*SR)].copy()
    f = int(0.01*SR); seg[:f] *= np.linspace(0,1,f); seg[-f:] *= np.linspace(1,0,f)
    i0 = int((offset + a0)*SR)
    if i0 < 0: seg = seg[-i0:]; i0 = 0
    p = PAN[L["speaker"]]; gl, gr = np.cos((p+1)*np.pi/4), np.sin((p+1)*np.pi/4)
    stem[i0:i0+len(seg), 0] += seg*gl*1.414*GAIN[L["speaker"]]; stem[i0:i0+len(seg), 1] += seg*gr*1.414*GAIN[L["speaker"]]
    ws = [{"w": w["w"], "start": round(offset+w["start"],3), "end": round(offset+w["end"],3)} for w in words]
    end = ws[-1]["end"]; prev_end = end
    sh = shots[L["shot"]]
    if end > sh[1] + 0.25 or start - L["target"] > 0.3:
        warn.append(f"{L['id']}: target {L['target']:.2f} placed {start:.2f}-{end:.2f}, shot {sh[0]:.1f}-{sh[1]:.1f}")
    out.append({"id": L["id"], "shot": L["shot"], "speaker": L["speaker"], "text": re.sub(r"\[[^\]]*\]\s*","",L["text"]).strip(),
                "start": ws[0]["start"], "end": end, "tempo": round(tempo,3), "words": ws})
stem = stem[:int(SR*DUR)]
json.dump({"fps": 24, "duration": DUR, "lines": out}, open("timings.json","w"), indent=1)
pathlib.Path("/d1/bar6/audio/mix").mkdir(exist_ok=True)
subprocess.run(["ffmpeg","-y","-v","error","-f","f32le","-ar",str(SR),"-ac","2","-i","-","-c:a","pcm_s24le","/d1/bar6/audio/mix/dialogue_stem.wav"], input=stem.tobytes())
print(len(out), "lines placed;", "peak", float(np.abs(stem).max()))
print("\n".join(warn) or "no warnings")
