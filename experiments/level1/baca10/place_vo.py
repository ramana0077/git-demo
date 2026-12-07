"""place_vo.py: picture-led narration (owner's rule, 6 Dec 2026). Each take's 'vo' list in story.json says where a recorded
line starts on the picture timeline; nothing is sped up, slowed down or trimmed. Writes vo.wav (length = picture),
words.json ([start, end, word], absolute seconds, from each take's ElevenLabs alignment) and lines.json.
Checks: lines never overlap; every line ends inside the picture."""
import json, subprocess
import numpy as np
SR = 44100
S = json.load(open('story.json'))
import tl9; S = tl9.real_story(S); total = S['takes'][-1]['t1']   # real clip lengths (every frame kept)
def pcm(f):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', 'vo/%s.mp3' % f, '-f', 's16le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.int16).astype(np.float32) / 32768
def words(f, t):
    a = json.load(open('vo/%s.json' % f)); W = []; cur = ''; s = e = None; inside = False
    for ch, a0, a1 in zip(a['characters'], a['character_start_times_seconds'], a['character_end_times_seconds']):
        if ch == '[': inside = True; continue
        if ch == ']': inside = False; continue
        if inside: continue
        if ch.isspace():
            if cur and s is not None: W.append([round(t + s, 3), round(t + max(e, s + 0.05), 3), cur])
            cur = ''; s = None; continue
        if s is None and ch.isalnum(): s = a0
        cur += ch
        if ch.isalnum() or ch == "'": e = a1
    if cur and s is not None: W.append([round(t + s, 3), round(t + max(e, s + 0.05), 3), cur])
    return W
spk = {l.split(': ', 1)[1]: l.split(': ', 1)[0] for l in open('script.txt').read().strip().split('\n')}
txt = [l.split(': ', 1) for l in open('script.txt').read().strip().split('\n')]
out = np.zeros(int((total + 0.5) * SR), np.float32); Wall = []; lines = []
for tk in S['takes']:
    for f, t in tk['vo']:
        a = pcm(f); i = int(t * SR); out[i:i + len(a)] += a[:len(out) - i]
        w = words(f, t); Wall += w
        n = int(f[1:3]) if f.startswith('N') else (6 if f == 'COWBOY' else 5) + (2 if f == 'COWBOY' else 0)
        n = {'ELFEGO': 5, 'COWBOY': 8}.get(f, n)
        lines.append(dict(speaker=txt[n - 1][0], text=txt[n - 1][1], start=w[0][0], end=w[-1][1], take=tk['name'], file=f))
lines.sort(key=lambda x: x['start'])
for a, b in zip(lines, lines[1:]): assert a['end'] <= b['start'] - 0.1, ('overlap', a['file'], b['file'])
assert lines[-1]['end'] <= total, 'last line runs past the picture'
import wave
with wave.open('vo.wav', 'wb') as wf:
    wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(SR); wf.writeframes((np.clip(out, -1, 1) * 32767).astype(np.int16).tobytes())
json.dump(sorted(Wall), open('words.json', 'w'), indent=0); json.dump(lines, open('lines.json', 'w'), indent=1)
for l in lines: print('%6.2f-%6.2f %-3s %s' % (l['start'], l['end'], l['take'], l['text']))
print('picture %.1f s, speech %.1f s' % (total, sum(l['end'] - l['start'] for l in lines)))
