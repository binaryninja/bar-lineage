"""Print artwork for the matchbook title and animate the two bar workstations."""
from pathlib import Path
import math
import subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from functools import lru_cache

ROOT = Path(__file__).resolve().parent
@lru_cache
def font(name, size):
    return ImageFont.truetype('/usr/share/fonts/opentype/urw-base35/' + name + '.otf', size)

def make_cover():
    w,h = 872,572
    rng = np.random.default_rng(51)
    y,x = np.indices((h,w))
    grain = rng.normal(0,2.6,(h,w,1)) + 1.8*np.sin(x[:,:,None]*1.6)
    surface = np.full((h,w,3), (237,208,152)) + grain
    card = Image.fromarray(surface.clip(0,255).astype('uint8'))
    draw = ImageDraw.Draw(card)
    red,ink = '#a43d37','#232f32'
    draw.rounded_rectangle((17,17,w-18,h-18),8,outline=ink,width=3)
    draw.line((39,80,833,80),fill=ink,width=2)
    draw.text((42,36),'BAR  5',font=font('NimbusSansNarrow-Bold',32),fill=ink)
    draw.text((828,41),'HOUSE MATCHES',anchor='ra',font=font('NimbusSansNarrow-Bold',26),fill=ink)
    draw.text((44,107),'NEON, FABLE, AND ASTRA',font=font('NimbusSansNarrow-Bold',43),fill=red)
    draw.text((39,177),'walk into',font=font('URWBookman-DemiItalic',108),fill=ink)
    draw.text((40,291),'a bar…',font=font('URWBookman-DemiItalic',122),fill=ink)
    for i,theta in enumerate((-.24,0,.24)):
        ox,oy=700,387
        tx,ty=ox+math.sin(theta)*220,oy-math.cos(theta)*220
        draw.line((ox+i*13,oy,tx+i*13,ty),fill=ink,width=8)
        draw.ellipse((tx+i*13-10,ty-18,tx+i*13+10,ty+15),fill=red)
    draw.rectangle((0,466,w,h),fill=red)
    for col in range(-24,w+44,16):
        for row in range(480,h,14):
            cx=col+8*((row//14)%2)
            draw.polygon([(cx,row-3),(cx+3,row),(cx,row+3),(cx-3,row)],fill='#e0a77f')
    a=np.asarray(card).copy()
    wear=rng.random((h,w))<.022
    a[wear] = (.72*a[wear]+.28*np.array([244,220,170])).astype('uint8')
    card=Image.fromarray(a).convert('RGBA')
    mask=Image.new('L',(w,h))
    ImageDraw.Draw(mask).rounded_rectangle((0,0,w-1,h-1),11,fill=255)
    card.putalpha(mask)
    card.rotate(3,Image.Resampling.BICUBIC,expand=True).save(ROOT/'cover.png')

def workstation(kind):
    w,h=960,540
    paper,teal,amber,red='#ede5ce','#73cbc8','#dfab70','#e2747a'
    p = subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-s','960x540','-pixel_format','rgb24','-r','24','-i','-','-c:v','libx264','-crf','16','-pix_fmt','yuv420p',str(ROOT/(kind+'.mp4'))],stdin=subprocess.PIPE)
    for n in range(144):
        t=n/144
        im=Image.new('RGB',(w,h),'#142326')
        d=ImageDraw.Draw(im)
        def txt(x,y,s,size=26,color=paper):
            d.text((x,y),s,font=font('NimbusSansNarrow-Bold',size),fill=color)
        txt(36,24,'BAR 5   /   '+('EDIT SUITE' if kind=='timeline' else 'VOICE BANK'),42)
        d.line((36,95,924,95),fill=teal,width=2)
        if kind=='timeline':
            for j,(label,color) in enumerate([('PICTURE',teal),('DIALOGUE',amber),('SCORE',red)]):
                yy=170+j*93
                txt(36,yy+12,label,25)
                for k in range(8):
                    xx=194+k*89
                    d.rounded_rectangle((xx,yy,xx+85,yy+63),4,fill=color)
                    if j==0:
                        d.polygon([(xx+8,yy+50),(xx+37,yy+14+k%3*6),(xx+74,yy+50)],outline='#283e40',width=3)
                    else:
                        for u in range(7,80,4):
                            amp=(1+math.sin(u*.72+k*3))*10+2
                            d.line((xx+u,yy+31-amp,xx+u,yy+31+amp),fill='#343b3a',width=2)
            xx=int(194+710*t)
            d.line((xx,135,xx,432),fill=paper,width=4)
            d.polygon([(xx-10,126),(xx+10,126),(xx,138)],fill=paper)
            txt(37,461,'PLAYBACK',24,teal)
            txt(728,452,'02 : %02d : %02d'%(int(t*6),n%24),34)
        else:
            txt(38,125,'BARTENDER',64,amber)
            txt(40,207,'CHANNEL  04',26,teal)
            for k in range(100):
                xx=40+k*8.8
                env=.28+.72*math.sin(math.pi*k/100)**2
                amp=(12+84*abs(math.sin(.135*k+2*math.pi*t)*math.cos(.45*k-4*math.pi*t)))*env
                d.rounded_rectangle((xx,350-amp,xx+5,350+amp),2,fill=amber if k%7 else paper)
            d.line((36,451,924,451),fill=teal,width=2)
            txt(38,470,'AUDITION',28,teal)
        p.stdin.write(im.tobytes())
    p.stdin.close()
    if p.wait(): raise RuntimeError(kind)
if __name__=='__main__':
    make_cover()
    for kind in ('timeline','voicebank'): workstation(kind)
