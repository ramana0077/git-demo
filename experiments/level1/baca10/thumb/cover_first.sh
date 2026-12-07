#!/bin/bash
# cover_first.sh <in.mp4> <out.mp4>: show the chosen cover (thumb/poster_1b.png) for the first 0.3 s, laid OVER the film
# (same length, so sound and captions stay in sync). Shorts cover = pick this first frame in the YouTube app.
IN=$1; OUT=$2; C=thumb/poster_1b.png
read W H < <(ffprobe -v error -select_streams v -show_entries stream=width,height -of csv=p=0 "$IN" | tr ',' ' ')
ffmpeg -v error -y -i "$IN" -loop 1 -i $C -filter_complex \
 "[1]scale=$W:-2:flags=lanczos,crop=$W:$H,format=yuv420p[c];[0][c]overlay=0:0:enable='lt(t,0.3)':shortest=1" \
 -c:v libx264 -crf 16 -preset slow -pix_fmt yuv420p -c:a copy -movflags +faststart "$OUT"
