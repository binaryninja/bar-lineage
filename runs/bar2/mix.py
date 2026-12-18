"""Score and mix the 15 twelve-second shots."""
import json
from pathlib import Path
import subprocess

import numpy as np
import soundfile as sf

rate = 32000
mix = np.zeros((180 * rate, 2), np.float32)
rng = np.random.default_rng(559)
def add(start, samples, pan=0):
    pos = round(start * rate)
    n = min(len(samples), len(mix) - pos)
    if n > 0:
        mix[pos:pos+n] += samples[:n,None] * np.array([1-pan, 1+pan])
def note(start, midi, amp, decay, pan=0, bass=False):
    t = np.arange(round(min(decay*6,4)*rate))/rate
    phase = 2*np.pi*440*2**((midi-69)/12)*t
    signal = np.sin(phase) + .27*np.sin(2*phase)*np.exp(-2*t)
    if not bass:
        signal += .15*np.sin(3*phase + .4*np.sin(phase*2))*np.exp(-4*t)
    add(start, amp*signal*(1-np.exp(-70*t))*np.exp(-t/decay),pan)
chords = [(38,[53,57,60,64]),(43,[53,57,59,64]),(36,[52,55,59,62]),(41,[52,55,57,60])]
for bar in range(60):
    start=3*bar
    root, keys=chords[bar%4]
    note(start,root,.037,.65,-.15,True)
    if bar>3:
        note(start+2.25,root+7,.019,.3,-.15,True)
    for j,k in enumerate(keys):
        note(start+.46+j*.021,k,.010,.76,.24)
    if bar%4 in (1,3):
        note(start+2.48,keys[-1]+12,.009,.33,.35)
    for beat in (1,3):
        noise=rng.normal(0,1,rate//4)
        brush=np.diff(noise,prepend=0)*np.exp(-np.arange(len(noise))/(rate*.025))
        add(start+beat*.75,.007*brush,-.35)
speech_times=[]
for i,voice in enumerate(json.loads(Path('production/voice.json').read_text())):
    def decode(speed):
        return np.frombuffer(subprocess.check_output(['ffmpeg','-loglevel','error','-i',voice,
            '-af',f'atempo={speed}','-f','f32le','-ac','1','-ar',str(rate),'-']),np.float32)
    samples=decode(1)
    if len(samples)>rate*10.95:
        samples=decode(len(samples)/(rate*10.85))
    samples=samples[:int(rate*11)]
    start=i*12+.53
    level=np.sqrt(np.mean(samples**2))
    add(start,np.tanh(samples*.106/max(level,.001)))
    speech_times.append([start,start+len(samples)/rate])
# Leave the voices room, then answer each line with a short piano phrase.
for i,(_,end) in enumerate(speech_times):
    for j,interval in enumerate([(0,3,7),(2,5,9),(7,5,2)][i%3]):
        when=end+.25+j*.46
        if when<(i+1)*12-.36:
            note(when,62+interval,.025,.40,.20)
# A soft glass clink at the start and a pair at last orders.
for start in [.13, 175.4,175.66]:
    for midi,amp in [(90,.035),(97,.017),(109,.009)]:
        note(start,midi,amp,.35,.2)
foley, foley_rate = sf.read("production/foley.wav")
assert foley_rate == rate and foley.ndim == 1
add(0,foley)
mix[-rate*2:] *= np.linspace(1,0,rate*2)[:,None]
sf.write('production/mix.wav',mix,rate)
Path('production/times.json').write_text(json.dumps(speech_times))
