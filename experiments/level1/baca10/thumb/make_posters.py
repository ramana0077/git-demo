"""Zelva-style poster covers for Baca v10 (Nano Banana 2.1 via Kie, reference = our Elfego sheet)."""
import sys, threading; sys.path.insert(0, '../skill'); import kie
STYLE = ("Vertical 9:16 YouTube Shorts cover, flat 2D cartoon illustration with clean bold ink outlines and warm cel shading, "
 "exactly the same character design as the reference sheet (Elfego Baca: young Hispanic deputy, 19 years old, "
 "black flat-brim hat, thin moustache, same face, same clothes). Character chest-up, filling the lower two thirds of the frame, "
 "huge expressive face, sharp and clear. Top third: a big bold heavy condensed poster headline in English, perfectly spelled, "
 "%s, with a soft drop shadow, centred, nothing else written anywhere. No logos, no watermark, no subtitles, no extra text. ")
P = {
 'poster_1': ("cream-white letters reading exactly \"4,000 BULLETS\" with the small word line \"HE TOOK\" above it",
   "Elfego stares straight at the viewer with a cocky half-smile, revolver raised beside his face, hat on. Behind him a wooden "
   "shack wall shredded by bullet holes, wood splinters and glowing bullet streaks flying past him, orange muzzle flashes, "
   "a big fiery explosion of dynamite in the background, embers and sparks, bright warm orange and golden light on his face."),
 'poster_2': ("golden-yellow letters reading exactly \"NOT A SCRATCH.\"",
   "Elfego calm and unbothered, eyebrow raised, tiny smirk, hat on, dust on his shoulders but no wounds. Behind him the shack "
   "explodes in a huge orange fireball with flying planks, smoke and sparks, bullet streaks crossing the sky, "
   "warm fire glow rim-lighting him, bright vivid colours."),
 'poster_3': ("white letters reading exactly \"80 VS 1\"",
   "Elfego grits his teeth, determined, revolver in hand, hat on, sweat on his brow. Behind him a dusty Western street at "
   "golden hour full of tiny silhouettes of angry cowboys firing rifles at him, dozens of muzzle flashes, bullets whizzing, "
   "flames rising from a burning wagon, bright warm sunset sky."),
}
ref = kie.upload('sheets/elfego.png')
def go(n):
    t, scene = P[n]
    kie.run('nano-banana-2-1', dict(prompt=STYLE % t + scene, image_input=[ref], aspect_ratio='9:16', resolution='2K', output_format='png'),
            'thumb/%s.png' % n, poll=5, timeout=900); print('done', n, flush=True)
ts = [threading.Thread(target=go, args=(n,)) for n in (sys.argv[1:] or P)]
[t.start() for t in ts]; [t.join() for t in ts]
