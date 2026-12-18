import json,os,sys,urllib.request
name=sys.argv[1]; d="/d1/bar4/audio/music"
if os.path.exists(f"{d}/{name}.mp3"): print("cached"); sys.exit()
plan=json.load(open(f"{d}/{name}.json"))
body={"composition_plan":plan,"model_id":"music_v1"}
req=urllib.request.Request("https://api.elevenlabs.io/v1/music?output_format=mp3_44100_192",data=json.dumps(body).encode(),
  headers={"xi-api-key":os.environ["ELEVENLABS_API_KEY"],"Content-Type":"application/json"})
try: data=urllib.request.urlopen(req,timeout=600).read()
except urllib.error.HTTPError as e: print(e.code,e.read()[:800]); sys.exit(1)
open(f"{d}/{name}.mp3","wb").write(data); print(name,len(data))
