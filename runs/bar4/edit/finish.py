"""Normalize the supplied stereo mix and package picture, audio and selectable captions."""
import argparse
import json
import re
import subprocess
from pathlib import Path

def ffmpeg(*args, capture=False):
    return subprocess.run(['ffmpeg','-nostdin','-hide_banner','-y',*map(str,args)],check=True,
                          stderr=subprocess.PIPE if capture else None,text=True)

parser = argparse.ArgumentParser()
for key in ('picture','mix','subtitles','title','output'):
    parser.add_argument(key)
args = parser.parse_args()
base = 'apad,atrim=duration=180,loudnorm=I=-16:LRA=11:TP=-1.5'
result = ffmpeg('-i',args.mix,'-af',base+':print_format=json','-f','null','-',capture=True)
values = json.loads(re.findall(r'\{[^{}]*"input_i"[^{}]*\}', result.stderr)[-1])
options = ':'.join(f'{key}={values[src]}' for key, src in [
    ('measured_I','input_i'), ('measured_TP','input_tp'), ('measured_LRA','input_lra'),
    ('measured_thresh','input_thresh'), ('offset','target_offset')])
Path(args.output).parent.mkdir(exist_ok=True)
ffmpeg('-loglevel','error','-i',args.picture,'-i',args.mix,'-i',args.subtitles,
       '-map','0:v:0','-map','1:a:0','-map','2:s:0','-c:v','copy',
       '-af',base+':'+options+':linear=true','-ar','48000','-ac','2','-c:a','aac','-b:a','256k',
       '-c:s','mov_text','-metadata:s:s:0','language=eng','-metadata:s:s:0','handler_name=English',
       '-disposition:s:0','0','-metadata','title='+args.title,'-movflags','+faststart',
       '-t','180',args.output)
