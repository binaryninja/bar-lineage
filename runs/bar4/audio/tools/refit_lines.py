"""Re-voice specific lines without moving anything: keep each line's start from timings.json,
trim, time-stretch only if it would run into the next line, write lines/<id>_<who>_fit.wav, update timings.json."""
import json, sys, subprocess, numpy as np, librosa, soundfile as sf
R="/d1/bar4/audio"; SR=48000
T=json.load(open(f"{R}/timings.json")); idx={l["id"]:i for i,l in enumerate(T["lines"])}
for lid in sys.argv[1:]:
    i=idx[lid]; row=T["lines"][i]; who=row["speaker"]
    y=librosa.load(f"{R}/lines/{lid}_{who}.mp3",sr=SR,mono=True)[0]
    _,(s,e)=librosa.effects.trim(y,top_db=42,frame_length=1024,hop_length=256)
    s=max(0,s-int(0.03*SR)); e=min(len(y),e+int(0.12*SR)); seg=y[s:e]
    limit=(T["lines"][i+1]["start"]-0.3 if i+1<len(T["lines"]) else 178.0)-row["start"]
    rate=max(1.0,(len(seg)/SR)/limit)
    if rate>1.0:
        seg=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-f","f32le","-ar",str(SR),"-ac","1","-i","-","-af",f"atempo={rate:.4f}","-f","f32le","-"],
            input=seg.astype(np.float32).tobytes(),capture_output=True).stdout,np.float32)
    sf.write(f"{R}/lines/{lid}_{who}_fit.wav",seg,SR,subtype="FLOAT")
    a=json.load(open(f"{R}/lines/{lid}_{who}.json"))["alignment"]; off=-s/SR
    words=[]; cur=""; ws=None; intag=False
    for ch,cs,ce in zip(a["characters"],a["character_start_times_seconds"],a["character_end_times_seconds"]):
        if ch=="[": intag=True; continue
        if ch=="]": intag=False; continue
        if intag: continue
        if ch.isspace():
            if cur.strip(): words.append((cur,ws,we))
            cur=""; ws=None; continue
        if ws is None: ws=cs
        cur+=ch; we=ce
    if cur.strip(): words.append((cur,ws,we))
    row["words"]=[{"w":w,"start":round(row["start"]+max(0,(a0+off))/rate,3),"end":round(row["start"]+max(0,(b0+off))/rate,3)} for w,a0,b0 in words]
    row["end"]=round(row["start"]+len(seg)/SR,3)
    print(lid,who,"start",row["start"],"end",row["end"],"limit",round(row["start"]+limit,3),"stretch",round(rate,3))
json.dump(T,open(f"{R}/timings.json","w"),indent=1)
