#!/usr/bin/env python3
"""Generate SFX via ElevenLabs sound-generation, cached by name (request saved next to output).
usage: sfx.py NAME "description" DURATION [PROMPT_INFLUENCE]"""
import json, os, sys, urllib.request, pathlib
name, text, dur = sys.argv[1], sys.argv[2], float(sys.argv[3])
pi = float(sys.argv[4]) if len(sys.argv) > 4 else 0.5
req = {"text": text, "duration_seconds": dur, "prompt_influence": pi}
out, meta = pathlib.Path(f"{name}.mp3"), pathlib.Path(f"{name}.json")
if out.exists() and meta.exists() and json.load(open(meta)) == req:
    print("cached", name); sys.exit(0)
r = urllib.request.Request("https://api.elevenlabs.io/v1/sound-generation?output_format=mp3_44100_192",
    data=json.dumps(req).encode(), headers={"xi-api-key": os.environ["ELEVENLABS_API_KEY"], "Content-Type": "application/json"})
out.write_bytes(urllib.request.urlopen(r, timeout=180).read())
json.dump(req, open(meta, "w"), indent=1); print("made", name)
