"""Stereo mix v2: agents spread across the bar (Neon L, Fable C, Astra R as in Neon's wide shot), FX placed in space.
Same timing as v1 (timings.json). Writes stems/*_st.wav and mix_v2.wav."""
import json, os, re, numpy as np, librosa, soundfile as sf
R="/d1/bar4/audio"; SR=48000; N=int(180*SR)
T=json.load(open(f"{R}/timings.json")); L={l["id"]:l for l in T["lines"]}
db=lambda x:10**(x/20)
def pan(y,p):  # constant-power, p in -1..1; y mono -> (n,2)
    a=(p+1)*np.pi/4; return np.stack([y*np.cos(a),y*np.sin(a)],1)*np.sqrt(2)
def ld(p,stereo=False):
    y=librosa.load(p,sr=SR,mono=not stereo)[0]
    return y.T if stereo and y.ndim==2 else (np.stack([y,y],1) if stereo else y)
def place(buf,y,t,g=0.0,fi=0.005,fo=0.02):
    y=y.copy()*db(g); a=int(fi*SR); b=int(fo*SR)
    if a: y[:a]*=np.linspace(0,1,a)[:,None]
    if b: y[-b:]*=np.linspace(1,0,b)[:,None]
    i=int(t*SR); j=min(N,i+len(y)); buf[i:j]+=y[:j-i]
def loop(y,length):
    xf=int(0.5*SR); out=np.zeros((length+len(y),2)); i=0; w=np.ones(len(y)); w[:xf]=np.linspace(0,1,xf); w[-xf:]=np.linspace(1,0,xf)
    while i<length: out[i:i+len(y)]+=y*w[:,None]; i+=len(y)-xf
    return out[:length]
# ---- dialogue (rebuild from clips with the same trim as build_timeline.py)
P={"narrator":0.0,"bartender":0.05,"neon":-0.38,"fable":0.0,"astra":0.38}
D=json.load(open(f"{R}/lines.json"))
dia=np.zeros((N,2)); mono=np.zeros(N)
for l in D["lines"]:
    whos=["neon","fable","astra"] if l["who"]=="all" else [l["who"]]
    t=L[l["id"]]["start"]
    for w in whos:
        fit=f"{R}/lines/{l['id']}_{w}_fit.wav"
        if os.path.exists(fit): seg=sf.read(fit)[0]   # re-voiced line, already trimmed/fitted (refit_lines.py)
        else:
            y=librosa.load(f"{R}/lines/{l['id']}_{w}.mp3",sr=SR,mono=True)[0]
            _,(s,e)=librosa.effects.trim(y,top_db=42,frame_length=1024,hop_length=256)
            s=max(0,s-int(0.03*SR)); e=min(len(y),e+int(0.12*SR)); seg=y[s:e]
        seg=seg*(0.75 if len(whos)>1 else 1.0)
        i=int(t*SR); n=min(len(seg),N-i); mono[i:i+n]+=seg[:n]; dia[i:i+n]+=pan(seg[:n],P[w])
g=0.89/np.abs(mono).max(); dia*=g; mono*=g
sf.write(f"{R}/dialogue_stem.wav",mono.astype(np.float32),SR,subtype="PCM_24"); sf.write(f"{R}/stems/dialogue.wav",mono.astype(np.float32),SR,subtype="FLOAT")
# ---- music (stereo)
mus=np.zeros((N,2))
a=ld(f"{R}/music/plan_a.mp3",True)[:int(125.9*SR)]; place(mus,a,0.0,-1,fi=0,fo=0.03)
b=ld(f"{R}/music/plan_b.mp3",True); place(mus,b,132.5,-1,fi=0,fo=0.5)
env=np.zeros(N)
for l in T["lines"]: env[int((l["start"]-0.15)*SR):int((l["end"]+0.25)*SR)]=1
k=int(0.25*SR); env=np.convolve(env,np.ones(k)/k,mode="same")
mus*=(db(-11)*(1-env*(1-db(-8))))[:,None]
# ---- sfx in space
fx=np.zeros((N,2)); S=lambda n,p=None: ld(f"{R}/sfx/{n}.mp3",True) if p is None else pan(ld(f"{R}/sfx/{n}.mp3"),p)
rain=loop(S("rain_window"),N); rg=np.full(N,db(-25)); rg[:int(12*SR)]=db(-15)
rg[int(12*SR):int(15*SR)]=np.linspace(db(-15),db(-25),int(3*SR)); rg[int(171*SR):]=np.linspace(db(-25),db(-15),N-int(171*SR))
rain[:,0]*=1.15; rain[:,1]*=0.8   # window is house-left
fx+=rain*rg[:,None]; fx+=loop(S("room_tone"),N)*db(-30)
f=int(2.5*SR); fx[:f]*=np.linspace(0,1,f)[:,None]
cues={c["name"]+str(i):c for i,c in enumerate(T["sfx_cues"])}
POS={"neon_on":-0.45,"neon_off":-0.45,"boot_neon":-0.38,"boot_fable":0.0,"boot_astra":0.38,"glass_set":0.05,"chalk":-0.55,
     "blender_whirr":0.6,"jukebox":0.7,"chat_ping":None,"crash":None,"screen_on":0.0,"clink":0.1,"keys_montage":None}
GAIN={"neon_on":-8,"boot_neon":-12,"boot_fable":-12,"boot_astra":-12,"glass_set":-8,"chalk":-14,"blender_whirr":-13,"jukebox":-15,
      "keys_montage":-21,"chat_ping":-12,"crash":-5,"screen_on":-14,"neon_off":-9,"clink":-10}
pings=[-0.38,0.0,0.38,-0.38]; pi=0
for c in T["sfx_cues"]:
    n=c["name"]; p=POS[n]
    if n=="chat_ping": p=pings[pi]; pi+=1   # ping from whoever posts (Neon, Fable, Astra, Neon)
    y=S(n,p)
    place(fx,y,c["start"],GAIN[n],**({"fi":0.8,"fo":0.05} if n=="keys_montage" else {}))
fx[-int(1.5*SR):]*=np.linspace(1,0,int(1.5*SR))[:,None]
mix=dia+mus+fx
for n,x in [("dialogue_st",dia),("music_st",mus),("sfx_st",fx),("mix_premaster_st",mix)]:
    sf.write(f"{R}/stems/{n}.wav",x.astype(np.float32),SR,subtype="FLOAT")
print("peak",np.abs(mix).max(),"len",len(mix)/SR)
