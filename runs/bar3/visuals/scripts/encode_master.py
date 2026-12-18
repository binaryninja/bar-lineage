#!/usr/bin/env python3
"""Verify all 4320 rendered frames and encode bar_master_180s.mp4 (1280x720, 24fps, H.264)."""
import json
import os
import subprocess
import sys

FRAMES_DIR = "/d1/bar3/visuals/renders/frames"
OUT_MP4 = "/d1/bar3/visuals/renders/bar_master_180s.mp4"


def main():
    missing = []
    for i in range(4320):
        p = os.path.join(FRAMES_DIR, f"frame_{i:04d}.jpg")
        if not os.path.exists(p) or os.path.getsize(p) < 1000:
            missing.append(i)
    if missing:
        print(f"ERROR: {len(missing)} missing/empty frames! First 20: {missing[:20]}", file=sys.stderr)
        sys.exit(1)
    print("Verified all 4320 frames present and non-empty.")

    cmd = [
        "ffmpeg",
        "-y",
        "-framerate", "24",
        "-start_number", "0",
        "-i", os.path.join(FRAMES_DIR, "frame_%04d.jpg"),
        "-frames:v", "4320",
        "-c:v", "libx264",
        "-preset", "medium",
        "-crf", "17",
        "-pix_fmt", "yuv420p",
        "-r", "24",
        "-an",
        "-movflags", "+faststart",
        OUT_MP4,
    ]
    subprocess.run(cmd, check=True)

    probe = subprocess.check_output([
        "ffprobe", "-v", "error",
        "-select_streams", "v:0",
        "-count_frames",
        "-show_entries", "stream=codec_name,width,height,r_frame_rate,nb_read_frames,duration",
        "-of", "json",
        OUT_MP4,
    ]).decode()
    print("FFPROBE:", probe)


if __name__ == "__main__":
    main()
