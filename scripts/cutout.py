"""Person cut-out (rembg u2net_human_seg) for frames that need a giant word BEHIND the head.
usage: python cutout.py FIRST_FRAME LAST_FRAME_EXCLUSIVE   (reads work/fr/NNNN.jpg, writes work/matte/NNNN.png)
pip install rembg  (model ~176 MB downloads on first run). Only cut the frames of the close-look ending.
The PNG holds the graded RGB + alpha, so laid over the footage it is seamless."""
import sys, os, numpy as np
from PIL import Image
from rembg import new_session, remove
s = new_session("u2net_human_seg")
a, b = int(sys.argv[1]), int(sys.argv[2])
for i in range(a, b):
    im = Image.open(f"work/fr/{i:04d}.jpg").resize((960, 540), Image.LANCZOS)
    m = remove(im, session=s, only_mask=True, post_process_mask=True)
    m = m.resize((1920, 1080), Image.LANCZOS)
    rgb = Image.open(f"work/fr/{i:04d}.jpg").convert("RGBA"); rgb.putalpha(m)
    rgb.save(f"work/matte/{i:04d}.png", optimize=False, compress_level=1)
    print(i, flush=True)
