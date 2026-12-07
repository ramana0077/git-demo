#!/usr/bin/env python3
"""Google (Nano Banana) + MiniMax (H3) direct: a drop-in for the skill's kie.py (same upload() and run()).

No keys in this file or on disk: the environment's network proxy adds the Google key to requests for
generativelanguage.googleapis.com and the MiniMax key to requests for api.minimax.io.
Images are sent inside the request (base64), so nothing gets a public link (Kie made 24 h public URLs).

  gm.py check                     free calls only: lists Google image models, tests the MiniMax key
  gm.py spend                     what this run has spent so far (estimate, from spend.jsonl)

Every paid call is written to $GM_LEDGER (default ./spend.jsonl) with its estimated cost, and refused once the
running total would pass $GM_BUDGET (default 12 dollars).
"""
import base64, io, json, os, sys, time, urllib.request, urllib.error

G = 'https://generativelanguage.googleapis.com/v1beta'
M = 'https://api.minimax.io'
LEDGER = os.environ.get('GM_LEDGER', 'spend.jsonl'); BUDGET = float(os.environ.get('GM_BUDGET', '12'))
IMG_PRICE = {'1K': 0.034, '2K': 0.051, '4K': 0.113}          # Nano Banana 2.1, per image (Google list price, Dec 2026)
VID_PRICE = {'2K': 0.13, '768P': 0.08, '480P': 0.04}          # MiniMax-H3, per output second (platform.minimax.io pricing)
EXTRA_REF = 0.04                                              # each reference image after the first 5 in one task


def http(url, body=None, method=None, timeout=300):
    data = json.dumps(body).encode() if body is not None else None
    r = urllib.request.Request(url, data=data, method=method or ('POST' if data else 'GET'), headers={'Content-Type': 'application/json'})
    try:
        with urllib.request.urlopen(r, timeout=timeout) as f: return json.loads(f.read())
    except urllib.error.HTTPError as e:
        sys.exit('%s %s: %s' % (e.code, url.split('?')[0], e.read().decode('utf-8', 'replace')[:600]))


def spent():
    if not os.path.exists(LEDGER): return 0.0
    return sum(json.loads(l)['usd'] for l in open(LEDGER) if l.strip())


def charge(what, usd, **kw):
    if spent() + usd > BUDGET: sys.exit('budget: %s would pass $%.2f (spent $%.2f). Raise GM_BUDGET to go on.' % (what, BUDGET, spent()))
    with open(LEDGER, 'a') as f: f.write(json.dumps(dict(t=time.strftime('%H:%M:%S'), what=what, usd=round(usd, 3), **kw)) + '\n')


def upload(path, max_side=1600):
    """Return a data URI (JPEG, long side <= max_side) instead of a public URL."""
    from PIL import Image
    im = Image.open(path).convert('RGB'); im.thumbnail((max_side, max_side))
    b = io.BytesIO(); im.save(b, 'JPEG', quality=90)
    return 'data:image/jpeg;base64,' + base64.b64encode(b.getvalue()).decode()


_IMG_MODEL = None
def image_model():
    global _IMG_MODEL
    if _IMG_MODEL: return _IMG_MODEL
    if os.environ.get('GM_IMAGE_MODEL'): _IMG_MODEL = os.environ['GM_IMAGE_MODEL']; return _IMG_MODEL
    ms = http(G + '/models?pageSize=1000').get('models', [])
    def score(m):
        n = (m['name'] + ' ' + m.get('displayName', '')).lower()
        return ('banana' in n or 'image' in n) * 1 + ('2.1' in n) * 4 + ('flash' in n and 'image' in n) * 1 - ('pro' in n) * 2 - ('lite' in n) * 2
    ms = [m for m in ms if 'generateContent' in m.get('supportedGenerationMethods', []) and score(m) > 0]
    if not ms: sys.exit('no Google image model found; set GM_IMAGE_MODEL')
    _IMG_MODEL = max(ms, key=score)['name'].split('/', 1)[1]
    return _IMG_MODEL


def nano_banana(inp, out):
    size = inp.get('resolution', '2K')
    parts = [{'text': inp['prompt']}]
    for u in inp.get('image_input', []):
        mime, b64 = u[5:].split(';base64,')
        parts.append({'inline_data': {'mime_type': mime, 'data': b64}})
    charge('image ' + os.path.basename(out), IMG_PRICE.get(size, 0.06), model=image_model())
    r = http('%s/models/%s:generateContent' % (G, image_model()), {
        'contents': [{'role': 'user', 'parts': parts}],
        'generationConfig': {'responseModalities': ['IMAGE'], 'imageConfig': {'aspectRatio': inp.get('aspect_ratio', '9:16'), 'imageSize': size}}})
    for c in r.get('candidates', []):
        for p in c.get('content', {}).get('parts', []):
            d = p.get('inlineData') or p.get('inline_data')
            if d:
                os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
                open(out, 'wb').write(base64.b64decode(d['data'])); return dict(file=out, model=image_model())
    sys.exit('no image returned: %s' % json.dumps({k: v for k, v in r.items() if k != 'candidates'} | {'finish': [c.get('finishReason') for c in r.get('candidates', [])]})[:400])


def h3(inp, out, poll=10, timeout=2400):
    res = inp.get('resolution', '2K'); dur = int(inp['duration']); refs = inp['reference_image_urls'][:9]
    content = [{'type': 'text', 'text': inp['prompt']}] + [{'type': 'image_url', 'image_url': {'url': u}, 'role': 'reference_image'} for u in refs]
    charge('video ' + os.path.basename(out), VID_PRICE[res] * dur + EXTRA_REF * max(0, len(refs) - 5), seconds=dur, refs=len(refs))
    tid = http(M + '/v2/video_generation', dict(model=os.environ.get('GM_VIDEO_MODEL', 'MiniMax-H3'), content=content, resolution=res, duration=dur,
                                                ratio=inp.get('aspect_ratio', '9:16'), generate_audio=False))['task_id']
    t0 = time.time()
    while time.time() - t0 < timeout:
        time.sleep(poll)
        t = http('%s/v2/query/video_generation/%s' % (M, tid)).get('task', {})
        st = t.get('status')
        if st == 'succeeded':
            os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
            try: urllib.request.urlretrieve(t['content']['url'], out)
            except Exception as e: sys.exit('download blocked for %s (allow that host): %s' % (t['content']['url'].split('/')[2], e))
            return dict(taskId=tid, file=out, usage=t.get('usage'), secs=int(time.time() - t0))
        if st in ('failed', 'cancelled'): sys.exit('task %s %s: %s' % (tid, st, json.dumps(t)[:400]))
    sys.exit('timed out waiting for %s' % tid)


def run(model, inp, out, poll=10, timeout=2400):
    if model.startswith('nano-banana'): return nano_banana(inp, out)
    if model.startswith('minimax-h3'): return h3(inp, out, poll, timeout)
    sys.exit('unknown model ' + model)


if __name__ == '__main__':
    a = sys.argv[1:]
    if a[:1] == ['check']:
        ms = http(G + '/models?pageSize=1000').get('models', [])
        for m in ms:
            if 'image' in (m['name'] + m.get('displayName', '')).lower(): print('google:', m['name'], '|', m.get('displayName'))
        print('google image model picked:', image_model())
        r = http(M + '/v2/query/video_generation?limit=1'); print('minimax key ok:', 'error' not in r)
    elif a[:1] == ['spend']: print('spent so far: $%.2f of $%.2f' % (spent(), BUDGET))
    else: sys.exit(__doc__)
