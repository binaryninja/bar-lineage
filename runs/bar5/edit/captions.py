"""Prepare two-line SDH cues from the final aligned voice takes."""
import json, textwrap, re
from pathlib import Path
root=Path(__file__).resolve().parents[1]
timing=json.loads((root/'audio/timing.json').read_text())
lines=timing['lines']
cues=[]
breaks={
'USER': [('Your','goal'),('that','describes'),('and','trying')],
}
def stamp(t):
    total=round(t*1000)
    m,s=divmod(total,60000)
    return f'00:{m:02}:{s//1000:02},{s%1000:03}'
def wrap_caption(text):
    if len(text)<=42:
        return text
    words=text.split()
    candidates=[]
    for j in range(1,len(words)):
        left,right=' '.join(words[:j]),' '.join(words[j:])
        if max(len(left),len(right))>42:
            continue
        penalty=abs(len(left)-len(right))
        if left.endswith(('.',',','?','!',':')): penalty-=11
        if words[j-1].lower() in ('a','the','to','my','of','and','your','is'): penalty+=15
        candidates.append((penalty,left+'\n'+right))
    if candidates: return min(candidates)[1]
    return '\n'.join(textwrap.wrap(text,42,break_long_words=False))
for i,line in enumerate(lines):
    words=line['words']
    # Keep the script's punctuation and emphasis where there is no alignment split.
    prefix=line['speaker'].title()+': '
    end=min(line['end']+.32,lines[i+1]['start'] if i<len(lines)-1 else 180)
    groups=[0]
    if line['speaker']=='USER':
        for j in range(1,len(words)-1):
            if tuple(w['w'].lower() for w in words[j:j+2]) in [tuple(s.lower() for s in pair) for pair in breaks['USER']]:
                groups.append(j)
    elif len(prefix+line['text'])>82:
        options=[j for j in range(3,len(words)-2) if re.search(r'[.!?,;]$',words[j-1]['w'])]
        if options: groups.append(min(options,key=lambda j:abs(j-len(words)/2)))
    groups.append(len(words))
    for k,(lo,hi) in enumerate(zip(groups,groups[1:])):
        if lo==hi: continue
        body=line['text'] if len(groups)==2 else ' '.join(w['w'] for w in words[lo:hi])
        body=body.replace('--','—').replace('VERY','very').replace('SAY','say').replace('IN it','in it')
        text=(prefix if k==0 else '')+body
        cue_end=end if hi==len(words) else min(words[hi]['start'],words[hi-1]['end']+.42)
        cues.append((words[lo]['start'],cue_end,wrap_caption(text)))
cues.extend([(0.35,2.85,'[Rain patters. A neon sign buzzes on.]'),
             (7.3,9.3,'[A glass squeaks against a cloth.]'),
             (14.62,15.89,'[A rising chime]')])
cues.sort()
out=root/'delivery/Three Agents Walk Into a Bar.srt'
out.write_text('\n\n'.join(f'{n}\n{stamp(a)} --> {stamp(b)}\n{t}' for n,(a,b,t) in enumerate(cues,1))+'\n')
