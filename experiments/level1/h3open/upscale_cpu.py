"""upscale_cpu.py <in.mp4> <model.onnx> <out.mp4> W H start dur: Real-ESRGAN realesr-animevideov3 (BSD-3-Clause) on the CPU with onnxruntime (~6 s/frame on 4 cores): for short tests only; the full film goes on the GPU (upscale_jl.py). ONNX from huggingface.co/skillsafe-ai/realesr-animevideov3 (sha256 78baa685...86e2)."""
import sys, subprocess, time, numpy as np, onnxruntime as ort
src, mdl, out, W, H, ss, dur = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]), int(sys.argv[5]), sys.argv[6], sys.argv[7]
s = ort.InferenceSession(mdl, providers=['CPUExecutionProvider'])
w, h = 768, 1344
rd = subprocess.Popen(['ffmpeg', '-v', 'error', '-ss', ss, '-t', dur, '-i', src, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
wr = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '%dx%d' % (w * 4, h * 4), '-r', '24', '-i', '-', '-vf', 'scale=%d:%d:flags=lanczos' % (W, H),
                       '-c:v', 'libx264', '-crf', '16', '-preset', 'slow', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
n = 0; t = time.time()
while True:
    b = rd.stdout.read(w * h * 3)
    if len(b) < w * h * 3: break
    x = np.frombuffer(b, np.uint8).reshape(1, h, w, 3).transpose(0, 3, 1, 2).astype(np.float32) / 255
    y = s.run(None, {'input': x})[0][0]
    wr.stdin.write((np.clip(y, 0, 1).transpose(1, 2, 0) * 255 + 0.5).astype(np.uint8).tobytes()); n += 1
    if n == 1: print('first frame %.1f s' % (time.time() - t), flush=True)
wr.stdin.close(); wr.wait(); print(n, 'frames in %.0f s' % (time.time() - t))
