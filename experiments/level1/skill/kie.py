#!/usr/bin/env python3
"""Small Kie.ai helper. The key is read from $KIE_API_KEY or ~/.config/kie/key (never printed).

  kie.py balance
  kie.py models "Image to Video"          list models of a task type with prices
  kie.py schema <model>                   print the input fields of a model
  kie.py upload <file>                    -> public URL (kept 24 h)
  kie.py run <model> <input.json> <out>   submit, poll, download the result (spends credits)
"""
import json, os, sys, time, urllib.request, urllib.parse, mimetypes, uuid

API = 'https://api.kie.ai'; UP = 'https://kieai.redpandaai.co'


def key():
    k = os.environ.get('KIE_API_KEY', '').strip()
    p = os.path.expanduser('~/.config/kie/key')
    if not k and os.path.exists(p): k = open(p).read().strip()
    if not k: sys.exit('No Kie key: put it in ~/.config/kie/key')
    return k


def req(url, data=None, headers=None, method=None):
    h = {'Authorization': 'Bearer ' + key()}; h.update(headers or {})
    r = urllib.request.Request(url, data=data, headers=h, method=method)
    with urllib.request.urlopen(r, timeout=120) as f: return json.loads(f.read())


def ok(d):
    if d.get('code') not in (200, None) or d.get('success') is False: sys.exit('Kie error: %s' % json.dumps(d)[:400])
    return d.get('data')


def balance(): return ok(req(API + '/api/v1/chat/credit'))


def models(task):
    d = ok(req(API + '/api/v1/models?' + urllib.parse.urlencode({'taskType': task})))
    return [(m['model'], m.get('pricingDesc') or '') for m in d['models']]


def schema(model):
    d = ok(req(API + '/api/v1/models/%s/schema' % model))
    oa = d.get('openapi') or {}
    return oa


def upload(path):
    b = uuid.uuid4().hex
    body = b''
    for name, val in (('uploadPath', 'zelva'), ('fileName', os.path.basename(path))):
        body += ('--%s\r\nContent-Disposition: form-data; name="%s"\r\n\r\n%s\r\n' % (b, name, val)).encode()
    body += ('--%s\r\nContent-Disposition: form-data; name="file"; filename="%s"\r\nContent-Type: %s\r\n\r\n' % (
        b, os.path.basename(path), mimetypes.guess_type(path)[0] or 'application/octet-stream')).encode() + open(path, 'rb').read() + ('\r\n--%s--\r\n' % b).encode()
    d = ok(req(UP + '/api/file-stream-upload', body, {'Content-Type': 'multipart/form-data; boundary=' + b}, 'POST'))
    return d['downloadUrl']


def run(model, inp, out, poll=8, timeout=1200):
    d = ok(req(API + '/api/v1/jobs/createTask', json.dumps({'model': model, 'input': inp}).encode(), {'Content-Type': 'application/json'}, 'POST'))
    tid = d['taskId']; t0 = time.time()
    while time.time() - t0 < timeout:
        time.sleep(poll)
        r = ok(req(API + '/api/v1/jobs/recordInfo?taskId=' + tid))
        st = (r.get('state') or '').lower()
        if st in ('success', 'succeeded', 'completed'):
            res = r.get('resultJson'); res = json.loads(res) if isinstance(res, str) else (res or {})
            urls = res.get('resultUrls') or res.get('result_urls') or []
            if not urls: sys.exit('no result url: %s' % json.dumps(r)[:400])
            os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
            urllib.request.urlretrieve(urls[0], out)
            return dict(taskId=tid, file=out, cost=r.get('costTime'), credits=r.get('creditsConsumed'))
        if st in ('fail', 'failed', 'error'):
            sys.exit('task failed: %s' % (r.get('failMsg') or json.dumps(r)[:400]))
    sys.exit('timed out waiting for %s' % tid)


if __name__ == '__main__':
    a = sys.argv[1:]
    if not a: sys.exit(__doc__)
    c = a[0]
    if c == 'balance': print('credits:', balance())
    elif c == 'models':
        for m, p in models(a[1]): print('%-55s %s' % (m, p[:160]))
    elif c == 'schema':
        oa = schema(a[1]); print(json.dumps(oa.get('components', {}).get('schemas', oa), indent=1)[:6000])
    elif c == 'upload': print(upload(a[1]))
    elif c == 'run': print(json.dumps(run(a[1], json.load(open(a[2])), a[3])))
    else: sys.exit(__doc__)
