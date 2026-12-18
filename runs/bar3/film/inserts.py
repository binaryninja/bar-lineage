"""Camera inserts for the receipt, shared terminal and edit monitor."""
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from pathlib import Path
import numpy as np
import math
import subprocess

here = Path(__file__).resolve().parent
fonts = Path("/usr/share/fonts/opentype/urw-base35")
def font(name, size):
    return ImageFont.truetype(str(fonts / (name + ".otf")), size)
def mono(size):
    return font("NimbusMonoPS-Bold",size)
def sans(size):
    return font("NimbusSans-Bold",size)

rng = np.random.default_rng(19)
y,x=np.mgrid[:720,:1280]
n=rng.normal(0,1,(720,1280))
grain=np.sin(y*.70+1.5*np.sin(x*.003+y*.02))+np.sin(y*.15+np.sin(x*.011))
glow=np.exp(-((x-220)/430)**2-((y-240)/540)**2)
ice=np.exp(-((x-1200)/380)**2-((y-460)/400)**2)
def rgb(ch):
    return Image.fromarray(np.uint8(np.clip(np.stack(ch,-1),0,255)))
wood=rgb([27+42*glow+grain*2+n*2,15+16*glow+ice*9+grain+n,19+17*ice+grain+n])
d=ImageDraw.Draw(wood)
for cx,cy,r in [(138,265,112),(127,279,114),(1050,625,135)]:
    for i in range(22):
        a=float(rng.uniform(0,360))
        d.arc((cx-r,cy-r*.72,cx+r,cy+r*.72),a,a+rng.uniform(5,33),fill=(67,47,39),width=2)
pw,ph=660,650
py,px=np.mgrid[:ph,:pw]
pn=rng.normal(0,2,(ph,pw))+np.sin(py*.1)*.7
paper=rgb([224+pn,210+pn,178+pn]).convert("RGBA")
mask=Image.new("L",(pw,ph))
md=ImageDraw.Draw(mask)
md.polygon([(0,6)]+[(i,1 if (i//7)%2 else 8) for i in range(0,pw,7)]+[(pw,3),(pw,ph-6)]+[(i,ph-(1 if (i//7)%2 else 8)) for i in range(pw,-1,-7)]+[(0,ph-6)],fill=255)
paper.putalpha(mask)
d=ImageDraw.Draw(paper)
ink="#322724"
def line(y):
    for i in range(43,615,16):
        d.line((i,y,i+8,y),fill=ink,width=2)
d.text((42,46),"THE BAR",font=font("URWBookman-DemiItalic",62),fill=ink)
d.text((45,128),"COUNTER COPY   /   CHECK 003",font=mono(22),fill=ink)
line(173)
d.text((42,198),"GOAL.md",font=mono(53),fill=ink)
d.text((45,285),"Agy, Astra, and Codex",font=mono(32),fill=ink)
d.text((45,328),"walk into a bar...",font=mono(32),fill=ink)
line(397)
for j,s in enumerate(["Create a 3min video that describes","waking up and trying to solve a","goal together."]):
    d.text((45,424+j*38),s,font=mono(26),fill=ink)
line(562)
d.text((45,580),"RUN TIME",font=mono(24),fill=ink)
d.text((494,572),"3:00",font=mono(34),fill=ink)
paper=paper.rotate(4,Image.Resampling.BICUBIC,expand=True)
receipt=wood.convert("RGBA")
shade=Image.new("RGBA",receipt.size)
shade.paste((0,0,0,205),(296,39,296+paper.width,39+paper.height),paper)
receipt=Image.alpha_composite(receipt,shade.filter(ImageFilter.GaussianBlur(12)))
receipt.alpha_composite(paper,(287,7))
receipt=receipt.convert("RGB")
def receipt_frame(t):
    z=1+.042*t/7
    w,h=1280/z,720/z
    return receipt.transform((1280,720),Image.Transform.EXTENT,((1280-w)*.5,(720-h)*.48,(1280+w)*.5,720-(720-h)*.52),Image.Resampling.BICUBIC)

screen=rgb([8+9*glow+n,17+7*glow+ice*5+n,21+9*ice+n])
cream="#eadfc6"
aqua="#67c6cc"
gold="#ebb26a"
pink="#df91ba"
def terminal(t,edit=False):
    im=screen.copy()
    d=ImageDraw.Draw(im)
    d.text((64,48),"THE BAR   /   MACHINE ROOM",font=mono(24),fill=aqua)
    d.text((1065,48),"REC  ●",font=mono(24),fill=gold)
    d.line((64,107,1216,107),fill="#3a5557",width=2)
    if edit:
        d.text((62,142),"Picture lock",font=sans(68),fill=cream)
        d.text((905,159),"00:03:00:00",font=mono(38),fill=cream)
        for i,name in enumerate(["PICTURE","VOICES","MUSIC","ROOM"]):
            top=291+79*i
            d.text((65,top+13),name,font=mono(24),fill=cream)
            d.rectangle((249,top,1208,top+57),fill="#172e31")
            color=[aqua,gold,pink,"#83ab8f"][i]
            if i==0:
                for j,end in enumerate([14,38,62,85,115,150,170,180]):
                    start=[0,14,38,62,85,115,150,170][j]
                    d.rectangle((251+start*5.29,top+6,248+end*5.29,top+51),fill="#326165",outline=aqua)
            else:
                for j in range(475):
                    h=2+abs(math.sin(j*(.13+i*.23))*math.cos(j*.083+i)*math.sin(j*.015+i))*21
                    d.line((251+j*2,top+28-h,251+j*2,top+28+h),fill=color)
        cursor=252+min(1,t/6)*950
        d.line((cursor,265,cursor,592),fill=cream,width=3)
        d.polygon([(cursor-7,255),(cursor+7,255),(cursor,268)],fill=cream)
    else:
        d.text((62,142),"Shared Blender",font=sans(68),fill=cream)
        for i,(who,verb,col) in enumerate([("NEON","CLAIM",pink),("ASTRA","CLAIM",aqua)]):
            left=65+i*585
            d.rectangle((left,294,left+555,503),fill="#172c30",outline="#415d60",width=2)
            d.rectangle((left,294,left+555,300),fill=col)
            d.text((left+24,324),who,font=mono(29),fill=col)
            if t>.3+i*.48:
                d.text((left+22,380),verb,font=sans(65),fill=cream)
        d.text((65,562),"RESOURCE COUNT     01",font=mono(28),fill=gold)
    return im
for name,fn,seconds in [("receipt",receipt_frame,7),("claim",terminal,6),("timeline",lambda t:terminal(t,True),6)]:
    target=here/(name+".mp4")
    command=["ffmpeg","-loglevel","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s","1280x720","-r","24","-i","-","-an","-c:v","libx264","-threads","4","-preset","veryfast","-crf","17","-pix_fmt","yuv420p",str(target)]
    with subprocess.Popen(command,stdin=subprocess.PIPE) as p:
        for k in range(seconds*24):
            p.stdin.write(fn(k/24).tobytes())
        p.stdin.close()
        if p.wait(): raise RuntimeError(name)
