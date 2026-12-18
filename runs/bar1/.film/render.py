from draw import *
import numpy as np,wave
from scipy.signal import resample_poly
sr=24000
track=np.zeros(sr*180)
def add(at,data):
 idx=round(at*sr); n=min(len(data),len(track)-idx)
 if n>0:track[idx:idx+n]+=data[:n]
def note(at,f,length,gain):
 t=np.arange(round(length*sr))/sr
 add(at,gain*np.exp(-2.9*t)*np.minimum(t*50,1)*np.minimum((length-t)*6,1)*(np.sin(t*f*2*np.pi)+.2*np.sin(t*f*4*np.pi)))
for i in range(60):
 chord=[[50,57,60,64],[48,55,59,62],[46,53,57,60],[45,52,55,59]][i//2%4]
 for j,p in enumerate(chord):
  note(i*3+j*.13,440*2**((p-69)/12),2.8,.019)
 if i%2==0:note(i*3+.85,440*2**((chord[-1]+12-69)/12),2,.03)
cues=json.loads(Path('.film/script.json').read_text())
for i,(at,who,line) in enumerate(cues):
 Path('.film/line.txt').write_text(line)
 voice={'Astra':'slt','Fable':'awb','Neon':'rms'}.get(who)
 if not voice:continue
 raw=subprocess.check_output(['ffmpeg','-loglevel','error','-f','lavfi','-i','flite=textfile=.film/line.txt:voice='+voice,'-ar',str(sr),'-f','f32le','-'])
 samples=np.frombuffer(raw,dtype='<f4')
 avail=((cues[i+1][0] if i+1<len(cues) else 180)-at-.4)
 if len(samples)>sr*avail:samples=resample_poly(samples,1000,math.ceil(1000*len(samples)/(sr*avail)))
 add(at+.2,samples*.73/max(.1,max(abs(samples))))
track[-sr*2:]*=np.linspace(1,0,sr*2)
with wave.open('.film/mix.wav','wb') as w:
 w.setparams((1,2,sr,0,'NONE','not compressed'));w.writeframes((np.clip(track,-1,1)*32767).astype('<i2').tobytes())
fps=8
p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pixel_format','rgb24','-video_size','960x540','-framerate',str(fps),'-i','-','-i','.film/mix.wav','-c:v','libx264','-preset','veryfast','-crf','19','-pix_fmt','yuv420p','-c:a','aac','-b:a','128k','-movflags','+faststart','.film/picture.mp4'],stdin=subprocess.PIPE)
i=0
for frame in range(180*fps):
 t=frame/fps
 if i+1<len(cues) and t>=cues[i+1][0]:i+=1
 p.stdin.write(draw(t,*cues[i][1:]).tobytes())
p.stdin.close();assert p.wait()==0
