"""Animate the three tabletop performers and photograph the set."""
import json
import math
import subprocess
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
from scenery import draw_scene
from inserts import insert

dialogue=json.loads(Path('dialogue.json').read_text())
times=json.loads(Path('production/times.json').read_text())
cast=['Astra','Neon','Fable']
colors=['#f3ab69','#68d4c3','#c6ade9']
ink='#19232c'
def font(path,size):
    return ImageFont.truetype('/usr/share/fonts/truetype/'+path,size)
subtitle=font('dejavu/DejaVuSans.ttf',25)
label=font('dejavu/DejaVuSansMono-Bold.ttf',14)
title=font('dejavu/DejaVuSerif.ttf',44)
def robot(draw,idx,t,active):
    x=[245,475,705][idx]
    # Approach the jam together, then clear the window for the reveal.
    approach=min(1,max(0,(t-94)/5))*min(1,max(0,(171-t)/4))
    x+=round([46,-32,-80][idx]*approach)
    awake=min(1,max(0,t*.8-idx*.4))
    y=401-round(2*math.sin(t*2+idx)*awake)
    metal=colors[idx]
    def box(a,b,c,e,r,fill,outline=ink,w=3):
        draw.rounded_rectangle((x+a,y+b,x+c,y+e),r,fill,outline,w)
    def line(coords,fill,w):
        draw.line([(x+a,y+b) for a,b in coords],fill,width=w,joint='curve')
    draw.ellipse((x-38,396,x+36,405),'#262b32')
    for sign in (-1,1):
        box(sign*15-7,-13,sign*15+7,0,3,'#797c77')
        lift=round((8+8*math.sin(t*2.7))*active) if sign==1 else 0
        coords=[(sign*20,-34),(sign*31,-19),(sign*39,-25-lift)]
        line(coords,ink,8)
        line(coords,metal,4)
        box(sign*39-4,-30-lift,sign*39+4,-22-lift,3,metal)
    if idx==0 and 165.6<t<171:
        reach=min(1,(t-165.6)*1.8)
        cx=x+37+round(14*reach)
        cy=y-35-round(12*reach)
        draw.polygon([(cx-15,cy-7),(cx+10,cy-13),(cx+14,cy+4),(cx-12,cy+10)],'#ffebbd',ink,width=2)
        line([(cx-x-9,cy-y-2),(cx-x+5,cy-y-5)],ink,1)
    box(-24,-43,24,-10,8,metal)
    for v in range(3):
        line([(-12+v*5,-22),(-12+v*5,-16)],ink,2)
    box(6,-24,15,-18,2,'#eff3c6',ink,1)
    if idx==1:
        draw.polygon([(x-31,y-42),(x-24,y-68),(x,y-83),(x+23,y-68),(x+32,y-42)],metal,ink,width=3)
    else:
        box(-32,-78,32,-40,13 if idx==0 else 4,metal)
    if idx==0:
        line([(0,-78),(4,-87)],ink,3)
        box(1,-91,8,-84,3,metal,ink,1)
    if idx==2:
        for a in (-38,31):box(a,-68,a+7,-49,2,metal)
    box(-23,-67,23,-47,6,ink)
    for a in (-11,11):
        h=1 if (t+idx*.73)%4.2<.14 or awake<.65 else 4
        draw.ellipse((x+a-3,y-57-h,x+a+3,y-57+h),'#fff2cf')
    if active:
        line([(-5,-51),(0,-51+round(math.sin(t*13)*2)),(5,-51)],metal,1)

def lines(text):
    out=['']
    for word in text.split():
        trial=(out[-1]+' '+word).strip()
        if subtitle.getlength(trial)>860:out.append(word)
        else:out[-1]=trial
    return out

def frame(t):
    i=min(14,int(t//12))
    local=t-i*12
    row=dialogue[i]
    idx=cast.index(row['speaker'])
    talking=times[i][0]<=t<times[i][1]
    im=Image.new('RGB',(960,540),ink)
    d=ImageDraw.Draw(im)
    draw_scene(d,t)
    for k in range(3):robot(d,k,t,k==idx and talking)
    # Cut between a wide master, speaker singles and a slow push on the ensemble.
    zoom=([1,1.23,1.14,1.04,1.26][i%5]+.022*local/12) if i<14 else 1.06-.06*local/12
    width=960/zoom
    left=(960-width)*([.18,.50,.82][idx] if i%5 else .5)
    bottom=425
    if i in {2,4,5,7,10,11} and 1.5<local<10:
        zoom=1.85+.025*local/12
        width=960/zoom
        left=max(0,min(960-width,[245,475,705][idx]-width*.5))
        bottom=415
    if (i==1 and local>6) or (i==14 and local<4):
        zoom=1.65
        width=960/zoom
        left=475-width*.5
        bottom=300
    if i==8 and local>4:
        zoom=1.65
        width=960/zoom
        left=20
        bottom=360
    crop=(left,max(0,bottom-425/zoom),left+width,bottom)
    photo=im.resize((960,425),Image.Resampling.BILINEAR,box=crop)
    im.paste(photo,(0,0))
    insert(im,i,local)
    d.rectangle((0,425,960,540),fill='#121d27')
    d.rectangle((0,425,960,426),fill='#816c57')
    if t<5.2:
        d.rounded_rectangle((26,21,392,89),8,fill=ink)
        d.text((42,24),'Five Fifty-Nine',font=title,fill='#ffebc6',stroke_width=0)
    d.text((42,440),row['speaker'].upper(),font=label,fill=colors[idx])
    if talking:
        for line_no,line in enumerate(lines(row['text'])):
            d.text((42,461+line_no*30),line,font=subtitle,fill='#f5f0e5')
    if i==14 and t>times[i][1]:
        d.rectangle((0,430,960,540),fill='#121d27')
        d.text((480,467),'Fin',font=title,fill='#ffebc6',anchor='mm')
        d.text((480,510),'ASTRA / CODEX    •    NEON / ANTIGRAVITY    •    FABLE / CLAUDE CODE',font=label,fill='#d5bf9f',anchor='mm')
    return im
if __name__=='__main__':
    fps=12
    with subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pixel_format','rgb24','-video_size','960x540','-framerate',str(fps),'-i','-','-i','production/mix.wav','-c:v','libx264','-preset','veryfast','-crf','18','-pix_fmt','yuv420p','-c:a','aac','-b:a','160k','-movflags','+faststart','Five Fifty-Nine.mp4'],stdin=subprocess.PIPE) as proc:
        for n in range(fps*180):
            proc.stdin.write(frame(n/fps).tobytes())
        proc.stdin.close()
        if proc.wait():raise RuntimeError('Video encode failed')
