"""retime.py <clip.mp4> <out_dir> <t0> <t1> <pairs: orig:clip,orig:clip,...>
Writes frames for original seconds [t0,t1) at 24 fps, sampling the clip at the piecewise-linear clip time for each
beat pair; blends neighbouring frames (sub-frame position) so slow stretches don't stutter. Output 1080x1920 jpgs named by
the ORIGINAL frame number (f%04d.jpg), so takes drop straight into one timeline."""
import sys, os, cv2, numpy as np
clip, out, t0, t1 = sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4])
P = np.array([[float(x) for x in p.split(':')] for p in sys.argv[5].split(',')])
os.makedirs(out, exist_ok=True)
cap = cv2.VideoCapture(clip); fps = cap.get(cv2.CAP_PROP_FPS); F = []
while True:
    ok, fr = cap.read()
    if not ok: break
    F.append(cv2.resize(fr, (1080, 1920), interpolation=cv2.INTER_AREA))
n = len(F)
def flow_mid(a, b, w):
    ga = cv2.cvtColor(cv2.resize(a, (540, 960)), cv2.COLOR_BGR2GRAY); gb = cv2.cvtColor(cv2.resize(b, (540, 960)), cv2.COLOR_BGR2GRAY)
    dis = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
    f = cv2.resize(dis.calc(ga, gb, None), (1080, 1920)) * 2
    h, wd = a.shape[:2]; gx, gy = np.meshgrid(np.arange(wd), np.arange(h))
    ma = (gx - f[..., 0] * w).astype(np.float32), (gy - f[..., 1] * w).astype(np.float32)
    fb = cv2.resize(dis.calc(gb, ga, None), (1080, 1920)) * 2
    mb = (gx - fb[..., 0] * (1 - w)).astype(np.float32), (gy - fb[..., 1] * (1 - w)).astype(np.float32)
    wa = cv2.remap(a, ma[0], ma[1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    wb = cv2.remap(b, mb[0], mb[1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    return wa if w < 0.5 else wb
prev_c = None
for k in range(int(round(t0 * 24)), int(round(t1 * 24))):
    t = k / 24; c = np.interp(t, P[:, 0], P[:, 1], left=None, right=None)
    if t < P[0, 0]: c = P[0, 1] + (t - P[0, 0])
    if t > P[-1, 0]: c = P[-1, 1] + (t - P[-1, 0])
    x = min(max(c * fps, 0), n - 1.001); i = int(x); a = x - i
    speed = abs(c - prev_c) * 24 if prev_c is not None else 1.0; prev_c = c
    if speed >= 0.7 or a < 0.2 or a > 0.8 or os.environ.get('RETIME_FLOW') == '0': fr = F[int(round(x))] if int(round(x)) < n else F[-1]   # sharp: nearest real frame (RETIME_FLOW=0: always, i.e. slow parts held 'on twos' with no warped in-betweens)
    else: fr = flow_mid(F[i], F[i + 1], a)   # slow stretch: motion-warped in-between, no ghosting
    cv2.imwrite('%s/f%04d.jpg' % (out, k), fr, [cv2.IMWRITE_JPEG_QUALITY, 93])
print(out, n, 'clip frames')
