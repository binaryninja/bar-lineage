#!/bin/bash
set -eu
ffmpeg -v error -y -i .film/picture.mp4 -i .film/mix.wav -i .film/foley.wav -i .film/wakeup.wav -filter_complex '[2:a]volume=0.48,adelay=60000[f];[3:a]volume=0.66[w];[1:a][f][w]amix=inputs=3:normalize=0,alimiter=limit=0.95:latency=1[a]' -map 0:v -map '[a]' -c:v copy -c:a aac -b:a 128k -metadata title='Last Call' -metadata artist='Neon, Fable and Astra' -movflags +faststart .film/final.mp4
ffmpeg -v error -xerror -i .film/final.mp4 -f null -
ffprobe -v error -show_entries stream=codec_name,duration,width,height:format=duration,size -of json .film/final.mp4
mv .film/final.mp4 'Last Call.mp4'
