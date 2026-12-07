"""mix9.py: vo.wav + music cues + effects -> mix.wav (-14 LUFS). Rulebook §5: a whoosh on every camera move (our signature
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
ORBIT = json.load(open('orbit.json')) if __import__('os').path.exists('orbit.json') else {'S3': T0['S3'] + 3.2, 'R1': T0['R1'] + 1.0, 'F1': T0['F1'] + 2.4}   # peak times of the whip moves, set from the clips
FX = [('wind', 0.0, -16, 'start'), ('whoosh_slow', 0.05, -10, 'start'), ('portal', T0['H2'], -6, 'peak'),
      ('portal_out', T0['H2'] + 0.05, -9, 'start'), ('whoosh_slow', T0['H2'] + 1.2, -12, 'start'), ('portal', T0['V1'], -6, 'peak'),
      ('portal_out', T0['V1'] + 0.05, -9, 'start'), ('riders', P['V1'][1] - 0.6, -9, 'start'), ('whoosh_fast', P['V1'][1] + 0.4, -8, 'peak'), ('doorshut', T0['A1'] - 0.15, -8, 'peak'),
      ('whoosh_slow', T0['A1'] + 0.1, -12, 'start'), ('tinstar', P['A1'][1] + 0.6, -6, 'peak'), ('whoosh_fast', P['A1'][2] - 0.2, -8, 'peak'), ('grab', P['A1'][2] - 0.05, -7, 'start'),
      ('gang', T0['F1'], -9, 'start'), ('whoosh_orbit', ORBIT['F1'], -9, 'peak'), ('wind', T0['C1'], -13, 'start'),
      ('shot', T0['R1'] + 0.1, -2, 'peak'), ('whoosh_orbit', ORBIT['R1'], -8, 'peak'), ('horsefall', word('crushing') + 0.05, -6, 'peak'),
      ('coins', P['M1'][0] + 0.4, -5, 'peak'), ('whoosh_slow', P['M1'][1] - 0.3, -11, 'start'), ('riders', P['M1'][2] - 0.4, -13, 'start'), ('whoosh_slow', P['M1'][2] - 0.6, -11, 'start'),
      ('whoosh_fast', T0['S1'], -8, 'start'), ('whizz', T0['S1'] + 0.4, -11, 'start'), ('doorslam', P['S1'][1] - 0.1, -6, 'peak'), ('shotwood', P['S1'][2] - 0.5, -3, 'peak'), ('bodyfall', P['S1'][2] - 0.2, -8, 'peak'),
      ('volley', T0['S2'], -7, 'start'), ('whoosh_fast', P['S2'][1] - 0.2, -8, 'peak'), ('torch', P['S2'][1], -9, 'start'), ('dynamite', P['S2'][2] + 0.1, -3, 'peak'),
      ('wallhits', T0['S3'] + 0.6, -12, 'start'), ('whoosh_orbit', ORBIT['S3'], -5, 'peak'), ('twoshots', word('back') + 0.35, -6, 'peak'),
      ('rooster', T0['S4'] + 0.1, -13, 'start'), ('sniff', T0['S4'] + 1.0, -8, 'start'), ('whoosh_fast', P['S4'][1] - 0.1, -10, 'peak'), ('tortilla', P['S4'][1] + 0.3, -6, 'start'),
      ('creak', P['D1'][1] - 0.4, -9, 'start'), ('whoosh_slow', P['D1'][1] + 0.2, -12, 'start'),
      ('murmur', T0['J1'] + 0.3, -13, 'start'), ('whoosh_slow', T0['J1'] + 0.05, -12, 'start'),
      ('whoosh_slow', T0['E1'] + 0.05, -13, 'start'), ('tinstar', P['E1'][1] + 0.5, -7, 'peak')]
# music (cue, at, from, to, fade_out); the gaps between cues are the drop-outs
MU = [('A', 0.0, 0.0, T0['C1'] + 0.1, 0.5),                       # sly setup; drop-out 1: the count is bare
      ('C', T0['R1'] + 0.6, 0.0, P['S2'][2] + 0.05 - T0['R1'] - 0.6, 0.15),   # escalation; drop-out 2: right before the dynamite
      ('D', T0['S3'] + 0.9, 0.0, T0['S4'] - T0['S3'] - 0.9, 0.6),   # the orbit swell; drop-out 3: the breakfast gag
      ('E', T0['D1'], 0.0, word('self-defense') - 0.5 - T0['D1'], 0.4),   # resolution; drop-out 4: before the verdict
      ('E', word('guilty') + 0.4, word('self-defense') - 0.5 - T0['D1'], word('self-defense') - 0.5 - T0['D1'] + END - word('guilty') - 0.4, 1.2)]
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
