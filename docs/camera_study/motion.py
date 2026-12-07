import cv2, numpy as np, sys, json
cap=cv2.VideoCapture(sys.argv[1]); fps=cap.get(5); prev=None; out=[]; i=0
while True:
    ok,f=cap.read()
    if not ok: break
    g=cv2.cvtColor(cv2.resize(f,(240,427)),cv2.COLOR_BGR2GRAY)
    r=dict(t=round(i/fps,3))
    if prev is not None:
        r['diff']=float(np.mean(cv2.absdiff(g,prev)))
        p=cv2.goodFeaturesToTrack(prev,400,0.01,6)
        if p is not None and len(p)>20:
            q,st,_=cv2.calcOpticalFlowPyrLK(prev,g,p,None)
            a,b=p[st[:,0]==1],q[st[:,0]==1]
            if len(a)>15:
                M,inl=cv2.estimateAffinePartial2D(a,b,ransacReprojThreshold=1.5)
                if M is not None:
                    s=np.hypot(M[0,0],M[1,0]); r.update(tx=float(M[0,2]),ty=float(M[1,2]),scale=float(s),rot=float(np.degrees(np.arctan2(M[1,0],M[0,0]))),inl=float(inl.mean()))
                    # parallax: residual flow after global fit (orbit/3D move indicator)
                    pr=(a.reshape(-1,2)@M[:,:2].T)+M[:,2]; res=np.linalg.norm(b.reshape(-1,2)-pr,axis=1); r['par']=float(np.median(res)); r['mag']=float(np.median(np.linalg.norm(b-a,axis=2)))
    out.append(r); prev=g; i+=1
json.dump(dict(fps=fps,frames=out),open(sys.argv[2],'w'))
