#!/usr/bin/env python3
"""Render ElevenLabs music from a composition plan JSON, cached. usage: music.py plan.json out.mp3"""
import json, os, sys, urllib.request, pathlib
plan_p, out = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
plan = json.load(open(plan_p)); req = {"composition_plan": plan}
meta = out.with_suffix(".request.json")
if out.exists() and meta.exists() and json.load(open(meta)) == req: print("cached", out); sys.exit()
r = urllib.request.Request("https://api.elevenlabs.io/v1/music?output_format=mp3_44100_192", data=json.dumps(req).encode(),
    headers={"xi-api-key": os.environ["ELEVENLABS_API_KEY"], "Content-Type": "application/json"})
try:
    out.write_bytes(urllib.request.urlopen(r, timeout=600).read())
except urllib.error.HTTPError as e:
    print(e.code, e.read()[:800]); sys.exit(1)
json.dump(req, open(meta, "w"), indent=1); print("made", out)
