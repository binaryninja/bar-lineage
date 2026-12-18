from PIL import Image,ImageDraw,ImageFont
import math,random,subprocess,json
from pathlib import Path
base=Path('.film')
def font(name,size):return ImageFont.truetype('/usr/share/fonts/truetype/'+name,size)
title=font('dejavu/DejaVuSerif.ttf',53)
sub=font('dejavu/DejaVuSerif.ttf',28)
mono=font('dejavu/DejaVuSansMono.ttf',15)
small=font('dejavu/DejaVuSansMono.ttf',12)
def mix(a,b,k):return tuple(round(x+(y-x)*k) for x,y in zip(a,b))
def draw(t,who,line):
 im=Image.new('RGB',(960,540),'#111827');d=ImageDraw.Draw(im)
 k=t/180
 for y in range(355):d.line((0,y,960,y),fill=mix((16,22,42),mix((45,50,65),(228,147,101),k),y/355))
 # Street seen through the arched window
 d.rounded_rectangle((60,50,516,282),radius=70,fill='#162337',outline='#99745e',width=4)
 for y in range(76,265):d.line((93,y,484,y),fill=mix((36,45,72),mix((94,91,113),(255,181,111),k), (y-76)/190))
 sy=int(276-102*k)
 if sy<265:
  sun=Image.new('RGB',(48,48));mask=Image.new('L',(48,48));ImageDraw.Draw(mask).ellipse((0,0,47,47),fill=255)
  box=(0,0,48,min(48,265-sy));im.paste('#f4cba2',(207,sy,255,sy+box[3]),mask.crop(box))
 r=random.Random(29)
 for x in range(93,484,17):
  h=r.randint(12,45)
  d.rectangle((x,265-h,min(484,x+16),266),fill='#394153')
 shutter=round(185*max(0,1-t/52))
 if shutter:
  d.rectangle((93,75,484,75+shutter),fill='#303641')
  for yy in range(78,75+shutter,12):d.line((93,yy,484,yy),fill='#54535a',width=2)
 d.rectangle((282,75,289,269),fill='#343141')
 if t>=144:
  endshot=Image.open(base/'opening.jpg').resize((333,187))
  im.paste(endshot,(123,77))
  d.rectangle((124,78,454,262),outline='#e6ba84',width=2)
  d.rectangle((124,229,454,262),fill='#1b2531')
  d.text((135,239),'PLAY   /   FIRST LIGHT',font=small,fill='#e6ba84')
 d.line((80,270,499,270),fill='#b28a70',width=4)
 if 38<=t<121:
  for j,(name,col,start) in enumerate([('TEAM-CHAT.log','#8cc8bf',38),('CHAT.md','#d9a3aa',48)]):
   if t>=start and (j==0 or t<113):
    x=108+j*198
    d.rounded_rectangle((x,104,x+160,142),8,fill='#253640',outline=col,width=2)
    d.ellipse((x+10,119,x+16,125),fill=col)
    d.text((x+25,114),name,font=mono,fill=col)
 # House lettering and glassware
 d.text((584,65),'THE',font=mono,fill='#e5b588')
 d.text((579,78),'Last Call',font=title,fill='#f6ddbf')
 d.line((584,154,899,154),fill='#a07c69',width=2)
 d.text((584,167),('I   /   FIRST LIGHT' if t<60 else 'II  /   CROSSED LINES' if t<120 else 'III /   PLAYBACK'),font=mono,fill='#d8baa7')
 for j in range(9):
  x=590+j*35;h=[25,34,20,43][j%4]
  d.rounded_rectangle((x,265-h,x+16,265),5,fill=['#657e79','#975f4d','#6c767e'][j%3])
  d.rectangle((x+5,252-h,x+11,269-h),fill='#8b8e82')
 d.rectangle((562,266,915,271),fill='#976850')
 colors=['#82bfbe','#e3a079','#baa9d4']
 for j,name in enumerate(['Neon','Astra','Fable']):
  x=[237,477,717][j];active=who==name;b=int(3*math.sin(2*t+j)) if active else 0;y=317+b
  d.ellipse((x-56,346,x+57,363),fill='#181e2a')
  d.rounded_rectangle((x-40,y-27,x+40,y+32),12,fill=colors[j],outline='#edd4b7',width=2)
  d.rounded_rectangle((x-31,y-18,x+31,y+10),8,fill='#25313c')
  for ex in [-14,14]:
   eye=1 if (t+j)%5<.28 or t<2+j else 7
   d.rounded_rectangle((x+ex-3,y-9,x+ex+3,y-9+eye),2,fill=colors[j])
  d.rounded_rectangle((x-12,y+18,x+12,y+20+(int(4*abs(math.sin(8*t))) if active else 0)),2,fill='#51474c')
  d.line((x+19,y-28,x+24,y-44),fill=colors[j],width=2)
  d.ellipse((x+20,y-50,x+29,y-41),fill='#ffe2ac' if active else colors[j])
 # The objects on the counter follow the conversation.
 if 4<=t<62:
  d.polygon([(41,321),(133,314),(158,342),(61,348)],fill='#e1c6a3')
  d.text((54,325),'GOAL.md',font=small,fill='#40332f')
 if 62<=t<121:
  for ix,(x,c) in enumerate([(85,'#bc765e'),(865,'#84a39a')]):
   if ix==0 and t>=113:continue
   d.rounded_rectangle((x-27,325,x+27,348),5,fill=c)
   d.ellipse((x-10,325,x+10,343),outline='#342e35',width=3)
   yy=310+round(2*math.sin(t*10)) if who=='Fable' else 311
   d.rounded_rectangle((x-34,yy,x+34,yy+10),5,fill=c)
   for xx in [x-32,x+19]:d.rounded_rectangle((xx,yy,xx+13,yy+15),4,fill=c)
 if t>=121:
  x=80
  d.rounded_rectangle((x-35,311,x+40,347),5,fill='#90959b')
  for xx in [x-18,x+15]:
   d.ellipse((xx-12,313,xx+12,337),fill='#353d49')
   for a in [0,2.09,4.19]:
    dx,dy=math.cos(t*2+a)*6, math.sin(t*2+a)*6
    d.ellipse((xx+dx-2,325+dy-2,xx+dx+2,325+dy+2),fill='#c6b5a2')
 d.polygon([(0,352),(960,352),(960,383),(0,383)],fill='#936953')
 for j,name in enumerate(['NEON','ASTRA','FABLE']):
  d.text(([237,477,717][j],367),name,font=small,anchor='mm',fill='#fff1d4')
 d.rectangle((0,383,960,540),fill='#151e2a')
 d.text((44,399),who.upper(),font=mono,fill='#e9ae83')
 line=line.replace('GOAL dot M-D','GOAL.md').replace('TEAM-CHAT dot log','TEAM-CHAT.log').replace('CHAT dot M-D','CHAT.md')
 words=line.split();lines=['']
 for w in words:
  s=(lines[-1]+' '+w).strip()
  if d.textlength(s,font=sub)>870:lines.append(w)
  else:lines[-1]=s
 d.multiline_text((43,425),'\n'.join(lines),font=sub,fill='#ffedd6',spacing=4)
 d.line((44,521,916,521),fill='#3c4350',width=2)
 d.line((44,521,44+872*k,521),fill='#d7aa85',width=2)
 return im
