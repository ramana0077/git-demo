# /// script
# dependencies = ["pillow", "websocket-client"]
# ///
"""run_take_jl.py <machine_id> <story_dir> <take>[,<take>...] <out_dir> [--full] [--steps N] [--seed S]
Open MiniMax H3 takes on a Jarvislabs ComfyUI container (India), over HTTPS only: uploads the keyframes and sheets,
queues the h3wf.py workflow, waits, downloads the mp4. Several takes run back to back on the warm GPU.
Licence: MiniMax H3 Community Licence excludes US/EU/UK/South Korea (use and display of outputs): test only."""
import sys, os, json, time, urllib.parse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from jl_remote import Remote
from h3wf import build
MID, D, TAKES, OUT = sys.argv[1:5]; A = sys.argv[5:]
TURBO = '--full' not in A
STEPS = int(A[A.index('--steps') + 1]) if '--steps' in A else None
SEED = int(A[A.index('--seed') + 1]) if '--seed' in A else 42
os.makedirs(OUT, exist_ok=True)
J = Remote(MID)
for name in TAKES.split(','):
    wf, images, info = build(D, name, TURBO, STEPS, SEED, VAE='minimax_h3_video_vae_fp16.safetensors')
    for nm, data in images: J.upload_image(nm, data)
    t = time.time(); pid = J.comfy('POST', 'prompt', {'prompt': wf})['prompt_id']
    print('%s queued (%s, %d steps)' % (name, 'turbo' if TURBO else 'full', info['steps']), flush=True)
    while True:
        h = J.comfy('GET', 'history/' + pid)
        if pid in h and h[pid].get('status', {}).get('completed') is not None or (pid in h and h[pid].get('outputs')): break
        if pid in h and h[pid].get('status', {}).get('status_str') == 'error': break
        time.sleep(5)
    st = h[pid].get('status', {}); info['seconds'] = round(time.time() - t, 1)
    vids = [v for o in h[pid].get('outputs', {}).values() for v in o.get('images', []) + o.get('videos', []) if v.get('filename', '').endswith('.mp4')]
    if not vids:
        print(json.dumps(st)[:3000]); sys.exit(1)
    v = vids[0]; q = urllib.parse.urlencode({'filename': v['filename'], 'subfolder': v.get('subfolder', ''), 'type': v.get('type', 'output')})
    path = os.path.join(OUT, '%s_%s.mp4' % (name, 'turbo' if TURBO else 'full'))
    open(path, 'wb').write(J.comfy('GET', 'view?' + q, raw=True)); json.dump(info, open(path + '.json', 'w'), indent=1)
    print('saved', path, json.dumps(info), flush=True)
