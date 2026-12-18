"""Rainy night exterior in layered, screen-printed colors."""
from PIL import Image,ImageDraw,ImageFont,ImageFilter
import numpy as np, math, random, subprocess
from pathlib import Path
random.seed(421)
W,H=1440,810
im=Image.new('RGB',(W,H));d=ImageDraw.Draw(im)
def rr(box,col,outline=None,w=1):d.rectangle(box,fill=col,outline=outline,width=w)
def line(pts,col,w=1):d.line(pts,fill=col,width=w)
def poly(pts,col):d.polygon(pts,fill=col)
def font(file,s): return ImageFont.truetype('/usr/share/fonts/opentype/urw-base35/'+file+'.otf',s)
for y in range(H):
    k=y/H;line((0,y,W,y),(int(14+20*k),int(24+23*k),int(39+15*k)))
# Opposite windows climb above a small corner bar.
for x in range(-80,1600,95):
    top=random.randint(0,78)
    rr((x,top,x+85,400),random.choice(('#182c36','#192b35','#192a33')))
    for yy in range(top+14,360,32):
        for xx in range(x+9,x+80,21):
            rr((xx,yy,xx+10,yy+15),random.choice(('#293d44','#293940','#687369','#494f4b')))
for i in range(3):
    points=[(x,42+i*13+55*math.sin(x/500)) for x in range(0,1442,10)]
    line(points,'#172427',3)
# Main brick facade, stepped crown and projecting cornice.
rr((205,60,1178,609),'#343a3a')
for yy in range(69,480,14):
    for xx in range(206-(yy//14%2)*18,1178,38):
        col=random.choice(('#3a4140','#383d3c','#35403f','#3c403e'))
        rr((max(xx,205),yy,min(1178,xx+35),yy+11),col)
for offset,col,height in [(0,'#101f28',13),(13,'#596060',4),(17,'#2c3538',10),(27,'#70716a',3)]:
    rr((186,52+offset,1194,52+offset+height),col)
for xx in range(243,1160,130):
    rr((xx,101,xx+90,228),'#1d292c')
    rr((xx+6,106,xx+84,218),random.choice(('#425355','#40453f','#605848','#354b50')))
    for yy in range(111,166,6):line((xx+7,yy,xx+84,yy),'#2c3839',2)
    line((xx+45,104,xx+45,220),'#202c31',4)
    line((xx+5,176,xx+84,176),'#283537',4)
    rr((xx-6,222,xx+96,230),'#6e6a5b')
rr((183,249,1200,296),'#1a302f','#89846b',3)
d.text((690,272),'B A R    F O U R',font=font('NimbusSansNarrow-Bold',32),fill='#d5c597',anchor='mm')
rr((206,298,1177,588),'#243736')
# A broad lit window with bottles, brass rail, hanging globe lamps and quiet stools.
for xx,width in ((237,487),(925,220)):
    rr((xx,311,xx+width,536),'#0e2426','#81806b',3)
    for yy in range(317,529):
        k=(yy-317)/212;line((xx+5,yy,xx+width-4,yy),(int(58+55*k),int(65+22*k),int(59-4*k)))
    for bx in range(xx+12,xx+width-15,12):
        hh=random.randint(7,28);cc=random.choice(('#4f5542','#364d45','#73623e','#82613f'))
        rr((bx,427-hh,bx+7,427),cc);rr((bx+2,422-hh,bx+5,430-hh),cc)
    line((xx+4,430,xx+width-5,430),'#b99a66',3)
    for bx in range(xx+47,xx+width-10,114):
        ll=random.randint(35,62)
        line((bx,315,bx,315+ll),'#473e30',2)
        d.pieslice((bx-22,305+ll,bx+22,339+ll),180,360,fill='#dcb77e')
        line((bx-22,322+ll,bx+22,322+ll),'#ffdc9e',3)
        rr((bx-18,497,bx+18,503),'#372f2a');line((bx-12,503,bx-17,528),'#382f28',3);line((bx+12,503,bx+17,528),'#382f28',3)
    rr((xx+2,466,xx+width-2,478),'#392f29');line((xx+2,467,xx+width-2,467),'#b89866',3)
    for bx in range(xx+90,xx+width-14,105):rr((bx,313,bx+6,535),'#263a37')
rr((749,308,902,587),'#151e20','#726e56',4)
rr((762,320,888,576),'#3c4c45','#8d8e70',2)
rr((772,331,878,489),'#505d53','#1b3332',3)
d.text((825,413),'4',font=font('URWBookman-Demi',58),fill='#d0b98a',anchor='mm')
rr((776,510,877,563),'#34433e','#5e6b59',2)
rr((867,466,873,486),'#d2ba89')
for xx in (227,922):
    rr((xx,549,xx+204,573),'#2d403a','#5a6557',2)
# Sidewalk and wet street reflections.
poly([(0,593),(1440,568),(1440,632),(0,676)],'#495754')
line((0,676,1440,632),'#9a9c81',3)
for xx in range(-170,1550,104):line((xx+48,597,xx,670),'#3a4645',2)
for yy in range(651,H):
    s=(yy-651)/159;line((0,yy,W,yy),(int(26-6*s),int(44-7*s),int(48-7*s)))
for n in range(2500):
    xx=random.randrange(W);yy=random.randrange(643,H)
    c=random.choice(('#2a4549','#294248','#355252','#495c54'))
    if 230<xx<1170 and random.random()<.4:c=random.choice(('#6c6c55','#8b805d','#666e5d'))
    if 1040<xx<1160 and random.random()<.35:c='#a25c63'
    line((xx,yy,xx+random.randint(2,37),yy),c,1)
# Painted projecting blade hung from a steel bracket.
line((1168,142,1265,142,1265,185),'#1d282a',7)
line((1174,183,1242,145),'#253333',5)
rr((1214,163,1304,422),'#172d30','#7e8c7b',3)
for j,c in enumerate('BAR'):
    d.text((1259,213+j*78),c,font=font('NimbusSansNarrow-Bold',69),fill='#dc9686',anchor='mm')
# Silhouette foreground railing and drain.
for k in range(22):line((28+k*8,667,40+k*8,660),'#1e2e34',3)
bg=np.asarray(im).astype(np.int16)
bg=np.uint8(np.clip(bg+np.random.default_rng(4).normal(0,2.4,(H,W,1)),0,255))
im=Image.fromarray(bg)
rain=[(random.randrange(W+60),random.randrange(H+60),random.uniform(400,650),random.randrange(10,21)) for k in range(144)]
face=font('NimbusSansNarrow-Bold',31)
outdir=Path('edit/inserts')
for name in ('arrival','departure'):
    with subprocess.Popen(['ffmpeg','-hide_banner','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','24','-i','-','-c:v','libx264','-threads','3','-preset','veryfast','-crf','17','-pix_fmt','yuv420p',str(outdir/(name+'.mp4'))],stdin=subprocess.PIPE) as proc:
        for f in range(192):
            scene=im.copy(); t=f/24
            g=ImageDraw.Draw(scene)
            on=(f>25 and f not in (28,29,35)) if name=='arrival' else f<148
            g.rounded_rectangle((998,356,1104,403),radius=14,fill='#334640',outline='#e1a09c' if on else '#736b61',width=2)
            g.text((1050,380),'OPEN',font=face,fill='#ffd3b9' if on else '#827970',anchor='mm')
            for xx,yy,speed,ln in rain:
                rx=(xx-t*speed*.13)%(W+60)-30;ry=(yy+t*speed)%(H+60)-30
                g.line((rx,ry,rx-ln*.18,ry+ln),fill='#8a9992',width=1)
            zoom=1.035+(f/191 if name=='arrival' else 1-f/191)*.075
            ww,hh=W/zoom,H/zoom
            left=(W-ww)*.61;top=(H-hh)*.57
            scene=scene.resize((W,H),Image.Resampling.BILINEAR,box=(left,top,left+ww,top+hh))
            proc.stdin.write(scene.tobytes())
        proc.stdin.close()
        if proc.wait():raise RuntimeError(name)
