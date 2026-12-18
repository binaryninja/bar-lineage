"""Check the delivery container, media clocks, subtitle coverage and decode integrity."""
import json
from pathlib import Path
import re
import subprocess
import sys

movie=Path(sys.argv[1])
def run(cmd):
    return subprocess.run(cmd,check=True,text=True,capture_output=True)

info=json.loads(run(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(movie)]).stdout)
streams={s['codec_type']:s for s in info['streams']}
v=streams['video']
assert (v['width'],v['height'],v['r_frame_rate'],int(v['nb_frames']))==(1920,1080,'24/1',4320),v
a=streams['audio']
assert int(a['sample_rate'])==48000 and a['channels']==2,a
assert abs(float(a['duration'])-180)<.05,a
assert streams['subtitle']['tags']['language']=='eng',streams['subtitle']
caps=run(['ffmpeg','-v','error','-i',str(movie),'-map','0:s:0','-f','srt','-']).stdout
assert len(re.findall('-->',caps))>=20,'incomplete captions'
scan=run(['ffmpeg','-nostdin','-hide_banner','-threads','4','-xerror','-i',str(movie),'-vf','scale=320:180,blackdetect=d=2:pix_th=0.035','-af','ebur128=peak=true:framelog=verbose','-f','null','-']).stderr
print(scan[scan.rfind('Summary:'):])
print('\n'.join(line for line in scan.splitlines() if 'black_start:' in line))
print('Verified 4320 picture frames, 48 kHz stereo and',caps.count('-->'),'caption cues.')
