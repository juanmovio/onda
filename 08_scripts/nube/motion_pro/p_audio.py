"""Original 120 BPM track for the onda pro motion (20 s). Writes p_track.wav + p_events.json.
 0-2   encendido: low drone, LED power-up chirps, reverse swell
 2-6   revelado: kick on the beat, 808 glides, claps from bar 2
 6-10  detalles: full groove, an impact on every cut (6, 7, 8, 9)
 10-12 build: short pad, accelerating roll + riser
 12-16 drop: full beat + stabs (Dm Bb F C)
 16-20 final: last hit, chirp when the LED fills, tail"""
import json, numpy as np, wave, sys
sys.path.insert(0, "/home/claude/onda/motion")
SR, BPM, DUR = 48000, 120, 20.0
BEAT = 60 / BPM
N = int(SR * DUR)
rng = np.random.default_rng(23)
L = np.zeros(N); R = np.zeros(N)
ev = {k: [] for k in ("kick", "clap", "hat", "roll", "stab", "bass", "hit", "chirp")}


def put(sig, t, gain=1.0, pan=0.0):
    i = int(round(t * SR))
    if i >= N:
        return
    s = sig[: N - i] * gain
    L[i:i + len(s)] += s * (1 - max(0, pan)); R[i:i + len(s)] += s * (1 + min(0, pan))


def filt(x, lo=0, hi=SR / 2):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR)
    X[(f < lo) | (f > hi)] = 0
    return np.fft.irfft(X, len(x))


def tt(sec):
    return np.arange(int(SR * sec)) / SR


def kick(length=0.5, drive=2.2):
    t = tt(length); f = 44 + 130 * np.exp(-t * 30)
    body = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 5.0)
    click = rng.standard_normal(len(t)) * np.exp(-t * 500) * 0.3
    return np.tanh(drive * (body + click))


def clap():
    t = tt(0.35); n = filt(rng.standard_normal(len(t)), 1000, 7000)
    env = np.exp(-t * 15) + 0.6 * np.exp(-((t - 0.012) % 0.011) * 300) * (t < 0.035)
    return (n / np.abs(n).max() * env + np.sin(2 * np.pi * 200 * t) * np.exp(-t * 30) * 0.4) * 0.7


def hat(open_=False):
    t = tt(0.22 if open_ else 0.05); n = filt(rng.standard_normal(len(t)), 7500, 18000)
    return n / np.abs(n).max() * np.exp(-t * (13 if open_ else 80))


def b808(f0, length, glide_to=None):
    t = tt(length)
    f = f0 * np.ones_like(t) if glide_to is None else f0 + (glide_to - f0) * np.clip((t - 0.05) / 0.25, 0, 1)
    s = np.sin(2 * np.pi * np.cumsum(f) / SR)
    env = np.minimum(1, t / 0.005) * np.exp(-t * 1.4) * (1 - np.clip((t - length + 0.04) / 0.04, 0, 1))
    return np.tanh(2.0 * s * env) * 0.9


def bass(freq, length):
    t = tt(length)
    env = np.minimum(1, t / 0.004) * np.exp(-t * 2.4) * (1 - np.clip((t - length + 0.03) / 0.03, 0, 1))
    s = np.sin(2 * np.pi * freq * t) + 0.4 * np.sin(4 * np.pi * freq * t) + 0.15 * np.sin(6 * np.pi * freq * t)
    return np.tanh(1.8 * s) * env


def saw(freqs, length, bright=3200, decay=7):
    t = tt(length); s = np.zeros_like(t)
    for f in freqs:
        for d in (-0.1, 0.0, 0.1):
            s += 2 * ((t * f * 2 ** (d / 12)) % 1) - 1
    s = filt(s, 90, bright) / (len(freqs) * 3)
    return s * np.minimum(1, t / 0.003) * np.exp(-t * decay)


def pad(freqs, length, lo=60, hi=2500):
    t = tt(length)
    s = sum(np.sin(2 * np.pi * f * t + 0.3 * np.sin(2 * np.pi * 0.3 * t)) for f in freqs) / len(freqs)
    return filt(s, lo, hi) * np.minimum(1, t / 0.5) * np.minimum(1, (length - t) / 0.6)


def chirp(f0, f1, length, gain=1.0):
    t = tt(length); f = f0 * (f1 / f0) ** (t / length)
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) + 0.3 * np.sign(np.sin(2 * np.pi * np.cumsum(f * 2) / SR))
    return filt(s, 200, 9000) * np.minimum(1, t / 0.01) * np.exp(-t * 2.0) * gain


def impact():
    t = tt(1.2)
    n = filt(rng.standard_normal(len(t)), 40, 5000) * np.exp(-t * 7)
    sub = np.sin(2 * np.pi * np.cumsum(70 * np.exp(-t * 3) + 30) / SR) * np.exp(-t * 3)
    return np.tanh(1.5 * (0.6 * n + sub))


D1, F1, G1, A1, Bb1, C2, D2 = 36.71, 43.65, 49.0, 55.0, 58.27, 65.41, 73.42
Dm = [293.66, 349.23, 440.0]; Bb = [233.08, 293.66, 349.23]; Fm = [261.63, 349.23, 440.0]; Cm = [261.63, 329.63, 392.0]
K, CL = kick(), clap()

# 0-2 encendido
put(pad([D1 * 2, D1 * 3, 110.0], 2.3, 40, 900), 0.0, 0.32)
for k, t0 in enumerate((0.20, 0.47, 0.73, 1.00, 1.20)):
    put(chirp(900 + 300 * k, 2600 + 500 * k, 0.12, 0.10 + 0.03 * k), t0, pan=(-0.3 if k % 2 else 0.3)); ev["chirp"].append(t0)
for i in range(8):
    t0 = 1.0 + i * BEAT / 4
    put(hat(), t0, 0.08 + 0.22 * i / 8, pan=0.25 if i % 2 else -0.25); ev["hat"].append(t0)
x = tt(1.5)
put(filt(rng.standard_normal(len(x)), 2000, 14000) * (x / 1.5) ** 3 * 0.22, 0.5)

# 2-6 revelado
for b in range(8):
    t0 = 2.0 + b * BEAT
    put(K, t0); ev["kick"].append(t0)
    if b in (0, 2, 4, 6):
        nxt = {0: D1, 2: D1, 4: F1, 6: A1}[b]
        put(b808(nxt, 0.95, glide_to=(nxt if b < 6 else G1)), t0, 0.8); ev["bass"].append(t0)
    if b >= 4:
        put(hat(open_=True), t0 + BEAT / 2, 0.2, pan=0.3); ev["hat"].append(t0 + BEAT / 2)
    if b in (5, 7):
        put(CL, t0, 0.85); ev["clap"].append(t0)
x = tt(0.5)
put(filt(rng.standard_normal(len(x)), 3000, 15000) * (x / 0.5) ** 2 * 0.2, 5.5)

# 6-10 detalles
line = [D1, D1, F1, D1, G1, D1, A1, F1]
for b in range(8):
    t0 = 6.0 + b * BEAT
    put(K, t0); ev["kick"].append(t0)
    if b % 2 == 1:
        put(CL, t0, 0.8); ev["clap"].append(t0)
    for s in range(4):
        th = t0 + s * BEAT / 4
        put(hat(open_=(s == 2)), th, 0.12 if s != 2 else 0.2, pan=(0.3 if s % 2 else -0.3)); ev["hat"].append(th)
    for s in range(2):
        tb = t0 + s * BEAT / 2
        put(bass(line[b] * (2 if s else 1), BEAT / 2 - 0.01), tb, 0.6); ev["bass"].append(tb)
for t0 in (6.0, 7.0, 8.0, 9.0):
    put(impact(), t0, 0.55); ev["hit"].append(t0)

# 10-12 build
put(pad([146.83, 220.0, 293.66, 349.23], 2.2, 80, 3000), 9.95, 0.2)
rolls = [10.0 + i * BEAT / 2 for i in range(4)] + [11.0 + i * BEAT / 4 for i in range(4)] + [11.5 + i * BEAT / 8 for i in range(8)]
for i, t0 in enumerate(rolls):
    put(CL, t0, 0.22 + 0.6 * i / len(rolls), pan=(-0.2 if i % 2 else 0.2)); ev["roll"].append(t0)
x = tt(2.0)
sw = np.sin(2 * np.pi * np.cumsum(180 + 2000 * (x / 2) ** 2) / SR) * (x / 2) ** 1.5 * 0.12
put(sw + filt(rng.standard_normal(len(x)), 1500, 14000) * (x / 2) ** 2 * 0.16, 10.0)

# 12-16 drop
prog = [Dm, Dm, Bb, Bb, Fm, Fm, Cm, Cm]
roots = [D1, D1, Bb1 / 2 * 2, Bb1, F1, F1, C2, C2]
for b in range(8):
    t0 = 12.0 + b * BEAT
    put(K, t0, 1.05); ev["kick"].append(t0)
    if b % 2 == 1:
        put(CL, t0, 0.85); ev["clap"].append(t0)
    for s in range(4):
        th = t0 + s * BEAT / 4
        put(hat(open_=(s == 2)), th, 0.15 if s != 2 else 0.22, pan=(0.3 if s % 2 else -0.3)); ev["hat"].append(th)
    for s in range(2):
        tb = t0 + s * BEAT / 2
        put(bass(roots[b] * (2 if s else 1), BEAT / 2 - 0.01), tb, 0.65); ev["bass"].append(tb)
    for s in (0.25, 0.75):
        put(saw(prog[b], 0.22), t0 + s * BEAT, 0.4); ev["stab"].append(t0 + s * BEAT)

# 16-20 final
put(K, 16.0, 1.1); ev["kick"].append(16.0)
put(b808(D1, 2.0), 16.0, 0.8)
put(saw(Dm + [587.33], 1.4, 2200, 3), 16.0, 0.38); ev["stab"].append(16.0)
put(pad([73.42, 146.83, 220.0, 293.66, 440.0], 3.9), 16.0, 0.17)
put(impact(), 16.0, 0.4); ev["hit"].append(16.0)
for k, t0 in enumerate((16.62, 16.95, 17.25, 17.47)):
    put(chirp(1200 + 300 * k, 3200 + 400 * k, 0.1, 0.08 + 0.02 * k), t0, pan=(-0.3 if k % 2 else 0.3)); ev["chirp"].append(t0)
put(hat(open_=True), 17.5, 0.25); put(K, 18.0, 0.5); ev["kick"].append(18.0)

mix = np.stack([L, R], 1)
mix = np.tanh(mix * 1.15); mix /= np.abs(mix).max() / 0.89
fade = np.ones(N); fade[-int(SR * 1.0):] = np.linspace(1, 0, int(SR * 1.0)) ** 2
mix *= fade[:, None]
with wave.open("/home/claude/onda/motion_pro/p_track.wav", "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((mix * 32767).astype("<i2").tobytes())
FPS = 30; mono = mix.mean(1); win = 2048; han = np.hanning(win)
rms = []
for k in range(int(DUR * FPS)):
    c = int(k / FPS * SR); seg = mono[max(0, c - win // 2): c + win // 2]; seg = np.pad(seg, (0, win - len(seg)))
    rms.append(float(np.sqrt((seg ** 2).mean())))
ev["rms"] = (np.array(rms) / max(rms)).round(4).tolist()
for k in ev:
    if k != "rms":
        ev[k] = sorted(ev[k])
json.dump(ev, open("/home/claude/onda/motion_pro/p_events.json", "w"))
print("ok")
