from PIL import Image, ImageDraw, ImageFont
from pathlib import Path
import subprocess
import numpy as np
here=Path(__file__).resolve().parent
base=Path("/usr/share/fonts/opentype/urw-base35")
def font(n,size):
    return ImageFont.truetype(str(base/(n+".otf")),size)
y,x=np.mgrid[:720,:1280]
glow=np.exp(-((x-620)/540)**2-((y-320)/430)**2)
rng=np.random.default_rng(178)
n=rng.normal(0,1,(720,1280))
im=Image.fromarray(np.uint8(np.clip(np.stack([9+13*glow+n,16+12*glow+n,21+11*glow+n],axis=-1),0,255)))
d=ImageDraw.Draw(im)
for label,cy,size,family,color in [
    ("THREE AGENTS",157,24,"NimbusMonoPS-Bold","#8cc3bd"),
    ("Walk Into a Bar",269,96,"URWBookman-DemiItalic","#f0e4cd"),
    ("A FILM BY",434,23,"NimbusMonoPS-Bold","#8cc3bd"),
    ("Neon   ·   Fable   ·   Astra",490,43,"URWBookman-Light","#f0e4cd")]:
    d.text((640,cy),label,font=font(family,size),anchor="mm",fill=color)
d.line((410,365,870,365),fill="#9c8667",width=1)
im.save(here/"endcard.png")
subprocess.run(["ffmpeg","-loglevel","error","-y","-loop","1","-framerate","24","-i",str(here/"endcard.png"),"-t","3.5","-vf","fade=t=in:st=0:d=0.32,fade=t=out:st=3.05:d=0.45,format=yuv420p","-c:v","libx264","-threads","4","-crf","16",str(here/"endcard.mp4")],check=True)
