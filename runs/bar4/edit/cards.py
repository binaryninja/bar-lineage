"""Design the film's opening and closing matchbook cards."""
from PIL import Image,ImageDraw,ImageFont,ImageFilter
import numpy as np
from pathlib import Path
import math, random
rng=np.random.default_rng(17)
root=Path('edit/cards')
root.mkdir(exist_ok=True)
W,H=1920,1080
fontdir='/usr/share/fonts/opentype/urw-base35/'
def font(face,size): return ImageFont.truetype(fontdir+face+'.otf',size)
def grain(im,strength):
    a=np.asarray(im.convert('RGB')).astype('int16')
    a+=rng.normal(0,strength,(im.height,im.width,1)).astype('int16')
    return Image.fromarray(np.uint8(np.clip(a,0,255)))
def centered(d,y,s,face,size,color):
    d.text((475,y),s,fill=color,font=font(face,size),anchor='mt')
def card(credits):
    w,h=950,770
    ink='#113934'; paper='#f3dca7'; gold='#d6864e'; red='#b5453c'
    im=Image.new('RGB',(w,h),paper);d=ImageDraw.Draw(im)
    d.rounded_rectangle((20,18,w-20,h-20),17,outline=ink,width=6)
    d.rounded_rectangle((32,30,w-32,h-32),11,outline=ink,width=2)
    d.rectangle((40,40,w-40,173),fill=ink)
    centered(d,82,'BAR  FOUR','NimbusSansNarrow-Bold',59,paper)
    for cx in (140,810):
        for k in range(8):
            ang=k*math.pi/4
            d.line((cx+math.cos(ang)*12,107+math.sin(ang)*12,cx+math.cos(ang)*32,107+math.sin(ang)*32),fill=gold,width=3)
    if credits:
        centered(d,214,'Closing Tab','URWBookman-DemiItalic',77,ink)
        for j,(role,name) in enumerate([('PICTURE','Neon'),('STORY & SOUND','Fable'),('FILM EDIT','Astra')]):
            yy=344+j*84
            d.text((88,yy+9),role,fill=ink,font=font('NimbusMonoPS-Bold',26))
            d.line((359,yy+29,650,yy+29),fill='#c6ad81',width=2)
            d.text((862,yy),name,anchor='rt',fill=red,font=font('P052-BoldItalic',48))
    else:
        centered(d,224,'Walk Into','URWBookman-DemiItalic',108,ink)
        centered(d,360,'a Bar','URWBookman-DemiItalic',145,red)
        centered(d,559,'NEON   ·   FABLE   ·   ASTRA','NimbusMonoPS-Bold',29,ink)
    d.rectangle((40,641,910,729),fill=ink)
    for row in range(5):
        for j in range(56):
            xx=48+j*15+(row%2)*6;yy=649+row*16
            d.polygon([(xx,yy),(xx+4,yy+4),(xx,yy+8),(xx-4,yy+4)],fill='#907c59')
    im=grain(im,7).convert('RGBA')
    im=im.rotate(4.2 if credits else -4.2,Image.Resampling.BICUBIC,expand=True)
    bg=Image.new('RGB',(W,H)); db=ImageDraw.Draw(bg)
    for y in range(H):
        k=.76+.24*math.sin(math.pi*y/H)
        db.line((0,y,W,y),fill=tuple(int(v*k) for v in (65,42,32)))
    random.seed(150)
    for k in range(1600):
        y=random.randint(0,H);x=random.randint(-600,W);length=random.randint(60,750)
        db.line([(x+i*length/30,y+4*math.sin(i/10+y)) for i in range(31)],fill=random.choice(('#382922','#493026','#402d25')),width=random.choice((1,2)))
    # Wet rings left by a rocks glass on the bar.
    for x,y,r in ((50,-210,238),(1570,680,190)):
        for j in range(9):
            db.arc((x+j,y+j,x+2*r-j,y+2*r-j),random.randint(0,40),random.randint(240,360),fill='#614737',width=1)
    bg=grain(bg,4).convert('RGBA')
    x=(W-im.width)//2;y=(H-im.height)//2
    mask=Image.new('L',(W,H));mask.paste(im.getchannel('A'),(x+13,y+20))
    bg.paste((11,13,9),mask=mask.filter(ImageFilter.GaussianBlur(14)))
    bg.alpha_composite(im,(x,y))
    return bg.convert('RGB')
for key in ('opening','closing'):card(key=='closing').save(root/(key+'.jpg'),quality=96)
