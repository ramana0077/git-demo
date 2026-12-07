"""Brunt Films typographic art (no characters, no effects): banner 2560x1440 + profile picture 800x800, two colour schemes.
Fonts: Anton and Oswald (SIL Open Font Licence), in fonts/. Run: python3 make_logo.py"""
import random
from PIL import Image, ImageDraw, ImageFont, ImageFilter
F = 'fonts/'; ANTON = F + 'Anton-Regular.ttf'; OSW = F + 'Oswald.ttf'
SCHEMES = {'dark': dict(bg=(20, 19, 18), main=(243, 233, 210), acc=(232, 163, 61), sub=(170, 160, 145)),
           'amber': dict(bg=(232, 163, 61), main=(20, 19, 18), acc=(20, 19, 18), sub=(70, 50, 25))}
def font(p, s, w=None):
    f = ImageFont.truetype(p, s)
    if w:
        try: f.set_variation_by_axes([w])
        except Exception: pass
    return f
def spaced(d, cx, top, text, f, fill, track):
    """Draw letter-spaced text with its INK top at `top`; returns (left, right, bottom)."""
    ws = [d.textlength(c, font=f) for c in text]; tot = sum(ws) + track * (len(text) - 1); x = cx - tot / 2
    bb = d.textbbox((0, 0), text, font=f); y = top - bb[1]
    for c, w in zip(text, ws): d.text((x, y), c, font=f, fill=fill); x += w + track
    return cx - tot / 2, cx + tot / 2, top + bb[3] - bb[1]
def ink_h(d, text, f): bb = d.textbbox((0, 0), text, font=f); return bb[3] - bb[1]
def grain(im, amt=10, seed=1):
    random.seed(seed); n = Image.effect_noise(im.size, amt).convert('L'); g = Image.merge('RGB', (n, n, n))
    return Image.blend(im, Image.composite(im, g, Image.new('L', im.size, 235)), 0.25)
def vignette(im, c):
    W, H = im.size; m = Image.new('L', (W, H), 0); d = ImageDraw.Draw(m)
    d.ellipse((-W * 0.15, -H * 0.35, W * 1.15, H * 1.35), fill=255); m = m.filter(ImageFilter.GaussianBlur(W // 8))
    dark = Image.new('RGB', (W, H), tuple(int(v * 0.55) for v in c)); return Image.composite(im, dark, m)
def banner(s, name):
    W, H = 2560, 1440; c = SCHEMES[s]; im = vignette(Image.new('RGB', (W, H), c['bg']), c['bg']); d = ImageDraw.Draw(im)
    f1, f2, f3 = font(ANTON, 285), font(OSW, 72, 500), font(OSW, 42, 400); g1, g2 = 40, 36
    h = ink_h(d, 'BRUNT', f1) + g1 + ink_h(d, 'FILMS', f2) + g2 + ink_h(d, 'STORIES THAT HIT HARD', f3)
    top = (H - h) / 2                                  # centred in YouTube's phone-safe band (1546x423)
    _, _, y = spaced(d, W / 2, top, 'BRUNT', f1, c['main'], 30)
    l, r, y2 = spaced(d, W / 2, y + g1, 'FILMS', f2, c['acc'], 40); ym = (y + g1 + y2) / 2
    d.line((l - 240, ym, l - 50, ym), fill=c['acc'], width=5); d.line((r + 50, ym, r + 240, ym), fill=c['acc'], width=5)
    spaced(d, W / 2, y2 + g2, 'STORIES THAT HIT HARD', f3, c['sub'], 12)
    grain(im).save(name, quality=92); return top, top + h
def avatar(s, name):
    S = 800; c = SCHEMES[s]; im = vignette(Image.new('RGB', (S, S), c['bg']), c['bg']); d = ImageDraw.Draw(im)
    f = font(ANTON, 560); bar, gap = 18, 34; h = ink_h(d, 'B', f) + gap + bar; top = (S - h) / 2
    l, r, y = spaced(d, S / 2, top, 'B', f, c['main'], 0)
    d.rectangle((l - 10, y + gap, r + 10, y + gap + bar), fill=c['acc'])
    grain(im).save(name, quality=92)
for s in SCHEMES:
    print(s, 'text band', banner(s, 'banner_%s_2560x1440.jpg' % s), 'safe band', (508.5, 931.5)); avatar(s, 'avatar_%s_800.jpg' % s)
