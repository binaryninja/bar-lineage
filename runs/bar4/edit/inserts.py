"""Animated close-ups of the team's analog post-production equipment."""
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import math, random, subprocess
import numpy as np
from pathlib import Path
W,H=1280,720
root=Path('edit/inserts')
root.mkdir(exist_ok=True)
fonts='/usr/share/fonts/opentype/urw-base35/'
def font(name,size): return ImageFont.truetype(fonts+name+'.otf',size)
narrow=font('NimbusSansNarrow-Bold',38)
small=font('NimbusMonoPS-Bold',19)
tiny=font('NimbusMonoPS-Regular',15)
big=font('URWBookman-DemiItalic',58)
rng=np.random.default_rng(8)
y,x=np.mgrid[:H,:W]
noise=rng.normal(0,2.4,(H,W))+np.sin(y*1.9)*1.25
shade=1-.25*((x-550)/800)**2-.22*((y-290)/580)**2
def backdrop(color):
    return Image.fromarray(np.uint8(np.clip(shade[:,:,None]*np.array(color)+noise[:,:,None],0,255)))
cream='#e6d6b2'; warm='#efa858'; dark='#101313'; sea='#8ed4c1'
def label(d,pos,s,f=small,fill=cream): d.text(pos,s,font=f,fill=fill)
def screw(d,x,y):
    d.ellipse((x-8,y-8,x+8,y+8),fill='#191b19',outline='#a79877',width=2)
    d.line((x-4,y+3,x+4,y-3),fill='#aaa089',width=2)
def circle(d,x,y,r,**kw): d.ellipse((x-r,y-r,x+r,y+r),**kw)
def reel(d,x,y,r,t):
    circle(d,x+5,y+10,r,fill='#141714')
    circle(d,x,y,r,fill='#897c62',outline='#e2cba1',width=3)
    for radius,col in ((r-5,'#45392c'),(r-12,'#847963'),(r-18,'#4d4030')):
        circle(d,x,y,radius,outline=col,width=3)
    for j in range(3):
        a=t*1.8+j*2*math.pi/3
        p=[(x+math.cos(a+i*.06)*rad,y+math.sin(a+i*.06)*rad)
           for rad,seq in ((r*.78,range(-10,11)),(r*.36,range(10,-11,-1))) for i in seq]
        d.polygon(p,fill='#201c17',outline='#baaa8b')
    circle(d,x,y,26,fill='#33332d',outline='#b8a78b',width=3)
    circle(d,x,y,8,fill='#171917')
def meter(d,x,y,t):
    d.rounded_rectangle((x,y,x+260,y+124),10,fill='#121717',outline='#beb291',width=2)
    d.rounded_rectangle((x+10,y+9,x+250,y+113),5,fill='#d9bf88')
    for k in range(25):
        a=math.radians(220+k*4)
        xx=x+128; yy=y+160
        d.line((xx+122*math.cos(a),yy+122*math.sin(a),xx+131*math.cos(a),yy+131*math.sin(a)), fill='#983d30' if k>17 else '#494334',width=2)
    a=math.radians(257+17*math.sin(t*5)+7*math.sin(t*14))
    d.line((x+128,y+107,x+128+80*math.cos(a),y+107+80*math.sin(a)),fill='#8a3932',width=3)
    label(d,(x+17,y+80),'VU',small,'#5d4c35')
def deck(t):
    im=base.copy();d=ImageDraw.Draw(im)
    d.rounded_rectangle((60,45,1220,670),25,fill='#47483f',outline='#aba184',width=3)
    for xx in (85,1195):
        for yy in (70,645): screw(d,xx,yy)
    label(d,(115,76),'Bar Four',big);label(d,(116,147),'SOUND DEPARTMENT   /   TWO-TRACK RECORDER',tiny)
    d.line((115,177,1160,177),fill='#817f67')
    d.line((195,378,383,532,629,530,814,378),fill='#1b1311',width=6)
    reel(d,292,365,155,t);reel(d,684,365,155,t*.96)
    for xx in (365,635): circle(d,xx,508,17,fill='#a4987d',outline='#403e34',width=4)
    d.rounded_rectangle((425,492,575,545),6,fill='#292d28',outline='#959682',width=2)
    meter(d,883,241,t)
    d.rectangle((884,397,1141,463),fill='#e0cbb0')
    label(d,(902,411),'FABLE  /  TAKE 12',small,'#3a352f')
    for j in range(6):
        col=warm if j==4 else '#c0b79f'
        d.rounded_rectangle((120+j*98,582,199+j*98,619),4,fill=col,outline='#181b18',width=2)
    circle(d,900,594,6,fill='#ff865a');label(d,(920,582),'PLAYBACK',small)
    return im
def trim(t,fix):
    im=base.copy();d=ImageDraw.Draw(im)
    label(d,(80,55),'The cutting room',big)
    label(d,(83,130),'ASTRA   /   PICTURE & SOUND',tiny)
    for j in range(2):
        yy=225+j*175
        d.rectangle((0,yy-3,W,yy+147), fill='#141c1d',outline='#756e5b',width=3)
        offset=int((t*(152 if fix else 92)+(0 if j==0 else 30))%180)
        for i in range(-1,9):
            xx=i*180-offset
            for k in range(6):
                for py in (yy+7,yy+128):
                    d.rounded_rectangle((xx+k*30,py,xx+k*30+13,py+9),2,fill='#b5ad91')
            d.rectangle((xx,yy+22,xx+175,yy+120),fill='#2a4445' if j==0 else '#313532')
            if j==0:
                # Three little pools of bar light captured in successive film frames.
                for c,col in enumerate(('#bd5879','#d59956','#83acbf')):
                    cx=xx+36+c*50;cy=yy+77+int(3*math.sin(i+c+t))
                    d.ellipse((cx-9,cy-12,cx+9,cy+6),outline=col,width=3)
                    d.line((cx,cy+8,cx,yy+99),fill=col,width=4)
                d.line((xx+2,yy+102,xx+172,yy+102),fill='#b29a71',width=2)
            else:
                for k in range(2,174,3):
                    v=(i*180+k)*.023+t
                    amp=(2+24*abs(math.sin(v)*math.cos(v*.31)))*abs(math.sin(k*3.27))
                    d.line((xx+k,yy+70-amp,xx+k,yy+70+amp),fill=sea,width=1)
    p=647 if fix else 570+int(22*t)
    d.line((p,193,p,562),fill=warm,width=3)
    d.polygon([(p-9,184),(p+9,184),(p,201)],fill=warm)
    label(d,(83,610),'SYNC   /   '+('LOCKED' if fix else 'FIND CUT'),small,sea)
    label(d,(927,609),f'01 : 48 : {int(t*24)%24:02d}',narrow)
    return im
base=backdrop((48,49,43))
for name in ('tape','trim','locked'):
    with subprocess.Popen(['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1280x720','-r','24','-i','-','-c:v','libx264','-threads','2','-preset','veryfast','-crf','16','-pix_fmt','yuv420p',str(root/(name+'.mp4'))],stdin=subprocess.PIPE) as proc:
        for f in range(120):
            im=deck(f/24) if name=='tape' else trim(f/24,name=='locked')
            proc.stdin.write(im.tobytes())
        proc.stdin.close()
        if proc.wait(): raise RuntimeError(name)
