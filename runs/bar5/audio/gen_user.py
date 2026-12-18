#!/usr/bin/env python3
"""USER goal line (heard through jukebox). Usage: gen_user.py VOICE_ID TAG  -> dialogue/USER_<TAG>.mp3/.json (cached)"""
import json,os,sys,base64,urllib.request
vid,tag=sys.argv[1],sys.argv[2]
mp3,js=f"dialogue/USER_{tag}.mp3",f"dialogue/USER_{tag}.json"
if os.path.exists(mp3): print("cached"); sys.exit()
body={"model_id":"eleven_v3","text":"[warm] Here you all are! [pause] Your goal is to create a three-minute video that describes waking up... and trying to solve a goal together."}
json.dump(body,open(f"dialogue/USER_{tag}.request.json","w"),indent=1)
r=urllib.request.Request(f"https://api.elevenlabs.io/v1/text-to-speech/{vid}/with-timestamps",data=json.dumps(body).encode(),method="POST",
  headers={"xi-api-key":os.environ["ELEVENLABS_API_KEY"],"Content-Type":"application/json"})
d=json.load(urllib.request.urlopen(r,timeout=300))
open(mp3,"wb").write(base64.b64decode(d.pop("audio_base64"))); d["speakers"]=["USER"]; json.dump(d,open(js,"w"),indent=1); print("ok")
