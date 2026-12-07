#!/bin/bash
# watch.sh: owner's rule (6 Dec 2026): upscale on the GPU only. Every 10 min check whether the RTX-PRO6000 (IN1) is free; when it
# is, upscale every part (resumable), then join the parts with the v10 sound -> final_1440.mp4. Writes upscale/STATUS.
cd "$(dirname "$0")/.."; export JL_API_KEY=proxy-injected
L=upscale/watch.log; S=upscale/STATUS; echo waiting > $S
for i in $(seq 1 288); do   # up to 48 h
  if (cd /tmp && uvx -q --from jarvislabs jl gpus 2>/dev/null) | grep -E "●.*RTX-PRO6000.*IN1" >/dev/null; then
    echo "$(date -u +%H:%M) GPU free, upscaling" >> $L; echo running > $S
    TMPDIR=/tmp/claude-0/-home-user-deadgiveaway-studio/58b6a489-328c-56ba-8bed-42f02cf30431/scratchpad/up uv run -q ../h3open/upscale_jl.py upscale/parts upscale/up >> $L 2>&1
    if [ $(ls upscale/up/*.mp4 2>/dev/null | wc -l) -eq $(ls upscale/parts/*.mp4 | wc -l) ]; then
      ls upscale/up/*.mp4 | sed "s/^/file '..\//; s/$/'/" | sed "s#'../upscale/up#'up#" > upscale/list.txt
      (cd upscale && ffmpeg -v error -y -f concat -safe 0 -i list.txt -i ../final.mp4 -map 0:v -map 1:a -c:v copy -c:a copy -shortest -movflags +faststart ../final_1440.mp4) >> $L 2>&1 \
        && echo done > $S && echo "$(date -u +%H:%M) final_1440.mp4 ready" >> $L && exit 0
    fi
    echo "$(date -u +%H:%M) run ended without all parts, will retry" >> $L; echo waiting > $S
  else echo "$(date -u +%H:%M) GPU busy" >> $L; fi
  sleep 600
done
echo gave-up > $S
