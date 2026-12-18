#!/usr/bin/env python3
"""Lay out the script, write timeline + captions, and mix dialogue/music/SFX stems.

Inputs : script/script.json, audio/cache/manifest.json (gen_voices.py), audio/sfx/*.mp3, audio/music/bed.mp3
Outputs: script/timeline.json, script/captions.srt, script/captions.vtt,
         audio/stems/{dialogue,music,sfx}.wav, audio/final_mix.wav  (all 180.000 s, 48 kHz stereo)
"""
import json, os, re, subprocess
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SR, LENGTH = 48000, 180.0
N = int(SR * LENGTH)
PAN = {'Narrator': 0.0, 'Fable': 0.0, 'Neon': 0.22, 'Astra': -0.22, 'User': 0.0}
GAIN_DB = {'Narrator': 0.0, 'Fable': 0.0, 'Neon': -1.0, 'Astra': 0.0, 'User': -1.0}


def P(*a):
    return os.path.join(ROOT, *a)


def load(path):
    raw = subprocess.check_output(['ffmpeg', '-v', 'error', '-i', path, '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-'])
    return np.frombuffer(raw, np.float32).reshape(-1, 2).copy()


def db(x):
    return 10 ** (x / 20)


def place(buf, clip, t, gain=1.0, fade_out=0.0):
    i = int(round(t * SR))
    if i >= N:
        return
    c = clip[: N - i] * gain
    if fade_out:
        k = min(len(c), int(fade_out * SR))
        c[-k:] *= np.linspace(1, 0, k)[:, None]
    buf[i:i + len(c)] += c


def layout(script, manifest):
    t, out = 0.0, []
    for line in script['lines']:
        al = json.load(open(P(manifest[line['id']]['align'])))['alignment']
        speech = al['character_end_times_seconds'][-1]
        if 'start' in line:
            if line['start'] < t - 1e-6:
                raise SystemExit(f"{line['id']} start {line['start']} overlaps previous end {t:.2f}")
            start = line['start']
        else:
            start = t + line['gap']
        out.append({**line, 'start': round(start, 3), 'end': round(start + speech, 3), 'align': al,
                    'mp3': manifest[line['id']]['mp3']})
        t = max(t, start + speech)
    if t > LENGTH - 3:
        raise SystemExit(f'dialogue ends at {t:.2f}, too late')
    return out


def cue_sheet(lines):
    by = {l['id']: l for l in lines}
    s = lambda i: by[i]['start']
    e = lambda i: by[i]['end']
    return [
        # name, time, gain_db, note
        ('neon_on', 0.6, -6, 'neon sign flickers on'),
        ('glass_polish', 9.6, -8, 'bartender sets a glass down'),
        ('boot_fable', s('L03') - 1.7, -8, 'Fable boots'),
        ('file_glow', e('L04') - 1.0, -10, 'GOAL.md glows on the counter'),
        ('boot_neon', e('L04') + 0.1, -8, 'Neon boots'),
        ('boot_astra', e('L05') + 0.1, -8, 'Astra boots'),
        ('whoosh', s('L07') - 0.9, -12, 'transition to beat 3'),
        ('file_glow', s('L08') - 0.4, -12, 'the joke is read off GOAL.md'),
        ('phone_msg', s('L13') - 1.4, -8, "user's message arrives"),
        ('chat_flurry', e('L16') - 0.3, -12, 'chat bubbles fly'),
        ('chat_ping', s('L17'), -10, 'Fable: Agreed'),
        ('chat_ping', s('L18'), -10, 'Neon: Claiming visuals'),
        ('whoosh', s('L20') - 1.0, -12, 'transition to beat 5'),
        ('record_scratch', e('L22') + 0.05, -10, 'double claim collision'),
        ('cube_pop', e('L22') + 1.1, -6, 'default cube appears'),
        ('chat_ping', s('L27'), -12, 'Astra releases Blender'),
        ('whoosh', s('L28') - 1.0, -12, 'transition to montage'),
        ('typing_montage', s('L29'), -16, 'montage work'),
        ('chat_ping', s('L30'), -12, 'Fable reminder'),
        ('chat_ping', s('L31'), -12, 'the ack'),
        ('whoosh', s('L34') - 1.0, -12, 'transition to done'),
        ('done_ding', e('L35') + 0.05, -7, '[done] sent'),
        ('glass_polish', s('L38') - 2.6, -10, 'last call glass'),
        ('neon_off', e('L41') + 0.7, -6, 'sign buzzes off'),
    ]


def srt_time(t, sep=','):
    ms = int(round(t * 1000))
    return f'{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d}{sep}{ms % 1000:03d}'


def caption_chunks(line, maxlen=74):
    """Split a line at sentence ends into chunks of <= maxlen chars, timed from character alignment."""
    text, al = line['text'], line['align']
    st, en = al['character_start_times_seconds'], al['character_end_times_seconds']
    if 'caption' in line:  # display text differs from spoken text: split by sentence, time proportionally
        parts = re.split(r'(?<=[.!?])\s+', line['caption'])
        groups, cur = [], ''
        for part in parts:
            if cur and len(cur) + 1 + len(part) > maxlen:
                groups.append(cur)
                cur = part
            else:
                cur = (cur + ' ' + part).strip()
        groups.append(cur)
        split = []
        for g in groups:  # break an over-long sentence into word runs
            words, run = g.split(), ''
            for w in words:
                if run and len(run) + 1 + len(w) > maxlen:
                    split.append(run)
                    run = w
                else:
                    run = (run + ' ' + w).strip()
            split.append(run)
        groups = split
        total, out, t0 = sum(len(g) for g in groups), [], 0.0
        dur = en[-1]
        for g in groups:
            t1 = t0 + dur * len(g) / total
            out.append((line['start'] + t0, line['start'] + t1, g))
            t0 = t1
        return out
    bounds = [m.end() for m in re.finditer(r'[.!?]+(?=\s)', text)] + [len(text)]
    chunks, a = [], 0
    for b in bounds:
        if chunks and len(text[chunks[-1][0]:b].strip()) <= maxlen and not (b - a > 0 and len(text[chunks[-1][0]:a]) > 30):
            chunks[-1] = (chunks[-1][0], b)
        else:
            chunks.append((a, b))
        a = b
    out = []
    for a, b in chunks:
        seg = text[a:b]
        lead = len(seg) - len(seg.lstrip())
        a2, b2 = a + lead, b - 1
        out.append((line['start'] + st[a2], line['start'] + en[b2], text[a2:b].strip()))
    return out


def wrap(s, width=42):
    if len(s) <= width:
        return s
    mid = len(s) // 2
    cut = min((i for i, c in enumerate(s) if c == ' '), key=lambda i: abs(i - mid))
    return s[:cut] + '\n' + s[cut + 1:]


def write_captions(lines):
    cues = []
    for l in lines:
        for i, (a, b, txt) in enumerate(caption_chunks(l)):
            label = 'Bartender' if l['speaker'] == 'Narrator' else l['speaker']
            cues.append([a, b + 0.35, f'{label}: {txt}' if i == 0 else txt, l['id']])
    cues.sort(key=lambda c: c[0])
    for i in range(len(cues) - 1):  # no overlaps except deliberate cross-talk
        if cues[i][1] > cues[i + 1][0]:
            cues[i][1] = max(cues[i][0] + 0.4, cues[i + 1][0])
    with open(P('script', 'captions.srt'), 'w') as f:
        for i, (a, b, txt, _) in enumerate(cues, 1):
            f.write(f'{i}\n{srt_time(a)} --> {srt_time(b)}\n{wrap(txt)}\n\n')
    with open(P('script', 'captions.vtt'), 'w') as f:
        f.write('WEBVTT\n\n')
        for a, b, txt, _ in cues:
            f.write(f"{srt_time(a, '.')} --> {srt_time(b, '.')}\n{wrap(txt)}\n\n")
    return cues


def main():
    script = json.load(open(P('script', 'script.json')))
    manifest = json.load(open(P('audio', 'cache', 'manifest.json')))
    lines = layout(script, manifest)
    cues = cue_sheet(lines)

    dia, sfx, mus = (np.zeros((N, 2), np.float32) for _ in range(3))
    for l in lines:
        clip = load(P(l['mp3'])) * db(GAIN_DB[l['speaker']])
        p = PAN[l['speaker']]
        clip[:, 0] *= np.sqrt(0.5 * (1 - p)) * np.sqrt(2)
        clip[:, 1] *= np.sqrt(0.5 * (1 + p)) * np.sqrt(2)
        place(dia, clip, l['start'])

    # rain/room bed: loop under everything, louder in the cold open and the outro
    rain = load(P('audio', 'sfx', 'rain_room.mp3'))
    xf = int(1.0 * SR)
    seg = rain[:-xf]
    loop = [seg]
    while sum(len(x) for x in loop) < N + SR:
        nxt = rain.copy()
        nxt[:xf] = nxt[:xf] * np.linspace(0, 1, xf)[:, None] + rain[-xf:] * np.linspace(1, 0, xf)[:, None]
        loop.append(nxt[:-xf])
    bed = np.concatenate(loop)[:N]
    tt = np.arange(N) / SR
    rain_env = np.interp(tt, [0, 1.5, 13, 17, 165, 170, 178, 180], [0, 1, 1, 0.4, 0.4, 0.8, 0.8, 0]) * db(4)
    sfx += bed * rain_env[:, None]
    cache = {}
    for name, t, g, _ in cues:
        cache.setdefault(name, load(P('audio', 'sfx', name + '.mp3')))
        place(sfx, cache[name], t, db(g), fade_out=0.3 if name == 'typing_montage' else 0.05)

    music = load(P('audio', 'music', 'bed.mp3'))[:N]
    mus[:len(music)] = music
    # duck music under dialogue: envelope from speech activity, 0.25 s attack / 0.8 s release
    act = np.zeros(N, np.float32)
    for l in lines:
        act[int((l['start'] - 0.15) * SR):int((l['end'] + 0.2) * SR)] = 1
    hop = SR // 100
    a = act[::hop]
    env, cur = np.zeros_like(a), 0.0
    for i, v in enumerate(a):
        k = 1 - np.exp(-1 / (25 if v > cur else 80))
        cur += (v - cur) * k
        env[i] = cur
    env = np.interp(np.arange(N) / hop, np.arange(len(env)), env)
    music_gain = db(-9) * (1 - env * (1 - db(-9)))  # -9 dB open, -18 dB under speech
    fade = np.interp(tt, [0, 2.5, 176.5, 180], [0, 1, 1, 0])
    mus *= (music_gain * fade)[:, None]

    os.makedirs(P('audio', 'stems'), exist_ok=True)
    mix = dia + sfx + mus
    peak = float(np.abs(mix).max())

    def wav(path, x):
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-',
                        '-c:a', 'pcm_s24le', path], input=x.astype(np.float32).tobytes(), check=True)

    for name, x in (('dialogue', dia), ('sfx', sfx), ('music', mus)):
        wav(P('audio', 'stems', name + '.wav'), x)
    tmp = P('audio', 'stems', '_premaster.wav')
    wav(tmp, mix / max(1.0, peak))
    # two-pass loudnorm to -16 LUFS / -1.5 dBTP, linear (no pumping)
    meas = subprocess.run(['ffmpeg', '-hide_banner', '-i', tmp, '-af', 'loudnorm=I=-16:TP=-1.5:LRA=11:print_format=json',
                           '-f', 'null', '-'], capture_output=True, text=True).stderr
    m = json.loads(meas[meas.rindex('{'):meas.rindex('}') + 1])
    af = (f"loudnorm=I=-16:TP=-1.5:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:"
          f"measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true,"
          f"aresample={SR},atrim=0:{LENGTH},apad=whole_dur={LENGTH}")
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', tmp, '-af', af, '-ar', str(SR), '-c:a', 'pcm_s24le',
                    P('audio', 'final_mix.wav')], check=True)
    os.remove(tmp)

    caps = write_captions(lines)
    timeline = {
        'length_s': LENGTH, 'sample_rate': SR, 'fps_hint': 24,
        'beats': {str(b): [min(l['start'] for l in lines if l['beat'] == b), max(l['end'] for l in lines if l['beat'] == b)]
                  for b in sorted({l['beat'] for l in lines})},
        'lines': [{k: l[k] for k in ('id', 'beat', 'speaker', 'text', 'start', 'end')} |
                  {'start_frame': int(l['start'] * 24), 'end_frame': int(np.ceil(l['end'] * 24))} for l in lines],
        'sfx': [{'name': n, 'time': round(t, 3), 'frame': int(t * 24), 'note': note} for n, t, _, note in cues],
        'captions': [{'start': round(a, 3), 'end': round(b, 3), 'text': txt} for a, b, txt, _ in caps],
    }
    json.dump(timeline, open(P('script', 'timeline.json'), 'w'), indent=1)
    print('dialogue ends', lines[-1]['end'], 'premaster peak', round(peak, 3), 'loudnorm in', m['input_i'])


if __name__ == '__main__':
    main()
