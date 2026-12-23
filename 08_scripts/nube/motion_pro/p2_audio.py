"""onda pro v2: 14 s suspense track"""
import json, numpy as np, wave, sys
sys.path.insert(0, "/home/claude/onda/motion")
SR, BPM, DUR = 48000, 120, 14.0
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
K = kick(0.6, 1.8)


def whoosh(length, gain=0.2, lo=400, hi=6000):
    t = tt(length); n = filt(rng.standard_normal(len(t)), lo, hi)
    env = np.sin(np.pi * t / length) ** 2
    # moving band: mix of a low and a high filtered noise, crossfading
    n2 = filt(rng.standard_normal(len(t)), lo * 3, hi * 2)
    u = t / length
    return (n * (1 - u) + n2 * u) / 3 * env * gain


def heart(gain=1.0):
    t = tt(0.5); f = 38 + 50 * np.exp(-t * 25)
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 9)
    return np.tanh(1.6 * s) * gain


def tick(gain=0.1):
    t = tt(0.03); n = filt(rng.standard_normal(len(t)), 3000, 12000)
    return n / np.abs(n).max() * np.exp(-t * 200) * gain


# drone under everything until the final, slowly opening
x = tt(10.6)
dr = sum(np.sin(2 * np.pi * f * x + 0.4 * np.sin(2 * np.pi * 0.11 * x * (i + 1))) for i, f in enumerate((D1, D1 * 2.005, D1 * 3, 110.0 * 1.003)))
dr = filt(dr, 30, 700) / 4 * np.minimum(1, x / 1.2) * (0.25 + 0.45 * (x / 10.6) ** 1.5)
put(dr, 0.0, 0.5)
air = filt(rng.standard_normal(len(x)), 2500, 9000) * 0.03 * (x / 10.6)
put(air, 0.0)
# light sweeps = whooshes
put(whoosh(2.4, 0.22, 300, 3000), 0.15, pan=-0.1)
put(whoosh(2.0, 0.22, 400, 5000), 2.6, pan=0.2)
put(whoosh(2.0, 0.22, 500, 6000), 4.6, pan=-0.2)
put(whoosh(1.4, 0.16, 600, 7000), 7.6, pan=0.1)
# heartbeat, from the first cut, getting closer
hb = []
t0 = 2.6
while t0 < 6.6:
    hb.append(t0); hb.append(t0 + 0.2); t0 += 1.0
for i, t0 in enumerate(hb):
    put(heart(0.35 + 0.35 * i / len(hb) if i % 2 == 0 else 0.2 + 0.2 * i / len(hb)), t0); ev["kick"].append(t0)
for i in range(16):
    t0 = 4.6 + i * 0.125
    put(tick(0.03 + 0.06 * i / 16), t0, pan=(0.3 if i % 2 else -0.3)); ev["hat"].append(t0)
# encendido: LED fill chirps 6.93-7.93, then hit at 8.067
for k, t0 in enumerate((6.95, 7.2, 7.45, 7.65, 7.82)):
    put(chirp(800 + 300 * k, 2400 + 500 * k, 0.12, 0.08 + 0.03 * k), t0, pan=(-0.3 if k % 2 else 0.3)); ev["chirp"].append(t0)
put(impact(), 8.067, 0.55); put(K, 8.067, 0.9); ev["hit"].append(8.067)
put(b808(D1, 1.0), 8.067, 0.6)
# build 9.0 - 10.6: roll + riser, then a breath of silence before the reveal
rolls = [9.0 + i * 0.25 for i in range(3)] + [9.75 + i * 0.125 for i in range(4)] + [10.25 + i * 0.0625 for i in range(5)]
for i, t0 in enumerate(rolls):
    put(heart(0.25 + 0.5 * i / len(rolls)), t0); put(tick(0.05 + 0.1 * i / len(rolls)), t0); ev["roll"].append(t0)
x = tt(1.5)
sw = np.sin(2 * np.pi * np.cumsum(150 + 1800 * (x / 1.5) ** 2) / SR) * (x / 1.5) ** 1.5 * 0.12
put(sw + filt(rng.standard_normal(len(x)), 1500, 14000) * (x / 1.5) ** 2 * 0.16, 9.05)
# final: impact on the reveal, LED chirps, hit when the ring flashes, chord + tail
put(impact(), 10.6, 0.7); put(K, 10.6, 1.0); ev["hit"].append(10.6)
put(b808(D1, 1.2), 10.6, 0.7)
for k, t0 in enumerate((11.02, 11.25, 11.45, 11.6)):
    put(chirp(1200 + 300 * k, 3200 + 400 * k, 0.1, 0.08 + 0.02 * k), t0, pan=(-0.3 if k % 2 else 0.3)); ev["chirp"].append(t0)
put(K, 11.83, 1.05); put(impact(), 11.83, 0.45); ev["hit"].append(11.83)
put(b808(D1, 2.0, glide_to=D1), 11.83, 0.75)
put(saw([293.66, 349.23, 440.0, 587.33], 1.6, 2200, 2.5), 11.83, 0.35); ev["stab"].append(11.83)
put(pad([73.42, 146.83, 220.0, 293.66, 440.0], 2.3), 11.8, 0.18)
put(heart(0.4), 12.83); put(heart(0.25), 13.03)
mix = np.stack([L, R], 1)
mix = np.tanh(mix * 1.15); mix /= np.abs(mix).max() / 0.89
fade = np.ones(N); fade[-int(SR * 0.6):] = np.linspace(1, 0, int(SR * 0.6)) ** 2
mix *= fade[:, None]
with wave.open("/home/claude/onda/motion_pro/p2_track.wav", "wb") as w:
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
json.dump(ev, open("/home/claude/onda/motion_pro/p2_events.json", "w"))
print("ok")
