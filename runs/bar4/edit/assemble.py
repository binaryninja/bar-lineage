"""Build a frame-accurate EDL from camera coverage and editorial inserts.

Camera coverage is a list of source, at, duration and optional source in-point.
Coverage and cutaways share the same absolute, 24 fps film timeline.
"""
import json
import sys
from pathlib import Path

def frame(seconds): return round(float(seconds)*24)
coverage=json.loads(Path(sys.argv[1]).read_text())
cutaways=json.loads(Path('edit/cutaways.json').read_text())
layers=coverage+cutaways
ends={0,4320}
for shot in layers:
    start=frame(shot['at']); stop=start+frame(shot['duration'])
    if 0 <= start <= 4320: ends.add(start)
    if 0 <= stop <= 4320: ends.add(stop)
edges=sorted(ends)
edits=[]
for a,b in zip(edges,edges[1:]):
    shot=next((s for s in reversed(layers) if frame(s['at'])<=a and frame(s['at'])+frame(s['duration'])>=b),None)
    if not shot: raise ValueError(f'Missing picture from {a/24} to {b/24}')
    if edits and edits[-1][0] is shot: edits[-1][2]=b
    else: edits.append([shot,a,b])
result=[]
for s,a,b in edits:
    if a==frame(s['at']) and b-a==frame(s['duration']):
        result.append(s.copy())
        continue
    item=dict(s, at=a/24,duration=(b-a)/24)
    if Path(s['source']).suffix.lower() not in {'.png','.jpg','.jpeg','.webp'}:
        item['in']=(frame(s.get('in',0))+a-frame(s['at']))/24
    result.append(item)
Path('edit/cut.json').write_text(json.dumps(result,indent=2))
print('Timeline:',len(result),'shots')
