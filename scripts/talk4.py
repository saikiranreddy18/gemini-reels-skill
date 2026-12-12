"""Flow lip-sync clips -> keyed alpha webms + tight segment list + voice track.
- green key per frame (person + floor shadow kept, Flow sparkle watermark dropped), VP9 alpha webm per clip
- silence trim: lead-in / tail cut, internal pauses longer than MAXP shortened to KEEP
Writes assets/talk/t{k}_alpha.webm, assets/talk/segs.json, renders/voice2.wav, renders/voice2_lines.json

Place this file in <project>/scripts/. Inputs: assets/talk/raw1..N.mp4 and assets/<PHOTO_WIDE>, assets/<PHOTO_CLOSE>.
python talk4.py            # key + timing
python talk4.py --no-key   # only re-cut timing / holds (fast)

Per video, edit: LINES, N, CLOSE, HOLD, HOLD_AFTER, KEEP_K, NOISE, PHOTO_WIDE / PHOTO_CLOSE.
"""
import json
import os
import re
import subprocess
import sys

import cv2
import numpy as np
from scipy.io import wavfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
TD = os.path.join(ROOT, "assets", "talk")
SR = 48000
N = 7
MAXP, KEEP = 0.25, 0.08
LINES = [
    "Your business might be great. But if people can't see it, it doesn't exist.",
    "Today, your customers scroll for hours every single day, on Instagram, YouTube, and Facebook.",
    "Social media lets them find you, trust you, and choose you, without you spending lakhs on ads.",
    "One good reel can bring new customers, more calls, and more bookings, even while you sleep.",
    "But posting randomly won't work. You need the right content, consistent videos, and a clear message.",
    "Social media isn't just about likes. It's about growing your business.",
    "If you need a video editor, DM me now.",
]
CLOSE = {7}  # clip 7 is generated from the close-up crop of the photo
HOLD = 0.2  # 0.2 s hold after every heading / sentence
HOLD_AFTER = {k: HOLD for k in range(1, N + 1)}  # idle (mouth closed) kept after each clip's last word
KEEP_K = {1: HOLD, 3: HOLD, 5: HOLD, 6: HOLD}  # sentence / heading pauses inside these clips stay at HOLD
END_AT = {}
EXTEND_WIDE = 0.75  # the last wide clip keeps playing (video only) under the close clip while the camera zooms in
PHOTO_WIDE, PHOTO_CLOSE = "photo_wide_green.jpg", "photo_close_green.jpg"
NOISE = {}  # e.g. {4: -28} if clip 4 has a faint room tone


def probe(path):
    o = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                        "stream=width,height,r_frame_rate:format=duration", "-of", "json", path],
                       capture_output=True, text=True).stdout
    j = json.loads(o)
    st = j["streams"][0]
    a, b = st["r_frame_rate"].split("/")
    return st["width"], st["height"], float(a) / float(b), float(j["format"]["duration"])


def key_clip(k):
    src = os.path.join(TD, f"raw{k}.mp4")
    W, H, fps, dur = probe(src)
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", src, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                         capture_output=True).stdout
    F = np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    X = np.stack([np.ones_like(xx), xx / W, yy / H, (xx / W) ** 2, (yy / H) ** 2, xx * yy / (W * H)], -1)

    # clean-green surface from the first frame (camera is locked)
    f0 = F[0].astype(np.float32) / 255
    dom0 = f0[..., 1] - np.maximum(f0[..., 0], f0[..., 2])
    fitm = (dom0 > 0.35) & ((yy < H * 0.80) | (np.abs(xx - W / 2) > W * 0.42))
    coef, *_ = np.linalg.lstsq(X[fitm], f0[..., 1][fitm], rcond=None)
    Gbg = np.maximum(X @ coef, 1e-3)

    out = os.path.join(TD, f"t{k}_alpha.webm")
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}",
                            "-r", f"{fps}", "-i", "-", "-c:v", "libvpx-vp9", "-pix_fmt", "yuva420p", "-b:v", "3M",
                            "-auto-alt-ref", "0", "-row-mt", "1", "-deadline", "good", "-cpu-used", "4", out],
                           stdin=subprocess.PIPE)
    k3 = np.ones((3, 3), np.uint8)

    # Flow sparkle watermark (bottom-right, on the green floor): patch it from the clean source photo
    from PIL import Image
    photo = np.asarray(Image.open(os.path.join(ROOT, "assets", PHOTO_CLOSE if k in CLOSE else PHOTO_WIDE))
                       .convert("RGB").resize((W, H), Image.LANCZOS))
    wy0, wy1, wx0, wx1 = int(H * 0.878), int(H * 0.935), int(W * 0.785), int(W * 0.880)

    for fr in F:
        fr = fr.copy()
        fr[wy0:wy1, wx0:wx1] = photo[wy0:wy1, wx0:wx1]
        im = fr.astype(np.float32) / 255
        R, G, B = im[..., 0], im[..., 1], im[..., 2]
        dom = G - np.maximum(R, B)
        a_p = 1.0 - np.clip((dom - 0.10) / 0.20, 0, 1)
        a_p = cv2.GaussianBlur(a_p, (0, 0), 0.6)

        solid = (a_p > 0.5).astype(np.uint8)
        n, lab, st, _ = cv2.connectedComponentsWithStats(solid, 8)
        keep = np.zeros_like(solid)
        if n > 1:
            big = 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA]))
            keep[lab == big] = 1
            for i in range(1, n):  # pieces touching the person (fingers, laces) survive, isolated specks do not
                if i != big and st[i, cv2.CC_STAT_AREA] > 1500:
                    keep[lab == i] = 1
        keep = cv2.dilate(keep, np.ones((5, 5), np.uint8))
        a_p = a_p * keep
        a_p = np.minimum(a_p, cv2.erode(a_p, k3) * 0.5 + a_p * 0.5)
        a_p = np.clip((a_p - 0.08) / 0.92, 0, 1)

        shade = np.clip(1.0 - G / Gbg, 0, 1)
        a_s = np.clip((shade - 0.03) / 0.65, 0, 1) * (1 - a_p)
        a_s = cv2.GaussianBlur(a_s, (0, 0), 2.0)
        a_s[yy < H * 0.70] = 0

        lim = np.maximum(R, B) + 0.02
        Gd = np.where(G > lim, lim, G)
        edge = cv2.dilate((a_p < 0.98).astype(np.uint8), np.ones((7, 7), np.uint8)).astype(bool)
        lim2 = (R + B) / 2 + 0.03
        Gd = np.where(edge & (Gd > lim2), lim2, Gd)
        col = np.stack([R, Gd, B], -1)

        A = a_p + (1 - a_p) * a_s
        C = np.where(A[..., None] > 1e-4, col * a_p[..., None] / np.maximum(A, 1e-4)[..., None], 0)
        rgba = np.concatenate([C, A[..., None]], -1)
        enc.stdin.write((np.clip(rgba, 0, 1) * 255 + 0.5).astype(np.uint8).tobytes())

    enc.stdin.close()
    enc.wait()
    print("keyed", k, len(F), "frames", flush=True)
    return dur


def speech(path, dur, db=-36):
    out = subprocess.run(["ffmpeg", "-hide_banner", "-i", path, "-af", f"silencedetect=n={db}dB:d=0.12",
                          "-f", "null", "-"], capture_output=True, text=True).stderr
    S = [float(x) for x in re.findall(r"silence_start: (-?[\d.]+)", out)]
    E = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", out)]
    sil = []
    for i, s in enumerate(S):
        e = E[i] if i < len(E) else dur
        sil.append((max(0.0, s), min(dur, e)))
    return sil


def segments(k, dur):
    path = os.path.join(TD, f"raw{k}.mp4")
    sil = speech(path, dur, NOISE.get(k, -36))
    lead = sil[0][1] if sil and sil[0][0] < 0.05 else 0.0
    tail = sil[-1][0] if sil and sil[-1][1] >= dur - 0.05 and sil[-1][0] > lead else dur
    a = max(0.0, lead - 0.03)
    b = min(dur - 0.05, tail + 0.08)
    if k in END_AT:
        b = END_AT[k]
    segs, cur = [], a
    for s, e in sil:
        if s <= a + 0.01 or e >= b - 0.01:
            continue
        kp = KEEP_K.get(k, KEEP)
        if e - s > max(MAXP, kp + 0.05):  # long pause inside the line: keep kp of it (half each side)
            cut0, cut1 = s + kp / 2, e - kp / 2
            segs.append([round(cur, 3), round(cut0, 3)])
            cur = cut1
    segs.append([round(cur, 3), round(b, 3)])
    # a tiny trailing piece after a long pause is a breath / noise, not speech: drop it
    while len(segs) > 1 and segs[-1][1] - segs[-1][0] < 0.35:
        segs.pop()
    segs[-1][1] = round(min(dur - 0.05, segs[-1][1] + (0.3 if k == N else 0.08)), 3)
    return segs


if __name__ == "__main__":
    durs = {}
    for k in range(1, N + 1):
        p = os.path.join(TD, f"raw{k}.mp4")
        durs[k] = probe(p)[3]
        if "--no-key" not in sys.argv:
            key_clip(k)

    out, t, track_parts, lines, holds = [], 0.0, [], [], []
    HOLD_BEFORE = {}
    last6 = None
    for k in range(1, N + 1):
        segs = segments(k, durs[k])
        hold = None
        if k in HOLD_AFTER:
            ext = min(HOLD_AFTER[k], durs[k] - 0.05 - segs[-1][1])
            hold = dict(at=None, dur=round(ext, 3), word=k)
            segs[-1][1] = round(segs[-1][1] + ext, 3)
        if k in HOLD_BEFORE:
            # the end of the hold is covered by this clip's own silent lead-in (presenter visible, mouth closed)
            use = min(segs[0][0], HOLD_BEFORE[k])
            segs[0][0] = round(segs[0][0] - use, 3)
            pure = HOLD_BEFORE[k] - use
            track_parts.append(np.zeros(int(round(pure * SR)), np.float32))
            t += pure
        lstart = t
        for a, b in segs:
            out.append(dict(k=k, start=round(t, 3), dur=round(b - a, 3), ms=a))
            tmp = os.path.join(TD, f"a{k}_{a:.2f}.wav")
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(a), "-i", os.path.join(TD, f"raw{k}.mp4"),
                            "-t", str(b - a), "-vn", "-ac", "1", "-ar", str(SR),
                            "-af", f"afade=t=in:d=0.02,afade=t=out:st={max(0, b - a - 0.04)}:d=0.04", tmp],
                           check=True)
            _, x = wavfile.read(tmp)
            track_parts.append(x.astype(np.float32) / 32768.0)
            n_ = int(round((b - a) * SR))
            if len(track_parts[-1]) < n_:
                track_parts[-1] = np.pad(track_parts[-1], (0, n_ - len(track_parts[-1])))
            track_parts[-1] = track_parts[-1][:n_]
            t += b - a
        lines.append(dict(k=k - 1, start=round(lstart, 3), end=round(t, 3), text=LINES[k - 1]))
        if k == N - 1:
            last6 = (segs[-1][1], durs[k])
        if hold:
            hold["at"] = round(t - hold["dur"], 3)
            holds.append(hold)
        print(k, "segments", segs)
    total = round(t, 3)

    # video only: the last wide clip runs on under the close-up clip while the camera zooms in (no audio)
    c7 = next(i for i, o in enumerate(out) if o["k"] == N)
    ext = min(EXTEND_WIDE, last6[1] - 0.05 - last6[0])
    out.insert(c7, dict(k=N - 1, start=out[c7]["start"], dur=round(ext, 3), ms=round(last6[0], 3), vo=True))

    track = np.concatenate(track_parts)
    track = track / (np.max(np.abs(track)) or 1) * 0.89
    os.makedirs(os.path.join(ROOT, "renders"), exist_ok=True)
    wavfile.write(os.path.join(ROOT, "renders", "voice2.wav"), SR,
                  (np.stack([track, track], 1) * 32767).astype(np.int16))
    json.dump(dict(total=total, segs=out), open(os.path.join(TD, "segs.json"), "w"), indent=1)
    json.dump(dict(total=total, lines=lines, holds=holds),
              open(os.path.join(ROOT, "renders", "voice2_lines.json"), "w"), indent=1)
    print("holds", holds)
    print("total", total, "segments", len(out))
