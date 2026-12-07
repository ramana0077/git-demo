"""Re-letter poster_1: same art, accurate headline (4,000 shots fired at him, none hit)."""
import sys, threading; sys.path.insert(0, '../skill'); import kie
ref = kie.upload('thumb/poster_1.png')
T = {'poster_1b': 'a small top line "4,000 SHOTS." and below it a bigger line "NOT ONE HIT."',
     'poster_1c': 'a small top line "THEY FIRED" and below it a bigger line "4,000 SHOTS"'}
P = ("Edit this exact image. Keep the character, pose, face, colours, explosion, bullets and the whole composition exactly the same. "
     "Only replace the headline text at the top with %s, in the same bold heavy condensed cream-white poster lettering with a soft drop shadow, "
     "centred, perfectly spelled. No other text anywhere.")
def go(n): kie.run('nano-banana-2-1', dict(prompt=P % T[n], image_input=[ref], aspect_ratio='9:16', resolution='2K', output_format='png'), 'thumb/%s.png' % n, poll=5, timeout=900)
ts = [threading.Thread(target=go, args=(n,)) for n in T]; [t.start() for t in ts]; [t.join() for t in ts]
