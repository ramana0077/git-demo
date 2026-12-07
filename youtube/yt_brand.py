#!/usr/bin/env python3
"""Set a channel's branding through the YouTube API (after the owner has created the channel and approved the uploader).
  YT_CHANNEL=brunt python3 youtube/yt_brand.py brunt/channel_branding.json [--dry-run]
Sets what the API allows: description, keywords, country, default language, banner, video watermark.
NOT possible through the API (owner does these in YouTube): create the channel, the @handle, the profile picture,
phone verification, approving the sign-in. Refuses to run if the signed-in channel is not the one in the config."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
cfg_p = sys.argv[1]; dry = '--dry-run' in sys.argv; cfg = json.load(open(cfg_p)); base = os.path.dirname(os.path.abspath(cfg_p))
for k in ('banner', 'watermark'):
    if cfg.get(k): cfg[k] = os.path.join(base, cfg[k]); assert os.path.exists(cfg[k]), cfg[k] + ' missing'
print('plan:', {k: (v if k not in ('description',) else v[:60] + '...') for k, v in cfg.items()})
if dry: sys.exit(0)
from yt_publish import youtube
from googleapiclient.http import MediaFileUpload
yt = youtube(); me = yt.channels().list(part='snippet,brandingSettings', mine=True).execute()['items'][0]
got = me['snippet'].get('customUrl', '')
if got.lower().lstrip('@') != cfg['channel_handle'].lower().lstrip('@'): sys.exit(f"✗ signed in as {got or me['snippet']['title']}, not {cfg['channel_handle']}: nothing changed")
bs = me['brandingSettings']; ch = bs.setdefault('channel', {})
ch.update(description=cfg['description'], keywords=' '.join('"%s"' % k if ' ' in k else k for k in cfg['keywords']),
          country=cfg['country'], defaultLanguage=cfg['language'])
if cfg.get('banner'):
    url = yt.channelBanners().insert(media_body=MediaFileUpload(cfg['banner'], mimetype='image/jpeg')).execute()['url']
    bs.setdefault('image', {})['bannerExternalUrl'] = url; print('✓ banner uploaded')
yt.channels().update(part='brandingSettings', body=dict(id=me['id'], brandingSettings=bs)).execute(); print('✓ description, keywords, country, language')
if cfg.get('watermark'):   # sent directly: the client library crashes on the empty 204 reply
    import urllib.request, uuid
    from yt_auth import access_token
    meta = json.dumps(dict(timing=dict(type='offsetFromStart', offsetMs=0), position=dict(type='corner', cornerPosition='bottomRight'))).encode()
    b = uuid.uuid4().hex.encode(); img = open(cfg['watermark'], 'rb').read()
    body = b'--' + b + b'\r\nContent-Type: application/json; charset=UTF-8\r\n\r\n' + meta + b'\r\n--' + b + b'\r\nContent-Type: image/png\r\n\r\n' + img + b'\r\n--' + b + b'--\r\n'
    r = urllib.request.Request('https://www.googleapis.com/upload/youtube/v3/watermarks/set?uploadType=multipart&channelId=' + me['id'], body,
                               {'Authorization': 'Bearer ' + access_token(), 'Content-Type': 'multipart/related; boundary=' + b.decode()})
    with urllib.request.urlopen(r, timeout=60) as f: print('✓ watermark (HTTP %d)' % f.status)
print('Still yours in YouTube: profile picture (upload_pack/2_profile_picture_800x800.jpg) and the @handle, if not set yet.')
