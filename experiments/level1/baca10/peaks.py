"""peaks.py: time of the fastest camera move in the whip takes (mean frame difference) -> orbit.json for mix9.py."""
import cv2, numpy as np, json, tl9
S = tl9.real_story(json.load(open('story.json'))); T0 = {t['name']: t['t0'] for t in S['takes']}
out = {}
for n, (a, b) in {'F1': (1, 4), 'R1': (0.8, 4), 'S3': (2, 7)}.items():
    c = cv2.VideoCapture('clips/%s.mp4' % n); prev = None; d = []
    while True:
        ok, f = c.read()
        if not ok: break
        g = cv2.resize(cv2.cvtColor(f, cv2.COLOR_BGR2GRAY), (96, 168)).astype(np.float32)
        if prev is not None: d.append(np.abs(g - prev).mean())
        prev = g
    d = np.convolve(np.array(d), np.ones(5) / 5, 'same'); i0, i1 = int(a * 24), int(b * 24); k = i0 + int(np.argmax(d[i0:i1]))
    out[n] = round(T0[n] + k / 24, 3); print(n, 'peak at clip %.2f s' % (k / 24))
json.dump(out, open('orbit.json', 'w'))
