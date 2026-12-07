"""jl_clips.py <story_dir> [take,take,...]
All of a story's clips with open MiniMax H3 on our paused Jarvislabs ComfyUI instance, in one step:
resume the GPU -> render every take that has no clips/<take>.mp4 yet -> copy into clips/ -> ALWAYS pause the GPU
(also on errors or Ctrl-C), so nothing is billed but the disk. Called by `story.py <dir> clips` when
STORY_CLIPS=jl (or story.json "clips_on": "jarvislabs"). Needs JL_API_KEY=proxy-injected (the proxy adds the key).
Licence: open MiniMax H3 outputs may not be used or shown in the US/EU/UK/South Korea: test only."""
import sys, os, re, json, shutil, subprocess
H = os.path.dirname(os.path.abspath(__file__))
D = os.path.abspath(sys.argv[1]); S = json.load(open(os.path.join(D, 'story.json')))
want = sys.argv[2].split(',') if len(sys.argv) > 2 else [t['name'] for t in S['takes']]
todo = [n for n in want if not os.path.exists('%s/clips/%s.mp4' % (D, n))]
NAME = os.environ.get('JL_INSTANCE', 'h3-comfy')
ENV = dict(os.environ, JL_API_KEY='proxy-injected')
def jl(*a): return subprocess.run(['uvx', '-q', '--from', 'jarvislabs', 'jl', *a], env=ENV, capture_output=True, text=True, cwd='/tmp', timeout=900).stdout
def mid():   # the machine id changes on every resume; find our instance by name
    for line in jl('list').splitlines():
        if NAME[:2] in line and ('Running' in line or 'Paused' in line):
            m = re.search(r'│\s*(\d+)\s*│', line)
            if m: return m.group(1), 'Running' in line
    sys.exit('no Jarvislabs instance named %s' % NAME)
if not todo: print('all clips exist'); sys.exit(0)
m, running = mid()
if not running:
    r = subprocess.run(['uvx', '-q', '--from', 'jarvislabs', 'jl', 'resume', m, '--yes'], env=ENV, capture_output=True, text=True, cwd='/tmp', timeout=900)
    m, running = mid()
    if not running: sys.exit('GPU did not start: ' + ' '.join((r.stdout + r.stderr).split())[-300:])   # e.g. Jarvislabs balance too low
print('GPU', m, 'running; takes:', ','.join(todo), flush=True)
out = os.path.join(D, 'clips_h3'); os.makedirs(out, exist_ok=True); os.makedirs(os.path.join(D, 'clips'), exist_ok=True)
try:
    subprocess.run(['uv', 'run', '-q', os.path.join(H, 'run_take_jl.py'), m, D, ','.join(todo), out], check=True)
finally:
    print(jl('pause', m, '--yes').strip().splitlines()[-1:], flush=True)
for n in todo:
    src = '%s/%s_turbo.mp4' % (out, n)
    if os.path.exists(src): shutil.copy(src, '%s/clips/%s.mp4' % (D, n))
print('clips:', sum(os.path.exists('%s/clips/%s.mp4' % (D, n)) for n in want), '/', len(want))
