"""Assemble the approved picture, stereo soundtrack, and timed captions."""
import argparse
import json
import subprocess
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DELIVERY = ROOT / "delivery" / "Make a Wish.mp4"


def probe(path):
    command = ["ffprobe", "-v", "error", "-show_streams", "-show_format",
               "-of", "json", str(path)]
    return json.loads(subprocess.check_output(command))


def require_picture(stream):
    if (stream["width"], stream["height"]) != (1920, 1080):
        raise ValueError("Expected a 1920 × 1080 picture master")
    if Fraction(stream["avg_frame_rate"]) != 24 or int(stream["nb_frames"]) != 4320:
        raise ValueError("Expected 4,320 picture frames at 24 fps")


def finish(picture, mix, captions):
    streams = probe(picture)["streams"]
    video = next(s for s in streams if s["codec_type"] == "video")
    require_picture(video)
    audio = next(s for s in probe(mix)["streams"] if s["codec_type"] == "audio")
    if audio["channels"] != 2 or abs(float(audio["duration"]) - 180) > 0.002:
        raise ValueError("Expected a 180-second stereo mix")
    temporary = ROOT / "edit" / "conform.mp4"
    copy_picture = video["codec_name"] == "h264" and video["pix_fmt"] == "yuv420p"
    picture_options = ["-c:v", "copy"] if copy_picture else [
        "-c:v", "libx264", "-preset", "fast", "-crf", "16", "-pix_fmt", "yuv420p"]
    subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y",
                    "-i", str(picture), "-i", str(mix), "-i", str(captions),
                    "-map", "0:v:0", "-map", "1:a:0", "-map", "2:s:0",
                    *picture_options, "-c:a", "aac", "-b:a", "320k",
                    "-ar", "48000", "-c:s", "mov_text",
                    "-metadata:s:s:0", "language=eng", "-disposition:s:0", "0",
                    "-metadata:s:a:0", "language=eng", "-metadata", "title=Make a Wish",
                    "-movflags", "+faststart", str(temporary)], check=True)
    result = probe(temporary)
    require_picture(result["streams"][0])
    if abs(float(result["format"]["duration"]) - 180) > 0.002:
        raise ValueError("Container duration differs from picture")
    subprocess.run(["ffmpeg", "-loglevel", "error", "-xerror", "-i", str(temporary),
                    "-map", "0:v", "-map", "0:a", "-f", "null", "-"], check=True)
    temporary.replace(DELIVERY)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("picture", "mix", "captions"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    finish(args.picture, args.mix, args.captions)
