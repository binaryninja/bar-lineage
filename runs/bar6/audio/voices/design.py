#!/usr/bin/env python3
"""Design candidate voices via ElevenLabs text-to-voice/design. Caches request+previews per character."""
import json, os, sys, base64, urllib.request, pathlib
KEY = os.environ["ELEVENLABS_API_KEY"]
name, desc, text = sys.argv[1], sys.argv[2], sys.argv[3]
model = sys.argv[4] if len(sys.argv) > 4 else "eleven_ttv_v3"
out = pathlib.Path(name); out.mkdir(exist_ok=True)
req = {"voice_description": desc, "text": text, "model_id": model, "guidance_scale": 5}
if (out / "request.json").exists() and json.load(open(out / "request.json")) == req:
    print("cached"); sys.exit(0)
r = urllib.request.Request("https://api.elevenlabs.io/v1/text-to-voice/design", data=json.dumps(req).encode(),
    headers={"xi-api-key": KEY, "Content-Type": "application/json"})
d = json.load(urllib.request.urlopen(r, timeout=180))
json.dump(req, open(out / "request.json", "w"), indent=1)
meta = []
for i, p in enumerate(d.get("previews", [])):
    (out / f"preview{i}.mp3").write_bytes(base64.b64decode(p["audio_base_64"]))
    meta.append({"i": i, "generated_voice_id": p["generated_voice_id"], "duration": p.get("duration_secs")})
json.dump(meta, open(out / "previews.json", "w"), indent=1)
print(json.dumps(meta))
