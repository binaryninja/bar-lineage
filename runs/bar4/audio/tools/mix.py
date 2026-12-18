"""Mix dialogue + score + SFX into stems and a full 180 s mix (48 kHz)."""
import json, numpy as np, librosa, soundfile as sf, os
R="/d1/bar4/audio"; SR=48000; N=int(180*SR)
T=json.load(open(f"{R}/timings.json")); L={l["id"]:l for l in T["lines"]}
db=lambda x:10**(x/20)
def load(p): return librosa.load(p,sr=SR,mono=True)[0]
def place(buf,y,t,g=0.0,fi=0.005,fo=0.02):
    if buf is globals().get("fx"): CUE_T.append((CUES[-1],round(t,3),round(len(y)/SR,3)))
    y=y.copy()*db(g); a=int(fi*SR); b=int(fo*SR)
    if a: y[:a]*=np.linspace(0,1,a)
    if b: y[-b:]*=np.linspace(1,0,b)
    i=int(t*SR); j=min(N,i+len(y)); buf[i:j]+=y[:j-i]
def loop(y,length):
    xf=int(0.5*SR); out=np.zeros(length+len(y)); i=0
    while i<length:
        seg=y.copy(); seg[:xf]*=np.linspace(0,1,xf); seg[-xf:]*=np.linspace(1,0,xf)
        out[i:i+len(seg)]+=seg; i+=len(seg)-xf
    return out[:length]
def word_t(lid,w):
    for x in L[lid]["words"]:
        if w in x["w"].lower(): return x["start"]
    return L[lid]["start"]
CUE_T=[]
dia=load(f"{R}/dialogue_stem.wav")[:N]; dia=np.pad(dia,(0,N-len(dia)))
# --- music
mus=np.zeros(N)
a=load(f"{R}/music/plan_a.mp3"); cut=int(125.9*SR); a=a[:cut]; place(mus,a,0.0,-1,fi=0.0,fo=0.03)
b=load(f"{R}/music/plan_b.mp3"); place(mus,b,132.5,-1,fi=0.0,fo=0.5)
# duck music under speech
env=np.zeros(N)
for l in T["lines"]: env[int((l["start"]-0.15)*SR):int((l["end"]+0.25)*SR)]=1
k=int(0.25*SR); env=np.convolve(env,np.ones(k)/k,mode="same")
mus*=db(-11)*(1-env*(1-db(-8)))
# --- sfx
fx=np.zeros(N); CUES=[]
def S(n):
    y=load(f"{R}/sfx/{n}.mp3"); CUES.append(n); return y
rain=loop(S("rain_window"),N); rg=np.full(N,db(-25)); rg[:int(12*SR)]=db(-15)
rg[int(12*SR):int(15*SR)]=np.linspace(db(-15),db(-25),int(3*SR)); rg[int(171*SR):]=np.linspace(db(-25),db(-15),N-int(171*SR))
fx+=rain*rg
fx+=loop(S("room_tone"),N)*db(-30)
fade=int(2.5*SR); fx[:fade]*=np.linspace(0,1,fade)
place(fx,S("neon_on"),0.8,-8)
place(fx,S("boot_neon"),L["L03"]["start"]-1.1,-12)
place(fx,S("boot_fable"),L["L04"]["start"]-1.0,-12)
place(fx,S("boot_astra"),L["L05"]["start"]-1.0,-12)
place(fx,S("glass_set"),L["L08"]["end"]+0.25,-8)
place(fx,S("chalk"),L["L13"]["start"]-1.3,-14)
place(fx,S("blender_whirr"),L["L14"]["end"]+0.05,-13)
place(fx,S("jukebox"),word_t("L16","jukebox")+0.4,-15)
place(fx,S("keys_montage"),109.6,-21,fi=0.8,fo=0.05)
for lid in ["L24","L25","L26","L27"]: place(fx,S("chat_ping"),L[lid]["start"]-0.55,-12)
place(fx,S("crash"),125.75,-5)
place(fx,S("screen_on"),L["L32"]["start"]-3.0,-14)
place(fx,S("neon_off"),L["L38"]["end"]+1.6,-9)
place(fx,S("clink"),L["L38"]["end"]+3.6,-10)
fx[-int(1.5*SR):]*=np.linspace(1,0,int(1.5*SR))
mix=dia+mus+fx
os.makedirs(f"{R}/stems",exist_ok=True)
for n,x in [("dialogue",dia),("music",mus),("sfx",fx),("mix_premaster",mix)]:
    sf.write(f"{R}/stems/{n}.wav",x.astype(np.float32),SR,subtype="FLOAT")
print("peak",np.abs(mix).max())

T["sfx_cues"]=[{"name":n,"start":t,"dur":d} for n,t,d in CUE_T]
T["music"]=[{"name":"part_a","start":0.0,"end":125.9,"note":"hard cut by crash sfx at 125.75"},{"name":"part_b","start":132.5,"end":178.55}]
json.dump(T,open(f"{R}/timings.json","w"),indent=1)
print(CUE_T)
