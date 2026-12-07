"""h3wf.py: build the open MiniMax H3 (Ref2VA) ComfyUI workflow for one story take (shared by RunPod and Jarvislabs runners).
build(D, NAME, turbo, steps, seed, vae) -> (workflow_dict, [(upload_name, jpeg_bytes)], info)"""
import os, io, json, math, re, base64
from PIL import Image
def build(D, NAME, TURBO=True, STEPS=None, SEED=42, VAE='minimax_h3_video_vae_int8_convrot.safetensors'):
    STEPS = STEPS or (4 if TURBO else 20)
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
    locs = []
    for pin in tk['pins']:
        l = (pin[4] if len(pin) > 4 else None) or tk.get('loc')
        if l and l not in locs: locs.append(l)
    for l in locs:
        L.append('<Picture %d> is a location sheet: four views of the empty place where this happens, not a frame: use it so the place stays the same when the camera moves or turns around; '
                 'do not use it as a frame and never show its grid, panels or white gaps.' % (len(imgs) + 1)); imgs.append('%s/locs/%s.png' % (D, l))
    mv = sub(tk['move'])
    L += ['', 'summary:', mv.split('.')[0] + '.', '', 'retention_analysis:', 'Every picture must be matched exactly in layout, pose, colours and line style at its second; every subject keeps the face, hair and clothes of their sheet.',
          '', 'detailed_description:', LOOK['VIDEO'], mv, 'Lively, energetic motion with weight. The camera never stops: between the named moves it keeps travelling at a brisk, clearly visible speed (pushing, drifting or arcing); no locked-off or static frames, no slow creeps.', '', 'overall_soundscape: quiet ambience.', 'non_diegetic_music: none.']
    prompt = '\n'.join(L); imgs = imgs[:9]
    dur = int(tk['dur']) if tk.get('dur') else max(4, min(15, math.ceil(tk['t1'] - t0 + 0.4))); length = dur * 24   # 'dur': picture-led takes (v9) set the clip length exactly
    W, H = 768, 1344                                    # 9:16 at the model's 768 short edge (open H3 is 768P only)

    # ---- ComfyUI API workflow (from Comfy's video_minimax_h3_multiframe_reference template) ----
    wf = {
     'unet': {'class_type': 'UNETLoader', 'inputs': {'unet_name': 'minimax_h3_ref2va_pruned_int8_convrot.safetensors', 'weight_dtype': 'default'}},
     'clip': {'class_type': 'CLIPLoader', 'inputs': {'clip_name': 'qwen3vl_32b_minimax_h3_nvfp4_awq.safetensors', 'type': 'minimax', 'device': 'default'}},
     'vae': {'class_type': 'VAELoader', 'inputs': {'vae_name': VAE}},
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
        # Owner's decision (6 Dec 2026, blind A/B review in baca/QA.md): run the turbo LoRA as its makers' ComfyUI workflow does,
        # MiniMaxH3SigmaShift(12, 3) on the model + the euler sampler. Ranked 1st of 5 (plain 29-step H3 2nd, Pika Flex 3rd,
        # our old res_multistep setup 4th, which dissolved instead of cutting), and it is the fastest.
        wf['shift'] = {'class_type': 'MiniMaxH3SigmaShift', 'inputs': {'model': ['lora', 0], 'shift_video': 12.0, 'shift_audio': 3.0}}
        wf['sampler']['inputs']['sampler_name'] = 'euler'
        model = ['shift', 0]
    images = []
    for i, p in enumerate(imgs):
        nm = 'ref%d.jpg' % i; im = Image.open(p).convert('RGB'); im.thumbnail((1344, 1344)); b = io.BytesIO(); im.save(b, 'JPEG', quality=92)
        images.append((nm, b.getvalue()))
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

    return wf, images, dict(take=NAME, refs=len(imgs), pins=len(tk['pins']), dur=dur, length=length, turbo=TURBO, steps=STEPS, seed=SEED)
