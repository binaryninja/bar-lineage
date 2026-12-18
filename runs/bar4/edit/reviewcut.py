from PIL import Image
from pathlib import Path
import json
root=Path('edit/reviewplates');root.mkdir(exist_ok=True)
wide=Image.open('renders/check_01_wide.png');W,H=wide.size
for name,cx,cy,scale in [('neon',.255,.56,.51),('astra',.739,.53,.52),('both',.40,.54,.70),('reverse',.64,.54,.70),('rig',.968,.51,.47)]:
    x0=min(1-scale,max(0,cx-scale/2));y0=min(1-scale,max(0,cy-scale/2))
    wide.crop((int(W*x0),int(H*y0),int(W*(x0+scale)),int(H*(y0+scale)))).save(root/(name+'.png'))
sources=dict(wide='renders/check_01_wide.png',fable='renders/check_02_heroes.png',sign='renders/check_03_chalk_open.png',
             rig='renders/check_04_blender_jukebox.png',board='edit/reviewplates/chalkboard.jpg',jukebox='edit/reviewplates/jukebox_plaque.jpg',
             screen='edit/inserts/playback.mp4')
sources.update({p.stem:str(p) for p in root.glob('*.png') if p.stem!='rig'})
points=[(0,'sign'),(12,'neon'),(18.25,'fable'),(25.75,'astra'),(31.75,'both'),(37.75,'wide'),(41,'reverse'),(48.75,'both'),(52.25,'astra'),(55.5,'board'),(63.75,'rig'),(70.75,'astra'),(75.5,'jukebox'),(80.75,'both'),(83.5,'wide'),(86.5,'astra'),(91.75,'neon'),(94.25,'wide'),(99,'fable'),(106.125,'reverse'),(109.5,'rig'),(123.25,'neon'),(125.75,'rig'),(129.75,'neon'),(132,'fable'),(135,'wide'),(138.25,'both'),(144.75,'screen'),(148,'neon'),(150.75,'fable'),(153.75,'astra'),(159.75,'wide'),(163.75,'sign'),(180,None)]
coverage=[]
for i,((a,name),(b,_)) in enumerate(zip(points,points[1:])):
    s={'source':sources[name],'at':a,'duration':b-a,'zoom':.055 if i%2==0 else -.055}
    if a==125.75:s['filter']="rotate=0.17:fillcolor=black,crop=1600:900,scale=1920:1080"
    coverage.append(s)
Path('edit/reviewcoverage.json').write_text(json.dumps(coverage))
