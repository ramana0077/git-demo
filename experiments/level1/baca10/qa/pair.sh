#!/bin/bash
# pair.sh TAKE: first version (clips_h3_v1/TAKE_turbo_a.mp4) | redo (clips_h3/TAKE_turbo.mp4) side by side -> qa/TAKE_first_vs_redo.mp4
cd "$(dirname "$0")/.." && t=$1; F=/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf
ffmpeg -v error -y -i clips_h3_v1/${t}_turbo_a.mp4 -i clips_h3/${t}_turbo.mp4 -filter_complex \
 "[0:v]drawtext=fontfile=$F:text='FIRST':x=20:y=20:fontsize=40:fontcolor=white:borderw=4[a];[1:v]drawtext=fontfile=$F:text='REDO':x=20:y=20:fontsize=40:fontcolor=white:borderw=4[b];[a][b]hstack=shortest=0" \
 -an -c:v libx264 -crf 22 -pix_fmt yuv420p qa/${t}_first_vs_redo.mp4
