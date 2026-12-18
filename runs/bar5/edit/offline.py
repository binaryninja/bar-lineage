"""Assemble a timed offline edit from Neon’s camera tests, for review before rendered footage."""
from pathlib import Path
import subprocess
from concurrent.futures import ThreadPoolExecutor
from PIL import Image,ImageOps
root=Path(__file__).resolve().parents[1]
folder=root/'edit/offline'
folder.mkdir(exist_ok=True)
shots=root/'shots/stills'
def src(name):
    if name in ('ext','stage','voice','edit'):
        return root/'edit'/({'ext':'exterior','stage':'stage','voice':'voicebank','edit':'timeline'}[name]+'.mp4')
    if name in ('goal','readme'):
        card=Image.open(root/'edit'/(name+'_napkin.jpg')).convert('RGB');card.thumbnail((528,528))
        bg=ImageOps.fit(Image.open(shots/'lookdev_CAM_NAPKIN.png').convert('RGB'),(960,540));bg.paste(card,((960-card.width)//2,6));dest=folder/(name+'.jpg');bg.save(dest);return dest
    found=sorted(shots.glob('lookdev*_CAM_'+name+'.png'),key=lambda p:p.stat().st_mtime)
    return found[-1]
cuts=[(0,'ext'),(3.8,'WIDE'),(11.5,'BARTENDER_CU'),(14.5,'THREE_FRONT'),(16.1,'NEON_CU'),(20.6,'ASTRA_CU'),(26.4,'THREE_FRONT'),(30.2,'BARTENDER_CU'),(35.8,'NEON_CU'),(39.6,'BARTENDER_CU'),(41.5,'JUKEBOX'),(45.9,'goal'),(52.8,'ASTRA_CU'),(55.4,'THREE_FRONT'),(61.5,'readme'),(68.4,'NEON_CU'),(72.1,'readme'),(75.9,'ASTRA_CU'),(78.3,'NEON_CU'),(82.8,'ASTRA_CU'),(84.5,'WIDE'),(86.5,'NEON_CU'),(90.2,'stage'),(92.6,'JUKEBOX'),(95.5,'voice'),(98.15,'ASTRA_CU'),(101.7,'edit'),(106.5,'BARTENDER_CU'),(109.5,'stage'),(113,'NEON_CU'),(116,'ext'),(119,'stage'),(123,'voice'),(128.6,'BARTENDER_CU'),(131,'edit'),(135.8,'ASTRA_CU'),(139.55,'NEON_CU'),(140.9,'THREE_FRONT'),(143.1,'stage'),(147.5,'EDITDESK'),(151.5,'ASTRA_CU'),(153.4,'ext'),(157.6,'WIDE'),(160,'THREE_FRONT'),(164.1,'ASTRA_CU'),(167.3,'NEON_CU'),(169.5,'BARTENDER_CU'),(174.9,'THREE_FRONT'),(176.85,'WIDE')]
frames=[round(t*24) for t,_ in cuts]+[4320]
sources=[src(name) for _,name in cuts]
def encode(idx):
    source=sources[idx]
    count=frames[idx+1]-frames[idx]
    cmd=['ffmpeg','-y','-hide_banner','-loglevel','error','-filter_threads','1']
    if source.suffix=='.mp4':
        cmd+=['-stream_loop','-1','-i',str(source)]
        vf='scale=960:540,fps=24'
    else:
        cmd+=['-i',str(source)]
        vf=f"scale=1440:810,zoompan=z='1+0.06*on/{count}':x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2':d={count}:s=960x540:fps=24"
    cmd+=['-vf',vf+',setsar=1','-frames:v',str(count),'-an','-c:v','libx264','-threads','2','-preset','veryfast','-crf','18','-pix_fmt','yuv420p',str(folder/f'{idx:02d}.mp4')]
    subprocess.run(cmd,check=True)
with ThreadPoolExecutor(4) as pool: list(pool.map(encode,range(len(cuts))))
lst=folder/'cuts.txt'
lst.write_text(''.join(f"file '{i:02d}.mp4'\n" for i in range(len(cuts))))
subprocess.run(['ffmpeg','-y','-loglevel','error','-f','concat','-safe','0','-i',str(lst),'-c','copy',str(folder/'picture.mp4')],check=True)
