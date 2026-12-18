"""Generate every line in audio/lines.json with ElevenLabs TTS + timestamps. Cached by hash."""
import json, os, sys, base64, hashlib, urllib.request, concurrent.futures as cf
ROOT = "/d1/bar4/audio"
D = json.load(open(f"{ROOT}/lines.json"))
MODEL = "eleven_v3"
os.makedirs(f"{ROOT}/lines", exist_ok=True)
only = set(sys.argv[1:])

def job(line, who):
    vid = D["voices"][who]
    key = hashlib.sha1(json.dumps([vid, line["text"], MODEL]).encode()).hexdigest()[:10]
    base = f"{ROOT}/lines/{line['id']}_{who}"
    meta_p = base + ".json"
    if os.path.exists(meta_p) and json.load(open(meta_p)).get("key") == key and os.path.exists(base + ".mp3"):
        return line["id"], who, "cached"
    body = {"text": line["text"], "model_id": MODEL, "voice_settings": {"stability": 0.5}}
    req = urllib.request.Request(f"https://api.elevenlabs.io/v1/text-to-speech/{vid}/with-timestamps?output_format=mp3_44100_192",
        data=json.dumps(body).encode(), headers={"xi-api-key": os.environ["ELEVENLABS_API_KEY"], "Content-Type": "application/json"})
    try:
        r = json.load(urllib.request.urlopen(req, timeout=240))
    except urllib.error.HTTPError as e:
        return line["id"], who, f"ERR {e.code} {e.read()[:300]}"
    open(base + ".mp3", "wb").write(base64.b64decode(r["audio_base64"]))
    json.dump({"key": key, "request": body | {"voice_id": vid}, "alignment": r.get("alignment"),
               "normalized_alignment": r.get("normalized_alignment")}, open(meta_p, "w"))
    return line["id"], who, "ok"

jobs = []
for l in D["lines"]:
    if only and l["id"] not in only: continue
    whos = ["neon", "fable", "astra"] if l["who"] == "all" else [l["who"]]
    jobs += [(l, w) for w in whos]
with cf.ThreadPoolExecutor(4) as ex:
    for r in ex.map(lambda a: job(*a), jobs): print(*r)
