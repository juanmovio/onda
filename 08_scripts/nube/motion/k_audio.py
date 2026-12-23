"""Original 120 BPM track for the onda kinetic piece (19 s). Writes k_track.wav and k_events.json.

Bars (2 s each, beat = 0.5 s):
 0 intro      hats + rising noise
 1 más        kick on every beat, sub hit on beat 4
 2-3 graves   kick, clap, hats, bass line
 4 silencio   everything cut to a soft pad (noise cancelling)
 5 build      snare roll accelerating + riser
 6-7 drop     full beat + stabs
 8 final      one last hit, tail
"""
import json, numpy as np, wave

SR = 48000
BPM = 120
BEAT = 60 / BPM
DUR = 19.0
N = int(SR * DUR)
rng = np.random.default_rng(7)
L = np.zeros(N); Rch = np.zeros(N)
events = {"kick": [], "clap": [], "hat": [], "roll": [], "stab": [], "bass": []}


def put(sig, t, gain=1.0, pan=0.0):
    i = int(round(t * SR))
    if i >= N:
        return
    s = sig[: N - i] * gain
    L[i:i + len(s)] += s * (1 - max(0, pan))
    Rch[i:i + len(s)] += s * (1 + min(0, pan))


def fft_filter(x, lo=0, hi=SR / 2):
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(len(x), 1 / SR)
    X[(f < lo) | (f > hi)] = 0
    return np.fft.irfft(X, len(x))


def kick(length=0.5):
    t = np.arange(int(SR * length)) / SR
    f = 46 + 110 * np.exp(-t * 28)
    ph = 2 * np.pi * np.cumsum(f) / SR
    body = np.sin(ph) * np.exp(-t * 5.5)
    click = rng.standard_normal(len(t)) * np.exp(-t * 400) * 0.25
    return np.tanh(1.8 * (body + click))


def clap():
    t = np.arange(int(SR * 0.35)) / SR
    n = fft_filter(rng.standard_normal(len(t)), 900, 6000)
    env = np.exp(-t * 16) + 0.6 * np.exp(-((t - 0.012) % 0.011) * 300) * (t < 0.035)
    tone = np.sin(2 * np.pi * 185 * t) * np.exp(-t * 30) * 0.5
    return (n / np.abs(n).max() * env + tone) * 0.7


def hat(open_=False):
    t = np.arange(int(SR * (0.22 if open_ else 0.06))) / SR
    n = fft_filter(rng.standard_normal(len(t)), 7000, 18000)
    return n / np.abs(n).max() * np.exp(-t * (14 if open_ else 70))


def bass(freq, length):
    t = np.arange(int(SR * length)) / SR
    env = np.minimum(1, t / 0.004) * np.exp(-t * 2.2) * (1 - np.clip((t - length + 0.03) / 0.03, 0, 1))
    s = np.sin(2 * np.pi * freq * t) + 0.35 * np.sin(4 * np.pi * freq * t) + 0.12 * np.sin(6 * np.pi * freq * t)
    return np.tanh(1.6 * s) * env


def saw_chord(freqs, length, bright=3500):
    t = np.arange(int(SR * length)) / SR
    s = np.zeros_like(t)
    for f in freqs:
        for det in (-0.12, 0.0, 0.12):
            ff = f * 2 ** (det / 12)
            s += 2 * ((t * ff) % 1) - 1
    s = fft_filter(s, 80, bright) / (len(freqs) * 3)
    env = np.minimum(1, t / 0.003) * np.exp(-t * 7)
    return s * env


def pad(freqs, length):
    t = np.arange(int(SR * length)) / SR
    s = sum(np.sin(2 * np.pi * f * t + 0.3 * np.sin(2 * np.pi * 0.4 * t)) for f in freqs) / len(freqs)
    env = np.minimum(1, t / 0.4) * np.minimum(1, (length - t) / 0.5)
    return s * env


A1, C2, D2, E2, F1, G1 = 55.0, 65.41, 73.42, 82.41, 43.65, 49.0
Am = [220.0, 261.63, 329.63]; F = [174.61, 220.0, 261.63]; C = [196.0, 261.63, 329.63]; G = [196.0, 246.94, 293.66]
K, CL = kick(), clap()

# bar 0: intro — 16th hats fading in, rising filtered noise
for i in range(16):
    t = i * BEAT / 4
    put(hat(), t, 0.10 + 0.25 * i / 16, pan=0.25 if i % 2 else -0.25); events["hat"].append(t)
tt = np.arange(int(SR * 2.0)) / SR
riser0 = fft_filter(rng.standard_normal(len(tt)), 300, 9000) * (tt / 2.0) ** 2 * 0.12
put(riser0, 0.0)

# bar 1: más más más fuerte
for b in range(4):
    t = 2.0 + b * BEAT
    put(K, t, 1.0); events["kick"].append(t)
    put(bass(A1 if b < 3 else E2, 0.45), t, 0.55 if b < 3 else 0.8); events["bass"].append(t)
put(CL, 2.0 + 3 * BEAT, 0.9); events["clap"].append(2.0 + 3 * BEAT)

# bars 2-3: graves — four-on-floor, claps on 2/4, offbeat hats, rolling bass
line = [A1, A1, C2, A1, D2, A1, E2, C2] * 2
for b in range(8):
    t0 = 4.0 + b * BEAT
    put(K, t0); events["kick"].append(t0)
    if b % 2 == 1:
        put(CL, t0, 0.8); events["clap"].append(t0)
    put(hat(open_=True), t0 + BEAT / 2, 0.22, pan=0.3); events["hat"].append(t0 + BEAT / 2)
    for s in range(2):
        tb = t0 + s * BEAT / 2
        put(bass(line[b * 2 + s], BEAT / 2 - 0.01), tb, 0.7); events["bass"].append(tb)

# bar 4: silencio — soft pad only (noise cancelled)
put(pad([110.0, 164.81, 220.0, 329.63], 2.2), 7.95, 0.18)

# bar 5: build — accelerating snare roll + riser + sweep
rolls = [10.0 + i * BEAT / 2 for i in range(4)] + [11.0 + i * BEAT / 4 for i in range(4)] + [11.5 + i * BEAT / 8 for i in range(8)]
for i, t in enumerate(rolls):
    put(CL, t, 0.25 + 0.6 * i / len(rolls), pan=(-0.2 if i % 2 else 0.2)); events["roll"].append(t)
tt = np.arange(int(SR * 2.0)) / SR
sweep = np.sin(2 * np.pi * np.cumsum(200 + 1800 * (tt / 2) ** 2) / SR) * (tt / 2) ** 1.5 * 0.12
noise = fft_filter(rng.standard_normal(len(tt)), 1500, 14000) * (tt / 2) ** 2 * 0.16
put(sweep + noise, 10.0)

# bars 6-7: drop
prog = [Am, Am, F, F, C, C, G, G]
roots = [A1, A1, F1, F1, C2, C2, G1, G1]
for b in range(8):
    t0 = 12.0 + b * BEAT
    put(K, t0, 1.05); events["kick"].append(t0)
    if b % 2 == 1:
        put(CL, t0, 0.85); events["clap"].append(t0)
    for s in range(4):
        th = t0 + s * BEAT / 4
        put(hat(open_=(s == 2)), th, 0.16 if s != 2 else 0.22, pan=(0.3 if s % 2 else -0.3)); events["hat"].append(th)
    for s in range(2):
        tb = t0 + s * BEAT / 2
        put(bass(roots[b] * (2 if s else 1), BEAT / 2 - 0.01), tb, 0.65); events["bass"].append(tb)
    for s in (0.25, 0.75):
        put(saw_chord(prog[b], 0.22), t0 + s * BEAT, 0.42); events["stab"].append(t0 + s * BEAT)

# bar 8: final hit + tail
put(K, 16.0, 1.1); events["kick"].append(16.0)
put(bass(A1, 1.6), 16.0, 0.75)
put(saw_chord(Am + [440.0], 1.2, 2200), 16.0, 0.4); events["stab"].append(16.0)
put(pad([110.0, 164.81, 220.0, 329.63, 440.0], 3.0), 16.0, 0.16)

# master: gentle glue + limit
mix = np.stack([L, Rch], 1)
mix = np.tanh(mix * 1.15)
mix /= np.abs(mix).max() / 0.89
fade = np.ones(N); fade[-int(SR * 0.8):] = np.linspace(1, 0, int(SR * 0.8)) ** 2
mix *= fade[:, None]

with wave.open("/home/claude/onda/motion/k_track.wav", "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((mix * 32767).astype("<i2").tobytes())

# per-frame analysis at 30 fps: rms + 8 log bands
FPS = 30
mono = mix.mean(1)
win = 2048
han = np.hanning(win)
edges = np.geomspace(30, 14000, 9)
f = np.fft.rfftfreq(win, 1 / SR)
rms, bands = [], []
for k in range(int(DUR * FPS)):
    c = int(k / FPS * SR)
    seg = mono[max(0, c - win // 2): c + win // 2]
    seg = np.pad(seg, (0, win - len(seg)))
    rms.append(float(np.sqrt((seg ** 2).mean())))
    X = np.abs(np.fft.rfft(seg * han))
    bands.append([float(X[(f >= edges[i]) & (f < edges[i + 1])].mean()) for i in range(8)])
bands = np.array(bands)
bands = np.log1p(bands) / np.log1p(bands).max(0).clip(1e-6)
events["rms"] = (np.array(rms) / max(rms)).round(4).tolist()
events["bands"] = bands.round(4).tolist()
json.dump(events, open("/home/claude/onda/motion/k_events.json", "w"))
print("ok", len(events["rms"]))
