"""Check technical delivery and generate a contact sheet for visual review."""
import json
from pathlib import Path
import subprocess
import sys

path = Path(sys.argv[1])
def run(*cmd):
    return subprocess.run(cmd, check=True, capture_output=True, text=True)
details = json.loads(run("ffprobe", "-v", "error", "-show_streams", "-show_format",
                         "-of", "json", path).stdout)
video, audio, *_ = details["streams"]
assert (video["width"], video["height"], video["r_frame_rate"]) == (1280, 720, "24/1")
assert video["codec_name"] == "h264" and int(video["nb_frames"]) == 4320
assert audio["codec_name"] == "aac" and audio["channels"] == 2
for stream in [video, audio]:
    assert abs(float(stream["duration"]) - 180) < 0.05, stream["duration"]
run("ffmpeg", "-hide_banner", "-loglevel", "error", "-xerror", "-i", path, "-map", "0:v",
    "-map", "0:a", "-f", "null", "-")
meter = run("ffmpeg", "-nostats", "-i", path, "-vn", "-af",
            "loudnorm=print_format=json", "-f", "null", "-").stderr
print(meter[meter.rfind("{"):].strip())
run("ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", path,
    "-vf", "fps=1/7.5,scale=256:144,tile=4x6", "-frames:v", "1",
    path.parent / "contact-sheet.jpg")
print("Verified duration, stream formats, frame count and full audio/video decode.")
