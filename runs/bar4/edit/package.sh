#!/bin/bash
set -eu
cd /d1/bar4
while true; do
    if python edit/conform.py renders/frames; then
        break
    else
        rc=$?
        if [ "$rc" -ne 2 ]; then exit "$rc"; fi
    fi
    sleep 20
done
python edit/finish.py edit/animated-picture.mp4 audio/mix_v3.wav edit/English.srt 'Walk Into a Bar' final/Walk-Into-a-Bar.mp4
python edit/verify.py final/Walk-Into-a-Bar.mp4
