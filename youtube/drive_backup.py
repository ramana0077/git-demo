#!/usr/bin/env python3
"""Back up Brunt Films files that git cannot hold (videos, audio, clips, libraries) to Google Drive, folder "Brunt Films".

  python3 youtube/drive_backup.py backup/<name>.json [--dry-run]

Uses the Brunt sign-in (youtube/token_brunt.json) with Drive permission 'drive.file': the app sees ONLY the files it created.
Config: "root": "root" (My Drive) or a folder ID; "folder": "Brunt Films/Short 001 ..." (nested path, created as needed);
"base": optional folder the relative paths start from (default: this repo).
Big files go up with Drive's resumable upload (the Drive connector stops at ~3 MB). Safe to re-run: a file already in
the case folder with the same size and checksum is skipped. The backup config lists what to keep:
  {"root": "<Drive folder ID>", "folder": "Case 004 · The Cold Man",
   "files": ["path", ...],                                 # copied as they are
   "zips": {"voices_ep004.zip": ["glob", ...], ...}}       # bundled (keeps folders), e.g. every voice line and the music
"""
import glob, hashlib, json, os, sys, tempfile, urllib.parse, urllib.request, zipfile
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(HERE)
sys.path.insert(0, HERE)
os.environ['YT_CHANNEL'] = 'brunt_drive'   # separate Drive-only sign-in: youtube/token_brunt_drive.json (say 'sign in Brunt Drive')
from yt_auth import access_token
API, UP = 'https://www.googleapis.com/drive/v3', 'https://www.googleapis.com/upload/drive/v3'
CHUNK = 16 * 1024 * 1024
FOLDER = 'application/vnd.google-apps.folder'

def call(method, url, body=None, headers=None, raw=None):
    h = {'Authorization': 'Bearer ' + access_token(), **(headers or {})}
    data = raw if raw is not None else (json.dumps(body).encode() if body is not None else None)
    if body is not None: h['Content-Type'] = 'application/json; charset=UTF-8'
    req = urllib.request.Request(url, data=data, headers=h, method=method)
    try: return urllib.request.urlopen(req, timeout=300)
    except urllib.error.HTTPError as e:
        if e.code == 308: return e   # resumable upload: chunk received, keep going
        msg = e.read().decode(errors='replace')
        if 'accessNotConfigured' in msg or 'has not been used' in msg: raise SystemExit('Drive API is off for the app: enable it once at console.cloud.google.com → APIs & Services → Library → Google Drive API (same project as the YouTube app).')
        if e.code in (401, 403) and ('insufficient' in msg.lower() or 'scope' in msg.lower()): raise SystemExit('The sign-in has no Drive permission: run  YT_CHANNEL=brunt_drive python3 youtube/yt_publish.py auth-desktop  again and tick the box.')
        if e.code == 404: raise SystemExit(f'Drive says not found ({url.split("?")[0]}): the app can only see folders it created itself')
        raise SystemExit(f'Drive error {e.code}: {msg[:300]}')
j = lambda r: json.load(r)
q = lambda s: urllib.parse.quote(s, safe='')

def find(parent, name, folder=False):
    cond = f"name = '{name.replace(chr(39), chr(92) + chr(39))}' and '{parent}' in parents and trashed = false" + (f" and mimeType = '{FOLDER}'" if folder else '')
    r = j(call('GET', f'{API}/files?q={q(cond)}&fields=files(id,name,size,md5Checksum)&supportsAllDrives=true&includeItemsFromAllDrives=true'))['files']
    return r[0] if r else None

def ensure_folder(parent, name, dry):
    f = find(parent, name, folder=True)
    if f or dry: return (f or {}).get('id', '(new folder)')
    return j(call('POST', f'{API}/files?supportsAllDrives=true&fields=id', dict(name=name, mimeType=FOLDER, parents=[parent])))['id']

def md5(path):
    h = hashlib.md5()
    with open(path, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''): h.update(b)
    return h.hexdigest()

def upload(parent, path, name, dry):
    size = os.path.getsize(path); old = find(parent, name) if not parent.startswith('(') else None
    if old and int(old.get('size', -1)) == size and old.get('md5Checksum') == md5(path): print(f'  = {name} (already backed up)'); return 'same'
    if dry: print(f"  ↑ {name}  {size / 1e6:.1f} MB" + ('  (replaces older copy)' if old else '')); return 'dry'
    if old: url, meth, meta = f"{UP}/files/{old['id']}?uploadType=resumable&supportsAllDrives=true", 'PATCH', dict(name=name)
    else: url, meth, meta = f'{UP}/files?uploadType=resumable&supportsAllDrives=true', 'POST', dict(name=name, parents=[parent])
    loc = call(meth, url, meta, {'X-Upload-Content-Length': str(size)}).headers['Location']
    with open(path, 'rb') as f:
        sent = 0
        while sent < size:
            b = f.read(CHUNK); end = sent + len(b) - 1
            call('PUT', loc, headers={'Content-Range': f'bytes {sent}-{end}/{size}', 'Content-Length': str(len(b))}, raw=b)
            sent = end + 1; print(f'\r  ↑ {name}  {sent * 100 // size}%', end='', flush=True)
    print(f'\r  ✓ {name}  {size / 1e6:.1f} MB      '); return 'up'

def run(cfg_path, dry=False):
    c = json.load(open(cfg_path)); B = c.get('base', REPO); P = lambda p: p if os.path.isabs(p) else os.path.join(B, p)
    print(f"Drive backup → {c['folder']}" + ('  (dry run)' if dry else ''))
    dest = c['root']
    for part in c['folder'].split('/'): dest = ensure_folder(dest, part, dry) if not dest.startswith('(') else dest
    n = dict(up=0, same=0, dry=0, missing=0)
    for p in c.get('files', []):
        if not os.path.exists(P(p)): print(f'  ✗ missing: {p}'); n['missing'] += 1; continue
        n[upload(dest, P(p), os.path.basename(p), dry)] += 1
    with tempfile.TemporaryDirectory() as tmp:
        for zname, globs in c.get('zips', {}).items():
            files = sorted({f for g in globs for f in glob.glob(P(g), recursive=True) if os.path.isfile(f)})
            if not files: print(f'  ✗ nothing matched for {zname}'); n['missing'] += 1; continue
            zp = os.path.join(tmp, zname)
            with zipfile.ZipFile(zp, 'w', zipfile.ZIP_DEFLATED, compresslevel=6) as z:
                for f in files: z.write(f, os.path.relpath(f, B) if f.startswith(B) else os.path.basename(f))
            n[upload(dest, zp, zname, dry)] += 1
    print(f"Backup: {n['up']} uploaded, {n['same']} already there" + (f", {n['dry']} to upload" if dry else '') + (f", {n['missing']} MISSING" if n['missing'] else ''))
    return n

if __name__ == '__main__':
    a = sys.argv[1:]
    if not a: print(__doc__); sys.exit(0)
    sys.exit(1 if run(a[0], '--dry-run' in a)['missing'] else 0)
