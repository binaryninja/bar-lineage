"""An optical close-up of the playback monitor showing the actual opening reel."""
import cv2, math, numpy as np, subprocess
from PIL import Image, ImageDraw, ImageFont
from pathlib import Path

W,H=1280,720
y,x=np.mgrid[:H,:W]
grain=np.random.default_rng(9).normal(0,2,(H,W))
bg=Image.fromarray(np.uint8(np.clip((.84-.27*((x-600)/760)**2-.18*((y-330)/540)**2)[:,:,None]*np.array([68,57,48])+grain[:,:,None],0,255)))
d=ImageDraw.Draw(bg)
d.rounded_rectangle((125,-40,1160,736),radius=60,fill='#3f413a',outline='#a89d83',width=4)
for pad,col in ((0,'#181e1c'),(5,'#51564b'),(13,'#242e2b'),(23,'#111d1d')):
    d.rounded_rectangle((164+pad,22+pad,1119-pad,614-pad),48-pad//2,fill=col)
for xx in (175,1106):
    for yy in (26,660):
        d.ellipse((xx-7,yy-7,xx+7,yy+7),fill='#272a26',outline='#8a8c7b')
        d.line((xx-3,yy-2,xx+3,yy+3),fill='#aba58b',width=1)
face=ImageFont.truetype('/usr/share/fonts/opentype/urw-base35/NimbusMonoPS-Bold.otf',20)
d.text((218,635),'BAR FOUR  /  PREVIEW',font=face,fill='#d8c9a7')
for i in range(23):
    d.rounded_rectangle((759+i*11,641,763+i*11,671),2,fill='#262c28')
d.ellipse((1026,649,1037,660),fill='#dfac66')
left,top,w,h=212,69,860,485
yy,xx=np.mgrid[:h,:w].astype('float32')
nx=(xx-w/2)/(w/2);ny=(yy-h/2)/(h/2)
curve=1+.026*(nx*nx+ny*ny)
mapx=((nx*curve+1)*w/2).astype('float32')
mapy=((ny*curve+1)*h/2).astype('float32')
falloff=(.99-.14*nx**4-.14*ny**4)*np.where((yy.astype(int)%3)==0,.89,1)
base=np.array(bg)
cap=cv2.VideoCapture('edit/inserts/arrival.mp4')
title=cv2.resize(cv2.imread('edit/cards/opening.jpg'),(w,h))
with subprocess.Popen(['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1280x720','-r','24','-i','-','-c:v','libx264','-threads','2','-preset','veryfast','-crf','17','-pix_fmt','yuv420p','edit/inserts/playback.mp4'],stdin=subprocess.PIPE) as proc:
    for f in range(144):
        ok,img=cap.read()
        if not ok: raise ValueError('missing source frame')
        clip=cv2.resize(img,(w,h)) if f<88 else title
        clip=cv2.remap(clip,mapx,mapy,cv2.INTER_LINEAR)
        rgb=np.uint8(np.clip(clip[:,:,::-1]*falloff[:,:,None]*[.97,1.04,.96]+[4,8,7],0,255))
        frame=base.copy()
        frame[top:top+h,left:left+w]=rgb
        proc.stdin.write(frame.tobytes())
    proc.stdin.close()
    if proc.wait():raise RuntimeError('encoding')
cap.release()
