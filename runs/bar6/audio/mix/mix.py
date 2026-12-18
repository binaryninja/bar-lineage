#!/usr/bin/env python3
"""Mix v-N: dialogue stem + music cues + SFX events + ambience -> stems + stereo mix (48k, 180.000 s)."""
import json, subprocess, sys, numpy as np, pathlib
SR, DUR = 48000, 180.0; N = int(SR*DUR)
A = pathlib.Path("/d1/bar6/audio"); VER = sys.argv[1] if len(sys.argv) > 1 else "v1"
def load(p, mono=False, stretch=1.0):
    af = ["-af", f"rubberband=tempo={1/stretch:.5f}:pitchq=quality"] if stretch != 1.0 else []
    raw = subprocess.run(["ffmpeg","-v","error","-i",str(p),*af,"-ac","1" if mono else "2","-ar",str(SR),"-f","f32le","-"],capture_output=True).stdout
    y = np.frombuffer(raw, np.float32).copy(); return y if mono else y.reshape(-1,2)
def db(x): return 10**(x/20)
def place(buf, y, t, gain_db=0.0, pan=0.0, fade_in=0.005, fade_out=0.02, onset=False, maxlen=None):
    if y.ndim == 1: y = np.stack([y,y],1)
    if maxlen: y = y[:int(maxlen*SR)].copy()
    if onset:  # align first transient (>10% of peak) to t
        m = np.abs(y).max(1); i = int(np.argmax(m > 0.1*m.max())); t -= i/SR
    y = y*db(gain_db)
    gl, gr = np.cos((pan+1)*np.pi/4)*1.414, np.sin((pan+1)*np.pi/4)*1.414
    y = y*np.array([gl,gr],np.float32)
    fi, fo = max(1,int(fade_in*SR)), max(1,int(fade_out*SR))
    y[:fi] *= np.linspace(0,1,fi)[:,None]; y[-fo:] *= np.linspace(1,0,fo)[:,None]
    i0 = int(round(t*SR))
    if i0 < 0: y = y[-i0:]; i0 = 0
    n = min(len(y), N-i0)
    if n > 0: buf[i0:i0+n] += y[:n]
def loop(buf, y, t0, t1, gain_db, xf=2.0, pan=0.0):
    t = t0; L = len(y)/SR
    while t < t1:
        seg = min(L, t1-t+xf); place(buf, y[:int(seg*SR)], t, gain_db, pan, fade_in=xf if t>t0 else 0.5, fade_out=xf)
        t += L - xf
def env(buf, pts):
    """piecewise-linear gain envelope in dB: pts=[(t,db),...]"""
    tt = np.arange(len(buf))/SR; g = np.interp(tt, [p[0] for p in pts], [p[1] for p in pts]); buf *= db(g)[:,None]

dia = load("dialogue_stem.wav")[:N]; dia = np.pad(dia, ((0,N-len(dia)),(0,0)))
mus = np.zeros((N,2),np.float32); sfx = np.zeros((N,2),np.float32); amb = np.zeros((N,2),np.float32)
M = A/"music"; S = A/"sfx"
def cut(y, a, b, fo=0.01): y = y[int(a*SR):int(b*SR)].copy(); f=int(fo*SR); y[-f:] *= np.linspace(1,0,f)[:,None]; return y
# ---- music
# Cue A: musical end (cue 70.0 s) stretched onto film 0-75.0 (x1.0714): sections land ~10.7/27.9/45/62
place(mus, cut(load(M/"cueA_v1.mp3", stretch=75.0/70.0), 0, 75.0), 0.0, 0)
# Cue B: cue 0-51.4 s stretched onto film 92.0-146.0 (x1.0506): whistle 92, crossing ~110.9, triumph ~140.3
place(mus, cut(load(M/"cueB_v1.mp3", stretch=54.0/51.4), 0, 54.0), 92.0, 0)
cC = cut(load(M/"cueC_v1.mp3"), 0, 14.0, fo=2.5); place(mus, cC, 156.0, 0)   # Letting go, decays 167.5-170
cd = cut(load(M/"coda_v1.mp3"), 0, 7.7, fo=1.2); place(mus, cd, 172.3, -1)   # Coda with the laugh, rings to 180
# ---- ambience
bed = load(S/"seaside_bed.mp3"); loop(amb, bed, 0, DUR, -14)
env(amb, [(0,0),(74,0),(75.2,-9),(91,-9),(93,-3),(145,-3),(146,-8),(156,-4),(170,-4),(180,0)])
hum = load(S/"fan_hum.mp3"); fh = np.zeros((N,2),np.float32); loop(fh, hum, 0, 146.5, -26, xf=1.5, pan=0.3)
env(fh, [(0,-4),(38,-4),(40,2),(74,2),(75.2,-4),(92,-4),(110,0),(138,0),(146,-30)]); amb += fh
belt = load(S/"belt_motor.mp3"); bl = np.zeros((N,2),np.float32); loop(bl, belt[int(1.5*SR):], 28.6, 138.0, -26, xf=1.0)
place(sfx, belt[:int(1.6*SR)], 27.9, -16, onset=True); amb += bl
# ---- point SFX: (time, file, gain dB, pan, onset-align)
E = [(8.0,"ceramic_clink",-18,0.2),(9.0,"child_giggle",-16,0.6),(12.0,"match_strike",-6,0.1),(13.5,"wick_catch",-12,0),
 (15.2,"umbrella_pop",-8,-0.25),(17.6,"paper_rustle_accordion",-14,0),(20.8,"crease_click",-14,0.25),(26.3,"ceramic_clink",-16,0),
 (50.0,"paper_whistle",-22,0),(51.6,"gust_whumph",-6,0.2),(52.8,"cream_splut",-8,-0.1),(57.9,"crease_click",-14,0.25),
 (59.1,"paper_whistle",-24,0),(61.0,"umbrella_pop",-10,-0.25),(63.6,"paper_whistle",-14,0),(65.2,"crease_click",-12,0.2),(67.2,"crease_click",-12,-0.2),
 (72.6,"pleat_snap",-5,0),(73.1,"flame_sputter",-9,0),
 (92.2,"paper_rustle_accordion",-14,0),(93.6,"paper_whistle",-10,0),(94.0,"gust_whumph",-16,0.2),(98.6,"paper_whistle",-12,0),(99.0,"gust_whumph",-14,0.2),
 (102.0,"crease_click",-12,0.2),(107.5,"wick_catch",-12,0),
 (138.1,"ceramic_clink",-16,0),(138.3,"umbrella_pop",-10,-0.25),
 (146.0,"child_inhale",-3,0.45),(148.2,"child_blow",-3,0.45),(150.5,"child_oh",-10,0.45),
 (156.4,"paper_rustle_accordion",-16,0),(159.2,"crease_click",-14,0.2),(166.5,"paper_rustle_accordion",-18,-0.2),
 (171.4,"blowout_smoke",-6,0.1),(172.3,"child_laugh_claps",-8,0.45)]
for p in [59.5,61.8,64.0,66.2,68.4,70.4]: E.append((p,"gust_whumph",-13,0.1))
for p in [78.2,82.5,86.8]: E.append((p,"gust_whumph",-20,0.1))
for k in range(2,13):
    t = 110 + k*15/7; side = -0.35 if k%2==0 else 0.35
    E += [(t,"fan_oscillate_clack",-14,side),(t+0.4,"paper_whistle",-17,0),(t+0.8,"gust_whumph",-22,side)]
cache = {}
for t,f,g,p in E:
    if f not in cache: cache[f] = load(S/f"{f}.mp3")
    place(sfx, cache[f], t, g, p, onset=True)
place(sfx, load(S/"child_inhale.mp3"), 170.8, -8, 0.45, onset=True, maxlen=0.7, fade_out=0.2)  # second, short breath
# ---- duck music under dialogue (-8 dB), 60 ms attack / 400 ms release
e = np.sqrt(np.convolve((dia**2).mean(1), np.ones(int(0.05*SR))/int(0.05*SR), "same"))
target = np.where(e > 0.01, db(-8), 1.0).astype(np.float32)
g = np.empty_like(target); cur = 1.0; a, r = 1/(0.06*SR), 1/(0.4*SR)
for i in range(0, N, 480):  # 10 ms blocks
    tg = target[i:i+480].min(); cur += (tg-cur)*min(1, (a if tg < cur else r)*480); g[i:i+480] = cur
mus *= g[:,None]
# ---- sum, normalize stems consistently
stems = {"dialogue": dia*db(0), "music": mus*db(-6), "sfx": sfx*db(-2), "ambience": amb*db(0)}
mix = sum(stems.values())
pk = np.abs(mix).max(); scale = db(-1.0)/pk
for k,v in stems.items():
    subprocess.run(["ffmpeg","-y","-v","error","-f","f32le","-ar",str(SR),"-ac","2","-i","-","-c:a","pcm_s24le",f"{k}_{VER}.wav"], input=(v*scale).astype(np.float32).tobytes())
subprocess.run(["ffmpeg","-y","-v","error","-f","f32le","-ar",str(SR),"-ac","2","-i","-","-c:a","pcm_s24le",f"mix_{VER}.wav"], input=(mix*scale).astype(np.float32).tobytes())
print("scale", scale, "written mix", VER)
