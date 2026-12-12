"""Six baked glitch frames from the first graded frame (spec section 4)."""
import sys, numpy as np
from PIL import Image
src, outdir = sys.argv[1], sys.argv[2]
im = np.asarray(Image.open(src).convert("RGB")).astype(np.float32)
H, W, _ = im.shape
rng = np.random.default_rng(7)

def blown(seed):
    r = np.random.default_rng(seed)
    f = np.clip(im * 1.9 + 70, 0, 255)
    # horizontal smear: stretch random rows
    for _ in range(14):
        y = r.integers(0, H - 40); h = r.integers(6, 40); x = r.integers(0, W - 200)
        f[y:y+h] = f[y:y+h, x:x+1].repeat(W, 1) * 0.6 + f[y:y+h] * 0.4
    # pixel-stretch bands
    for _ in range(6):
        x = r.integers(0, W - 60); w = r.integers(20, 120); y0 = r.integers(0, H//2)
        f[y0:, x:x+w] = f[y0:y0+1, x:x+w]
    # mosaic blocks
    for _ in range(10):
        bs = int(r.integers(24, 60)); y = r.integers(0, H - 3*bs); x = r.integers(0, W - 4*bs)
        blk = f[y:y+3*bs, x:x+4*bs]
        small = blk[::bs, ::bs]
        f[y:y+3*bs, x:x+4*bs] = small.repeat(bs, 0).repeat(bs, 1)[:3*bs, :4*bs]
    # cyan / yellow corruption blocks
    for c in ([40, 230, 240], [250, 230, 40], [40, 230, 240]):
        y = r.integers(0, H - 80); x = r.integers(0, W - 300)
        f[y:y+r.integers(20, 80), x:x+r.integers(120, 300)] = c
    # grey slab over the head
    f[int(H*0.08)+r.integers(-20, 20):int(H*0.22), int(W*0.38):int(W*0.66)] = 170
    return f

def sliced(amp, split, seed):
    r = np.random.default_rng(seed)
    f = im.copy(); y = 0
    while y < H:
        h = int(r.integers(12, 70)); dx = int(r.integers(-amp, amp + 1))
        f[y:y+h] = np.roll(im[y:y+h], dx, axis=1); y += h
    out = f.copy()
    out[..., 0] = np.roll(f[..., 0], split, axis=1)
    out[..., 2] = np.roll(f[..., 2], -split, axis=1)
    return out

frames = [blown(1), blown(2), blown(3), sliced(60, 12, 4), sliced(30, 6, 5), sliced(10, 3, 6)]
for i, f in enumerate(frames):
    Image.fromarray(np.clip(f, 0, 255).astype(np.uint8)).save(f"{outdir}/gf{i}.jpg", quality=92)
print("ok")
