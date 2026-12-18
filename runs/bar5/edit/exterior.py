"""Practical neon sign and rain filmed through a wet pane, built in layers."""
from PIL import Image,ImageDraw,ImageFilter,ImageFont
import numpy as np
import math,random,subprocess
from art import ROOT,font
W,H=1280,720
rng=np.random.default_rng(204)
y,x=np.indices((H,W))
scene=np.zeros((H,W,3),dtype=np.float32)+[12,21,34]
scene+=4*rng.normal(size=(H,W,1))
def wash(cx,cy,r,col):
    global scene
    q=np.exp(-((x-cx)**2+(y-cy)**2)/(2*r*r))[...,None]
    scene+=q*np.array(col)
wash(1040,326,262,[45,8,25])
wash(300,515,200,[4,19,19])
back=Image.fromarray(np.uint8(np.clip(scene,0,255)))
d=ImageDraw.Draw(back)
random.seed(43)
for bx in range(-55,1500,100):
    top=random.randint(-260,100)
    for by in range(top,590,50):
        for j in range(3):
            if random.random()>.46: continue
            c=random.choice(['#39464a','#4b3a45','#5b4b46','#275056'])
            d.rectangle((bx+j*27,by,bx+j*27+random.randint(9,18),by+random.randint(12,27)),fill=c)
for i in range(48):
    xx=random.randrange(W);yy=random.randrange(390,600);r=random.randrange(2,8)
    d.ellipse((xx-r,yy-r,xx+r,yy+r),fill=random.choice(['#9c665c','#529493','#905368','#cf9374']))
back=back.filter(ImageFilter.GaussianBlur(7))
# Mounted outside the window, behind the drops. Each letter is bent from tubing.
d=ImageDraw.Draw(back)
d.line((800,-20,800,194),fill='#0f191f',width=7);d.line((1167,-10,1167,194),fill='#10181e',width=7)
d.rounded_rectangle((681,160,1250,447),22,fill='#16202a',outline='#37424a',width=4)
d.rounded_rectangle((694,172,1237,434),16,outline='#352f37',width=2)
tubes=Image.new('RGB',(W,H));p=ImageDraw.Draw(tubes)
def tube(coords,color,width):
    p.line(coords,fill=color,width=width,joint='curve')
    for xx,yy in [coords[0],coords[-1]]:
        p.ellipse((xx-width//2,yy-width//2,xx+width//2,yy+width//2),fill=color)
def text_tube():
    rose='#ff7264';aqua='#5ed6db'
    for off,paths in [(0,[[(0,1),(0,119)],[(11,1),(50,1),(69,8),(79,24),(78,40),(66,53),(18,57),(58,57),(78,68),(86,86),(83,103),(73,114),(55,120),(11,120)]]),(112,[[(0,118),(34,4),(44,2),(80,118)],[(18,77),(62,77)]]),(224,[[(0,119),(0,2),(47,2),(65,10),(72,23),(71,40),(60,54),(17,60),(73,120)]])]:
        for path in paths: tube([(749+off+xx,229+yy) for xx,yy in path],rose,7)
    tube([(1180,230),(1112,230),(1107,279),(1147,278),(1166,284),(1177,296),(1179,319),(1171,335),(1153,346),(1126,348),(1108,341)],aqua,8)
    tube([(750,383),(1179,383)],aqua,4)
text_tube()
from PIL import ImageChops,ImageEnhance
halo=ImageChops.add(tubes.filter(ImageFilter.GaussianBlur(25)),tubes.filter(ImageFilter.GaussianBlur(9)))
glow=ImageChops.add(ImageEnhance.Brightness(halo).enhance(2.2),tubes)
on=ImageChops.add(back,glow)
reflection=on.crop((0,370,W,570)).transpose(Image.Transpose.FLIP_TOP_BOTTOM).resize((W,150)).filter(ImageFilter.GaussianBlur(5))
on.paste(ImageEnhance.Brightness(reflection).enhance(.43),(0,570))
off=back.copy()
drops=[(random.random()*W,random.random()*H,random.choice([1,1,2,3]),random.random()*25+4) for _ in range(525)]
rain=[(random.random()*W,random.random()*H,random.uniform(150,360)) for _ in range(110)]
p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-s','1280x720','-pixel_format','rgb24','-r','24','-i','-','-c:v','libx264','-pix_fmt','yuv420p','-crf','15',str(ROOT/'exterior.mp4')],stdin=subprocess.PIPE)
for n in range(336):
    t=n/24
    power=.08 if t<.72 or .85<t<1.01 or 1.24<t<1.34 else .98+.017*math.sin(t*19)
    im=Image.blend(off,on,power)
    draw=ImageDraw.Draw(im,'RGBA')
    for px,py,speed in rain:
        yy=(py+t*speed)%H;xx=(px-t*speed*.17)%W
        draw.line((xx,yy,xx+3,yy-11),fill=(141,178,191,38),width=1)
    for px,py,r,speed in drops:
        yy=(py+t*speed*.33)%H;xx=px+1.2*math.sin(yy*.029+px)
        lit=.25+.75*math.exp(-((px-955)/350)**2-((yy-320)/230)**2)
        draw.ellipse((xx-r,yy-r*1.6,xx+r,yy+r),fill=(12,22,28,118))
        draw.arc((xx-r,yy-r*1.6,xx+r,yy+r),195,332,fill=(219,215,215,round(155*lit)),width=1)
    k=1+.05*t/14
    sw,sh=W/k,H/k
    xx=(W-sw)*.82;yy=(H-sh)*.5
    im=im.resize((W,H),Image.Resampling.BICUBIC,box=(xx,yy,xx+sw,yy+sh))
    p.stdin.write(im.tobytes())
p.stdin.close()
if p.wait(): raise RuntimeError('exterior encode')
