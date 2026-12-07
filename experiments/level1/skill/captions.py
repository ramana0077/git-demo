"""captions.py <in_dir> <out_dir>: Zelva-style captions (golden yellow, heavy black outline, lowercase as spoken, 1-3 words)
from words.json onto frames f%04d.jpg (24 fps)."""
import sys, os, json, re
from PIL import Image, ImageDraw, ImageFont
src, dst = sys.argv[1], sys.argv[2]; os.makedirs(dst, exist_ok=True)
W = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'words.json')))
M = []
for s_, e_, w_ in W:
    if M and w_.startswith('-'): M[-1] = (M[-1][0], e_, M[-1][2] + w_)
    else: M.append((s_, e_, w_))
W = M
# group words: max 3 words / 16 chars, break after punctuation
G = []; cur = []
for s, e, w in W:
    cur.append((s, e, w))
    txt = ' '.join(x[2] for x in cur)
    if re.search(r'[.,?!]$', w) or len(cur) == 3 or (len(cur) == 2 and len(txt) > 9) or len(txt) > 13:
        G.append(cur); cur = []
if cur: G.append(cur)
# optional story.json next to the frame folder: shot cuts (a caption never runs on past a cut after its last word) and
# "caption_y": [[t0, t1, y_fraction]] to move captions off a face in a given shot
SJ = os.path.join(os.path.dirname(os.path.abspath(src)), 'story.json')
ST = json.load(open(SJ)) if os.path.exists(SJ) else {}
CUTS = sorted({tk['t0'] for tk in ST.get('takes', [])} | {p[0] for tk in ST.get('takes', []) for p in tk['pins'][1:]})
YO = ST.get('caption_y', [])
spans = []
for i, g in enumerate(G):
    s = g[0][0]; e = g[-1][1] + 0.25
    if i + 1 < len(G): e = min(max(e, g[-1][1]), G[i + 1][0][0])
    e = min([e] + [c - 0.06 for c in CUTS if g[-1][1] <= c < e])   # end a frame early: the cut snaps to the frame grid
    spans.append((s, e, ' '.join(x[2] for x in g).replace(' -', '-')))
font = None
for fp, ix in (('/System/Library/Fonts/Supplemental/Futura.ttc', 2), ('C:/Windows/Fonts/futuraxk.ttf', 0), ('C:/Windows/Fonts/arialbd.ttf', 0), ('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 0)):
    try: font = ImageFont.truetype(fp, 74, index=ix); break
    except OSError: pass
font = font or ImageFont.load_default(74)
YEL = (226, 176, 16)
for f in sorted(os.listdir(src)):
    if not f.endswith('.jpg'): continue
    t = int(f[1:5]) / 24; im = Image.open(os.path.join(src, f)).convert('RGB')
    txt = next((x for s, e, x in spans if s <= t < e), None)
    if txt:
        d = ImageDraw.Draw(im); w = d.textlength(txt, font=font)
        x = (im.width - w) / 2; y = int(im.height * next((f for a, b, f in YO if a <= t < b), 0.785))
        d.text((x + 3, y + 5), txt, font=font, fill=(0, 0, 0), stroke_width=9, stroke_fill=(0, 0, 0))
        d.text((x, y), txt, font=font, fill=YEL, stroke_width=8, stroke_fill=(12, 8, 6))
    im.save(os.path.join(dst, f), quality=92)
print(len(spans), 'caption groups')
