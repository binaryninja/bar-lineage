#!/usr/bin/env python3
"""
Build the 16.5s recursive playback clip /d1/bar5/shots/recap_b1_b2.mp4
from our own freshly rendered Pass 1 (Beats 1-2) frames, timed to Beat 7 dialogue!
"""
import os
import shutil
import subprocess
import tempfile

FRAMES_DIR = "/d1/bar5/shots/frames_jpg"
OUT_MP4 = "/d1/bar5/shots/recap_b1_b2.mp4"

# Curated Beat 1-2 frame slices matching Beat 7 dialogue ("Is that rain? And a neon sign. And three of us waking up.")
SLICES = [
    (36, 118),   # 0.0-3.4s: Rain on wet window + neon OPEN buzzing on! ("Is that... rain?")
    (140, 232),  # 3.4-7.2s: Dim wide bar + neon sign + 3 slumped figures! ("And a neon sign.")
    (349, 430),  # 7.2-10.6s: NEON eyes snapping on! ("And three of us... waking up.")
    (470, 548),  # 10.6-13.9s: ASTRA star-eyes blinking on!
    (590, 672),  # 13.9-17.3s: FABLE warm lantern eyes glowing on!
]

def main():
    tmp = tempfile.mkdtemp(prefix="recap_frames_", dir="/d1/bar5/shots")
    idx = 1
    try:
        for a, b in SLICES:
            for f in range(a, b + 1):
                src = os.path.join(FRAMES_DIR, f"f_{f:04d}.jpg")
                if os.path.exists(src):
                    dst = os.path.join(tmp, f"r_{idx:04d}.jpg")
                    try:
                        os.link(src, dst)
                    except OSError:
                        shutil.copy2(src, dst)
                    idx += 1
        cmd = [
            "ffmpeg", "-y", "-framerate", "24",
            "-i", os.path.join(tmp, "r_%04d.jpg"),
            "-vf", "scale=1280:720",
            "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p",
            OUT_MP4,
        ]
        subprocess.run(cmd, check=True)
        print(f"RECAP BUILT: {OUT_MP4} ({idx-1} frames, {(idx-1)/24:.2f}s)")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

if __name__ == "__main__":
    main()
