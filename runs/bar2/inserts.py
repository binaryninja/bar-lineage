"""Cutaways to the physical artifacts that the bar's crew is using."""
from PIL import ImageDraw, ImageFont

def face(name,size):
    return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/'+name+'.ttf',size)
mono=face('DejaVuSansMono',19)
heading=face('DejaVuSerif-Bold',35)
small=face('DejaVuSansMono-Bold',15)
inserts={
    3:('The wall log','TEAM.log',['05:59   ASTRA  | Can you read this?','05:59   NEON   | Loud and clear.','05:59   FABLE  | I see you both.']),
    6:('Opening shift','DUTY ROSTER',['NEON     Set the scene. Catch the light.','FABLE    Find the words.','ASTRA    Put the pieces on screen.']),
    9:('The doorstop','GOAL.md',['Agy, Astra, and Codex walk into a bar…','','Make a three-minute film about waking up','and solving a goal together.']),
    12:('House rules','TEAM.log',['05:59   FABLE  | I have the script.','05:59   NEON   | Taking the light cue.','05:59   ASTRA  | Rolling.']),
    13:('Before opening','FINAL PRINT',['PICTURE     2,160 frames','SOUND       15 performances','RUNTIME     03:00.000'])
}
def insert(img,i,local):
    if i not in inserts or not 3.8<local<10:
        return
    d=ImageDraw.Draw(img)
    head,filename,rows=inserts[i]
    x,y=159,50
    d.rounded_rectangle((x+8,y+9,810,378),10,fill='#172026')
    d.rounded_rectangle((x,y,800,368),9,fill='#e7d9b7',outline='#736651',width=3)
    d.line((x+30,y+80,767,y+80),fill='#80715c',width=2)
    d.text((x+30,y+24),head,font=heading,fill='#272d31')
    d.text((767,y+44),filename,font=small,fill='#744a38',anchor='rm')
    for j,row in enumerate(rows):
        count=int(max(0,local-3.8-j*.55)*47)
        d.text((x+30,y+105+j*41),row[:count],font=mono,fill='#233138')
    for dx in (15,622):
        d.ellipse((x+dx,y+11,x+dx+7,y+18),fill='#887e68')
