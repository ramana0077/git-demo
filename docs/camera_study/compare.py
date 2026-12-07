"""compare.py: camera + animation metrics from motion.py output, side by side for several videos.
Camera move = global affine motion (pan/zoom/roll) above a small threshold. Animation metrics:
- held frames: consecutive frames that are (almost) identical -> 'animated on twos/threes' (hand-drawn timing)
- subject motion: residual flow after removing the camera (characters/props moving on their own)
- pose snaps: frames with a big residual jump while the camera is calm (a pose change in 1-2 frames, not a slow morph)"""
import json, sys, numpy as np
def stats(p):
    d = json.load(open(p)); F = d['frames'][1:]; fps = d['fps']
    diff = np.array([f.get('diff', 0) for f in F])
    cuts = [i for i in range(1, len(diff) - 1) if diff[i] > max(18, 5 * np.median(diff[max(0, i - 12):i + 12])) and diff[i] > 2.5 * max(diff[i - 1], diff[i + 1])]
    def cam(f):
        if 'tx' not in f: return 0.0
        return float(np.hypot(f['tx'], f['ty']) + abs(f['scale'] - 1) * 240 + abs(f['rot']) * 4)
    c = np.array([cam(f) for f in F]); par = np.array([f.get('par', 0) for f in F])
    held = float(np.mean(diff < 0.35)) * 100
    moving = float(np.mean(c > 0.6)) * 100
    seg = np.split(np.arange(len(F)), cuts); lens = [len(s) / fps for s in seg]
    still_runs = []; r = 0
    for v in c > 0.6:
        if not v: r += 1
        else:
            if r: still_runs.append(r / fps)
            r = 0
    calm = c < 0.8
    snaps = int(np.sum((par > 1.2) & calm))
    return dict(dur=round(len(F) / fps, 1), cuts=len(cuts), avg_take=round(float(np.mean(lens)), 2), longest_take=round(max(lens), 1),
                moving_pct=round(moving), median_cam=round(float(np.median(c)), 2), p90_cam=round(float(np.percentile(c, 90)), 2),
                longest_still=round(max(still_runs or [0]), 2), held_frames_pct=round(held, 1), subject_motion_med=round(float(np.median(par)), 3),
                pose_snaps_per_10s=round(snaps / (len(F) / fps) * 10, 1), fps=fps)
rows = {n: stats(p) for n, p in (a.split('=') for a in sys.argv[1:])}
keys = list(next(iter(rows.values())).keys())
print('%-20s' % 'metric' + ''.join('%14s' % n for n in rows))
for k in keys: print('%-20s' % k + ''.join('%14s' % rows[n][k] for n in rows))
