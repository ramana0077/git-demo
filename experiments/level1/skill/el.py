"""el.py: small ElevenLabs helper (the proxy adds the key; never put a key here).
  tts <voice_id> <text> <out.mp3> [model] [stability] [speed]  -> out.mp3 + out.json (character alignment)
  stt <audio> <out.json>                                       -> words with times (scribe)
  sfx <prompt> <seconds> <out.mp3>
  music <prompt> <seconds> <out.mp3>"""
import sys, json, base64, urllib.request, urllib.error
API = 'https://api.elevenlabs.io'
def req(path, body=None, files=None, raw=False):
    if files:
        bnd = 'elbnd7d2f'; parts = []
        for k, v in (body or {}).items(): parts.append(('--%s\r\nContent-Disposition: form-data; name="%s"\r\n\r\n%s\r\n' % (bnd, k, v)).encode())
        for k, p in files.items():
            parts.append(('--%s\r\nContent-Disposition: form-data; name="%s"; filename="a.mp3"\r\nContent-Type: audio/mpeg\r\n\r\n' % (bnd, k)).encode() + open(p, 'rb').read() + b'\r\n')
        data = b''.join(parts) + ('--%s--\r\n' % bnd).encode(); ct = 'multipart/form-data; boundary=' + bnd
    else:
        data = json.dumps(body).encode() if body is not None else None; ct = 'application/json'
    r = urllib.request.Request(API + path, data=data, headers={'Content-Type': ct, 'xi-api-key': 'proxy-injected'})
    try: b = urllib.request.urlopen(r, timeout=600).read()
    except urllib.error.HTTPError as e: raise SystemExit('%s %s' % (e.code, e.read()[:400]))
    return b if raw else json.loads(b)
def tts(voice, text, out, model='eleven_v3', stability=0.5, speed=1.0, seed=None, prev=None, nxt=None):
    vs = dict(stability=float(stability), similarity_boost=0.8, speed=float(speed))
    body = dict(text=text, model_id=model, voice_settings=vs, output_format='mp3_44100_128')
    if seed is not None: body['seed'] = int(seed)
    if prev and model != 'eleven_v3': body['previous_text'] = prev
    if nxt and model != 'eleven_v3': body['next_text'] = nxt
    d = req('/v1/text-to-speech/%s/with-timestamps?output_format=mp3_44100_128' % voice, body)
    open(out, 'wb').write(base64.b64decode(d['audio_base64']))
    json.dump(d.get('normalized_alignment') or d.get('alignment'), open(out.rsplit('.', 1)[0] + '.json', 'w'))
    return out
def stt(audio, out):
    d = req('/v1/speech-to-text', dict(model_id='scribe_v1', timestamps_granularity='word', tag_audio_events='false'), files={'file': audio})
    json.dump(d, open(out, 'w'), indent=0); return d
def sfx(prompt, sec, out):
    b = req('/v1/sound-generation', dict(text=prompt, duration_seconds=float(sec), prompt_influence=0.5), raw=True); open(out, 'wb').write(b); return out
def music(prompt, sec, out):
    b = req('/v1/music?output_format=mp3_44100_128', dict(prompt=prompt, music_length_ms=int(float(sec) * 1000)), raw=True); open(out, 'wb').write(b); return out
if __name__ == '__main__':
    c, a = sys.argv[1], sys.argv[2:]
    if c == 'tts': print(tts(*a))
    elif c == 'stt': d = stt(*a); print(d.get('text'))
    elif c == 'sfx': print(sfx(*a))
    elif c == 'music': print(music(*a))
