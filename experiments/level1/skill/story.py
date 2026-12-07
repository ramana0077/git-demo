# /// script
# dependencies = ["opencv-python-headless", "numpy", "pillow"]
# ///
"""story.py <story_dir> <step>   steps: sheets | locs | keys | clips | cut | all
Zelva-style 2D story pipeline: character sheets + location sheets (Nano Banana 2.1, 1K) -> keyframes (Nano Banana 2.1
+ character sheets + location sheet) -> one H3 reference-to-video clip per take (Kie, or open H3 on our Jarvislabs GPU
by default, the owner's rule; Kie only with STORY_CLIPS=kie) -> retime each take so every keyframe lands on its second -> captions + narration (or silent when
story.json has no voice) -> final.mp4.  Spec: <story_dir>/story.json. Story-writing rules: ../README.md "Story rules"."""
import sys, os, json, math, re, subprocess
from concurrent.futures import ThreadPoolExecutor
K = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, K)
kie = __import__('gm' if os.environ.get('STORY_BACKEND') == 'gm' else 'kie')   # default Kie; STORY_BACKEND=gm for Google + MiniMax direct
COST = {'image': {'1K': 4, '2K': 6, '4K': 9}, 'video_s': {'768P': 8, '2K': 13}, 'extra_ref': 4}       # Kie credits (Dec 2026)
def guard(need, what):
    # spending cap: never start a job the balance can't cover, and keep STORY_KEEP credits in reserve
    if kie.__name__ != 'kie': return
    bal = float(kie.balance()); keep = float(os.environ.get('STORY_KEEP', '0'))
    if bal - need < keep: raise SystemExit('stop: %s needs %s credits, balance %.0f, reserve %.0f' % (what, need, bal, keep))
D = os.path.abspath(sys.argv[1]); step = sys.argv[2]; S = json.load(open(D + '/story.json'))
if os.environ.get('STORY_UNTIL'):   # make only the takes that end by this second (test a part before paying for all)
    S['takes'] = [t for t in S['takes'] if t['t1'] <= float(os.environ['STORY_UNTIL']) + 0.01]
if os.environ.get('STORY_TAKES') and step in ('keys', 'clips'):   # only these takes (redos, or parts in parallel); cut always uses all
    S['takes'] = [t for t in S['takes'] if t['name'] in os.environ['STORY_TAKES'].split(',')]
for d in ('sheets', 'locs', 'keys', 'clips', 'tl', 'tlc'): os.makedirs('%s/%s' % (D, d), exist_ok=True)
LOOK = json.load(open(K + '/look.json')) if not S.get('look') else S['look']
IMG_RES = S.get('image_resolution', '1K')   # Nano Banana sheets and keys: 1K matches 768P video (H3 shrinks references to 1344 px anyway); 4 credits vs 6 at 2K
UP = {}
def up(p):
    if p not in UP: UP[p] = kie.upload(p)
    return UP[p]
def nb(prompt, imgs, out, ar):
    if os.path.exists(out): return out
    guard(COST['image'][IMG_RES], os.path.basename(out))
    for attempt in range(2):
        try:
            print(json.dumps(kie.run('nano-banana-2-1', dict(prompt=prompt, image_input=[up(i) for i in imgs], aspect_ratio=ar, resolution=IMG_RES, output_format='png'), out, poll=5, timeout=900)), flush=True); return out
        except SystemExit as e: print('retry', out, e, flush=True)
def sheet(name):
    return nb('Make a character reference sheet of this one person: four full-body views side by side, left to right front, three-quarter, side profile and back, '
              'standing in a neutral pose, evenly spaced, on a plain flat white background. No text, no labels, no captions, no other people, no scenery. '
              + LOOK['CHAR'] + ' The person: ' + S['characters'][name], [], '%s/sheets/%s.png' % (D, name), '16:9')
def locsheet(name):   # one place seen from four sides, empty, so keyframes and camera moves keep the same set
    return nb('Make a location reference sheet of this one place, completely empty with no people and no animals: four views of the same place in a 2x2 grid of equal panels, '
              'top-left seen from the front, top-right from the left side, bottom-left from the right side, bottom-right turned around looking the other way. '
              'Same time of day, light and colours in all four. No text, no labels, no captions, no borders between panels other than a thin white gap. '
              + LOOK['ENV'] + ' The place: ' + S['locations'][name] + ' ' + S.get('world', ''), [], '%s/locs/%s.png' % (D, name), '16:9')
def pinloc(tk, i): p = tk['pins'][i]; return (p[4] if len(p) > 4 else None) or tk.get('loc')
def names_in(txt): return [n for n in sorted(S['characters'], key=len, reverse=True) if '<%s>' % n in txt]
def key(tk, i):
    t, tags, txt = tk['pins'][i][:3]; chars = [c for c in tk['chars'] if '<%s>' % c in txt]
    body = txt
    for j, c in enumerate(chars, 1): body = body.replace('<%s>' % c, 'the person from image %d' % j)
    blocks = ' '.join(LOOK[b] for b in tags.split())
    prompt = ('A single vertical 9:16 frame from a 2D animated film (one picture, not a sheet, no panels). ' + blocks +
              (' Characters must match their reference sheets exactly (face, hair, clothes, colours); draw them in the pose described, never as a sheet. ' if chars else '') +
              'The shot: ' + body)
    refs = ['%s/sheets/%s.png' % (D, c) for c in chars]
    loc = pinloc(tk, i)
    if loc:
        refs.append('%s/locs/%s.png' % (D, loc))
        prompt += (' Image %d is a location reference sheet (four views of the same empty place): the buildings, props, ground and sky must match it; '
                   'draw only the single view this shot needs, never a grid or panels.' % len(refs))
    prev = [j for j in range(i) if (tk['pins'][j][3] if len(tk['pins'][j]) > 3 else 1) == (tk['pins'][i][3] if len(tk['pins'][i]) > 3 else 1)]
    if prev and os.path.exists(keyfile(tk, prev[-1])):   # continuity: the previous moment of the same shot is a reference, so place, light and people stay the same
        refs.append(keyfile(tk, prev[-1]))
        prompt += (' Image %d is the previous moment of this same continuous shot: keep exactly the same place, light, colours, objects and people;'
                   ' only the camera position and the action move on.' % len(refs))
    return nb(prompt + ' ' + S.get('world', ''), refs, '%s/keys/%s_%05.2f.png' % (D, tk['name'], t), '9:16')
def keyfile(tk, i): return '%s/keys/%s_%05.2f.png' % (D, tk['name'], tk['pins'][i][0])
def clip(tk):
    out = '%s/clips/%s.mp4' % (D, tk['name'])
    if os.path.exists(out): return out
    t0 = tk['t0']; L = ['subject_definitions:']; imgs = []
    seen = set()
    for i, pin in enumerate(tk['pins'], 1):
        t, tags, txt = pin[:3]; shot = pin[3] if len(pin) > 3 else 1
        d = re.sub(r'<(\w+)>', lambda m: '<Subject %d>' % (tk['chars'].index(m.group(1)) + 1) if m.group(1) in tk['chars'] else m.group(0), txt)
        L.append('<Picture %d> is %s of [Shot %d] at %.2f seconds: %s' % (i, 'a keyframe' if shot in seen else 'the first frame', shot, t - t0, d)); seen.add(shot); imgs.append(keyfile(tk, i - 1))
    for j, c in enumerate(tk['chars'], 1):
        L.append('<Subject %d> %s <Picture %d> is a character sheet, not a frame: do not use it as a frame, do not inherit its composition, its white background or its side-by-side layout.'
                 % (j, S['characters'][c].split(':')[0] + '.', len(imgs) + 1)); imgs.append('%s/sheets/%s.png' % (D, c))
    mv = re.sub(r'<(\w+)>', lambda m: '<Subject %d>' % (tk['chars'].index(m.group(1)) + 1) if m.group(1) in tk['chars'] else m.group(0), tk['move'])
    L += ['', 'summary:', mv.split('.')[0] + '.', '', 'retention_analysis:', 'Every picture must be matched exactly in layout, pose, colours and line style at its second; every subject keeps the face, hair and clothes of their sheet.',
          '', 'detailed_description:', LOOK['VIDEO'], mv, 'Lively, energetic motion with weight; the camera always moves.', '', 'overall_soundscape: quiet ambience.', 'non_diegetic_music: none.']
    dur = max(4, min(15, round(tk['t1'] - t0) if S.get('clip_fit') == 'round' else math.ceil(tk['t1'] - t0 + 0.4)))   # 'round': a slightly short clip is stretched by the retime (saves ~1 s of paid video per take)
    guard(dur * COST['video_s'][S.get('resolution', '2K')] + COST['extra_ref'] * max(0, len(imgs[:9]) - 5), 'clip ' + tk['name'])
    inp = dict(prompt='\n'.join(L), reference_image_urls=[up(p) for p in imgs[:9]], duration=dur, aspect_ratio='9:16', resolution=S.get('resolution', '2K'))
    for attempt in range(1):   # one try: a bad clip is judged by eye before paying again
        try: print(json.dumps(kie.run('minimax-h3/reference-to-video', inp, out, poll=10, timeout=2400)), flush=True); return out
        except SystemExit as e: print('clip retry', tk['name'], e, flush=True)
def cut():
    import cv2, numpy as np
    if S.get('retime_flow') is False: os.environ['RETIME_FLOW'] = '0'   # no optical-flow in-betweens (they warp thin lines and ghost guns); slow parts hold real frames
    def feat(im):
        g = cv2.resize(im, (36, 64), interpolation=cv2.INTER_AREA).astype(np.float32); g = (g - g.mean()) / (g.std() + 1e-6); return g.ravel()
    for tk in S['takes']:
        if os.environ.get('STORY_RETIME') and tk['name'] not in os.environ['STORY_RETIME'].split(','): continue   # redo only these takes' frames; the rest of tl/ stays
        if tk.get('map'):   # hand-set retime pairs 'orig:clip,...' (e.g. to skip a bad moment inside a clip)
            print(tk['name'], tk['map'], '(map)', flush=True)
            subprocess.run(['uv', 'run', '-q', '--with', 'opencv-python-headless', '--with', 'numpy', 'python', K + '/retime.py', '%s/clips/%s.mp4' % (D, tk['name']), D + '/tl', str(tk['t0']), str(tk['t1']), tk['map']], check=True)
            continue
        c = cv2.VideoCapture('%s/clips/%s.mp4' % (D, tk['name'])); fps = c.get(5); F = []
        while True:
            ok, f = c.read()
            if not ok: break
            F.append(feat(f))
        F = np.array(F); n = len(F); pairs = [(tk['t0'], 0.0)]; lo = 0
        dd = 1 - (F[1:] * F[:-1]).sum(1) / F.shape[1]; med = float(np.median(dd))   # hard cuts inside the clip
        hard = [j + 1 for j in range(len(dd)) if dd[j] > max(0.25, 6 * med) and dd[j] == dd[max(0, j - 3):j + 4].max()]
        starts = [i for i, pin in enumerate(tk['pins']) if i and len(pin) > 3 and pin[3] != tk['pins'][i - 1][3]]
        inorder = dict(zip(starts, hard)) if S.get('snap_cuts') and len(starts) == len(hard) else {}   # as many hard cuts as new shots: they belong in order
        for i, pin in enumerate(tk['pins']):
            t = pin[0]
            if i in inorder:
                if inorder[i] / fps > pairs[-1][1] + 0.05 and t > pairs[-1][0] + 0.05: pairs.append((t, inorder[i] / fps)); lo = inorder[i] + 1
                continue
            kf = feat(cv2.imread(keyfile(tk, i))); exp = int((t - tk['t0']) * fps)
            win = range(max(lo, exp - int(1.2 * fps)), min(n, exp + int(1.2 * fps)))  # pin must land near where we asked
            if not len(win): continue
            j = max(win, key=lambda j: float(np.dot(kf, F[j])))
            if S.get('snap_cuts') and i and len(pin) > 3 and pin[3] != tk['pins'][i - 1][3]:   # a new shot: put the clip's hard cut (not the best-matching frame, which can be mid-shot) on the word
                near = [c for c in hard if lo < c and j - 1.5 * fps <= c <= j + 0.5 * fps]
                if near: j = min(near, key=lambda c: abs(c - j))
            if j / fps > pairs[-1][1] + 0.05 and t > pairs[-1][0] + 0.05: pairs.append((t, j / fps)); lo = j + 1
        end = min(pairs[-1][1] + (tk['t1'] - pairs[-1][0]), (n - 1) / fps); pairs.append((tk['t1'], max(end, pairs[-1][1] + 0.05)))
        arg = ','.join('%.3f:%.3f' % p for p in pairs); print(tk['name'], arg, flush=True)
        subprocess.run(['uv', 'run', '-q', '--with', 'opencv-python-headless', '--with', 'numpy', 'python', K + '/retime.py', '%s/clips/%s.mp4' % (D, tk['name']), D + '/tl', str(tk['t0']), str(tk['t1']), arg], check=True)
    if S.get('fix'): subprocess.run([sys.executable, D + '/' + S['fix'], D + '/tl'], check=True)   # story's own frame fixes (paint-outs, grades, inserts) before captions
    import glob
    for tk in S['takes'][1:]:
        if tk.get('in') != 'whip': continue
        k0 = int(round(tk['t0'] * 24)); dirn = tk.get('dir', 1)
        for k, (amt, shift) in zip(range(k0 - 2, k0 + 2), [(40, 60), (120, 220), (120, -220), (40, -60)]):
            p = '%s/tl/f%04d.jpg' % (D, k)
            if not os.path.exists(p): continue
            im = cv2.imread(p); ker = np.zeros((1, amt * 2 + 1), np.float32); ker[0] = 1.0 / (amt * 2 + 1)
            im = cv2.filter2D(im, -1, ker); M = np.float32([[1, 0, shift * dirn], [0, 1, 0]])
            cv2.imwrite(p, cv2.warpAffine(im, M, (im.shape[1], im.shape[0]), borderMode=cv2.BORDER_REFLECT), [cv2.IMWRITE_JPEG_QUALITY, 93])
    if not S.get('voice'):   # silent test: no captions, no audio
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', '24', '-i', D + '/tl/f%04d.jpg', '-c:v', 'libx264', '-crf', '18', '-pix_fmt', 'yuv420p', D + '/final.mp4'], check=True)
        print('final', D + '/final.mp4'); return
    W = json.load(open(D + '/words.json'))
    for a, b in S.get('fix_words', {}).items(): W = [(s, e, w.replace(a, b)) for s, e, w in W]
    json.dump(W, open(K + '/words.json', 'w'))
    subprocess.run(['uv', 'run', '-q', '--with', 'pillow', 'python', K + '/captions.py', D + '/tl', D + '/tlc'], check=True)
    mean = float(re.findall(r'mean_volume: (-?[\d.]+)', subprocess.run(['ffmpeg', '-i', D + '/' + S['voice'], '-af', 'volumedetect', '-f', 'null', '-'], capture_output=True, text=True).stderr)[0])
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', '24', '-i', D + '/tlc/f%04d.jpg', '-i', D + '/' + S['voice'], '-af', 'volume=%.1fdB,alimiter=limit=0.95' % (-14 - mean),
                    '-c:v', 'libx264', '-crf', '18', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-shortest', D + '/final.mp4'], check=True)
    print('final', D + '/final.mp4')
if step in ('sheets', 'all'):
    with ThreadPoolExecutor(4) as ex: list(ex.map(sheet, S['characters']))
if step in ('locs', 'sheets', 'all') and S.get('locations'):
    with ThreadPoolExecutor(4) as ex: list(ex.map(locsheet, S['locations']))
if step in ('keys', 'all'):
    # pins of one shot are made in order (each uses the previous as a reference); different shots run in parallel
    shots = {}
    for tk in S['takes']:
        for i, p in enumerate(tk['pins']): shots.setdefault((tk['name'], p[3] if len(p) > 3 else 1), []).append((tk, i))
    with ThreadPoolExecutor(4) as ex: list(ex.map(lambda js: [key(*a) for a in js], shots.values()))
# Owner's rule (6 Dec 2026): video clips are rendered on the open H3 on Jarvislabs, never on Kie. Kie video only with an explicit
# STORY_CLIPS=kie, and only when the owner asks for it.
if step in ('clips', 'all') and os.environ.get('STORY_CLIPS') != 'kie':
    subprocess.run(['python3', os.path.join(K, '..', 'h3open', 'jl_clips.py'), D], check=True)   # resume GPU, render, always pause
elif step in ('clips', 'all'):
    with ThreadPoolExecutor(4) as ex: list(ex.map(clip, S['takes']))
if step in ('cut', 'all'): cut()
