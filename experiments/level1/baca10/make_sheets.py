"""make_sheets.py: v10 character sheets for owner approval (gate 1). Each sheet: top row 4 full-body views (front,
three-quarter, side, back); bottom row 6 head close-ups of the expressions the story needs. Plus a cast line-up.
Look: skill/look_dg2.json (bolder caricature, big heads). Kie Nano Banana 2.1 at 1K, 4 credits per image."""
import json, os, sys
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, '../skill'); import kie
LOOK = json.load(open('../skill/look_dg2.json'))
CH = json.load(open('characters.json'))
def sheet(name):
    out = 'sheets/%s.png' % name
    if os.path.exists(out): return out
    c = CH[name]
    p = ('Make a character model sheet of this one person on a plain flat warm-white background, in two rows. TOP ROW: four full-body views side by side, '
         'left to right front, three-quarter, side profile and back, neutral standing pose, all the same height and scale. BOTTOM ROW: six head-and-shoulders '
         'close-ups of the same person showing these expressions, left to right: ' + c['expr'] + '. No text, no labels, no captions, no other people, no scenery. '
         + LOOK['CHAR'] + ' The person: ' + c['desc'])
    kie.run('nano-banana-2-1', dict(prompt=p, image_input=[], aspect_ratio='16:9', resolution='1K', output_format='png'), out, poll=5, timeout=900); return out
def lineup():
    out = 'sheets/_lineup.png'
    if os.path.exists(out): return out
    names = list(CH)
    p = ('A cast line-up for an animated film: these ' + str(len(names)) + ' characters standing side by side on a plain warm-white background, full body, all drawn at the SAME scale so their heights and shapes '
         'compare, facing the viewer in their typical pose. Left to right: ' + '; '.join('image %d (%s)' % (i + 1, CH[n]['short']) for i, n in enumerate(names)) +
         '. Each must match its reference sheet exactly. No text, no labels. ' + LOOK['CHAR'])
    kie.run('nano-banana-2-1', dict(prompt=p, image_input=[kie.upload('sheets/%s.png' % n) for n in names], aspect_ratio='16:9', resolution='1K', output_format='png'), out, poll=5, timeout=900); return out
if __name__ == '__main__':
    with ThreadPoolExecutor(3) as ex: print(list(ex.map(sheet, CH)))
    print(lineup())
