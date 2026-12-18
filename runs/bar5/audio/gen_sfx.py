#!/usr/bin/env python3
"""Sound effects via /v1/sound-generation. Cached: skips existing files. Usage: gen_sfx.py [name ...]"""
import json,os,sys,urllib.request
SFX={
 "rain_room":("steady rain on a large window, heard from inside a quiet empty late-night bar, soft distant city hum, seamless ambience",30,0.5),
 "neon_on":("old neon sign flickering to life: two sharp electrical clicks, a sputter, then a steady low buzzing hum",4,0.6),
 "boot_neon":("bright quick sci-fi robot power-up chime, sparkly rising synth sweep, playful",1.6,0.7),
 "boot_astra":("clean precise digital robot boot-up, two crisp short tones, cool and minimal",1.2,0.7),
 "boot_fable":("warm slow power-up hum swelling like a vintage tube amplifier warming up, soft and round",2.5,0.6),
 "servo":("small robot servo whirr, a head turning smoothly",1.0,0.6),
 "glass_polish":("cloth squeaking while polishing a drinking glass, slow",3,0.6),
 "jukebox_on":("vintage jukebox powering on, mechanical clunk of a record dropping, then vinyl crackle and hiss",3.5,0.6),
 "napkin_slide":("paper napkin sliding across a polished wooden bar counter",1.5,0.6),
 "chalk":("chalk writing quickly on a chalkboard, light taps and squeaks",3,0.6),
 "typing":("fast typing on a mechanical keyboard with a few mouse clicks",3,0.6),
 "whoosh":("short soft cinematic whoosh transition",1.0,0.5),
 "jukebox_flip":("jukebox rapidly flipping through records, quick mechanical clicks and clacks",3,0.6),
 "render_done":("computer render completing: soft rising digital tone ending in a pleasant bright ding",4,0.6),
 "glass_down":("heavy glass set down on a wooden bar counter, one clean solid clink",1.0,0.7),
 "sign_flip":("neon sign switching over, electrical click then a new brighter buzz",2,0.6),
 "rain_splash":("sudden burst of heavy rain splashing indoors, comic, water splatter",2,0.6),
}
os.makedirs("sfx",exist_ok=True)
for n in (sys.argv[1:] or SFX):
    f=f"sfx/{n}.mp3"
    if os.path.exists(f): print(n,"cached"); continue
    t,d,p=SFX[n]; body={"text":t,"duration_seconds":d,"prompt_influence":p}
    json.dump(body,open(f"sfx/{n}.request.json","w"))
    r=urllib.request.Request("https://api.elevenlabs.io/v1/sound-generation",data=json.dumps(body).encode(),method="POST",
      headers={"xi-api-key":os.environ["ELEVENLABS_API_KEY"],"Content-Type":"application/json"})
    try: open(f,"wb").write(urllib.request.urlopen(r,timeout=300).read()); print(n,"ok")
    except urllib.error.HTTPError as e: print(n,"HTTP",e.code,e.read()[:300])
