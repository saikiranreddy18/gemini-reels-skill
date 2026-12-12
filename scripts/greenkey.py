"""Green-screen key that keeps the floor shadow.
person alpha : from green dominance (G - max(R,B)), with despill on the edges
shadow alpha : how much darker a background pixel is than the clean green there (smooth fitted surface)
Output: one RGBA PNG (person + soft black shadow) plus a preview on light grey.

usage: python greenkey.py assets/photo_green.jpg assets/photo_cut.png preview.jpg
"""
import sys

import cv2
import numpy as np
from PIL import Image

src, out, prev = sys.argv[1], sys.argv[2], sys.argv[3]
im = np.asarray(Image.open(src).convert("RGB")).astype(np.float32) / 255.0
H, W, _ = im.shape
R, G, B = im[..., 0], im[..., 1], im[..., 2]
dom = G - np.maximum(R, B)

# --- person alpha
lo, hi = 0.10, 0.30
a_p = 1.0 - np.clip((dom - lo) / (hi - lo), 0, 1)
a_p = cv2.GaussianBlur(a_p, (0, 0), 0.6)

# remove specks: keep the solid foreground blobs (+ everything touching them)
solid = (a_p > 0.5).astype(np.uint8)
n, lab, st, _ = cv2.connectedComponentsWithStats(solid, 8)
keep = np.zeros_like(solid)
for i in range(1, n):
    if st[i, cv2.CC_STAT_AREA] > 400:
        keep[lab == i] = 1
keep = cv2.dilate(keep, np.ones((7, 7), np.uint8))
a_p = a_p * keep

# --- clean background green surface (fit on clear background, away from the floor shadow)
bg = dom > 0.35
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
fitm = bg & ((yy < H * 0.80) | (np.abs(xx - W / 2) > W * 0.42))
X = np.stack([np.ones_like(xx), xx / W, yy / H, (xx / W) ** 2, (yy / H) ** 2, xx * yy / (W * H)], -1)
coef, *_ = np.linalg.lstsq(X[fitm], G[fitm], rcond=None)
Gbg = X @ coef
shade = np.clip(1.0 - G / np.maximum(Gbg, 1e-3), 0, 1)
a_s = np.clip((shade - 0.03) / 0.65, 0, 1) * (1 - a_p)
a_s = cv2.GaussianBlur(a_s, (0, 0), 2.0)
a_s[yy < H * 0.70] = 0  # shadow only on the floor

# choke the matte ~1px so the green-lit rim goes
a_p = np.minimum(a_p, cv2.erode(a_p, np.ones((3, 3), np.uint8)) * 0.5 + a_p * 0.5)
a_p = np.clip((a_p - 0.08) / 0.92, 0, 1)

# --- despill the person's colours (stronger in a band around the edge)
lim = np.maximum(R, B) + 0.02
Gd = np.where(G > lim, lim, G)
edge = cv2.dilate((a_p < 0.98).astype(np.uint8), np.ones((9, 9), np.uint8)).astype(bool)
lim2 = (R + B) / 2 + 0.03
Gd = np.where(edge & (Gd > lim2), lim2, Gd)
col = np.stack([R, Gd, B], -1)

A = a_p + (1 - a_p) * a_s
C = np.where(A[..., None] > 1e-4, col * a_p[..., None] / np.maximum(A, 1e-4)[..., None], 0)
rgba = np.concatenate([C, A[..., None]], -1)
Image.fromarray((np.clip(rgba, 0, 1) * 255 + 0.5).astype(np.uint8), "RGBA").save(out)

bgc = np.ones((H, W, 3), np.float32) * np.array([0.925, 0.925, 0.94])
comp = C * A[..., None] + bgc * (1 - A[..., None])
Image.fromarray((np.clip(comp, 0, 1) * 255).astype(np.uint8)).save(prev)

ys, xs = np.where(a_p > 0.5)
print("person bbox", xs.min(), ys.min(), xs.max(), ys.max(), "shadow max", float(a_s.max()))
