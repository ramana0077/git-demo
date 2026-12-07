# /// script
# dependencies = ["pillow", "websocket-client"]
# ///
"""ab_test.py <machine_id> <story_dir> <take> <out_dir> [variant,...]
Owner's A/B test (6 Dec 2026): the same take, the same pictures and seed, rendered with different speed add-ons (LoRAs) on open H3,
so quality can be judged against GPU time. Variants:
  v01    the old setup: Ref2V turbo 4-step v0.1, res_multistep, 4 steps
  v01s   the same LoRA as its makers' ComfyUI workflow runs it: MiniMaxH3SigmaShift(12, 3) + euler, 4 steps (h3wf.py default since 6 Dec)
  v11    Ref2V turbo 8-step v1.1 768p (lightx2v, Nov 2026): SigmaShift(6, 3) + euler, 8 steps
  pika   Pika H3 Flex Ref2VA v1: lcm + the template's 6 manual sigmas
  full   plain H3, no LoRA: res_multistep, 29 steps
Saves <out>/<take>_<variant>.mp4 (+ .json with GPU seconds). Licence: open H3 outputs: test only outside US/EU/UK/KR."""
import sys, os, json, time, urllib.parse, copy
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from jl_remote import Remote
from h3wf import build
MID, D, TAKE, OUT = sys.argv[1:5]
VARS = sys.argv[5].split(',') if len(sys.argv) > 5 else ['v01', 'v01s', 'v11', 'pika', 'full']
SEED = 42
LORA = dict(v01='minimax_h3_ref2v_turbo_4step_v0.1_comfyui_bf16.safetensors', v01s='minimax_h3_ref2v_turbo_4step_v0.1_comfyui_bf16.safetensors',
            v11='minimax_h3_ref2v_turbo_8step_v1.1_768p_comfyui_bf16.safetensors', pika='pika_h3_flex_ref2va_v1_bf16.safetensors')
os.makedirs(OUT, exist_ok=True)
J = Remote(MID)
SHIFT = J.comfy('GET', 'object_info/MiniMaxH3SigmaShift')['MiniMaxH3SigmaShift']['input']['required']
SK = list(SHIFT)   # input names, in order: model, video shift, audio shift
def variant(v):
    wf, images, info = build(D, TAKE, True, 4, SEED, VAE='minimax_h3_video_vae_fp16.safetensors')
    wf = copy.deepcopy(wf)
    if v == 'full':
        wf.pop('shift', None); wf['sampler']['inputs']['sampler_name'] = 'res_multistep'; del wf['lora']; wf['guider']['inputs']['model'] = ['unet', 0]; wf['sched']['inputs']['steps'] = 29; info['steps'] = 29
    else:
        wf['lora']['inputs']['lora_name'] = LORA[v]
        wf.pop('shift', None); wf['sampler']['inputs']['sampler_name'] = 'res_multistep'; wf['guider']['inputs']['model'] = ['lora', 0]   # start from the old setup
    if v in ('v01s', 'v11'):
        vs, au = (12, 3) if v == 'v01s' else (6, 3)
        wf['shift'] = {'class_type': 'MiniMaxH3SigmaShift', 'inputs': {SK[0]: ['lora', 0], SK[1]: vs, SK[2]: au}}
        wf['guider']['inputs']['model'] = ['shift', 0]; wf['sampler']['inputs']['sampler_name'] = 'euler'
        if v == 'v11': wf['sched']['inputs']['steps'] = 8; info['steps'] = 8
    if v == 'pika':
        wf['sampler']['inputs']['sampler_name'] = 'lcm'
        wf['sched'] = {'class_type': 'ManualSigmas', 'inputs': {'sigmas': '1.0, 0.972973, 0.923077, 0.8, 0.571429, 0.333333, 0.0'}}; info['steps'] = 6
    info['variant'] = v
    return wf, images, info
for v in VARS:
    path = os.path.join(OUT, '%s_%s.mp4' % (TAKE, v))
    if os.path.exists(path): print('exists', path); continue
    wf, images, info = variant(v)
    for nm, data in images: J.upload_image(nm, data)
    t = time.time(); r = J.comfy('POST', 'prompt', {'prompt': wf})
    if 'prompt_id' not in r: print(v, json.dumps(r)[:2000]); continue
    pid = r['prompt_id']; print('%s queued (%d steps)' % (v, info['steps']), flush=True)
    while True:
        h = J.comfy('GET', 'history/' + pid)
        if pid in h and (h[pid].get('status', {}).get('completed') is not None or h[pid].get('outputs')): break
        time.sleep(5)
    info['seconds'] = round(time.time() - t, 1)
    vids = [x for o in h[pid].get('outputs', {}).values() for x in o.get('images', []) + o.get('videos', []) if x.get('filename', '').endswith('.mp4')]
    if not vids: print(v, 'FAILED', json.dumps(h[pid].get('status', {}))[:2000], flush=True); continue
    x = vids[0]; q = urllib.parse.urlencode({'filename': x['filename'], 'subfolder': x.get('subfolder', ''), 'type': x.get('type', 'output')})
    open(path, 'wb').write(J.comfy('GET', 'view?' + q, raw=True)); json.dump(info, open(path + '.json', 'w'), indent=1)
    print('saved', path, json.dumps(info), flush=True)
