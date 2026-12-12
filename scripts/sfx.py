"""Synthesised SFX bed (48 kHz stereo, licence free) + mix with the voice.
Writes work/sfx.wav and work/mix.wav. Same sound within 0.2 s is dropped.
Per video: set DUR, rewrite CUES from words.json (the list below is the Nano Banana Part 4 example),
and point the mix at the voice source (in/src.mp4). Print shows the cue count: check it after every change.
After the mix, run a TWO-PASS loudnorm to I=-14, TP=-1.7 (single pass lands too loud on short clips)."""
import numpy as np, subprocess, json
from scipy.io import wavfile
from scipy.signal import butter, sosfilt

SR = 48000
DUR = 13.4
rng = np.random.default_rng(11)

def env(n, a=0.005, d=None, curve=4.0):
    t = np.arange(n) / SR
    att = np.clip(t / max(a, 1e-4), 0, 1)
    dec = np.exp(-curve * t / (d if d else n / SR))
    return att * dec

def bp(x, lo, hi, order=2):
    sos = butter(order, [lo, hi], btype="band", fs=SR, output="sos"); return sosfilt(sos, x)
def lp(x, f, order=2):
    sos = butter(order, f, btype="low", fs=SR, output="sos"); return sosfilt(sos, x)
def hp(x, f, order=2):
    sos = butter(order, f, btype="high", fs=SR, output="sos"); return sosfilt(sos, x)
def add(*xs):
    n = max(len(x) for x in xs); y = np.zeros(n)
    for x in xs: y[:len(x)] += x
    return y
def norm(x, peak=0.9): m = np.max(np.abs(x)) or 1; return x / m * peak
def sweep_noise(dur, f0, f1, bw=0.6, shape=None):
    n = int(dur * SR); x = rng.standard_normal(n); out = np.zeros(n); step = 1024
    for i in range(0, n, step):
        fr = i / n; f = f0 * (f1 / f0) ** fr
        seg = x[max(0, i - 2048):i + step]
        y = bp(seg, max(40, f * (1 - bw / 2)), min(SR / 2 - 100, f * (1 + bw / 2)))
        out[i:i + step] = y[-len(out[i:i + step]):]
    t = np.arange(n) / n
    e = shape(t) if shape else np.sin(np.pi * t) ** 1.5
    return out * e
def tone(f, dur, decay=6, harm=(1,), f_end=None):
    n = int(dur * SR); t = np.arange(n) / SR
    fr = f if f_end is None else f * (f_end / f) ** (t / dur)
    ph = 2 * np.pi * np.cumsum(fr) / SR
    y = sum(np.sin(ph * h) / (i + 1) for i, h in enumerate(harm))
    return y * env(n, 0.003, dur, decay)

# ---------- sound library ----------
def s_softwhoosh(): return norm(sweep_noise(0.55, 300, 2400, 0.9))
def s_slowwhoosh(): return norm(sweep_noise(1.0, 200, 1500, 0.8, lambda t: np.sin(np.pi * t) ** 2))
def s_whip(): return norm(sweep_noise(0.32, 600, 5000, 0.9, lambda t: np.sin(np.pi * t ** 0.6) ** 2))
def s_risewhoosh(): return norm(sweep_noise(0.9, 250, 4000, 0.7, lambda t: t ** 2 * (1 - t) ** 0.3 * 2.5))
def s_static():
    n = int(0.3 * SR); x = rng.standard_normal(n) * (rng.random(n) > 0.6)
    return norm(hp(x, 1500) * env(n, 0.002, 0.3, 3))
def s_glitchfx():
    out = np.zeros(int(0.35 * SR)); i = 0
    while i < len(out) - 2000:
        L = int(rng.integers(600, 3000)); f = rng.choice([180, 420, 900, 1800, 3200])
        t = np.arange(L) / SR; sq = np.sign(np.sin(2 * np.pi * f * t))
        out[i:i + L] += sq * rng.uniform(0.3, 1.0) * (rng.random() > 0.25); i += L + int(rng.integers(0, 800))
    out = np.round(out * 4) / 4
    return norm(lp(out, 7000) * env(len(out), 0.001, 0.35, 1.5))
def s_subdrop(): return norm(tone(90, 0.9, 3.5, (1, 2), f_end=32))
def s_shutter():
    n = int(0.12 * SR); x = rng.standard_normal(n)
    c1 = hp(x, 2000) * env(n, 0.0005, 0.03, 8)
    c2 = np.zeros(n); k = int(0.055 * SR); c2[k:] = (hp(x, 1200) * env(n, 0.0005, 0.03, 8))[:n - k] * 0.8
    return norm(c1 + c2)
def s_uipop(): return norm(add(tone(900, 0.14, 9, (1, 2), f_end=520), 0.3 * tone(1800, 0.05, 12)))
def s_cardpop():
    y = tone(560, 0.22, 8, (1, 2, 3), f_end=380); n = len(y)
    th = lp(rng.standard_normal(n), 900) * env(n, 0.001, 0.06, 6)
    return norm(add(y, 0.6 * th))
def s_softimpact():
    n = int(0.6 * SR); y = tone(110, 0.6, 7, (1, 2), f_end=55)
    nz = lp(rng.standard_normal(n), 2500) * env(n, 0.001, 0.12, 6)
    return norm(add(y, 0.5 * nz))
def s_impactpop():
    n = int(0.5 * SR); y = tone(150, 0.5, 8, (1, 2), f_end=60)
    cl = hp(rng.standard_normal(n), 2500) * env(n, 0.0005, 0.03, 7)
    return norm(add(y, 0.45 * cl, 0.3 * tone(1200, 0.08, 14)))
def s_cinehit():
    n = int(1.6 * SR); y = tone(65, 1.6, 3, (1, 2, 3), f_end=40)
    nz = lp(rng.standard_normal(n), 3500) * env(n, 0.001, 0.5, 4)
    tail = lp(rng.standard_normal(n), 1200) * env(n, 0.05, 1.6, 3) * 0.3
    return norm(add(y, 0.6 * nz, tail))
def s_braam():
    n = int(1.4 * SR); t = np.arange(n) / SR; y = np.zeros(n)
    for d in (0, 0.7, -0.6, 1.3):
        f = 55 * 2 ** (d / 12); y += 2 * ((t * f) % 1) - 1
    y = lp(y, 900) * (np.clip(t / 0.05, 0, 1) * np.exp(-2.2 * t))
    return norm(y)
def s_toggle():
    a = tone(1400, 0.04, 14); b = tone(2000, 0.05, 14); n = int(0.12 * SR)
    y = np.zeros(n); y[:len(a)] += a; k = int(0.06 * SR); y[k:k + len(b)] += b
    return norm(y)
def s_ping(): return norm(tone(1760, 0.35, 6, (1, 2.01)))
def s_uiclick():
    n = int(0.05 * SR); return norm(add(bp(rng.standard_normal(n), 1500, 6000) * env(n, 0.0005, 0.015, 6), tone(2400, 0.03, 15) * 0.4))
def s_multiclick():
    n = int(0.45 * SR); y = np.zeros(n); c = s_uiclick()
    for k in (0, 0.13, 0.26):
        i = int(k * SR); y[i:i + len(c)] += c * (1 - k)
    return norm(y)
def s_typing(dur=1.15):
    n = int(dur * SR); y = np.zeros(n); c = s_uiclick(); t = 0.0
    while t < dur - 0.06:
        i = int(t * SR); y[i:i + len(c)] += c * rng.uniform(0.45, 0.8); t += rng.uniform(0.035, 0.07)
    return norm(y, 0.8)
def s_notif():
    a = tone(1320, 0.18, 7, (1, 2)); b = tone(1760, 0.3, 6, (1, 2)); k = int(0.09 * SR)
    y = np.zeros(k + len(b)); y[:len(a)] += a; y[k:] += b; return norm(y)
def s_notifclick(): return norm(add(s_uiclick() * 0.6, tone(1500, 0.12, 9)))
def s_success():
    y = np.zeros(int(0.9 * SR))
    for k, f in enumerate((523.25, 659.25, 783.99, 1046.5)):
        z = tone(f, 0.75, 4, (1, 2)); i = int(k * 0.05 * SR); y[i:i + len(z)] += z
    return norm(y)
def s_ctapop(): return norm(add(tone(700, 0.18, 8, (1, 2), f_end=1000), 0.4 * s_uiclick()))
def s_swish(): return norm(sweep_noise(0.25, 2500, 700, 0.9, lambda t: np.sin(np.pi * t) ** 2))
def s_revcym():
    n = int(0.9 * SR); x = hp(rng.standard_normal(n), 3000); t = np.arange(n) / n
    return norm(x * t ** 3)
def s_rollcount(dur=1.15):
    n = int(dur * SR); t = np.arange(n) / SR
    rate = 14 + 26 * (t / dur) ** 0.7                     # rolling digit ticks speed up
    ph = np.cumsum(rate) / SR; tick = (np.diff(np.floor(ph), prepend=0) > 0).astype(float)
    f = 700 * (2.2) ** (t / dur)                          # pitch rises
    car = np.sin(2 * np.pi * np.cumsum(f) / SR)
    roll = np.convolve(tick, np.exp(-np.arange(400) / 60), "same") * car
    ding = tone(2093, 0.6, 5, (1, 2.0, 3.01))
    y = np.zeros(n + len(ding)); y[:n] += roll * 0.6; y[n - 200:n - 200 + len(ding)] += ding
    return norm(y)

# ---------- cue sheet (time, sound, gain) ----------
CUES = [
    (0.00, s_softwhoosh, 0.14), (0.00, s_static, 0.10), (0.04, s_glitchfx, 0.16), (0.05, s_subdrop, 0.20), (0.34, s_shutter, 0.14),
    (0.62, s_slowwhoosh, 0.10), (0.78, s_softwhoosh, 0.08),
    (1.05, s_cardpop, 0.16), (1.30, s_rollcount, 0.13),
    (1.98, s_softimpact, 0.22), (2.12, s_toggle, 0.16), (2.30, s_uipop, 0.12),
    (3.10, s_softwhoosh, 0.09), (3.23, s_slowwhoosh, 0.10), (3.50, s_softwhoosh, 0.08),
    (4.45, s_cardpop, 0.16), (4.66, s_impactpop, 0.22), (4.95, s_typing, 0.10),
    (5.95, s_whip, 0.09), (6.10, s_multiclick, 0.12), (6.90, s_toggle, 0.15), (7.00, s_ping, 0.12),
    (7.40, s_softwhoosh, 0.10), (7.60, s_softwhoosh, 0.08), (7.75, s_slowwhoosh, 0.09),
    (7.95, s_cardpop, 0.15), (8.22, s_softimpact, 0.22), (8.82, s_uipop, 0.14), (8.86, s_swish, 0.08),
    (8.75, s_revcym, 0.08), (9.32, s_risewhoosh, 0.10),
    (9.46, s_cinehit, 0.24), (9.48, s_subdrop, 0.16), (9.50, s_braam, 0.10),
    (9.75, s_cardpop, 0.14), (10.48, s_uiclick, 0.18), (10.56, s_toggle, 0.14),
    (10.84, s_whip, 0.09), (11.04, s_impactpop, 0.22), (11.20, s_notif, 0.14),
    (12.60, s_notifclick, 0.14), (12.64, s_ctapop, 0.12),
]

def build():
    n = int(DUR * SR) + SR; bus = np.zeros((n, 2)); last = {}; cnt = 0
    for t0, fn, g in sorted(CUES, key=lambda c: c[0]):
        if fn.__name__ in last and t0 - last[fn.__name__] < 0.2: continue
        last[fn.__name__] = t0; x = fn() * g; i = int(t0 * SR); L = min(len(x), n - i)
        pan = 0.5 + 0.18 * np.sin(cnt * 2.1)
        bus[i:i + L, 0] += x[:L] * np.sqrt(1 - pan) * 1.41; bus[i:i + L, 1] += x[:L] * np.sqrt(pan) * 1.41; cnt += 1
    bus = bus[:int(DUR * SR)]
    wavfile.write("work/sfx.wav", SR, (np.clip(bus, -1, 1) * 32767).astype(np.int16))
    print("cues", cnt, "of", len(CUES))

if __name__ == "__main__":
    build()
    # voice (original camera audio) -15 LUFS, SFX bus -29 LUFS, no music, limiter -> ~ -14 LUFS
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", "in/src.mp4", "-i", "work/sfx.wav", "-filter_complex",
        f"[0:a]atrim=0:{DUR},asetpts=N/SR/TB,aresample=48000,loudnorm=I=-15:TP=-2:LRA=11,afade=t=out:st={DUR-0.12}:d=0.12[v];"
        "[1:a]loudnorm=I=-29:TP=-6:LRA=20[s];[v][s]amix=inputs=2:normalize=0,volume=1.5dB,alimiter=limit=0.8[m]",
        "-map", "[m]", "-ar", "48000", "-ac", "2", "work/mix.wav"], check=True)
    print("mix ok")
