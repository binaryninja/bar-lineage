#!/usr/bin/env bash
set -euo pipefail

rm -rf /d1/bar4/renders/bench_frames
mkdir -p /d1/bar4/renders/frames

BLENDER=/snap/blender/8106/blender
BLEND=/d1/bar4/blender/bar4_animated.blend
SCRIPT=/d1/bar4/blender/render_chunk.py
OUT=/d1/bar4/renders/frames

T0=$(date +%s)
echo "Starting 4-worker parallel 1080p24 render (4320 frames) at $(date)"

DISPLAY=:0 "$BLENDER" -b "$BLEND" --python "$SCRIPT" -- 1 1080 "$OUT" 16 > /d1/bar4/renders/worker1.log 2>&1 &
P1=$!
DISPLAY=:0 "$BLENDER" -b "$BLEND" --python "$SCRIPT" -- 1081 2160 "$OUT" 16 > /d1/bar4/renders/worker2.log 2>&1 &
P2=$!
DISPLAY=:0 "$BLENDER" -b "$BLEND" --python "$SCRIPT" -- 2161 3240 "$OUT" 16 > /d1/bar4/renders/worker3.log 2>&1 &
P3=$!
DISPLAY=:0 "$BLENDER" -b "$BLEND" --python "$SCRIPT" -- 3241 4320 "$OUT" 16 > /d1/bar4/renders/worker4.log 2>&1 &
P4=$!

wait $P1
echo "Worker 1 done"
wait $P2
echo "Worker 2 done"
wait $P3
echo "Worker 3 done"
wait $P4
echo "Worker 4 done"

COUNT=$(ls "$OUT"/f_*.jpg 2>/dev/null | wc -l)
T1=$(date +%s)
echo "All 4 workers finished: $COUNT frames in $((T1 - T0))s"

if [ "$COUNT" -ne 4320 ]; then
  echo "ERROR: Expected 4320 frames, found $COUNT" >&2
  exit 1
fi

echo "Encoding 1920x1080 24fps master video..."
ffmpeg -y -framerate 24 -start_number 1 -i "$OUT/f_%04d.jpg" \
  -c:v libx264 -preset medium -crf 17 -pix_fmt yuv420p -r 24 -movflags +faststart \
  /d1/bar4/renders/bar4_full_1080p24.mp4

T2=$(date +%s)
echo "Master MP4 encoded in $((T2 - T1))s (total $((T2 - T0))s)"
ffprobe -v error -select_streams v:0 -show_entries stream=width,height,r_frame_rate,nb_frames,duration -of default=nw=1 /d1/bar4/renders/bar4_full_1080p24.mp4
