"""mix10.py (from mix9.py, v10 takes): vo.wav + music cues + effects -> mix.wav (-14 LUFS). Rulebook §5: a whoosh on every camera move (our signature
family: whoosh_fast / whoosh_slow / whoosh_orbit / portal / portal_out), foley on every prop, 4 music drop-outs (the count,
after the dynamite, the breakfast gag, before the verdict), music cues per act. Picture-led: times are picture times
(pins in story.json, words.json for spoken cues). Effects are placed by their loudest moment ('peak') or their start."""
import json, subprocess
import numpy as np
import tl9
S = tl9.real_story(json.load(open('story.json'))); W = json.load(open('words.json'))
P = {tk['name']: [p[0] for p in tk['pins']] for tk in S['takes']}
T0 = {tk['name']: tk['t0'] for tk in S['takes']}
END = S['takes'][-1]['t1']
def word(w, n=1): return [x for x in W if x[2].strip('.,?!').lower() == w][n - 1][0]
def pk(f):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-f', 's16le', '-ac', '1', '-ar', '22050', '-'], capture_output=True).stdout
    x = np.abs(np.frombuffer(raw, np.int16).astype(np.float32)); h = 220
    return int(np.argmax([x[i:i + h].mean() for i in range(0, len(x) - h, h)])) * h / 22050
# v10 effects, placed on picture times (take start T0 + the second the action happens in that clip; see strips in qa/)
def T(n, x): return T0[n] + x
FX = [('wind', 0.0, -16, 'start'), ('whoosh_slow', 0.05, -10, 'start'), ('whoosh_fast', T('H1', 2.0), -9, 'start'), ('portal', T('H1', 3.5), -6, 'peak'),
      ('portal_out', T('H1', 3.6), -9, 'start'), ('whoosh_slow', T('H1', 9.0), -12, 'start'),
      ('whoosh_fast', T('V1', 0.05), -9, 'start'), ('riders', T('V1', 2.0), -10, 'start'), ('whoosh_fast', T('V1', 2.5), -9, 'peak'), ('shot', T('V1', 3.1), -12, 'peak'), ('shot', T('V1', 3.6), -13, 'peak'),
      ('whoosh_fast', T('V1', 4.5), -9, 'peak'), ('whizz', T('V1', 4.7), -11, 'start'), ('whoosh_fast', T('V1', 6.5), -9, 'peak'), ('doorshut', T('V1', 9.6), -7, 'peak'),
      ('whoosh_fast', T('A1', 0.05), -10, 'start'), ('tinstar', T('A1', 3.3), -6, 'peak'), ('whoosh_fast', T('A1', 4.5), -8, 'peak'), ('grab', T('A1', 4.7), -7, 'start'),
      ('whoosh_fast', T('A1', 7.0), -8, 'peak'), ('gang', T('A1', 7.0), -9, 'start'), ('whoosh_orbit', T('A1', 9.8), -9, 'peak'),
      ('wind', T('C1', 0.0), -13, 'start'),
      ('shot', T('R1', 0.1), -2, 'peak'), ('whoosh_orbit', T('R1', 1.2), -8, 'peak'), ('horsefall', T('R1', 4.2), -6, 'peak'), ('whoosh_fast', T('R1', 5.2), -10, 'start'),
      ('coins', T('M1', 0.4), -5, 'peak'), ('whoosh_slow', T('M1', 2.0), -11, 'start'), ('whoosh_fast', T('M1', 4.5), -10, 'start'), ('riders', T('M1', 5.0), -13, 'start'), ('whoosh_fast', T('M1', 7.2), -9, 'peak'),
      ('whoosh_fast', T('S1', 0.0), -8, 'start'), ('whizz', T('S1', 0.4), -11, 'start'), ('doorslam', T('S1', 2.5), -6, 'peak'), ('shotwood', T('S1', 4.0), -3, 'peak'), ('bodyfall', T('S1', 4.4), -8, 'peak'),
      ('volley', T('S1', 6.0), -7, 'start'), ('whoosh_fast', T('S1', 8.5), -8, 'peak'), ('torch', T('S1', 9.0), -9, 'start'), ('dynamite', T('S1', 12.0), -3, 'peak'),
      ('wallhits', T('S3', 0.3), -12, 'start'), ('whoosh_orbit', T('S3', 4.2), -5, 'peak'), ('shot', T('S3', 7.5), -6, 'peak'),
      ('rooster', T('D1', 0.1), -13, 'start'), ('sniff', T('D1', 0.5), -8, 'start'), ('whoosh_fast', T('D1', 1.95), -10, 'peak'), ('tortilla', T('D1', 2.3), -6, 'start'), ('sizzle', T('D1', 2.0), -14, 'start'),
      ('creak', T('D1', 7.6), -9, 'start'), ('whoosh_slow', T('D1', 8.0), -12, 'start'),
      ('murmur', T('J1', 0.3), -13, 'start'), ('whoosh_slow', T('J1', 0.05), -12, 'start'), ('whoosh_fast', T('J1', 2.0), -10, 'peak'), ('whoosh_fast', T('J1', 4.5), -10, 'peak'), ('whoosh_slow', T('J1', 7.5), -12, 'start')]
# music (cue, at, from, to, fade_out); the gaps between cues are the 4 drop-outs: the count, before the dynamite, the breakfast gag, before the verdict
SD = word('self-defense') - 0.5; TH = word('thirty-three') - 0.4
MU = [('A', 0.0, 0.0, T0['C1'] + 0.1, 0.5),
      ('C', T('R1', 0.6), 0.0, T('S1', 12.0) + 0.05 - T('R1', 0.6), 0.15),
      ('D', T('S3', 0.9), 0.0, T0['D1'] - T('S3', 0.9), 0.6),
      ('E', TH, 0.0, SD - TH, 0.4),
      ('E', word('guilty') + 0.4, SD - TH, SD - TH + END - word('guilty') - 0.4, 1.2)]
inp = ['-i', 'vo.wav']; f = []; n = 1; mus = []; fx = []
for c, at, a, b, fo in MU:
    inp += ['-i', 'music/cue_%s.mp3' % c]; d = b - a
    f.append('[%d:a]atrim=%.3f:%.3f,asetpts=PTS-STARTPTS,aresample=44100,aformat=channel_layouts=stereo,afade=t=in:d=0.08,afade=t=out:st=%.3f:d=%.3f,adelay=%d|%d[m%d]' % (n, a, b, max(0, d - fo), fo, at * 1000, at * 1000, n)); mus.append('[m%d]' % n); n += 1
for name, t, g, mode in FX:
    p = 'sfx/%s.mp3' % name; st = t - (pk(p) if mode == 'peak' else 0); cut = max(0, -st); st = max(0, st)
    inp += ['-i', p]
    f.append('[%d:a]atrim=start=%.3f,asetpts=PTS-STARTPTS,aresample=44100,aformat=channel_layouts=stereo,volume=%ddB,adelay=%d|%d[x%d]' % (n, cut, g, st * 1000, st * 1000, n)); fx.append('[x%d]' % n); n += 1
f.append('[0:a]aresample=44100,aformat=channel_layouts=stereo,asplit=3[v][k1][k2]')
f.append('%samix=inputs=%d:normalize=0,volume=-14dB[mus]' % (''.join(mus), len(mus)))
f.append('%samix=inputs=%d:normalize=0[fx]' % (''.join(fx), len(fx)))
f.append('[mus][k1]sidechaincompress=threshold=0.02:ratio=8:attack=15:release=350:makeup=1[md]')
f.append('[fx][k2]sidechaincompress=threshold=0.03:ratio=3:attack=10:release=250:makeup=1[fd]')
f.append('[v][md][fd]amix=inputs=3:normalize=0,atrim=0:%.3f,afade=t=out:st=%.3f:d=0.6,loudnorm=I=-14:TP=-2.0:LRA=11[out]' % (END, END - 0.6))
subprocess.run(['ffmpeg', '-v', 'error', '-y'] + inp + ['-filter_complex', ';'.join(f), '-map', '[out]', '-ar', '44100', 'mix.wav'], check=True)
r = subprocess.run(['ffmpeg', '-i', 'mix.wav', '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr
print('mix.wav', [l.strip() for l in r.splitlines() if l.strip().startswith(('I:', 'LRA:'))][-2:])
