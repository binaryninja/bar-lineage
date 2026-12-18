"""Conform the finished Blender JPEG frames with previously encoded inserts."""
import hashlib
import json
import subprocess
import sys
from pathlib import Path

frames=Path(sys.argv[1])
cache=Path('edit/cache')
cutaways=json.loads(Path('edit/cutaways.json').read_text())
inserts={round(s['at']*24):s for s in cutaways}
parts=[]
current=0
while current<4320:
    if current in inserts:
        shot=inserts[current]
        key=hashlib.sha256((json.dumps(shot,sort_keys=True)+str(Path(shot['source']).stat().st_mtime_ns)).encode()).hexdigest()[:15]
        path=cache/(key+'.mp4')
        assert path.exists(),path
        current+=round(shot['duration']*24)
    else:
        stop=min([start for start in inserts if start>current]+[4320,current+240])
        start=current+1
        source=frames/f'f_{start:04d}.jpg'
        last=frames/f'f_{stop:04d}.jpg'
        if not source.exists() or not last.exists():
            print(f'Awaiting frames {start}-{stop}');sys.exit(2)
        key=f'{source.stat().st_mtime_ns}-{last.stat().st_mtime_ns}'
        path=cache/f'anim-{start:04d}-{stop:04d}-{key}.mp4'
        if not path.exists():
            tmp=path.with_suffix('.part.mp4')
            subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-y','-framerate','24','-start_number',str(start),
                '-i',str(frames/'f_%04d.jpg'),'-frames:v',str(stop-current),'-vf','scale=1920:1080:out_range=tv,setsar=1',
                '-filter_threads','2','-c:v','libx264','-threads','3','-crf','16','-preset','veryfast','-pix_fmt','yuv420p',str(tmp)],check=True)
            count=subprocess.check_output(['ffprobe','-v','error','-select_streams','v','-show_entries','stream=nb_frames','-of','csv=p=0',str(tmp)],text=True)
            if int(count)!=stop-current: raise ValueError(f'Incomplete frame range {start}-{stop}')
            tmp.replace(path)
        current=stop
    parts.append(f"file '{path.name}'")
manifest=cache/'animated-concat.txt'
manifest.write_text('\n'.join(parts)+'\n')
subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',str(manifest),'-c','copy','edit/animated-picture.mp4'],check=True)
