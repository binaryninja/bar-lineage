#!/usr/bin/env python3
"""Generate one cached ElevenLabs TTS clip (with character timestamps) per script line.

Cache key = sha1(voice, model, settings, text): edits regenerate only changed lines.
Usage: python3 script/gen_voices.py [LINE_ID ...]
The API key is read from $ELEVENLABS_API_KEY and never printed.
"""
import base64, hashlib, json, os, sys, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CACHE = os.path.join(ROOT, 'audio', 'cache')
MODEL = os.environ.get('TTS_MODEL', 'eleven_multilingual_v2')
SETTINGS = {
    'Narrator': {'stability': 0.55, 'similarity_boost': 0.8, 'style': 0.25, 'use_speaker_boost': True},
    'Fable': {'stability': 0.5, 'similarity_boost': 0.8, 'style': 0.2, 'use_speaker_boost': True},
    'Neon': {'stability': 0.35, 'similarity_boost': 0.8, 'style': 0.5, 'use_speaker_boost': True},
    'Astra': {'stability': 0.55, 'similarity_boost': 0.8, 'style': 0.2, 'use_speaker_boost': True},
    'User': {'stability': 0.5, 'similarity_boost': 0.8, 'style': 0.3, 'use_speaker_boost': True},
}


def key_for(voice_id, text, speaker):
    blob = json.dumps([voice_id, MODEL, SETTINGS[speaker], text], sort_keys=True)
    return hashlib.sha1(blob.encode()).hexdigest()[:16]


def tts(voice_id, text, speaker):
    body = json.dumps({'text': text, 'model_id': MODEL, 'voice_settings': SETTINGS[speaker]}).encode()
    req = urllib.request.Request(
        f'https://api.elevenlabs.io/v1/text-to-speech/{voice_id}/with-timestamps?output_format=mp3_44100_192',
        data=body, method='POST',
        headers={'xi-api-key': os.environ['ELEVENLABS_API_KEY'], 'Content-Type': 'application/json'})
    with urllib.request.urlopen(req, timeout=120) as r:
        return json.load(r)


def main():
    script = json.load(open(os.path.join(ROOT, 'script', 'script.json')))
    only = set(sys.argv[1:])
    os.makedirs(CACHE, exist_ok=True)
    manifest = {}
    for line in script['lines']:
        voice = script['voices'][line['speaker']]['id']
        k = key_for(voice, line['text'], line['speaker'])
        mp3 = os.path.join(CACHE, f"{line['id']}-{k}.mp3")
        meta = mp3[:-4] + '.json'
        manifest[line['id']] = {'mp3': os.path.relpath(mp3, ROOT), 'align': os.path.relpath(meta, ROOT)}
        if os.path.exists(mp3) and os.path.exists(meta):
            continue
        if only and line['id'] not in only:
            continue
        print('generating', line['id'], line['speaker'], repr(line['text'][:50]), flush=True)
        res = tts(voice, line['text'], line['speaker'])
        open(mp3, 'wb').write(base64.b64decode(res['audio_base64']))
        json.dump({'alignment': res.get('alignment'), 'normalized_alignment': res.get('normalized_alignment'),
                   'text': line['text'], 'speaker': line['speaker'], 'model': MODEL}, open(meta, 'w'))
    json.dump(manifest, open(os.path.join(CACHE, 'manifest.json'), 'w'), indent=1)


if __name__ == '__main__':
    main()
