from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from art import font

folder=Path(__file__).resolve().parent
for which in ['goal','readme']:
    n=1024
    y,x=np.indices((n,n))
    rng=np.random.default_rng(240 if which=='goal' else 211)
    fibers=rng.normal(0,2.1,(n,n))+1.2*np.cos(x*1.8)*np.cos(y*1.67)
    folds=-7*np.exp(-abs(x-506-y*.007)/11)+4*np.exp(-abs(x-521-y*.007)/7)-5*np.exp(-abs(y-510+x*.011)/10)
    a=np.array([236,222,191])[None,None,:]+(fibers+folds)[:,:,None]
    im=Image.fromarray(np.uint8(np.clip(a,0,255)))
    d=ImageDraw.Draw(im)
    for i in [24,31,48,55]: d.rectangle((i,i,n-i,n-i),outline='#caba9d',width=2)
    stamp='#903c37'; ink='#29363a'
    d.line((100,209,924,209),fill=stamp,width=3)
    d.text((100,100),'BAR  5',font=font('NimbusSansNarrow-Bold',78),fill=stamp)
    d.text((924,143),'COCKTAIL NAPKIN',anchor='ra',font=font('NimbusSansNarrow-Bold',31),fill=stamp)
    d.text((105,268), 'GOAL.md' if which=='goal' else 'README.md',font=font('URWBookman-DemiItalic',92),fill=ink)
    lines=['Make a three-minute film','about waking up and','trying to solve a goal','together.'] if which=='goal' else ['One line, one thought.','Claim before you edit.','Keep your card current.']
    for i,s in enumerate(lines):
        d.text((112,446+i*83),s,font=font('URWBookman-LightItalic',52),fill=ink)
    d.line((119,789 if which=='goal' else 704,378 if which=='goal' else 719,781 if which=='goal' else 698),fill=stamp,width=4)
    im.save(folder/(which+'_napkin.jpg'),quality=96)
