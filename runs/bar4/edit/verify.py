"""Verify mux integrity and make a timecoded sheet for editorial inspection."""
import json, subprocess, sys
from pathlib import Path
import cv2
from PIL import Image,ImageDraw,ImageFont

movie=sys.argv[1]
info=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',movie]))
v,a,s=info['streams']
assert (v['codec_name'],v['width'],v['height'],int(v['nb_frames']))==('h264',1920,1080,4320)
assert v['avg_frame_rate']=='24/1' and float(v['duration'])==180
assert a['channels']==2 and a['sample_rate']=='48000' and abs(float(a['duration'])-180)<.001
assert s['codec_name']=='mov_text' and s['tags']['language']=='eng'
assert abs(float(info['format']['duration'])-180)<.001
subprocess.run(['ffmpeg','-nostdin','-v','error','-xerror','-i',movie,'-map','0:v','-map','0:a','-f','null','-'],check=True)
cap=cv2.VideoCapture(movie)
times=[2,8,14,21,27,33,35.5,39,44,49.5,53,59,65,72,78,84,88,94,102,107,112,115,120,124.5,126.5,128,131,133,136,140,143,147,149,152,156,161,165,170,175,178]
sheet=Image.new('RGB',(5*320,8*206),(27,29,28));draw=ImageDraw.Draw(sheet)
for i,t in enumerate(times):
    cap.set(cv2.CAP_PROP_POS_MSEC,t*1000)
    ok,img=cap.read();assert ok, t
    tile=Image.fromarray(cv2.cvtColor(cv2.resize(img,(320,180)),cv2.COLOR_BGR2RGB))
    x=i%5*320;y=i//5*206
    sheet.paste(tile,(x,y));draw.text((x+6,y+183),f'{int(t//60):02}:{t%60:04.1f}',fill='white')
cap.release()
sheet.save('edit/'+Path(movie).stem+'-sheet.jpg',quality=88)
print('Full decode passed. 4320 frames at 24 fps, 180.000s, stereo 48 kHz and English subtitles.')
