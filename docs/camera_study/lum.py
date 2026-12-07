import cv2, numpy as np, sys
c = cv2.VideoCapture(sys.argv[1]); fps = c.get(5); n = int(c.get(7)); L=[]; S=[]; D=[]
for i in range(0, n, int(fps)):
    c.set(1, i); ok, f = c.read()
    if not ok: break
    h, w = f.shape[:2]; f = f[int(h*.1):int(h*.75)]   # skip caption/tag bands
    hsv = cv2.cvtColor(f, cv2.COLOR_BGR2HSV); y = cv2.cvtColor(f, cv2.COLOR_BGR2GRAY)
    L.append(y.mean()); S.append(hsv[..., 1].mean()); D.append((y < 50).mean() * 100)
L = np.array(L); print('p75 %.0f p90 %.0f' % (np.percentile(L,75), np.percentile(L,90)), end=' | '); print('%-8s luma median %.0f  p25 %.0f  | saturation %.0f | dark pixels %.0f %% | frames brighter than 130: %.0f %%' % (sys.argv[2], np.median(L), np.percentile(L, 25), np.median(S), np.median(D), (L > 130).mean() * 100))
