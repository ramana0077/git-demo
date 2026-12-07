# /// script
# dependencies = ["pillow", "websocket-client"]
# ///
"""qwen_images.py <machine_id> <story_dir> <out_dir> <take>[,<take>...] [--sheets] [--model qwen|qwen-full|flux2] [--noprev]
  qwen (round 1): 4-step Lightning LoRAs. qwen-full: 30 steps, cfg 4, no LoRA. flux2: FLUX.2 [dev] fp8, 28 steps, guidance 4,
  references through ReferenceLatent (up to 10). --noprev: no previous-moment reference (Qwen copies it instead of moving on).
Open-model replacement for story.py's Nano Banana steps, on our Jarvislabs ComfyUI GPU (Apache-2.0 Qwen models):
  sheets: Qwen-Image-2512 (text to image) + 4-step Lightning LoRA, 1664x928
  keys:   Qwen-Image-Edit-2511 + 4-step Lightning LoRA, 928x1664, references = character sheets (+ previous moment of the same shot)
Prompts are word for word story.py's sheet() and key(). Writes <out_dir>/sheets/<who>.png and <out_dir>/keys/<take>_<t>.png;
keyframes reference the sheets in <out_dir>/sheets (so run --sheets first). Existing files are skipped."""
import sys, os, io, json, time, urllib.parse, urllib.error
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from jl_remote import Remote
from PIL import Image
MID, D, OUT, TAKES = sys.argv[1:5]; A = sys.argv[5:]
S = json.load(open(os.path.join(D, 'story.json'))); LOOK = S['look']
for d in ('sheets', 'keys'): os.makedirs('%s/%s' % (OUT, d), exist_ok=True)
J = Remote(MID); SEED = 42
MODEL = A[A.index('--model') + 1] if '--model' in A else 'qwen'; NOPREV = '--noprev' in A
FULL = MODEL == 'qwen-full'
TE = 'qwen_2.5_vl_7b_fp8_scaled.safetensors'; VAE = 'qwen_image_vae.safetensors'

def run(wf, out):
    t = time.time()
    try: pid = J.comfy('POST', 'prompt', {'prompt': wf})['prompt_id']
    except urllib.error.HTTPError as e: print(e.read().decode()[:3000]); raise
    while True:
        h = J.comfy('GET', 'history/' + pid)
        if pid in h and (h[pid].get('outputs') or h[pid].get('status', {}).get('status_str') == 'error'): break
        time.sleep(2)
    ims = [v for o in h[pid].get('outputs', {}).values() for v in o.get('images', [])]
    if not ims: print(json.dumps(h[pid].get('status'))[:3000]); sys.exit(1)
    v = ims[0]; q = urllib.parse.urlencode({'filename': v['filename'], 'subfolder': v.get('subfolder', ''), 'type': v.get('type', 'output')})
    open(out, 'wb').write(J.comfy('GET', 'view?' + q, raw=True)); print('%5.1fs %s' % (time.time() - t, out), flush=True)

def base(unet, lora, W, H):
    return {'unet': {'class_type': 'UNETLoader', 'inputs': {'unet_name': unet, 'weight_dtype': 'default'}},
            'lora': {'class_type': 'LoraLoaderModelOnly', 'inputs': {'model': ['unet', 0], 'lora_name': lora, 'strength_model': 0.0 if FULL else 1.0}},
            'ms': {'class_type': 'ModelSamplingAuraFlow', 'inputs': {'model': ['lora', 0], 'shift': 3.1}},
            'clip': {'class_type': 'CLIPLoader', 'inputs': {'clip_name': TE, 'type': 'qwen_image', 'device': 'default'}},
            'vae': {'class_type': 'VAELoader', 'inputs': {'vae_name': VAE}},
            'lat': {'class_type': 'EmptySD3LatentImage', 'inputs': {'width': W, 'height': H, 'batch_size': 1}},
            'dec': {'class_type': 'VAEDecode', 'inputs': {'samples': ['ks', 0], 'vae': ['vae', 0]}},
            'save': {'class_type': 'SaveImage', 'inputs': {'images': ['dec', 0], 'filename_prefix': 'qwen/img'}}}
def ks(model, pos, neg):
    return {'class_type': 'KSampler', 'inputs': {'model': model, 'positive': pos, 'negative': neg, 'latent_image': ['lat', 0], 'seed': SEED,
            'steps': 30 if FULL else 4, 'cfg': 4.0 if FULL else 1.0, 'sampler_name': 'euler', 'scheduler': 'simple', 'denoise': 1.0}}

def sheet(name):
    out = '%s/sheets/%s.png' % (OUT, name)
    if os.path.exists(out): return
    p = ('Make a character reference sheet of this one person: four full-body views side by side, left to right front, three-quarter, side profile and back, '
         'standing in a neutral pose, evenly spaced, on a plain flat white background. No text, no labels, no captions, no other people, no scenery. '
         + LOOK['CHAR'] + ' The person: ' + S['characters'][name])
    wf = base('qwen_image_2512_fp8_e4m3fn.safetensors', 'Qwen-Image-2512-Lightning-4steps-V1.0-fp32.safetensors', 1664, 928)
    wf['pos'] = {'class_type': 'CLIPTextEncode', 'inputs': {'clip': ['clip', 0], 'text': p}}
    if MODEL == 'flux2': return run(flux2(p, [], 1664, 928), out)
    wf['neg'] = {'class_type': 'CLIPTextEncode', 'inputs': {'clip': ['clip', 0], 'text': ''}}
    wf['ks'] = ks(['ms', 0], ['pos', 0], ['neg', 0]); run(wf, out)

def flux2(prompt, refs, W, H):
    wf = {'unet': {'class_type': 'UNETLoader', 'inputs': {'unet_name': 'flux2_dev_fp8mixed.safetensors', 'weight_dtype': 'default'}},
          'clip': {'class_type': 'CLIPLoader', 'inputs': {'clip_name': 'mistral_3_small_flux2_fp8.safetensors', 'type': 'flux2', 'device': 'default'}},
          'vae': {'class_type': 'VAELoader', 'inputs': {'vae_name': 'flux2-vae.safetensors'}},
          'pe': {'class_type': 'CLIPTextEncode', 'inputs': {'clip': ['clip', 0], 'text': prompt}}}
    c = ['pe', 0]
    for k, r in enumerate(refs):
        wf['ld%d' % k] = {'class_type': 'LoadImage', 'inputs': {'image': upload(r)}}
        wf['sc%d' % k] = {'class_type': 'ImageScaleToTotalPixels', 'inputs': {'image': ['ld%d' % k, 0], 'upscale_method': 'lanczos', 'megapixels': 1.0, 'resolution_steps': 16}}
        wf['en%d' % k] = {'class_type': 'VAEEncode', 'inputs': {'pixels': ['sc%d' % k, 0], 'vae': ['vae', 0]}}
        wf['rl%d' % k] = {'class_type': 'ReferenceLatent', 'inputs': {'conditioning': c, 'latent': ['en%d' % k, 0]}}; c = ['rl%d' % k, 0]
    wf.update({'fg': {'class_type': 'FluxGuidance', 'inputs': {'conditioning': c, 'guidance': 4.0}},
               'gd': {'class_type': 'BasicGuider', 'inputs': {'model': ['unet', 0], 'conditioning': ['fg', 0]}},
               'nz': {'class_type': 'RandomNoise', 'inputs': {'noise_seed': SEED}},
               'sm': {'class_type': 'KSamplerSelect', 'inputs': {'sampler_name': 'euler'}},
               'sg': {'class_type': 'Flux2Scheduler', 'inputs': {'steps': 28, 'width': W, 'height': H}},
               'lat': {'class_type': 'EmptyFlux2LatentImage', 'inputs': {'width': W, 'height': H, 'batch_size': 1}},
               'smp': {'class_type': 'SamplerCustomAdvanced', 'inputs': {'noise': ['nz', 0], 'guider': ['gd', 0], 'sampler': ['sm', 0], 'sigmas': ['sg', 0], 'latent_image': ['lat', 0]}},
               'dec': {'class_type': 'VAEDecode', 'inputs': {'samples': ['smp', 0], 'vae': ['vae', 0]}},
               'save': {'class_type': 'SaveImage', 'inputs': {'images': ['dec', 0], 'filename_prefix': 'flux2/img'}}})
    return wf

def keyfile(tk, i): return '%s/keys/%s_%05.2f.png' % (OUT, tk['name'], tk['pins'][i][0])
def upload(path):
    im = Image.open(path).convert('RGB'); im.thumbnail((1664, 1664)); b = io.BytesIO(); im.save(b, 'PNG')
    nm = 'q_' + os.path.basename(path); J.upload_image(nm, b.getvalue()); return nm
def key(tk, i):
    out = keyfile(tk, i)
    if os.path.exists(out): return
    t, tags, txt = tk['pins'][i][:3]; chars = [c for c in tk['chars'] if '<%s>' % c in txt]
    body = txt
    for j, c in enumerate(chars, 1): body = body.replace('<%s>' % c, 'the person from image %d' % j)
    prompt = ('A single vertical 9:16 frame from a 2D animated film (one picture, not a sheet, no panels). ' + ' '.join(LOOK[b] for b in tags.split()) +
              (' Characters must match their reference sheets exactly (face, hair, clothes, colours); draw them in the pose described, never as a sheet. ' if chars else '') +
              'The shot: ' + body)
    refs = ['%s/sheets/%s.png' % (OUT, c) for c in chars]
    shot = lambda j: tk['pins'][j][3] if len(tk['pins'][j]) > 3 else 1
    prev = [j for j in range(i) if shot(j) == shot(i)]
    if prev and not NOPREV and os.path.exists(keyfile(tk, prev[-1])):
        refs.append(keyfile(tk, prev[-1]))
        prompt += (' Image %d is the previous moment of this same continuous shot: keep exactly the same place, light, colours, objects and people;'
                   ' only the camera position and the action move on.' % len(refs))
    prompt += ' ' + S.get('world', '')
    if MODEL == 'flux2': return run(flux2(prompt, refs, 928, 1664), out)
    refs = refs[:3]                                   # Qwen-Image-Edit takes up to 3 pictures
    wf = base('qwen_image_edit_2511_bf16.safetensors', 'Qwen-Image-Edit-2511-Lightning-4steps-V1.0-bf16.safetensors', 928, 1664)
    wf['cfgn'] = {'class_type': 'CFGNorm', 'inputs': {'model': ['ms', 0], 'strength': 1.0}}
    enc = lambda text: {'class_type': 'TextEncodeQwenImageEditPlus', 'inputs': dict({'clip': ['clip', 0], 'vae': ['vae', 0], 'prompt': text},
                        **{'image%d' % (k + 1): ['ld%d' % k, 0] for k in range(len(refs))})}
    for k, r in enumerate(refs): wf['ld%d' % k] = {'class_type': 'LoadImage', 'inputs': {'image': upload(r)}}
    wf['pe'] = enc(prompt); wf['ne'] = enc('')
    wf['pos'] = {'class_type': 'FluxKontextMultiReferenceLatentMethod', 'inputs': {'conditioning': ['pe', 0], 'reference_latents_method': 'index_timestep_zero'}}
    wf['neg'] = {'class_type': 'FluxKontextMultiReferenceLatentMethod', 'inputs': {'conditioning': ['ne', 0], 'reference_latents_method': 'index_timestep_zero'}}
    wf['ks'] = ks(['cfgn', 0], ['pos', 0], ['neg', 0]); run(wf, out)

if '--sheets' in A:
    for c in S['characters']: sheet(c)
for name in [n for n in TAKES.split(',') if n]:
    tk = next(t for t in S['takes'] if t['name'] == name)
    for i in range(len(tk['pins'])): key(tk, i)
