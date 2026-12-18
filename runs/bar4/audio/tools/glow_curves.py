"""Per-speaker per-frame (24 fps) speech envelope 0..1 for emission/mouth animation."""
import json, numpy as np, librosa
R="/d1/bar4/audio"; FPS=24; NF=180*FPS
T=json.load(open(f"{R}/timings.json"))
dia,sr=librosa.load(f"{R}/stems/dialogue.wav",sr=48000)
hop=sr//FPS; rms=librosa.feature.rms(y=dia,frame_length=hop*2,hop_length=hop,center=True)[0][:NF]
rms=np.pad(rms,(0,max(0,NF-len(rms))))
lvl=np.clip((20*np.log10(rms+1e-9)+45)/35,0,1)  # -45 dBFS ->0, -10 ->1
curves={s:np.zeros(NF) for s in ["narrator","bartender","neon","fable","astra"]}
for l in T["lines"]:
    a,b=int(l["start"]*FPS),int(np.ceil(l["end"]*FPS))
    for s in (["neon","fable","astra"] if l["speaker"]=="all" else [l["speaker"]]): curves[s][a:b]=np.maximum(curves[s][a:b],lvl[a:b])
# smooth attack/release
for s,c in curves.items():
    o=np.zeros_like(c); v=0
    for i,x in enumerate(c): v=v+(x-v)*(0.6 if x>v else 0.25); o[i]=v
    curves[s]=[round(float(x),3) for x in o]
json.dump({"fps":FPS,"frame_start":1,"note":"value[i] is frame i+1 (frame 1 = 0.000s); 0 silent .. 1 loud","curves":curves},open(f"{R}/glow_curves.json","w"))
print({s:round(float(np.mean(np.array(c)>0.05)),3) for s,c in curves.items()})
