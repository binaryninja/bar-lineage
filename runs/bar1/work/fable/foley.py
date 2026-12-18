# Act-two foley for "Last Call": 60 s mono, 24 kHz, 16-bit -> /d1/bar/.film/foley.wav
# Track t=0 corresponds to film t=60. Visuals (draw.py): phones appear at film 62, left phone gone at film 116.
import numpy as np, wave
from scipy.signal import butter, sosfilt
sr = 24000; L = 60
rng = np.random.default_rng(7)
track = np.zeros(sr * L)
def add(at, x, g=1.0):
    i = int(at * sr); n = min(len(x), len(track) - i)
    if n > 0: track[i:i+n] += g * x[:n]
def tt(d): return np.arange(int(d * sr)) / sr
def bp(x, lo, hi, order=2):
    return sosfilt(butter(order, [lo, hi], 'bandpass', fs=sr, output='sos'), x)
def lp(x, f): return sosfilt(butter(2, f, 'lowpass', fs=sr, output='sos'), x)
def env(t, a, d): return np.minimum(t / a, 1) * np.exp(-t / d)

def click(sharp=1.0):                 # switch / plug click: two snaps
    t = tt(0.06); n = rng.standard_normal(len(t))
    s = bp(n, 1500, 7000) * env(t, 0.0005, 0.004 * sharp)
    s2 = bp(rng.standard_normal(len(t)), 800, 4000) * env(t, 0.0005, 0.006)
    out = np.zeros(int(0.12 * sr)); out[:len(s)] += s; out[int(0.035*sr):int(0.035*sr)+len(s2)] += .6 * s2
    return out / np.abs(out).max()
def slide(d=0.7):                     # coaster sliding on wood
    t = tt(d); n = bp(rng.standard_normal(len(t)), 300, 2500)
    e = np.sin(np.pi * t / d) ** 1.5 * (1 + .3 * np.sin(2*np.pi*23*t))
    return n * e / np.abs(n*e).max()
def thunk(f=110):                     # object set down on wood
    t = tt(0.35)
    s = np.sin(2*np.pi*f*t) * env(t, .002, .05) + .5*np.sin(2*np.pi*f*2.3*t)*env(t,.001,.03)
    s += .4 * bp(rng.standard_normal(len(t)), 200, 1500) * env(t, .0005, .01)
    return s / np.abs(s).max()
def glass():                          # glass set on bar: knock + ring
    s = thunk(140) * .7; t = tt(1.6)
    r = sum(a*np.sin(2*np.pi*f*t)*np.exp(-t/dd) for f,a,dd in [(1870,.5,.5),(4410,.3,.3),(2960,.25,.4),(6200,.12,.15)])
    out = np.zeros(len(t)); out[:len(s)] += s; out += r * np.minimum(t/.001,1)
    return out / np.abs(out).max()
def ring(f0, d=1.9, detune=0.0):      # old bell phone: 20 Hz hammer on two bells
    t = tt(d); ham = (np.sin(2*np.pi*20*t) > 0).astype(float)
    bell = np.sin(2*np.pi*f0*(1+detune)*t) + .6*np.sin(2*np.pi*f0*1.5*(1+detune)*t) + .3*np.sin(2*np.pi*f0*2.76*t)
    s = bell * (0.55 + 0.45*lp(ham, 60)) * np.minimum(t/.01,1) * np.minimum((d-t)/.05,1)
    return s / np.abs(s).max()
def phones(at, cycles=2, g=.22):      # two phones ringing at once, detuned, slightly out of phase
    for c in range(cycles):
        add(at + c*3.0,        ring(1020),             g)
        add(at + c*3.0 + .23,  ring(1020, detune=.034), g*.85)
def static(d, g=1.0):                 # radio/line static with crackle
    t = tt(d); n = bp(rng.standard_normal(len(t)), 900, 6000) * .35
    cr = (rng.random(len(t)) < .0009) * rng.standard_normal(len(t)) * 3
    s = (n + bp(cr, 1500, 9000)) * (.7 + .3*np.sin(2*np.pi*.7*t))
    s *= np.minimum(t/.08,1) * np.minimum((d-t)/.08,1)
    return g * s / np.abs(s).max()
def clatter():                        # receivers swapped: several knocks
    out = np.zeros(int(.9*sr))
    for k,(dt,f) in enumerate([(0,180),(.09,240),(.21,150),(.45,200),(.52,130)]):
        s = thunk(f) * (.9 - k*.12); i = int(dt*sr); n=min(len(s),len(out)-i); out[i:i+n] += s[:n]
    return out / np.abs(out).max()

# Room tone: very low dim bar hum (60 Hz + harmonics) and soft air, under everything.
t = tt(L)
hum = .5*np.sin(2*np.pi*60*t) + .25*np.sin(2*np.pi*120*t) + .1*np.sin(2*np.pi*180*t)
air = lp(rng.standard_normal(len(t)), 400)
track += .010*hum + .012*air/np.abs(air).max()

# Line 1 (~0-11 s): "Lights off. One coaster on the bar..."
add(0.30, click(), .45); add(0.75, click(1.4), .35)      # switch flicked twice, nothing happens
add(2.10, static(.8), .05)                                 # dead fixture buzz
add(5.2, slide(.8), .18); add(6.05, thunk(95), .22)       # coaster slides, stops
# Line 2 (~12-23 s): "I'll run us a phone line... a lock on it"
add(13.0, thunk(170), .2); add(14.2, click(.6), .4)       # cable plugged in
add(17.4, click(1.8), .35)                                 # lock snaps shut
add(18.0, static(1.6), .06)                                # line comes alive
# Phones appear on screen at film 62 = track 2 s; ring them for the reveal in line 3
# Line 3 (~24-35 s): "Wait. There's already a log... Same second as mine."
phones(21.0, cycles=2, g=.18)
add(24.0, static(2.5), .05)
# Line 4 (~36-47 s): "...swapping receivers"
add(35.3, clatter(), .30)
phones(39.5, cycles=1, g=.11)
add(44.0, clatter(), .22)
# Line 5 (49 s): 'I'm unplugging mine' ends ~52.9 s -> yank at 53.0 (= film 113)
add(45.2, static(7.7, 1), .07)                             # crossed-line static rising...
add(52.85, slide(.15), .25); add(53.0, click(1.6), .5)     # cable yanked
track[int(53.0*sr):int(53.4*sr)] *= np.linspace(1, .5, int(.4*sr))  # sudden quiet
add(57.0, glass(), .32)                                    # "Now, who's pouring?"

track[:int(.05*sr)] *= np.linspace(0,1,int(.05*sr)); track[-int(.5*sr):] *= np.linspace(1,0,int(.5*sr))
peak = np.abs(track).max(); track *= min(1, .7/peak)
with wave.open('/d1/bar/.film/foley.wav', 'wb') as w:
    w.setparams((1, 2, sr, 0, 'NONE', 'not compressed'))
    w.writeframes((np.clip(track, -1, 1) * 32767).astype('<i2').tobytes())
print('peak', peak, 'rms', np.sqrt((track**2).mean()))
