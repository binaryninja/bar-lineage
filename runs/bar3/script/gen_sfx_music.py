#!/usr/bin/env python3
"""Generate cached ElevenLabs sound effects and the music bed. Skips anything already on disk.
Usage: python3 script/gen_sfx_music.py [name ...]   (API key from $ELEVENLABS_API_KEY, never printed)"""
import json, os, sys, urllib.request
from concurrent.futures import ThreadPoolExecutor

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SFX_DIR = os.path.join(ROOT, 'audio', 'sfx')
MUSIC_DIR = os.path.join(ROOT, 'audio', 'music')

SFX = {
    'rain_room': ('Cozy late-night bar interior ambience, soft rain against the windows, distant low hum of a fridge, no voices, no music', 22, True),
    'neon_on': ('Old neon sign flickering on: electrical clicks, crackle, then a steady low buzz', 3.5, False),
    'neon_off': ('Neon sign buzzing then switching off with a click and a fading electrical hum', 3.0, False),
    'glass_polish': ('Bartender polishing a glass with a cloth, then setting it down on a wooden bar with a soft clink', 3.0, False),
    'boot_fable': ('Warm soft sci-fi robot powering on, gentle rising tone with a soft chime', 2.0, False),
    'boot_neon': ('Bouncy sparkly sci-fi robot powering on, playful rising zip with a bright twinkle', 2.0, False),
    'boot_astra': ('Crisp clean sci-fi computer powering on, precise digital beeps then a confident tone', 2.0, False),
    'file_glow': ('Magical shimmer as a glowing document appears, soft paper rustle with sparkle', 2.5, False),
    'phone_msg': ('Smartphone message notification, two short pleasant tones, vibrating on a wooden bar counter', 1.5, False),
    'chat_ping': ('Single soft UI chat message pop, short and clean', 0.6, False),
    'chat_flurry': ('Rapid flurry of soft UI chat message pops and keyboard taps, overlapping, playful', 3.0, False),
    'cube_pop': ('Cartoon comedic pop as an object appears out of thin air, with a small wooden bonk', 1.2, False),
    'record_scratch': ('Short comedic record scratch', 1.0, False),
    'typing_montage': ('Busy keyboard typing and mouse clicks in a quiet room, focused work', 8.0, False),
    'whoosh': ('Soft cinematic whoosh transition', 1.5, False),
    'done_ding': ('Bright satisfying success chime, like a task completed, sparkling', 2.0, False),
    'crowd_chuckle': ('Small warm bar crowd of three or four people chuckling quietly', 2.5, False),
}

MUSIC_PROMPT = (
    'Instrumental late-night jazz lounge score for a short comedy film set in a neon bar. 3 minutes. '
    'Opens sparse and sleepy: soft rhodes chords and brushed drums under rain (0:00-0:40). '
    'Gentle walking upright bass enters as characters wake and get curious (0:40-1:30). '
    'A playful plucky tension moment around 1:32-1:55, light pizzicato and muted trumpet stabs, comedic. '
    'Then an upbeat hopeful working-montage groove with vibraphone and steady drums (1:55-2:30). '
    'Warm triumphant resolution (2:30-2:50), then a gentle last-call outro that ends cleanly on a soft final chord at 3:00. '
    'No vocals. Leave room for dialogue: keep it mellow and mid-low in level.')


def post(url, body, out):
    req = urllib.request.Request(url, data=json.dumps(body).encode(), method='POST', headers={
        'xi-api-key': os.environ['ELEVENLABS_API_KEY'], 'Content-Type': 'application/json'})
    with urllib.request.urlopen(req, timeout=600) as r:
        data = r.read()
    open(out, 'wb').write(data)
    return out


def sfx(name):
    text, dur, loop = SFX[name]
    out = os.path.join(SFX_DIR, name + '.mp3')
    if os.path.exists(out):
        return out
    body = {'text': text, 'duration_seconds': dur, 'prompt_influence': 0.5}
    if loop:
        body['loop'] = True
    return post('https://api.elevenlabs.io/v1/sound-generation?output_format=mp3_44100_192', body, out)


def music():
    out = os.path.join(MUSIC_DIR, 'bed.mp3')
    if os.path.exists(out):
        return out
    body = {'prompt': MUSIC_PROMPT, 'music_length_ms': 180000, 'force_instrumental': True}
    return post('https://api.elevenlabs.io/v1/music?output_format=mp3_44100_192', body, out)


def main():
    os.makedirs(SFX_DIR, exist_ok=True)
    os.makedirs(MUSIC_DIR, exist_ok=True)
    only = set(sys.argv[1:])
    jobs = [(sfx, n) for n in SFX if not only or n in only]
    if not only or 'music' in only:
        jobs.append((lambda _: music(), 'music'))
    with ThreadPoolExecutor(6) as ex:
        futs = {ex.submit(f, n): n for f, n in jobs}
        for fu, n in futs.items():
            try:
                print('ok', n, fu.result())
            except Exception as e:
                body = getattr(e, 'read', lambda: b'')()[:300]
                print('FAIL', n, e, body)


if __name__ == '__main__':
    main()
