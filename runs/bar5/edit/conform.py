"""Conform completed frame ranges from the Blender manifest to final-quality video clips."""
from pathlib import Path
import json,subprocess,sys,time
from PIL import Image
root=Path(__file__).resolve().parents[1]
manifest=json.loads((root/'shots/manifest.json').read_text())
dest=root/'edit/conform'
dest.mkdir(exist_ok=True)
def frame(n): return root/'shots/frames_jpg'/f'f_{n:04}.jpg'
def render(shot):
    start,count=shot['frame_start'],shot['frames']
    out=dest/(shot['shot']+'.mp4')
    if out.exists(): return
    if not all(frame(n).is_file() for n in range(start,start+count)): return
    try:
        with Image.open(frame(start+count-1)) as image: image.verify()
    except (OSError,SyntaxError): return
    cmd=['ffmpeg','-v','error','-nostdin','-y','-threads','3','-framerate','24','-start_number',str(start),'-i',str(root/'shots/frames_jpg/f_%04d.jpg')]
    if start==1:
        cmd+=['-i',str(root/'edit/exterior.mp4'),'-filter_complex_threads','3','-filter_complex','[1:v]trim=end_frame=87,scale=1920:1080,setsar=1[street];[0:v][street]overlay=eof_action=pass:repeatlast=0[v]','-map','[v]']
    if shot['shot']=='S02':
        cmd+=['-ss',str((start-1)/24),'-i',str(root/'edit/title.mov'),'-filter_complex_threads','3','-filter_complex','[0:v][1:v]overlay=eof_action=pass:repeatlast=0[v]','-map','[v]']
    if "-map" in cmd:
        idx=cmd.index("-filter_complex")+1
        cmd[idx]=cmd[idx][:-3]+",scale=out_color_matrix=bt709:out_range=tv[v]"
    else:
        filters='scale=out_color_matrix=bt709:out_range=tv'
        if shot['shot']=='S42':
            filters+=f',fade=t=out:s={count-15}:n=12'
        cmd+=['-vf',filters]
    tmp=out.with_suffix('.partial.mp4')
    cmd+=['-frames:v',str(count),'-an','-c:v','libx264','-crf','17','-preset','fast','-threads','5','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',str(tmp)]
    subprocess.run(cmd,check=True);tmp.replace(out)
    print('Encoded',shot['shot'],count,flush=True)
for shot in manifest['shots']: render(shot)
if "--mux" in sys.argv and all((dest/(s['shot']+'.mp4')).exists() for s in manifest['shots']):
    listing=dest/'shots.txt'
    listing.write_text(''.join("file '"+s['shot']+".mp4'\n" for s in manifest['shots']))
    final=root/'delivery/Three Agents Walk Into a Bar.mp4'
    subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',str(listing),'-i',str(root/'audio/mix_180s.wav'),'-i',str(final.with_suffix('.srt')),'-map','0:v','-map','1:a','-map','2:s','-c:v','copy','-c:a','aac','-b:a','256k','-ar','48000','-c:s','mov_text','-metadata:s:s:0','language=eng','-disposition:s:0','0','-metadata','title=Three Agents Walk Into a Bar','-metadata','artist=Neon, Fable and Astra','-movflags','+faststart','-t','180',str(final)],check=True)
