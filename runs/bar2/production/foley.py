"""Fable's foley for bar2: shutter rattle (97s), card slide (166s), shutter roll-up (167s)."""
import numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt
R = 32000; N = 180 * R
out = np.zeros(N, np.float32)
rng = np.random.default_rng(559)

def bp(x, lo, hi, order=2):
    return sosfilt(butter(order, [lo, hi], 'bandpass', fs=R, output='sos'), x)
def lp(x, f):
    return sosfilt(butter(2, f, 'lowpass', fs=R, output='sos'), x)
def add(t, x, g=1.0):
    p = int(t * R); n = min(len(x), N - p); out[p:p+n] += g * x[:n]

def clack(dur=0.09, bright=1.0, pitch=1.0):
    """One metal slat hitting its neighbour: inharmonic partials + noise burst."""
    n = int(dur * R); t = np.arange(n) / R
    x = np.zeros(n)
    for f, a, d in [(410, 1, .03), (1130, .7, .022), (2270, .45, .015), (3480, .3, .01)]:
        f *= pitch * rng.uniform(.96, 1.04)
        x += a * np.sin(2*np.pi*f*t + rng.uniform(0, 6)) * np.exp(-t/d)
    x += bright * .8 * bp(rng.normal(0, 1, n), 1500, 7000) * np.exp(-t/.006)
    return x

def thunk(dur=.35, f=70):
    n = int(dur * R); t = np.arange(n) / R
    x = np.sin(2*np.pi*f*t*(1 - .25*t)) * np.exp(-t/.07)
    x += .5 * lp(rng.normal(0, 1, n), 400) * np.exp(-t/.03)
    return x

# 1) failed tug at 97s: grab, two hard yanks, rattle, settle
seg = np.zeros(int(2.2*R))
def put(t, x, g):
    p = int(t*R); n = min(len(x), len(seg)-p); seg[p:p+n] += g*x[:n]
for yank in (0.0, 0.75):
    put(yank, thunk(.3, 62), .9)
    k = 14 if yank == 0 else 18
    for i in range(k):  # rattle decays after each yank
        put(yank + .02 + i*.028 + rng.uniform(0, .012), clack(), .55*np.exp(-i/6))
for i in range(10):     # loose settle
    put(1.45 + i*.06 + rng.uniform(0, .02), clack(pitch=1.1), .2*np.exp(-i/4))
add(97.0, seg)

# 2) card sliding free at 166s: papery friction swell then a little pop
n = int(.75*R); t = np.arange(n)/R
fric = bp(rng.normal(0, 1, n), 1800, 6500) * (1 + .6*np.sin(2*np.pi*23*t))
env = np.minimum(t/.45, 1)**2 * np.exp(-np.maximum(t-.55, 0)/.05)
card = .45 * fric * env
pop = np.zeros(n); m = int(.07*R); tt = np.arange(m)/R
pop[int(.6*R):int(.6*R)+m] = bp(rng.normal(0, 1, m), 2500, 9000)*np.exp(-tt/.004) + .6*np.sin(2*np.pi*1900*tt)*np.exp(-tt/.012)
add(166.0, card + .8*pop)

# 3) shutter rolls up from 167s: slats clatter fast, slow toward the top, clunk
dur = 3.4; seg = np.zeros(int((dur+.6)*R)); tt = 0.0
put(0.0, thunk(.3, 75), .6)
while tt < dur:
    rate = 22 - 12*(tt/dur)          # clacks per second, slowing down
    put(tt, clack(bright=.7, pitch=.9 + .2*tt/dur), .38*(.8 + .2*rng.random()))
    tt += 1/rate * rng.uniform(.85, 1.15)
n = len(seg); t = np.arange(n)/R      # motor/rail rumble under it
rumble = lp(rng.normal(0, 1, n), 180) * np.clip(t/.2, 0, 1) * np.clip((dur - t)/.3, 0, 1)
seg += 1.4 * rumble
put(dur, thunk(.45, 58), 1.0)        # hits the top
put(dur+.02, clack(pitch=.8), .5)
add(167.0, seg)

out *= 0.095 / np.max(np.abs(out))     # peaks below 0.10 as requested
sf.write('/d1/bar2/production/foley.wav', out, R, subtype='FLOAT')
print('peak', float(np.max(np.abs(out))), 'len_s', len(out)/R)
