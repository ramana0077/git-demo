import json, subprocess, os, sys, math
S=sys.argv[1]; os.chdir(S)
for v, mj in [tuple(x.split(':')) for x in sys.argv[2].split(',')]:
    M=json.load(open(mj)); F=M['frames']; fps=M['fps']; dur=len(F)/fps
    W=[w for w in json.load(open(v+'_stt.json'))['words'] if w.get('type','word')=='word']
    od='pack/'+v; os.makedirs(od, exist_ok=True)
    # motion table, 0.25 s bins
    rows=['t,diff,pan_x,pan_y,zoom_pct,roll_deg,parallax,words']
    b=0.25; n=math.ceil(dur/b)
    for k in range(n):
        seg=[f for f in F if k*b<=f['t']<(k+1)*b and 'scale' in f]
        if not seg: continue
        z=math.prod(f['scale'] for f in seg)
        ws=' '.join(w['text'] for w in W if k*b<=w['start']<(k+1)*b)
        rows.append('%.2f,%.1f,%+.1f,%+.1f,%+.1f,%+.1f,%.2f,"%s"'%(k*b,max(f['diff'] for f in seg),sum(f['tx'] for f in seg),sum(f['ty'] for f in seg),(z-1)*100,sum(f['rot'] for f in seg),sum(f['par'] for f in seg)/len(seg),ws))
    open(od+'/motion.csv','w').write('\n'.join(rows)+'\n')
    open(od+'/transcript.txt','w').write('\n'.join('%.2f-%.2f %s'%(w['start'],w['end'],w['text']) for w in W)+'\n')
    for i,t0 in enumerate(range(0, math.ceil(dur), 8)):
        subprocess.run(['ffmpeg','-v','error','-y','-ss',str(t0),'-t','8','-i',v+'.mp4','-vf',"fps=6,scale=160:-1,drawtext=text='%%{eif\\:t+%d\\:d}.%%{eif\\:mod(t*100\\,100)\\:d\\:2}':x=3:y=3:fontsize=13:fontcolor=yellow:box=1:boxcolor=black@0.7,tile=12x4"%t0,'-frames:v','1','-update','1','%s/strip_%03d.jpg'%(od,t0)],check=True)
    print(v, dur, len(os.listdir(od)))
