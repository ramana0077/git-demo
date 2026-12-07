# /// script
# dependencies = ["pillow"]
# ///
"""run_take_runpod.py <story_dir> <take> <out.mp4> [--turbo] [--steps N] [--seed S]
One take through the OPEN MiniMax H3 (Ref2VA) on our RunPod Serverless endpoint (ComfyUI worker, India H100).
Same prompt and reference pictures as story.py's Kie clip (keyframes then character sheets as <Picture N>), plus each
keyframe pinned at its exact frame with MiniMaxH3AddGuide (Kie can't do this). Keys: the network proxy adds the RunPod key.
Licence note: MiniMax H3 Community Licence excludes US/EU/UK/South Korea (use and display of outputs): test only."""
import sys, os, io, json, math, re, time, base64, urllib.request
from PIL import Image
D, NAME, OUT = sys.argv[1:4]; A = sys.argv[4:]
TURBO = '--turbo' in A
STEPS = int(A[A.index('--steps') + 1]) if '--steps' in A else (4 if TURBO else 20)
SEED = int(A[A.index('--seed') + 1]) if '--seed' in A else 42
EP = os.environ.get('RUNPOD_ENDPOINT', 'nzofa7taidxmtp')
S = json.load(open(os.path.join(D, 'story.json'))); tk = next(t for t in S['takes'] if t['name'] == NAME)
LOOK = S['look']
def keyfile(i): return '%s/keys/%s_%05.2f.png' % (D, NAME, tk['pins'][i][0])

# ---- prompt: identical to story.py clip() ----
t0 = tk['t0']; L = ['subject_definitions:']; imgs = []; seen = set()
sub = lambda s: re.sub(r'<(\w+)>', lambda m: '<Subject %d>' % (tk['chars'].index(m.group(1)) + 1) if m.group(1) in tk['chars'] else m.group(0), s)
for i, pin in enumerate(tk['pins'], 1):
    t, tags, txt = pin[:3]; shot = pin[3] if len(pin) > 3 else 1
    L.append('<Picture %d> is %s of [Shot %d] at %.2f seconds: %s' % (i, 'a keyframe' if shot in seen else 'the first frame', shot, t - t0, sub(txt))); seen.add(shot); imgs.append(keyfile(i - 1))
for j, c in enumerate(tk['chars'], 1):
    L.append('<Subject %d> %s <Picture %d> is a character sheet, not a frame: do not use it as a frame, do not inherit its composition, its white background or its side-by-side layout.'
             % (j, S['characters'][c].split(':')[0] + '.', len(imgs) + 1)); imgs.append('%s/sheets/%s.png' % (D, c))
mv = sub(tk['move'])
L += ['', 'summary:', mv.split('.')[0] + '.', '', 'retention_analysis:', 'Every picture must be matched exactly in layout, pose, colours and line style at its second; every subject keeps the face, hair and clothes of their sheet.',
      '', 'detailed_description:', LOOK['VIDEO'], mv, 'Lively, energetic motion with weight; the camera always moves.', '', 'overall_soundscape: quiet ambience.', 'non_diegetic_music: none.']
prompt = '\n'.join(L); imgs = imgs[:9]
dur = max(4, min(15, math.ceil(tk['t1'] - t0 + 0.4))); length = dur * 24
W, H = 768, 1344                                    # 9:16 at the model's 768 short edge (open H3 is 768P only)

# ---- ComfyUI API workflow (from Comfy's video_minimax_h3_multiframe_reference template) ----
wf = {
 'unet': {'class_type': 'UNETLoader', 'inputs': {'unet_name': 'minimax_h3_ref2va_pruned_int8_convrot.safetensors', 'weight_dtype': 'default'}},
 'clip': {'class_type': 'CLIPLoader', 'inputs': {'clip_name': 'qwen3vl_32b_minimax_h3_nvfp4_awq.safetensors', 'type': 'minimax', 'device': 'default'}},
 'vae': {'class_type': 'VAELoader', 'inputs': {'vae_name': 'minimax_h3_video_vae_int8_convrot.safetensors'}},
 'avae': {'class_type': 'VAELoader', 'inputs': {'vae_name': 'minimax_h3_audio_vae_fp32.safetensors'}},
 'r2v': {'class_type': 'MiniMaxH3ReferenceToVideo', 'inputs': {'clip': ['clip', 0], 'vae': ['vae', 0], 'audio_vae': ['avae', 0], 'prompt': prompt,
         'width': W, 'height': H, 'length': length, 'ref_image_size': 'match'}},
 'sampler': {'class_type': 'KSamplerSelect', 'inputs': {'sampler_name': 'res_multistep'}},
 'noise': {'class_type': 'RandomNoise', 'inputs': {'noise_seed': SEED}},
 'sched': {'class_type': 'BasicScheduler', 'inputs': {'model': ['unet', 0], 'scheduler': 'simple', 'steps': STEPS, 'denoise': 1.0}},
}
model = ['unet', 0]
if TURBO:
    wf['lora'] = {'class_type': 'LoraLoaderModelOnly', 'inputs': {'model': ['unet', 0], 'lora_name': 'minimax_h3_ref2v_turbo_4step_v0.1_comfyui_bf16.safetensors', 'strength_model': 1.0}}
    model = ['lora', 0]
images = []
for i, p in enumerate(imgs):
    nm = 'ref%d.jpg' % i; im = Image.open(p).convert('RGB'); im.thumbnail((1344, 1344)); b = io.BytesIO(); im.save(b, 'JPEG', quality=92)
    images.append({'name': nm, 'image': base64.b64encode(b.getvalue()).decode()})
    wf['load%d' % i] = {'class_type': 'LoadImage', 'inputs': {'image': nm}}
    wf['r2v']['inputs']['ref_images.ref_image_%d' % i] = ['load%d' % i, 0]
pos = ['r2v', 0]
for i, pin in enumerate(tk['pins']):                 # pin every keyframe at its exact frame
    f = min(length - 1, max(0, round((pin[0] - t0) * 24)))
    wf['guide%d' % i] = {'class_type': 'MiniMaxH3AddGuide', 'inputs': {'positive': pos, 'latent': ['r2v', 1], 'vae': ['vae', 0], 'audio_vae': ['avae', 0],
                         'image': ['load%d' % i, 0], 'frame_idx': f}}
    pos = ['guide%d' % i, 0]
wf.update({
 'guider': {'class_type': 'BasicGuider', 'inputs': {'model': model, 'conditioning': pos}},
 'sample': {'class_type': 'SamplerCustomAdvanced', 'inputs': {'noise': ['noise', 0], 'guider': ['guider', 0], 'sampler': ['sampler', 0], 'sigmas': ['sched', 0], 'latent_image': ['r2v', 1]}},
 'vdec': {'class_type': 'VAEDecode', 'inputs': {'samples': ['sample', 0], 'vae': ['vae', 0]}},
 'adec': {'class_type': 'VAEDecodeAudio', 'inputs': {'samples': ['sample', 0], 'vae': ['avae', 0]}},
 'video': {'class_type': 'CreateVideo', 'inputs': {'images': ['vdec', 0], 'audio': ['adec', 0], 'fps': 24.0}},
 'save': {'class_type': 'SaveVideo', 'inputs': {'video': ['video', 0], 'filename_prefix': 'h3/' + NAME, 'format': 'mp4', 'format.codec': 'h264'}},
})

def api(method, path, body=None):
    r = urllib.request.Request('https://api.runpod.ai/v2/%s/%s' % (EP, path), data=json.dumps(body).encode() if body else None, method=method,
                               headers={'Authorization': 'Bearer proxy-injected', 'Content-Type': 'application/json'})
    return json.load(urllib.request.urlopen(r, timeout=120))
payload = {'input': {'workflow': wf, 'images': images}}
print('take %s: %d refs, %d pins, %ds (%d frames), %s %d steps, payload %.1f MB' % (NAME, len(imgs), len(tk['pins']), dur, length, 'turbo' if TURBO else 'full', STEPS, len(json.dumps(payload)) / 1e6), flush=True)
job = api('POST', 'run', payload); jid = job['id']; t_start = time.time(); last = None
while True:
    s = api('GET', 'status/' + jid)
    if s['status'] != last: print('%5.0fs %s' % (time.time() - t_start, s['status']), flush=True); last = s['status']
    if s['status'] in ('COMPLETED', 'FAILED', 'CANCELLED', 'TIMED_OUT'): break
    time.sleep(10)
meta = {k: s.get(k) for k in ('status', 'delayTime', 'executionTime')}; meta.update(take=NAME, turbo=TURBO, steps=STEPS, seed=SEED)
out = s.get('output') or {}
vids = [x for x in (out.get('images') or []) if x.get('type') == 'base64']
if s['status'] != 'COMPLETED' or not vids:
    print(json.dumps(s)[:3000]); sys.exit(1)
open(OUT, 'wb').write(base64.b64decode(vids[0]['data']))
json.dump(meta, open(OUT + '.json', 'w'), indent=1); print('saved', OUT, json.dumps(meta))
