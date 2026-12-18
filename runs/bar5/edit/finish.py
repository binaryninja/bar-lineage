"""Encode the 24 fps final cut with a transparent title layer and selectable captions."""
import argparse
from pathlib import Path
import subprocess

parser = argparse.ArgumentParser()
for field in ("picture", "sound", "captions", "titles", "output"):
    parser.add_argument(field, type=Path)
parser.add_argument("--title", required=True)
parser.add_argument("--exterior", type=Path)
args = parser.parse_args()
command = [
    "ffmpeg", "-hide_banner", "-loglevel", "warning", "-nostdin", "-y",
    "-i", str(args.picture), "-i", str(args.sound), "-i", str(args.captions),
    "-i", str(args.titles),
    ]
picture = "[0:v]fps=24,scale=1920:1080:flags=lanczos,setsar=1,format=yuv420p[base];"
if args.exterior:
    command += ["-i", str(args.exterior)]
    picture += "[4:v]trim=end_frame=90,scale=1920:1080,setsar=1[first];[base][first]overlay=eof_action=pass:repeatlast=0[v];"
else:
    picture += "[base]null[v];"
picture += "[v][3:v]overlay=eof_action=pass:repeatlast=0:format=yuv420,format=yuv420p[out]"
command += [
    "-filter_complex_threads", "4", "-filter_complex", picture,
    "-map", "[out]", "-map", "1:a:0", "-map", "2:s:0",
    "-c:v", "libx264", "-preset", "fast", "-crf", "17", "-threads", "8",
    "-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-c:s", "mov_text",
    "-metadata:s:s:0", "language=eng", "-disposition:s:0", "0",
    "-metadata", "title=" + args.title, "-metadata", "artist=Neon, Fable and Astra",
    "-t", "180", "-movflags", "+faststart", str(args.output),
]
subprocess.run(command, check=True)
