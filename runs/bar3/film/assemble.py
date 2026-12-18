"""Assemble approved shots and the sound mix from paths relative to the project."""
import argparse
import json
from pathlib import Path
import subprocess

parser = argparse.ArgumentParser()
parser.add_argument("timeline", type=Path, help="JSON with shots, audio, optional captions and title")
args = parser.parse_args()
root = Path(__file__).resolve().parents[1]
timeline = json.loads(args.timeline.read_text())
output = root / "film"
cache = output / "edit-cache"
cache.mkdir(exist_ok=True)
fps = 24
frames = 0
clips = []
for index, shot in enumerate(timeline["shots"]):
    source = root / shot["path"]
    count = round(shot["seconds"] * fps)
    start = shot.get("start", 0)
    filters = ["fps=24", "scale=1280:720:force_original_aspect_ratio=decrease",
               "pad=1280:720:(ow-iw)/2:(oh-ih)/2", "setsar=1", "format=yuv420p"]
    filters.extend(shot.get("filters", []))
    clip = cache / f"shot-{index:03d}.mp4"
    command = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-threads", "4",
               "-ss", str(start), "-i", str(source), "-an", "-filter_threads", "4",
               "-vf", ",".join(filters), "-frames:v", str(count), "-c:v", "libx264",
               "-threads", "4", "-preset", "veryfast", "-crf", "17", str(clip)]
    subprocess.run(command, check=True)
    actual = subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0",
              "-show_entries", "stream=nb_frames", "-of", "csv=p=0", str(clip)], text=True)
    if int(actual.strip()) != count:
        raise ValueError(f"{source} supplied {actual.strip()} frames, expected {count}")
    clips.append(f"file '{clip.name}'")
    frames += count
if frames != 180 * fps:
    raise ValueError(f"Timeline runs {frames / fps:.3f} seconds")
playlist = cache / "concat.txt"
playlist.write_text("\n".join(clips) + "\n")
command = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-f", "concat",
           "-safe", "0", "-i", str(playlist), "-i", str(root / timeline["audio"])]
if "captions" in timeline:
    command += ["-i", str(root / timeline["captions"]), "-map", "0:v", "-map", "1:a",
                "-map", "2:s", "-c:s", "mov_text", "-metadata:s:s:0", "language=eng"]
else:
    command += ["-map", "0:v", "-map", "1:a"]
command += ["-metadata", "title=" + timeline["title"], "-c:v", "copy", "-c:a", "aac",
            "-b:a", "192k", "-t", "180", "-movflags", "+faststart", str(output / "feature.mp4")]
subprocess.run(command, check=True)
