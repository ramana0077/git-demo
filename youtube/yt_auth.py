# YouTube sign-in helpers shared by yt_publish.py and yt_readonly.py.
#
# Two ways to supply the OAuth client secret ("the app's ID card"):
#   1. Basic auth via the network proxy (preferred): the environment has a network secret for
#      oauth2.googleapis.com of type Basic (username = client ID, password = client secret).
#      We send a placeholder Basic header and the proxy swaps in the real one, so the secret
#      never exists inside the session.
#   2. File fallback: youtube/client_secret_desktop.json (never committed, never printed).
# The client ID is not secret (it appears in every sign-in link), so it is kept in oauth_client.json.
import base64, json, os, time, urllib.parse, urllib.request
HERE = os.path.dirname(os.path.abspath(__file__))
os.environ.setdefault('YT_CHANNEL', 'brunt')   # Brunt Films studio: this repo only ever signs in to Brunt Films
TOKEN = os.path.join(HERE, 'token%s.json' % ('_' + os.environ['YT_CHANNEL'] if os.environ.get('YT_CHANNEL') else ''))   # YT_CHANNEL=brunt -> token_brunt.json: one sign-in per channel
DESKTOP = os.path.join(HERE, 'client_secret_desktop.json')
CLIENT = os.path.join(HERE, 'oauth_client.json')
TOKEN_URI = 'https://oauth2.googleapis.com/token'
_cache = {'value': None, 'exp': 0}

def client():
    """(client_id, client_secret or None). None means: let the proxy add it (Basic auth)."""
    if os.path.exists(DESKTOP):
        c = json.load(open(DESKTOP)); c = c.get('installed') or c
        return c['client_id'], c['client_secret']
    if os.path.exists(CLIENT): return json.load(open(CLIENT))['client_id'], None
    raise SystemExit('no OAuth client: add youtube/oauth_client.json (client ID) or client_secret_desktop.json')

def token_post(data, client_id=None, secret=None):
    """POST to Google's token endpoint with client authentication (body or proxy-filled Basic header)."""
    cid, sec = (client_id, secret) if client_id else client()
    headers = {'Content-Type': 'application/x-www-form-urlencoded'}
    if sec: data = dict(data, client_id=cid, client_secret=sec)
    else: headers['Authorization'] = 'Basic ' + base64.b64encode(f'{cid}:proxy-injected'.encode()).decode()   # replaced by the proxy
    try: return json.load(urllib.request.urlopen(urllib.request.Request(TOKEN_URI, urllib.parse.urlencode(data).encode(), headers), timeout=30))
    except urllib.error.HTTPError as e:
        err = json.load(e).get('error', 'unknown')
        if err == 'invalid_client' and not sec: raise SystemExit('Google rejected the app ID: the Basic network secret for oauth2.googleapis.com is missing or wrong in this environment.')
        raise SystemExit(f'sign-in request failed: {err}')

def access_token():
    """A fresh 1-hour access token from the saved sign-in (token.json holds no client secret in proxy mode)."""
    if _cache['value'] and time.time() < _cache['exp'] - 120: return _cache['value']
    if not os.path.exists(TOKEN): raise SystemExit('not signed in: run  python3 yt_publish.py auth-desktop')
    t = json.load(open(TOKEN))
    r = token_post(dict(refresh_token=t['refresh_token'], grant_type='refresh_token'), t.get('client_id'), t.get('client_secret'))
    _cache.update(value=r['access_token'], exp=time.time() + r.get('expires_in', 3600)); return _cache['value']

def signout(local_only=False, dry_run=False):
    """Sign this tool out of YouTube.
    local_only=False: revoke the sign-in with Google (cancels the app's access everywhere, all sessions), then delete token.json.
    local_only=True : only delete this session's token.json (other sessions keep their sign-in)."""
    if not os.path.exists(TOKEN): print('Not signed in in this session (no token.json).'); return
    if dry_run:
        print('Dry run: would ' + ('delete token.json only.' if local_only else 'revoke the sign-in with Google (all sessions) and delete token.json.')); return
    if not local_only:
        t = json.load(open(TOKEN))
        try:
            urllib.request.urlopen(urllib.request.Request('https://oauth2.googleapis.com/revoke', urllib.parse.urlencode(dict(token=t['refresh_token'])).encode(), {'Content-Type': 'application/x-www-form-urlencoded'}), timeout=30)
            print('✓ Google revoked the sign-in: the app no longer has access to the channel (in any session).')
        except urllib.error.HTTPError as e:
            err = json.load(e).get('error', 'unknown')
            if err != 'invalid_token': raise SystemExit(f'revoke failed ({err}); token.json kept. Remove access manually: myaccount.google.com/permissions')
            print('• Google says this sign-in was already cancelled.')
    os.remove(TOKEN); _cache.update(value=None, exp=0)
    print('✓ token.json deleted from this session.')
