"""Verify frame count, motion, subtitle content, and stereo alignment after mux."""
import json
import subprocess
import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont

movie, master, expected_captions = map(Path, sys.argv[1:])
root = Path(__file__).resolve().parent
def media_bytes(*args):
    return subprocess.check_output(["ffmpeg","-v","error","-i",str(args[0]), *args[1:]])

raw = media_bytes(movie, "-map","0:v", "-vf","scale=96:54", "-pix_fmt","gray",
                  "-f","rawvideo","-")
frames = np.frombuffer(raw,np.uint8).reshape((-1,54,96))
if len(frames)!=4320:
    raise ValueError(f"Decoded {len(frames)} frames")
dark = np.where(frames.mean(axis=(1,2))<7)[0]
diff = np.abs(np.diff(frames.astype(np.int16),axis=0)).mean(axis=(1,2))
bound = np.r_[0,np.flatnonzero(diff > .05)+1,len(frames)]
holds = [(round(a/24,3),round((b-a)/24,3)) for a,b in zip(bound,bound[1:]) if b-a>=24]

def read_audio(path):
    return np.frombuffer(media_bytes(path,"-map","0:a:0","-ar","12000","-ac","2",
                                    "-f","f32le","-"),np.float32).reshape(-1,2)
ref, mix = map(read_audio,(master,movie))
points = {}
for t in (2,12,46,75,93,115,128,148,171,178):
    ix = t*12000
    points[t] = [round(float(np.corrcoef(ref[ix:ix+12000,c],mix[ix:ix+12000,c])[0,1]),5)
                 for c in (0,1)]
    if min(points[t])<.96:
        raise ValueError(f"Audio failed sample-aligned correlation at {t}s")
captions = media_bytes(movie,"-map","0:s:0","-f","srt","-").decode()
def lines(cues):
    return [x.strip() for x in cues.splitlines() if x.strip() and not x.strip().isdigit() and "-->" not in x]
if lines(captions)!=lines(expected_captions.read_text()):
    raise ValueError("Caption text differs after mux")

samples = (2,7,12,14,16,19,21,25,29,32,36,40,44,47,50,52,55,60,62,64,
           66,68,70,72,74,77,85,93,97,101,105,108,112,115,118,121,129,
           139,144,147,149,153,158,160,163,167,172,176,179)
sheet=Image.new("RGB",(7*240,7*156),"#142026")
draw=ImageDraw.Draw(sheet)
selection="+".join(f"eq(n,{t*24})" for t in samples)
raw=media_bytes(movie,"-vf",f"select='{selection}',scale=240:135","-fps_mode","passthrough",
                "-pix_fmt","rgb24","-f","rawvideo","-")
thumbs = np.frombuffer(raw,np.uint8).reshape(-1,135,240,3)
if len(thumbs)!=len(samples): raise ValueError("Contact sheet is incomplete")
for i,(thumb,t) in enumerate(zip(thumbs,samples)):
    x,y=i%7*240,i//7*156
    sheet.paste(Image.fromarray(thumb),(x,y))
    draw.text((x+5,y+137),f"{t//60}:{t%60:02d}",fill="white")
sheet.save(root/"final-contact.jpg",quality=94)
print(json.dumps({"decoded_frames": len(frames),"black_frames": dark.tolist(),
                  "near_static_holds_s":holds,"audio_correlations":points,
                  "captions_match":True},indent=2))
