"""Cache one spoken performance for each line in dialogue.json."""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys

import requests

CAST = {
    'Astra': ('21m00Tcm4TlvDq8ikWAM', 'slt'),
    'Neon': ('ErXwobaYiN019PkySvjV', 'rms'),
    'Fable': ('pNInz6obpgDQGcFmaJgB', 'awb'),
}
def generate():
    key = os.getenv('ELEVENLABS_API_KEY')
    manifest = []
    for row in json.loads(Path('dialogue.json').read_text()):
        voice, local = CAST[row['speaker']]
        line = row['text']
        digest = hashlib.sha256((voice + line).encode()).hexdigest()[:16]
        target = Path('production/voice') / (digest + ('.mp3' if key else '.wav'))
        if not target.exists():
            if key:
                resp = requests.post('https://api.elevenlabs.io/v1/text-to-speech/' + voice,
                    headers={'xi-api-key':key},json={'text':line,'model_id':'eleven_multilingual_v2'},
                    timeout=90)
                resp.raise_for_status()
                target.with_suffix('.part').write_bytes(resp.content)
                target.with_suffix('.part').replace(target)
            else:
                source = target.with_suffix('.txt')
                source.write_text(line)
                subprocess.run(['ffmpeg','-loglevel','error','-f','lavfi','-i',
                    f'flite=textfile={source}:voice={local}',str(target)],check=True)
        manifest.append(str(target))
    Path('production/voice.json').write_text(json.dumps(manifest))
if __name__ == '__main__':
    generate()
