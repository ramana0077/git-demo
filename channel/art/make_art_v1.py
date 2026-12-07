"""Brunt Films channel art (Nano Banana 2.1 on Kie): banner + 2 profile-picture options. Run from the repo root."""
import sys, threading; sys.path.insert(0, 'experiments/level1/skill'); import kie
O = 'branding/brunt/'
STY = ("flat 2D cartoon poster illustration, clean bold ink outlines, warm cel shading, same art style as the reference image, "
       "bright warm cinematic colours, no logos other than the requested text, no watermark. ")
J = {
 'banner': (STY + "Wide YouTube channel banner. Centre: the words \"BRUNT FILMS\" in huge bold heavy condensed cream-white poster letters "
   "with a soft shadow, and under it in smaller gold letters \"TRUE STORIES. REAL LEGENDS.\", perfectly spelled, nothing else written. "
   "Keep all text and important content inside the middle horizontal band (centre 60% wide, centre 30% tall). Left and right sides: "
   "a row of heroic chest-up silhouettes from different eras and countries (a young Wild West deputy in a flat-brim hat, a mountaineer, "
   "a pilot with goggles, a woman scientist, a soldier, a sailor), lit by fire glow, sparks, embers and bullet streaks, warm orange "
   "explosion light behind them fading to deep blue at the edges.", '16:9'),
 'avatar_a': (STY + "Square channel profile picture: a single bold cream-white letter \"B\" in heavy condensed poster type, centred, with "
   "a bullet hole cracked through the letter and glowing orange sparks, on a deep warm orange-to-red explosion background, simple, "
   "readable when tiny, nothing else written.", '1:1'),
 'avatar_b': (STY + "Square channel profile picture: the young Wild West deputy from the reference, chest-up, cocky half-smile, black "
   "flat-brim hat, teal bandana, on a bright orange fire-glow background with sparks, centred so it still reads inside a circle, no text.", '1:1'),
}
ref = kie.upload('experiments/level1/baca10/thumb/poster_1b.png')
def go(n):
    p, ar = J[n]; kie.run('nano-banana-2-1', dict(prompt=p, image_input=[ref], aspect_ratio=ar, resolution='2K', output_format='png'), O + n + '.png', poll=5, timeout=900); print('done', n, flush=True)
ts = [threading.Thread(target=go, args=(n,)) for n in (sys.argv[1:] or J)]; [t.start() for t in ts]; [t.join() for t in ts]
