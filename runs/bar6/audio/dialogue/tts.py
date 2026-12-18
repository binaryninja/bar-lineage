#!/usr/bin/env python3
"""Per-line ElevenLabs TTS with timestamps, cached by request hash.
usage: tts.py lines.json   (list of {id, speaker, text, [model], [take]})
Writes takes/<id>.mp3 and takes/<id>.json (request + alignment)."""
import json, os, sys, base64, hashlib, urllib.request, pathlib, concurrent.futures as cf
CAST = {"user": "mIUyP76jgbo66riDJK6m", "jeremy": "mIUyP76jgbo66riDJK6m",
        "neon": "O85cwolMqldpIxQ9gM5f", "fable": "oMeI7NKNwTGlYidyCor8", "astra": "7lrkMTLmu7BHMd9P9CPt"}
out = pathlib.Path("takes"); out.mkdir(exist_ok=True)
def run(L):
    vid = CAST[L["speaker"].lower()]
    req = {"text": L["text"], "model_id": L.get("model", "eleven_v3"),
           "voice_settings": L.get("voice_settings", {"stability": 0.5, "similarity_boost": 0.8})}
    if "seed" in L: req["seed"] = L["seed"]
    key = hashlib.sha1(json.dumps([vid, req], sort_keys=True).encode()).hexdigest()[:10]
    name = L["id"] + (f"_t{L['take']}" if "take" in L else "")
    j = out / f"{name}.json"
    if j.exists() and json.load(open(j)).get("hash") == key:
        return f"cached {name}"
    r = urllib.request.Request(f"https://api.elevenlabs.io/v1/text-to-speech/{vid}/with-timestamps?output_format=mp3_44100_192",
        data=json.dumps(req).encode(), headers={"xi-api-key": os.environ["ELEVENLABS_API_KEY"], "Content-Type": "application/json"})
    d = json.load(urllib.request.urlopen(r, timeout=300))
    (out / f"{name}.mp3").write_bytes(base64.b64decode(d["audio_base64"]))
    json.dump({"hash": key, "voice_id": vid, "line": L, "request": req,
               "alignment": d.get("alignment"), "normalized_alignment": d.get("normalized_alignment")}, open(j, "w"))
    return f"made {name}"
lines = json.load(open(sys.argv[1]))
with cf.ThreadPoolExecutor(2) as ex:
    for m in ex.map(run, lines): print(m)
