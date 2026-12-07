# /// script
# dependencies = ["websocket-client"]
# ///
"""upscale_jl.py <in_dir> <out_dir> [WIDTH HEIGHT]  (every .mp4 in in_dir; default 1440x2520, 4:7 like our clips)
Parts keep the transfers small (Jupyter API); a part already in out_dir is skipped, so a rerun resumes.
Upscale a video on our Jarvislabs GPU with Real-ESRGAN realesr-animevideov3: resume the GPU -> upload the video, the weights
and upscale_remote.py over HTTPS (Jupyter) -> run -> download -> ALWAYS pause. Weights: the official v0.2.5.0 release file
(sha256 b8a83768...75d), fetched here from a Hugging Face mirror and checked. Needs JL_API_KEY=proxy-injected via the proxy."""
import sys, os, re, json, base64, hashlib, subprocess, urllib.request
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
from jl_remote import Remote
IND, OUTD = sys.argv[1], sys.argv[2]; os.makedirs(OUTD, exist_ok=True); PARTS = sorted(f for f in os.listdir(IND) if f.endswith('.mp4') and not os.path.exists(os.path.join(OUTD, f)))
if not PARTS: sys.exit('nothing to do')
W, HH = (int(sys.argv[3]), int(sys.argv[4])) if len(sys.argv) > 4 else (1440, 2520)
SHA = 'b8a8376811077954d82ca3fcf476f1ac3da3e8a68a4f4d71363008000a18b75d'
WT = os.path.join(os.environ.get('TMPDIR', '/tmp'), 'realesr-animevideov3.pth')
if not os.path.exists(WT) or hashlib.sha256(open(WT, 'rb').read()).hexdigest() != SHA:
    urllib.request.urlretrieve('https://huggingface.co/Mitroshenkov87/voxprint-mirror-realesr-animevideov3/resolve/main/realesr-animevideov3.pth', WT)
assert hashlib.sha256(open(WT, 'rb').read()).hexdigest() == SHA, 'weights hash mismatch'
ENV = dict(os.environ, JL_API_KEY='proxy-injected')
def jl(*a): return subprocess.run(['uvx', '-q', '--from', 'jarvislabs', 'jl', *a], env=ENV, capture_output=True, text=True, cwd='/tmp', timeout=900)
def mid():
    for line in jl('list').stdout.splitlines():
        if 'h3' in line and ('Running' in line or 'Paused' in line):
            m = re.search(r'│\s*(\d+)\s*│', line)
            if m: return m.group(1), 'Running' in line
    sys.exit('no Jarvislabs instance')
m, running = mid()
if not running:
    r = jl('resume', m, '--yes'); m, running = mid()
    if not running: sys.exit('GPU did not start: ' + ' '.join((r.stdout + r.stderr).split())[-300:])
print('GPU', m, 'running', flush=True)
try:
    J = Remote(m)
    def put(local, remote):
        J._j('PUT', 'contents/' + remote, {'type': 'file', 'format': 'base64', 'content': base64.b64encode(open(local, 'rb').read()).decode()})
    try: J._j('PUT', 'contents/up', {'type': 'directory'})
    except Exception: pass
    put(WT, 'up/w.pth'); put(os.path.join(H, 'upscale_remote.py'), 'up/upscale_remote.py')
    J.sh('which ffmpeg >/dev/null || apt-get install -y -qq ffmpeg >/dev/null 2>&1')
    for f in PARTS:                                   # a unique remote name per part: a reused name came back as a cached copy of part 1
        n_in = int(subprocess.run(['ffprobe', '-v', 'error', '-count_packets', '-select_streams', 'v', '-show_entries', 'stream=nb_read_packets',
                                   '-of', 'csv=p=0', os.path.join(IND, f)], capture_output=True, text=True).stdout.strip())
        put(os.path.join(IND, f), 'up/in_' + f)
        code, out = J.sh('cd up && python3 upscale_remote.py in_%s w.pth out_%s %d %d 2>/dev/null' % (f, f, W, HH), timeout=3600)
        print(f, out.strip()[-200:], flush=True); assert code == 0, 'remote upscale failed on ' + f
        d = J._j('GET', 'contents/up/out_%s?content=1&format=base64&t=%s' % (f, os.urandom(4).hex()))
        tmp = os.path.join(OUTD, f + '.part'); open(tmp, 'wb').write(base64.b64decode(d['content']))
        n_out = int(subprocess.run(['ffprobe', '-v', 'error', '-count_packets', '-select_streams', 'v', '-show_entries', 'stream=nb_read_packets',
                                    '-of', 'csv=p=0', tmp], capture_output=True, text=True).stdout.strip())
        assert n_out == n_in, '%s: %d frames in, %d out' % (f, n_in, n_out)
        os.replace(tmp, os.path.join(OUTD, f)); J.sh('rm -f up/in_%s up/out_%s' % (f, f)); print('saved', f, n_out, 'frames', flush=True)
finally:
    print(jl('pause', m, '--yes').stdout.strip().splitlines()[-1:], flush=True)
