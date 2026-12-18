"""Render a cut list of still and moving shots to a frame-accurate silent master."""
import hashlib
import json
import subprocess
import sys
from pathlib import Path

WIDTH, HEIGHT, FPS = 1920, 1080, 24
directory = Path('edit/cache')
directory.mkdir(exist_ok=True)
shots = json.loads(Path(sys.argv[1]).read_text())
total_frames = sum(round(shot['duration'] * FPS) for shot in shots)
parts = []
for index, shot in enumerate(shots):
    source = Path(shot['source'])
    frames = round(shot['duration'] * FPS)
    key = hashlib.sha256((json.dumps(shot,sort_keys=True)+str(source.stat().st_mtime_ns)).encode()).hexdigest()[:15]
    target = directory / f'{key}.mp4'
    if target.exists():
        parts.append(f"file '{target.name}'")
        continue
    aspect = f'scale={WIDTH}:{HEIGHT}:force_original_aspect_ratio=increase,crop={WIDTH}:{HEIGHT},setsar=1'
    flags = []
    if source.suffix.lower() in {'.jpg', '.png', '.jpeg', '.webp'}:
        # Continuous subpixel camera movement through a larger intermediate image.
        zoom = shot.get('zoom', .06)
        z = f'1.01+{zoom}*on/{frames}' if zoom >= 0 else f'1.01+{-zoom}*(1-on/{frames})'
        filters = (f'{aspect},scale=3840:2160,zoompan=z=\'{z}\':'
                   f'x=\'(iw-iw/zoom)*{shot.get("x", .5)}\':'
                   f'y=\'(ih-ih/zoom)*{shot.get("y", .5)}\':d={frames}:s={WIDTH}x{HEIGHT}:fps={FPS}')
    else:
        flags = ['-ss', str(shot.get('in', 0))]
        filters = f'fps={FPS},{aspect},tpad=stop_mode=clone:stop_duration={shot["duration"]}'
    if shot.get('filter'):
        filters += ',' + shot['filter']
    subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-y','-filter_threads','2',*flags,
                    '-i',str(source),'-vf',filters,'-frames:v',str(frames),'-an','-c:v','libx264',
                    '-threads','3','-preset','veryfast','-crf','16','-pix_fmt','yuv420p',str(target.with_suffix('.work.mp4'))],check=True)
    target.with_suffix('.work.mp4').replace(target)
    parts.append(f"file '{target.name}'")
if total_frames != 180 * FPS:
    print(f'Cached {total_frames} frames for assembly')
    sys.exit(0)
manifest = directory / 'concat.txt'
manifest.write_text('\n'.join(parts))
subprocess.run(['ffmpeg','-loglevel','error','-y','-f','concat','-safe','0','-i',str(manifest),'-c','copy','edit/picture.mp4'],check=True)
