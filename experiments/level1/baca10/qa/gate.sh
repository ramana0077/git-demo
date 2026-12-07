#!/bin/bash
# gate.sh TAKE: compare.py camera gate (redo if median camera speed < 3 px/frame or a still moment > 2.5 s) + 2 fps strip
cd "$(dirname "$0")/.." && t=$1
uv run -q --with opencv-python-headless --with numpy python ../../../docs/camera_study/motion.py clips_h3/${t}_turbo.mp4 qa/motion/$t.json
uv run -q --with numpy python ../../../docs/camera_study/compare.py $t=qa/motion/$t.json | awk -v t=$t '/median_cam/{m=$2}/longest_still/{s=$2}/moving_pct/{p=$2}END{print t, "moving", p"%", "median", m, "still", s, ((m>=3&&s<=2.5)?"PASS":"REDO")}'
ffmpeg -v error -y -i clips_h3/${t}_turbo.mp4 -vf "fps=2,scale=180:-1,tile=13x2" -frames:v 1 qa/${t}_strip.jpg
