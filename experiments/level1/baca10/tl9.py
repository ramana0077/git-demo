"""tl9.py: the real picture timeline. H3 clips come out a little longer than asked (e.g. 107 frames for a 4 s take); by the
owner's rule every frame is kept, so each take really starts where the previous clip ends. real_story() returns story.json
with t0/t1/dur, pins and vo shifted to those real times (relative times inside a take are unchanged). Takes without a clip
yet keep their planned length."""
import json, os, subprocess, copy
def frames(p):
    return int(subprocess.run(['ffprobe', '-v', 'error', '-count_frames', '-select_streams', 'v', '-show_entries', 'stream=nb_read_frames', '-of', 'csv=p=0', p], capture_output=True, text=True).stdout.strip())
def real_story(S):
    S = copy.deepcopy(S); t = 0.0
    for tk in S['takes']:
        c = 'clips/%s.mp4' % tk['name']; d = frames(c) / 24 if os.path.exists(c) else tk['dur']
        sh = t - tk['t0']
        tk['plan_t0'] = tk['t0']; tk['t0'] = round(t, 4); tk['t1'] = round(t + d, 4); tk['dur'] = d
        for p in tk['pins']: p[0] = round(p[0] + sh, 4)
        tk['vo'] = [[f, round(x + sh, 4)] for f, x in tk['vo']]
        t += d
    return S
if __name__ == '__main__':
    for tk in real_story(json.load(open('story.json')))['takes']: print('%-3s %7.3f %6.3f s' % (tk['name'], tk['t0'], tk['dur']))
