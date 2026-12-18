import json,os,urllib.request,concurrent.futures as cf
d="/d1/bar4/audio/sfx"; S=json.load(open(f"{d}/sfx.json"))
def go(k):
    p=f"{d}/{k}.mp3"
    if os.path.exists(p): return k,"cached"
    v=S[k]; body={"text":v["text"],"duration_seconds":v["duration_seconds"],"prompt_influence":0.5}
    if v.get("loop"): body["loop"]=True
    req=urllib.request.Request("https://api.elevenlabs.io/v1/sound-generation?output_format=mp3_44100_192",data=json.dumps(body).encode(),
      headers={"xi-api-key":os.environ["ELEVENLABS_API_KEY"],"Content-Type":"application/json"})
    try: open(p,"wb").write(urllib.request.urlopen(req,timeout=300).read()); return k,"ok"
    except urllib.error.HTTPError as e: return k,f"ERR {e.code} {e.read()[:300]}"
with cf.ThreadPoolExecutor(5) as ex:
    for r in ex.map(go,S): print(*r)
