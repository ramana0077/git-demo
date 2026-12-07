"""upscale_remote.py: runs ON the Jarvislabs GPU (sent by upscale_jl.py). Real-ESRGAN realesr-animevideov3 (SRVGGNetCompact, 4x,
BSD-3-Clause, Xintao Wang), made for flat cartoon video. Every frame 4x on the GPU, then Lanczos down to the target size.
Usage: python3 upscale_remote.py in.mp4 weights.pth out.mp4 WIDTH HEIGHT"""
import sys, subprocess, numpy as np, torch, torch.nn as nn, torch.nn.functional as F
src, wts, out, W, H = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]), int(sys.argv[5])
class SRVGGNetCompact(nn.Module):
    def __init__(s, nf=64, nc=16, up=4):
        super().__init__(); s.up = up; b = [nn.Conv2d(3, nf, 3, 1, 1), nn.PReLU(num_parameters=nf)]
        for _ in range(nc): b += [nn.Conv2d(nf, nf, 3, 1, 1), nn.PReLU(num_parameters=nf)]
        b += [nn.Conv2d(nf, 3 * up * up, 3, 1, 1)]; s.body = nn.ModuleList(b); s.ps = nn.PixelShuffle(up)
    def forward(s, x):
        o = x
        for m in s.body: o = m(o)
        return s.ps(o) + F.interpolate(x, scale_factor=s.up, mode='nearest')
m = SRVGGNetCompact(); sd = torch.load(wts, map_location='cpu', weights_only=True); m.load_state_dict(sd['params'] if 'params' in sd else sd)
m = m.cuda().half().eval()
probe = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v', '-show_entries', 'stream=width,height,r_frame_rate', '-of', 'csv=p=0', src], capture_output=True, text=True).stdout.strip().split(',')
w, h, fps = int(probe[0]), int(probe[1]), probe[2]
rd = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', src, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
wr = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '%dx%d' % (W, H), '-r', fps, '-i', '-', '-i', src, '-map', '0:v', '-map', '1:a?',
                       '-c:v', 'libx264', '-crf', '16', '-preset', 'slow', '-pix_fmt', 'yuv420p', '-c:a', 'copy', '-movflags', '+faststart', out], stdin=subprocess.PIPE)
n = 0
with torch.no_grad():
    while True:
        b = rd.stdout.read(w * h * 3)
        if len(b) < w * h * 3: break
        x = torch.from_numpy(np.frombuffer(b, np.uint8).reshape(h, w, 3).copy()).cuda().permute(2, 0, 1)[None].half() / 255
        y = m(x).float().clamp(0, 1)
        y = F.interpolate(y, size=(H, W), mode='bicubic', antialias=True, align_corners=False).clamp(0, 1)
        wr.stdin.write((y[0].permute(1, 2, 0) * 255 + 0.5).byte().cpu().numpy().tobytes()); n += 1
wr.stdin.close(); wr.wait(); print('frames', n, '->', out)
