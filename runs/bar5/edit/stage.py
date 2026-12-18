"""Bar model appearing on Neon's in-world stage monitor."""
from PIL import Image,ImageDraw
from art import font,ROOT
from math import sin,cos,pi
import subprocess
W,H=1280,720
blocks=[]
def box(x,y,z,a,b,c,col):
    blocks.append((x,y,z,a,b,c,col))
box(0,0,-.08,7,4.6,.16,'#725f56')
box(0,2.19,1.14,7,.16,2.4,'#5e5260')
box(-3.42,0,1.14,.16,4.4,2.4,'#624b54')
for j in range(2):
    box(.15,1.9,1.07+.59*j,5.8,.47,.11,'#d1a977')
    for i in range(13):
        x=-2.42+i*.404
        ht=.21+.10*(i%3)
        co=['#74a99d','#cd8d63','#acbb93','#8baec1'][i%4]
        box(x,1.90,1.13+.59*j+ht/2,.14,.15,ht,co)
        box(x,1.90,1.13+.59*j+ht+.05,.067,.074,.1,co)
box(.2,.55,.48,5.85,.82,.96,'#9f6755')
box(.2,.55,1.01,6.08,1,.12,'#e5b78a')
for x,co in [(-1.46,'#d97c98'),(.2,'#e2ad66'),(1.86,'#8fbcdc')]:
    box(x,-.46,.05,.48,.45,.1,'#b19b78')
    box(x,-.46,.34,.12,.12,.57,'#a89076')
    box(x,-.46,.63,.55,.51,.15,co)
for j in range(3):
    box(-1.9+1.9*j,.62,2.31,.04,.04,.58,'#bfa988')
    box(-1.9+1.9*j,.62,1.99,.41,.37,.15,'#eab77b')
box(2.91,-1.48,.62,.56,.6,1.24,'#ca8b6b')
box(2.91,-1.79,.91,.42,.04,.33,'#82cfbd')
def tone(color,f):
    return tuple(min(255,round(int(color[i:i+2],16)*f)) for i in (1,3,5))
def frame(t):
    angle=-.73+.18*sin(2*pi*t/10)
    def project(x,y,z):
        return (640+(x*cos(angle)-y*sin(angle))*105,420-(x*sin(angle)+y*cos(angle))*38-z*96)
    im=Image.new('RGB',(W,H),'#14272b')
    d=ImageDraw.Draw(im)
    for i in range(-12,13):
        for p,q in [((i,-12,0),(i,12,0)),((-12,i,0),(12,i,0))]:
            d.line([project(*p),project(*q)],fill='#25383a')
    polys=[]
    for k,(x,y,z,dx,dy,dz,col) in enumerate(blocks):
        points=[(x+ax*dx*.5,y+ay*dy*.5,z+az*dz*.5) for az in (-1,1) for ay in (-1,1) for ax in (-1,1)]
        for ids,f in [((0,1,5,4),.92),((0,2,6,4),.74),((1,3,7,5),.78),((2,3,7,6),.84),((4,5,7,6),1.12)]:
            vs=[points[i] for i in ids]
            depth=sum(-a*sin(angle)-b*cos(angle)+.45*c for a,b,c in vs)/4
            polys.append((depth,[(round(px),round(py)) for px,py in (project(*v) for v in vs)],col,f,k))
    for _,poly,col,f,k in sorted(polys,key=lambda v:(min(v[4],2) if v[4]<3 else 3,v[0])):
        active=t>1.2+3.0*(k/max(1,len(blocks)-1))
        d.polygon(poly,fill=tone(col,f) if active else '#1c3236',outline='#333e40' if active else '#789b99',width=1)
    d.rectangle((0,0,W,75),fill='#102024')
    d.text((42,16),'BAR 5    /    SCENE ASSEMBLY',font=font('NimbusSansNarrow-Bold',36),fill='#eadfc2')
    d.text((W-40,26),'VIEW  01',anchor='ra',font=font('NimbusSansNarrow-Bold',24),fill='#84bfb8')
    d.rectangle((0,H-53,W,H),fill='#102024')
    d.text((42,H-42),'WIREFRAME' if t<1.2 else 'MATERIAL PREVIEW',font=font('NimbusSansNarrow-Bold',25),fill='#84bfb8')
    return im
p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-s',f'{W}x{H}','-pixel_format','rgb24','-r','24','-i','-','-c:v','libx264','-crf','16','-pix_fmt','yuv420p',str(ROOT/'stage.mp4')],stdin=subprocess.PIPE)
for i in range(240): p.stdin.write(frame(i/24).tobytes())
p.stdin.close()
if p.wait(): raise RuntimeError('stage encode failed')
