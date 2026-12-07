#!/usr/bin/env python3
"""Brunt Films YouTube publisher: one approval, then everything in the manifest is uploaded.

  python3 yt_publish.py auth                      # one-time per session: Google sign-in (device code)
  python3 yt_publish.py check   MANIFEST          # validate files + metadata, print the plan (uploads nothing)
  python3 yt_publish.py publish MANIFEST --start 2026-11-28T17:00:00Z [--yes]
                                                  # upload episode + Shorts, schedule them, captions, thumbnail,
                                                  # playlist, comments. Safe to re-run: finished steps are skipped.
  python3 yt_publish.py status  MANIFEST          # show what is uploaded and the YouTube links

Credentials: client_secret.json (OAuth client, type "TVs and Limited Input devices") must sit next to this file.
The refresh token is written to token.json (chmod 600) in this folder. Neither is ever printed.
"""
import argparse, datetime as dt, json, os, re, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
SECRET = os.path.join(HERE, 'client_secret.json'); from yt_auth import TOKEN   # YT_CHANNEL=brunt -> token_brunt.json: one sign-in per channel
SCOPES = ['https://www.googleapis.com/auth/youtube.upload', 'https://www.googleapis.com/auth/youtube']   # device sign-in rejects youtube.force-ssl
# Quota cost per call (default daily quota 10,000 units)
COST = dict(insert=1600, captions=400, thumbnail=50, playlist=50, comment=50, list=1)

def die(msg): print('✗ ' + msg); sys.exit(1)

# ---------- auth ----------
def device_auth():
    import urllib.request, urllib.parse
    if not os.path.exists(SECRET): die('client_secret.json missing (see README.md, step 1).')
    c = json.load(open(SECRET)); c = c.get('installed') or c.get('web') or c
    post = lambda url, data: json.load(urllib.request.urlopen(urllib.request.Request(url, urllib.parse.urlencode(data).encode()), timeout=30))
    d = post('https://oauth2.googleapis.com/device/code', dict(client_id=c['client_id'], scope=' '.join(SCOPES)))
    print(f"\n  On your phone or computer open:  {d['verification_url']}\n  and enter the code:              {d['user_code']}\n  (choose the Brunt Films channel)\n")
    t0 = time.time()
    while time.time() - t0 < d['expires_in']:
        time.sleep(d.get('interval', 5))
        try:
            tok = post('https://oauth2.googleapis.com/token', dict(client_id=c['client_id'], client_secret=c['client_secret'], device_code=d['device_code'], grant_type='urn:ietf:params:oauth:grant-type:device_code'))
        except urllib.error.HTTPError as e:
            err = json.load(e).get('error')
            if err in ('authorization_pending', 'slow_down'): continue
            die(f'sign-in failed: {err}')
        json.dump(dict(refresh_token=tok['refresh_token'], client_id=c['client_id'], client_secret=c['client_secret'], token_uri='https://oauth2.googleapis.com/token', scopes=SCOPES), open(TOKEN, 'w'))
        os.chmod(TOKEN, 0o600); print('✓ signed in; token saved.'); return
    die('code expired; run auth again.')

# ---------- desktop sign-in (adds youtube.force-ssl: subtitles + comments) ----------
DESKTOP = os.path.join(HERE, 'client_secret_desktop.json'); PKCE = os.path.join(HERE, '.pkce.json')
SCOPES_FULL = (['https://www.googleapis.com/auth/drive.file'] if os.environ.get('YT_CHANNEL') == 'brunt_drive'   # Drive-only sign-in (personal account) for backups
               else SCOPES + ['https://www.googleapis.com/auth/youtube.force-ssl'])   # YouTube sign-in (Brunt Films channel)
REDIRECT = 'http://localhost:8765/'
def desktop_start():
    import secrets, hashlib, base64, urllib.parse
    from yt_auth import client
    cid, _ = client()
    ver = secrets.token_urlsafe(64); state = secrets.token_urlsafe(16)
    ch = base64.urlsafe_b64encode(hashlib.sha256(ver.encode()).digest()).rstrip(b'=').decode()
    json.dump(dict(verifier=ver, state=state), open(PKCE, 'w')); os.chmod(PKCE, 0o600)
    q = dict(client_id=cid, redirect_uri=REDIRECT, response_type='code', scope=' '.join(SCOPES_FULL), access_type='offline', prompt='consent', code_challenge=ch, code_challenge_method='S256', state=state)
    print('\n  Open this link and approve:\n\n  https://accounts.google.com/o/oauth2/v2/auth?' + urllib.parse.urlencode(q) + '\n')
def desktop_finish(url):
    import urllib.parse
    from yt_auth import client, token_post
    q = urllib.parse.parse_qs(urllib.parse.urlparse(url).query); p = json.load(open(PKCE))
    if q.get('error'): die(f"sign-in refused: {q['error'][0]}")
    if q.get('state', [''])[0] != p['state']: die('state mismatch: start again with  auth-desktop')
    cid, sec = client()
    tok = token_post(dict(code=q['code'][0], code_verifier=p['verifier'], grant_type='authorization_code', redirect_uri=REDIRECT), cid, sec)
    missing = [x.rsplit('/', 1)[-1] for x in SCOPES_FULL if x not in tok.get('scope', '')]
    if missing: die('signed in, but not every permission was granted (' + ', '.join(missing) + '): tick every box on the consent page.')
    saved = dict(refresh_token=tok['refresh_token'], client_id=cid, token_uri='https://oauth2.googleapis.com/token', scopes=SCOPES_FULL)
    if sec: saved['client_secret'] = sec          # file fallback only; proxy mode stores no client secret
    json.dump(saved, open(TOKEN, 'w')); os.chmod(TOKEN, 0o600); os.remove(PKCE)
    if os.environ.get('YT_CHANNEL') == 'brunt_drive': print('✓ Drive backup sign-in saved as', os.path.basename(TOKEN)); return
    try:
        me = youtube().channels().list(part='snippet', mine=True).execute().get('items', [])
        print('  signed-in channel: ' + (f"{me[0]['snippet']['title']} ({me[0]['snippet'].get('customUrl', '')})" if me else 'none'), '-> saved as', os.path.basename(TOKEN))
    except Exception as e: print('  (could not read the channel name:', e, ')')
    print('✓ signed in with subtitles + comments permission (' + ('client file' if sec else 'Basic auth via the network proxy') + '); token saved.' + ('' if 'refresh_token_expires_in' not in tok else f"  ⚠ expires in {tok['refresh_token_expires_in']//3600} h: app is still in Testing"))

def captions_only(path):
    from googleapiclient.http import MediaFileUpload
    m = json.load(open(path)); state_p = path.replace('.json', '_state.json'); st = json.load(open(state_p)); yt = youtube()
    for u in m['uploads']:
        s = st.get(u['key'], {})
        if not u.get('captions') or s.get('captions') or not s.get('upload'): continue
        s['captions'] = yt.captions().insert(part='snippet', body=dict(snippet=dict(videoId=s['upload'], language='en', name='English')), media_body=MediaFileUpload(u['captions'], mimetype='application/octet-stream')).execute()['id']
        json.dump(st, open(state_p, 'w'), indent=1); print(f"  ✓ {u['key']}: subtitles uploaded")

def youtube():
    from google.oauth2.credentials import Credentials
    from google.auth.transport.requests import Request
    from googleapiclient.discovery import build
    if not os.path.exists(TOKEN): die('not signed in: run  python3 yt_publish.py auth-desktop')
    from yt_auth import access_token
    cr = Credentials(token=access_token())   # fresh 1-hour token; refreshed per run (works with proxy Basic auth or the client file)
    return build('youtube', 'v3', credentials=cr, cache_discovery=False)

# ---------- manifest checks ----------
def yt_tag_len(tags): return sum(len(t) + (2 if ' ' in t else 0) for t in tags) + max(0, len(tags) - 1)

def check(m, quiet=False):
    root = os.path.dirname(HERE)   # manifest paths are relative to the repo root (survives renaming the repo)
    for u in m['uploads']:
        for k in ('file', 'captions', 'thumbnail'):
            if u.get(k) and not os.path.isabs(u[k]): u[k] = os.path.join(root, u[k])
    probs, warns, units = [], [], 0
    for u in m['uploads']:
        k = u['key']
        if not os.path.exists(u['file']): probs.append(f'{k}: video file missing: {u["file"]}')
        if not 1 <= len(u['title']) <= 100: probs.append(f'{k}: title must be 1–100 chars (is {len(u["title"])})')
        if re.search(r'[<>]', u['title'] + u['description']): probs.append(f'{k}: "<" or ">" not allowed in title/description')
        if len(u['description'].encode()) > 5000: probs.append(f'{k}: description over 5000 bytes')
        if yt_tag_len(u.get('tags', [])) > 500: probs.append(f'{k}: tags over 500 chars ({yt_tag_len(u["tags"])})')
        if '[' in u['description'] and u['kind'] == 'episode': warns.append(f'{k}: description still has a [PLACEHOLDER]: ' + ', '.join(sorted(set(re.findall(r"\[[A-Z0-9 ]+\]", u['description'])))))
        if u.get('captions') and not os.path.exists(u['captions']): probs.append(f'{k}: captions file missing')
        if u.get('thumbnail'):
            if not os.path.exists(u['thumbnail']): warns.append(f'{k}: no thumbnail file yet → YouTube will auto-pick a frame')
            elif os.path.getsize(u['thumbnail']) > 2_000_000: probs.append(f'{k}: thumbnail over 2 MB')
        units += COST['insert'] + COST['list'] + (COST['captions'] if u.get('captions') else 0) + (COST['thumbnail'] if u.get('thumbnail') and os.path.exists(u['thumbnail']) else 0) + (COST['playlist'] if u.get('playlist') else 0) + (COST['comment'] if u.get('comment') else 0)
    if units > 10000: warns.append(f'needs ~{units} quota units; the default daily quota is 10,000 → the tool will stop and resume tomorrow')
    if not quiet:
        print(f"Plan for {m['case']}  (~{units} of 10,000 daily quota units)")
        for u in m['uploads']:
            print(f"  • {u['key']:<10} {u['kind']:<8} {os.path.basename(u['file'])}\n      title: {u['title']}\n      when:  {u.get('publish_after_episode', 'episode time (--start)')}")
        for w in warns: print('  ⚠ ' + w)
        for p in probs: print('  ✗ ' + p)
        print('  ✓ ready' if not probs else f'  {len(probs)} problem(s) must be fixed first')
        print('  Still manual after upload: ' + '; '.join(m.get('manual_after_upload', [])))
    return probs

def when(start, rel):
    if not rel: return start
    n, unit = int(rel[1:-1]), rel[-1]; return start + (dt.timedelta(hours=n) if unit == 'h' else dt.timedelta(days=n))

# ---------- publish ----------
def publish(path, start, yes, private=False, public=False):
    from googleapiclient.http import MediaFileUpload
    from googleapiclient.errors import HttpError
    m = json.load(open(path)); state_p = path.replace('.json', '_state.json')
    st = json.load(open(state_p)) if os.path.exists(state_p) else {}
    save = lambda: json.dump(st, open(state_p, 'w'), indent=1)
    if check(m): die('fix the problems above first.')
    if private or public: start = None
    else:
        start = dt.datetime.fromisoformat(start.replace('Z', '+00:00'))
        if start < dt.datetime.now(dt.timezone.utc) + dt.timedelta(minutes=20): die('--start must be at least 20 minutes in the future (UTC).')
    if not yes and input(f'Upload {len(m["uploads"])} videos ' + ('as PRIVATE' if private else 'PUBLIC NOW' if public else f'going live {start:%Y-%m-%d %H:%M} UTC') + '. Type YES: ') != 'YES': die('cancelled.')
    yt = youtube(); D = m['defaults']
    if m.get('channel_handle'):   # never upload to the wrong channel: the signed-in channel must match the manifest
        me = yt.channels().list(part='snippet', mine=True).execute().get('items', [])
        got = me[0]['snippet'].get('customUrl', '') if me else ''
        if got.lower().lstrip('@') != m['channel_handle'].lower().lstrip('@'):
            die(f"signed in as {got or 'no channel'}, but this manifest is for {m['channel_handle']}. Use YT_CHANNEL=<name> with that channel's sign-in.")
        print(f"✓ channel check: {me[0]['snippet']['title']} ({got})")
    def step(k, name, fn):
        s = st.setdefault(k, {})
        if s.get(name): print(f'  ↷ {k}: {name} already done'); return s[name]
        try: r = fn(); s[name] = r or True; save(); print(f'  ✓ {k}: {name}'); return s[name]
        except HttpError as e:
            reason = e.error_details[0].get('reason') if getattr(e, 'error_details', None) else str(e)
            if 'quota' in str(reason).lower(): save(); die(f'daily quota used up during "{k}: {name}". Re-run tomorrow; finished steps are kept.')
            die(f'{k}: {name} failed: {reason}')
    ep_url = None
    for u in m['uploads']:
        k = u['key']; at = None if (private or public) else when(start, u.get('publish_after_episode'))
        desc = u['description'].replace('{EPISODE_URL}', ep_url or '')
        body = dict(snippet=dict(title=u['title'], description=desc, tags=u.get('tags', []), categoryId=u.get('category_id', '1'), defaultLanguage=D['language'], defaultAudioLanguage=D['language']),
                    status=dict(privacyStatus='public' if public else 'private', **({} if at is None else dict(publishAt=at.strftime('%Y-%m-%dT%H:%M:%SZ'))), selfDeclaredMadeForKids=D['made_for_kids'], containsSyntheticMedia=D['synthetic_media'], license=D['license'], embeddable=D['embeddable']))
        def up():
            req = yt.videos().insert(part='snippet,status', body=body, media_body=MediaFileUpload(u['file'], chunksize=8 << 20, resumable=True))
            resp = None
            while resp is None:
                s, resp = req.next_chunk()
                if s: print(f'      {k}: {int(s.progress() * 100)}%', end='\r')
            return resp['id']
        vid = step(k, 'upload', up)
        if u['kind'] == 'episode': ep_url = f'https://youtu.be/{vid}'
        if u.get('captions'):
          try: step(k, 'captions', lambda: yt.captions().insert(part='snippet', body=dict(snippet=dict(videoId=vid, language='en', name='English')), media_body=MediaFileUpload(u['captions'], mimetype='application/octet-stream')).execute()['id'])
          except SystemExit: print(f'  ⚠ {k}: subtitles not accepted with this sign-in → upload the .srt in Studio (Subtitles → Upload file)')
        if u.get('thumbnail') and os.path.exists(u['thumbnail']):
          try: step(k, 'thumbnail', lambda: yt.thumbnails().set(videoId=vid, media_body=MediaFileUpload(u['thumbnail'])).execute() and 'set')
          except SystemExit: print(f'  ⚠ {k}: thumbnail not accepted yet → will retry; or set it in Studio')
        if u.get('playlist'):
            def pl():
                pls = yt.playlists().list(part='snippet', mine=True, maxResults=50).execute().get('items', [])
                pid = next((p['id'] for p in pls if p['snippet']['title'] == u['playlist']), None) or yt.playlists().insert(part='snippet,status', body=dict(snippet=dict(title=u['playlist']), status=dict(privacyStatus='public'))).execute()['id']
                return yt.playlistItems().insert(part='snippet', body=dict(snippet=dict(playlistId=pid, resourceId=dict(kind='youtube#video', videoId=vid)))).execute()['id']
            step(k, 'playlist', pl)
        # verify YouTube kept our privacy/schedule (unaudited API projects can force uploads to stay private)
        def verify():
            s = yt.videos().list(part='status', id=vid).execute()['items'][0]['status']
            if public: return s['privacyStatus'] + (' (YouTube kept it private: unaudited API app)' if s['privacyStatus'] != 'public' else '')
            if private: return f"{s['privacyStatus']} (you publish it when ready)" + (' — upload status: ' + s.get('uploadStatus', '') if s.get('uploadStatus') else '')
            if s.get('publishAt') is None and s.get('privacyStatus') == 'private': return 'LOCKED_PRIVATE'
            return f"{s['privacyStatus']} → goes public {s.get('publishAt')}"
        print(f'      {k}: {step(k, "schedule_check", verify)}   https://youtu.be/{vid}')
    print('\nComments: YouTube only allows comments on public videos, so run  `publish ... --comments`  after the episode is live.')
    print('Manual (not possible through the API): ' + '; '.join(m.get('manual_after_upload', [])))

def comments(path):
    m = json.load(open(path)); state_p = path.replace('.json', '_state.json'); st = json.load(open(state_p)); yt = youtube()
    for u in m['uploads']:
        s = st.get(u['key'], {})
        if not u.get('comment') or s.get('comment') or not s.get('upload'): continue
        live = yt.videos().list(part='status', id=s['upload']).execute()['items'][0]['status']['privacyStatus'] == 'public'
        if not live: print(f"  … {u['key']}: not public yet, skipping"); continue
        s['comment'] = yt.commentThreads().insert(part='snippet', body=dict(snippet=dict(videoId=s['upload'], topLevelComment=dict(snippet=dict(textOriginal=u['comment']))))).execute()['id']
        json.dump(st, open(state_p, 'w'), indent=1); print(f"  ✓ {u['key']}: comment posted → pin it in Studio (Comments → ⋮ → Pin)")

def status(path):
    st_p = path.replace('.json', '_state.json'); st = json.load(open(st_p)) if os.path.exists(st_p) else {}
    for u in json.load(open(path))['uploads']:
        s = st.get(u['key'], {}); print(f"  {u['key']:<10} " + (f"https://youtu.be/{s['upload']}  " + ', '.join(k for k in s if k != 'upload') if s.get('upload') else 'not uploaded'))

if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('cmd', choices=['auth', 'auth-desktop', 'auth-desktop-finish', 'signout', 'captions', 'check', 'publish', 'status']); ap.add_argument('manifest', nargs='?')
    ap.add_argument('--start'); ap.add_argument('--yes', action='store_true'); ap.add_argument('--comments', action='store_true'); ap.add_argument('--private', action='store_true'); ap.add_argument('--public', action='store_true', help='public immediately: only on the owner\'s explicit say'); ap.add_argument('--local', action='store_true'); ap.add_argument('--dry-run', action='store_true'); a = ap.parse_args()
    if a.cmd == 'auth': die('the TV/device sign-in was retired on 26 Nov 2026: use  auth-desktop  then  auth-desktop-finish')
    elif a.cmd == 'auth-desktop': desktop_start()
    elif a.cmd == 'signout': __import__('yt_auth').signout(local_only=a.local, dry_run=a.dry_run)
    elif a.cmd == 'auth-desktop-finish': desktop_finish(a.manifest)
    elif a.cmd == 'captions': captions_only(a.manifest)
    elif a.cmd == 'check': sys.exit(1 if check(json.load(open(a.manifest))) else 0)
    elif a.cmd == 'status': status(a.manifest)
    elif a.comments: comments(a.manifest)
    else:
        if not a.start and not a.private and not a.public: die('use --private, --public (owner said so), or --start 2026-11-28T17:00:00Z to schedule')
        publish(a.manifest, a.start, a.yes, a.private, a.public)
