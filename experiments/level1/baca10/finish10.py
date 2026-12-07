"""finish10.py (from finish9.py, v10 takes): picture-led finish. Every clip plays whole at natural speed (no retime, no trim) -> frames -> captions
(rulebook §6, our own style) + small top labels -> final.mp4 with mix.wav, plus final.srt.
Run after: tl9 (real lengths) -> place_vo.py -> mix9.py.
Captions (DG style): 2-4 words, sentence case as written, bold sans in warm bone (#F4EAD5) with a deep indigo outline
(#1B1F3B), centred at 79 % of the height (clear of the bottom 15 % UI), 0.15 s soft fade in/out, no bounce."""
import json, os, re, subprocess, shutil
from PIL import Image, ImageDraw, ImageFont
import tl9
S = tl9.real_story(json.load(open('story.json'))); W = json.load(open('words.json')); L = json.load(open('lines.json'))
FPS = 24; END = S['takes'][-1]['t1']
shutil.rmtree('frames', ignore_errors=True); os.makedirs('frames')
n = 0
for tk in S['takes']:   # every frame of every clip, in order
    tmp = 'frames/_%s' % tk['name']; os.makedirs(tmp)
    subprocess.run(['ffmpeg', '-v', 'error', '-i', os.environ.get('CLIPS', 'clips') + '/%s.mp4' % tk['name'], '-q:v', '2', tmp + '/%05d.jpg'], check=True)
    for f in sorted(os.listdir(tmp)): os.rename('%s/%s' % (tmp, f), 'frames/f%05d.jpg' % n); n += 1
    os.rmdir(tmp)
print(n, 'frames =', n / FPS, 's; timeline', END)
# caption groups: 2-4 words, break after punctuation, never across a speaker line
G = []
i = 0
for l in L:
    k = len(l['text'].replace('...', '... ').split()); ws = W[i:i + k]; i += k; cur = []
    for j, w in enumerate(ws):
        cur.append(w); txt = ' '.join(x[2] for x in cur); last = j == len(ws) - 1
        nxt_short = not last and len(ws) - j - 1 == 1   # don't leave a single word alone at the end of a line
        if l['speaker'] == 'ELFEGO' or last or (re.search(r'[.?!]$', w[2])) or (len(cur) >= 2 and w[2].endswith(',') and not nxt_short) or len(cur) == 4 or (len(cur) >= 3 and len(txt) > 16):
            G.append(cur); cur = []
FONT = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 50)
MAXW = 0.80 * 768   # final review B1: a caption never wider than 80 % of the frame
def fits(g): return ImageDraw.Draw(Image.new('RGB', (8, 8))).textlength(' '.join(x[2] for x in g), font=FONT) <= MAXW
G2 = []
for g in G:   # split any group that is too wide
    while not fits(g):
        k = max(j for j in range(1, len(g)) if fits(g[:j])) if len(g) > 1 else 1
        G2.append(g[:k]); g = g[k:]
    if g: G2.append(g)
G = G2
G3 = []   # v10 fresh-eyes review #14: a lone word flashed too briefly to read -> join it to the group before it when it fits
for g in G:
    if G3 and len(g) == 1 and g[0][2] not in ('Uno.', 'Dos.', 'Tres.') and g[0][0] - G3[-1][-1][1] < 0.35 and not re.search(r'[.?!]$', G3[-1][-1][2]) and fits(G3[-1] + g): G3[-1] = G3[-1] + g
    else: G3.append(g)
G = G3
spans = []
CNT = {x[2] for x in W if x[2] in ('Uno.', 'Dos.', 'Tres.')}   # the count's alignment runs ~0.35 s late (speech-to-text check): lead it by 0.45 s
for g in G: spans.append([g[0][0] - (0.45 if g[0][2] in CNT else 0.05), g[-1][1] + 0.3, ' '.join(x[2] for x in g)])
for a, b in zip(spans, spans[1:]): a[1] = min(a[1], b[0])
def fitt(t): return ImageDraw.Draw(Image.new('RGB', (8, 8))).textlength(t, font=FONT) <= MAXW
MIN = 0.6   # v10 fresh-eyes review #14: every caption readable for at least 0.6 s
k = 0
while k < len(spans):
    a = spans[k]
    if a[1] - a[0] < MIN and a[2] not in CNT:
        if k > 0 and not re.search(r'[.?!]$', spans[k - 1][2]) and fitt(spans[k - 1][2] + ' ' + a[2]) and abs(spans[k - 1][1] - a[0]) < 0.05:
            spans[k - 1][1] = a[1]; spans[k - 1][2] += ' ' + a[2]; del spans[k]; continue
        if k + 1 < len(spans) and not re.search(r'[.?!]$', a[2]) and fitt(a[2] + ' ' + spans[k + 1][2]) and abs(a[1] - spans[k + 1][0]) < 0.05:
            a[1] = spans[k + 1][1]; a[2] += ' ' + spans[k + 1][2]; del spans[k + 1]; continue
        if k + 1 < len(spans) and spans[k + 1][1] - (a[0] + MIN) >= MIN: a[1] = a[0] + MIN; spans[k + 1][0] = max(spans[k + 1][0], a[1])
        elif k > 0 and a[1] - MIN - spans[k - 1][0] >= MIN and abs(spans[k - 1][1] - a[0]) < 0.05: a[0] = a[1] - MIN; spans[k - 1][1] = a[0]   # or take the time from the caption before
    k += 1
FS = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 26)
BONE, INK, TURQ = (244, 234, 213), (27, 31, 59), (64, 178, 170)
HOOK = S['takes'][0]['t1']; LAST = L[-1]['start']   # v10: the hook is H1; source lines only over the last narration line
TK = {tk['name']: tk for tk in S['takes']}
YO = [(TK['C1']['t0'], TK['C1']['t0'] + 3.15, 0.15),   # review N7: Elfego's chin in the eye close-up -> caption up over the sky
      (TK['M1']['t0'], TK['M1']['t0'] + 2.35, 0.58)]   # review N7: the coins on the table -> caption above them
for f in sorted(os.listdir('frames')):
    t = int(f[1:6]) / FPS; im = Image.open('frames/' + f).convert('RGBA'); ov = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    sp = next((s for s in spans if s[0] <= t < s[1]), None)
    if sp:
        a = max(0.0, min(1.0, (t - sp[0]) / 0.15, (sp[1] - t) / 0.15)); A = int(255 * a)
        w = d.textlength(sp[2], font=FONT); x = (im.width - w) / 2; y = int(im.height * next((yf for a_, b_, yf in YO if a_ <= t < b_), 0.79)) - 30
        d.text((x, y), sp[2], font=FONT, fill=BONE + (A,), stroke_width=7, stroke_fill=INK + (A,))
    if t < HOOK:   # opening ritual: a small turquoise "true story" tag
        txt = 'TRUE STORY  ·  NEW MEXICO 1884'; w = d.textlength(txt, font=FS); x = (im.width - w) / 2; y = int(im.height * 0.07)
        d.rounded_rectangle((x - 16, y - 8, x + w + 16, y + 38), 19, fill=TURQ + (235,)); d.text((x, y), txt, font=FS, fill=INK + (255,))
    if t >= LAST:
        for k, txt in enumerate(['Numbers from Baca\'s own account', 'Sources in the description']):
            w = d.textlength(txt, font=FS); x = (im.width - w) / 2; y = int(im.height * 0.07) + k * 40
            d.text((x, y), txt, font=FS, fill=BONE + (255,), stroke_width=4, stroke_fill=INK + (255,))
    Image.alpha_composite(im, ov).convert('RGB').save('frames/' + f, quality=93)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', str(FPS), '-i', 'frames/f%05d.jpg', '-i', 'mix.wav', '-c:v', 'libx264', '-crf', '17', '-preset', 'slow',
                '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '256k', '-shortest', '-movflags', '+faststart', os.environ.get('OUT', 'final') + '.mp4'], check=True)
def ts(x): return '%02d:%02d:%06.3f' % (x // 3600, x % 3600 // 60, x % 60)
with open(os.environ.get('OUT', 'final') + '.srt', 'w') as fh:
    for k, (a, b, txt) in enumerate(spans, 1): fh.write('%d\n%s --> %s\n%s\n\n' % (k, ts(max(0, a)).replace('.', ','), ts(b).replace('.', ','), txt))
print('final.mp4 + final.srt (%d captions)' % len(spans))
