"""onda – "subilo" v2: cinematic cut. Virtual camera on every scene, motion blur by sub-frames,
the onda uno earbud rendered in After Effects (Advanced 3D) composited with depth, film grade.
1080x1920, 30 fps, 19 s, synced to k_track.wav."""
import json, math, os, subprocess, sys
from functools import lru_cache
import numpy as np, cv2
import cairocffi as cairo
sys.path.insert(0, "/home/claude/onda/motion")
import vtype
from mlib import wordmark, HUESO, CARBON, ROJO, NACAR, SOMBRA, DYS, ease, ease_out, ease_in_out

W, H, FPS, DUR = 1080, 1920, 30, 19.0
EV = json.load(open("/home/claude/onda/motion/k_events.json"))
BANDS = np.array(EV["bands"])
BEAT = 0.5
SUB = 3                     # sub-frames per frame for motion blur
SHUTTER = 0.5               # fraction of a frame the shutter is open
rnd = np.random.default_rng(11)
NOISE = rnd.standard_normal((4000, 2))
F30, F120 = "/home/claude/onda/ae/f30/%04d.png", "/home/claude/onda/ae/f120/%04d.png"


# ------------------------------------------------------------------ helpers
def pulse(t, times, decay=9.0):
    best = None
    for x in times:
        if x <= t + 1e-6:
            best = x
        else:
            break
    return math.exp(-(t - best) * decay) if best is not None else 0.0


def last_i(t, times):
    return sum(1 for x in times if x <= t + 1e-6) - 1


def smooth_noise(t, k, freq):
    """cheap 1D value noise for camera wobble."""
    x = t * freq
    i = int(math.floor(x)); f = x - i
    a, b = NOISE[(i + 37 * k) % 4000, 0], NOISE[(i + 1 + 37 * k) % 4000, 0]
    f = f * f * (3 - 2 * f)
    return a + (b - a) * f


def mono(ctx, txt, x, y, size, color, alpha=1.0, align="left", track=0.14):
    ctx.select_font_face("IBM Plex Mono"); ctx.set_font_size(size)
    txt = txt.upper()
    ws = [ctx.text_extents(c)[4] for c in txt]
    total = sum(ws) + track * size * (len(txt) - 1)
    if align == "center":
        x -= total / 2
    elif align == "right":
        x -= total
    ctx.set_source_rgba(*color, alpha)
    for c, w in zip(txt, ws):
        ctx.move_to(x, y); ctx.show_text(c); x += w + track * size


def fit(text, wght, width, track=0.0):
    return width / vtype.measure(text, wght, track)


def brand_wordmark(ctx, cx, cy, S, dys=DYS, ink=CARBON):
    ctx.save(); ctx.translate(cx - 224 * S, cy - 50 * S); ctx.scale(S, S)
    wordmark(ctx, dys, ink=ink); ctx.restore()


@lru_cache(maxsize=48)
def bud_frame(which, idx):
    p = (F30 if which == 30 else F120) % idx
    im = cv2.imread(p, cv2.IMREAD_UNCHANGED)          # BGRA, premultiplied by AE
    return im


def bud_at(ts, which=30):
    n = 360 if which == 30 else 192
    fps = 30 if which == 30 else 120
    idx = int(round(ts * fps)) + 1
    return bud_frame(which, max(1, min(n, idx)))


# camera: (cx, cy, zoom, rot_deg) — the scene point that lands at screen centre
def cam_matrix(cam):
    cx, cy, z, r = cam
    a = math.radians(r)
    c, s = math.cos(a) * z, math.sin(a) * z
    # screen = R*S*(p - c) + centre
    return np.array([[c, -s, W / 2 - (c * cx - s * cy)], [s, c, H / 2 - (s * cx + c * cy)]], np.float32)


def apply_cam(ctx, cam):
    cx, cy, z, r = cam
    ctx.translate(W / 2, H / 2); ctx.rotate(math.radians(r)); ctx.scale(z, z); ctx.translate(-cx, -cy)


def comp_premult(base, fg):
    """base BGRA uint8 (opaque), fg BGRA premultiplied uint8."""
    a = fg[:, :, 3:4].astype(np.uint16)
    out = (base[:, :, :3].astype(np.uint16) * (255 - a) // 255 + fg[:, :, :3]).clip(0, 255).astype(np.uint8)
    base[:, :, :3] = out
    return base


def place_bud(base, img, cam, x, y, s, rot=0.0):
    """Put a 1080x1920 bud frame into the scene at (x, y) scene coords (frame centre), scale s, then through the camera."""
    a = math.radians(rot)
    c, sn = math.cos(a) * s, math.sin(a) * s
    Mloc = np.array([[c, -sn, x - (c * 540 - sn * 960)], [sn, c, y - (sn * 540 + c * 960)], [0, 0, 1]], np.float32)
    Mc = np.vstack([cam_matrix(cam), [0, 0, 1]])
    M = (Mc @ Mloc)[:2]
    fg = cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0))
    return comp_premult(base, fg)


def new_layer(opaque_bg=None):
    arr = np.zeros((H, W, 4), np.uint8)
    surf = cairo.ImageSurface.create_for_data(memoryview(arr.reshape(-1)), cairo.FORMAT_ARGB32, W, H, W * 4)
    ctx = cairo.Context(surf)
    if opaque_bg is not None:
        ctx.set_source_rgb(*opaque_bg); ctx.paint()
    return arr, surf, ctx


# ------------------------------------------------------------------ scenes
# each returns a BGRA frame for the exact time t (sub-frame times included)

def sc_intro(t):
    hats = [x for x in EV["hat"] if x < 2.0]
    cam = (540, 960 + 40 * (1 - ease_out(t / 2)), 1.0 + 0.16 * ease_in_out(t / 2), -2.5 * ease_in_out(t / 2))
    arr, surf, ctx = new_layer(CARBON)
    apply_cam(ctx, cam)
    word = "escuchá."
    n = min(len(word), max(0, last_i(t, hats) - 5))
    size = fit(word, 300, 800)
    hp = pulse(t, hats, 20)
    ctx.set_source_rgba(*HUESO, 0.95)
    vtype.draw_text(ctx, word, 300, W / 2, 1420, size, align="center",
                    per=lambda i, c: {"alpha": 1.0 if i < n else 0.0, "w": 200 + 600 * pulse(t, hats[i + 5:i + 6], 10)})
    surf.flush()
    arr = place_bud(arr, bud_at(1.0 + t * 1.5), cam, 540, 900, 1.0)
    # front HUD (not camera-bound)
    _, fs, fc = None, None, None
    front, fs, fc = new_layer()
    mono(fc, "onda uno", 72, 120, 24, NACAR, 0.85)
    mono(fc, "%03d bpm" % min(120, int(120 * ease_out(t / 1.4))), W - 72, 120, 24, NACAR, 0.85, "right")
    fs.flush()
    return comp_premult(arr, front)


MAS_Y = [520, 980, 1480]
MAS_SIZE = [300, 380, 470]


def sc_mas(t):
    beats = [2.0, 2.5, 3.0, 3.5]
    b = last_i(t, beats)
    if b < 3:
        u = (t - beats[b]) / BEAT
        # whip from previous word to this one in the first 0.14 s
        prev_y = MAS_Y[b - 1] if b > 0 else MAS_Y[0] - 900
        k = ease_in_out(min(1, (t - beats[b]) / 0.14))
        cy = prev_y + (MAS_Y[b] - prev_y) * k
        rots = [-6, 5, -3]
        rot = rots[b] * (1 - ease_out(u)) + (rots[b - 1] if b else 0) * 0
        zoom = 1.55 - 0.25 * ease_out(u * 1.5)
        if b == 2 and t > 3.3:      # pull back to reveal the stack before "fuerte."
            pb = ease_in_out((t - 3.3) / 0.2)
            cy = cy + (960 - cy) * pb; zoom = zoom + (0.95 - zoom) * pb; rot = rot * (1 - pb)
        sh = pulse(t, beats[:3], 10)
        cam = (540 + 14 * sh * NOISE[int(t * 60) % 4000, 0], cy + 14 * sh * NOISE[int(t * 60) % 4000, 1], zoom, rot)
        arr, surf, ctx = new_layer(CARBON)
        apply_cam(ctx, cam)
        for i in range(b + 1):
            kp = pulse(t, beats[i:i + 1], 7)
            ctx.set_source_rgb(*(ROJO if i == b else HUESO))
            vtype.draw_text(ctx, "más.", 420 + 480 * kp, W / 2, MAS_Y[i] + 120, MAS_SIZE[i], align="center")
        surf.flush()
        return arr
    # fuerte. — dolly zoom + stretch on red
    u = (t - 3.5) / 0.5
    kp = pulse(t, [3.5], 6)
    cam = (540 + 30 * kp * NOISE[int(t * 90) % 4000, 0], 1150 + 30 * kp * NOISE[int(t * 90) % 4000, 1], 0.78 + 0.42 * ease_out(u), 4 * (1 - ease_out(u * 2)))
    arr, surf, ctx = new_layer(ROJO)
    apply_cam(ctx, cam)
    size = fit("fuerte.", 900, 1000)
    ctx.set_source_rgb(*HUESO)
    ctx.save(); ctx.translate(W / 2, 1180); ctx.scale(1, 1 + 2.4 * ease_out(u * 1.6) - 0.5 * kp); ctx.translate(-W / 2, -1180)
    vtype.draw_text(ctx, "fuerte.", 900, W / 2, 1180, size, align="center",
                    per=lambda i, c: {"dy": -40 * kp * math.sin(i * 1.7 + t * 30)})
    ctx.restore()
    surf.flush()
    front, fs, fc = new_layer()
    mono(fc, "+ 12 db", 72, 140, 26, HUESO, 0.9)
    fs.flush()
    return comp_premult(arr, front)


def sc_graves(t, f):
    """Bass = one long, slow, heavy wave. The word rides it."""
    u = t - 4.0
    kicks = [x for x in EV["kick"] if 4.0 <= x < 6.0]
    kp = pulse(t, kicks, 5)
    bass = float(BANDS[min(f, len(BANDS) - 1)][:2].mean())
    wob = smooth_noise(t, 1, 1.2)
    cam = (540 + 30 * wob, 980 - 60 * kp, 1.12 + 0.08 * kp + 0.05 * u / 2, -6 + 2.5 * wob)
    if u > 1.86:   # whip up out of the scene
        w = ease_in_out((u - 1.86) / 0.14); cam = (cam[0], cam[1] - 2600 * w, cam[2], cam[3] + 10 * w)
    arr, surf, ctx = new_layer(CARBON)
    apply_cam(ctx, cam)
    lam, A = 2100.0, 230 + 80 * kp
    om = 2 * math.pi * 0.45

    def wave(x, ph=0.0):
        return 1000 + A * math.sin(2 * math.pi * x / lam - om * t + ph)
    # echoes and the ribbon
    for k, (col, lw, alpha, ph) in enumerate([(HUESO, 3, 0.18, 0.5), (HUESO, 3, 0.12, -0.5), (ROJO, 150 + 80 * bass, 1.0, 0.0)]):
        ctx.set_source_rgba(*col, alpha); ctx.set_line_width(lw); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.new_path()
        for xi in range(-600, W + 601, 12):
            y = wave(xi, ph) + (k - 1) * 70 * (k < 2)
            (ctx.move_to if xi == -600 else ctx.line_to)(xi, y)
        ctx.stroke()
    # letters ride the wave, rotated to its slope
    word = "graves"
    size = 250
    wgt = 820 + 80 * kp
    total = vtype.measure(word, wgt, 0.10) * size
    x = W / 2 - total / 2
    ctx.set_source_rgb(*HUESO)
    for i, ch in enumerate(word):
        adv = vtype.advance(ch, wgt) * size
        xc = x + adv / 2
        y = wave(xc)
        slope = A * 2 * math.pi / lam * math.cos(2 * math.pi * xc / lam - om * t)
        ctx.save(); ctx.translate(xc, y + 0.36 * size); ctx.rotate(math.atan(slope)); ctx.translate(-xc, -(y + 0.36 * size))
        vtype.draw_letter(ctx, ch, wgt, x, y + 0.36 * size, size, 1.0, 1.0 + 0.25 * kp)
        ctx.restore()
        x += adv + 0.10 * size
    surf.flush()
    front, fs, fc = new_layer()
    mono(fc, "graves", 72, 140, 26, NACAR, 0.9)
    mono(fc, "20 — 250 hz", W - 72, 140, 26, NACAR, 0.9, "right")
    mono(fc, "onda larga · lenta · pesada", 72, H - 120, 22, NACAR, 0.7)
    fs.flush()
    return comp_premult(arr, front)


def sc_agudos(t, f):
    """Treble = many short, fast, thin waves. The word shivers."""
    u = t - 6.0
    hats = [x for x in EV["hat"] if 6.0 <= x < 8.0] + [6.0 + k * 0.25 for k in range(8)]
    hats.sort()
    hp = pulse(t, hats, 26)
    j = last_i(t, hats)
    snap = NOISE[(j * 7) % 4000]
    # camera snaps on every 8th, settles fast
    settle = math.exp(-(t - hats[j]) * 14) if j >= 0 else 0
    ent = 1 - ease_out(min(1, u / 0.18))          # arrive from below after the whip
    cam = (540 + 60 * snap[0] * settle, 960 + 40 * snap[1] * settle + 2600 * ent, 1.06 + 0.04 * hp, 3 * snap[0] * settle + 10 * ent)
    arr, surf, ctx = new_layer(HUESO)
    apply_cam(ctx, cam)
    hi = float(BANDS[min(f, len(BANDS) - 1)][5:].mean())
    for k in range(17):
        y0 = 120 + k * 112
        lam = 46 + 14 * (k % 3)
        A = 22 + 34 * hi + 8 * math.sin(k)
        om = 2 * math.pi * (5 + k % 4)
        ctx.set_source_rgba(*(ROJO if k % 6 == 2 else CARBON), 1.0 if k % 6 == 2 else 0.8)
        ctx.set_line_width(2.6 if k % 6 == 2 else 2.0)
        ctx.new_path()
        for xi in range(-200, W + 201, 4):
            y = y0 + A * math.sin(2 * math.pi * xi / lam - om * t + k)
            (ctx.move_to if xi == -200 else ctx.line_to)(xi, y)
        ctx.stroke()
    # word: thin, wide-tracked, every letter vibrating at high frequency
    word = "agudos"
    size = 210
    band = (W / 2 - 470, 990 - 150, 940, 300)
    ctx.set_source_rgb(*HUESO); ctx.rectangle(*band); ctx.fill()
    ctx.set_source_rgb(*CARBON)
    vtype.draw_text(ctx, word, 120, W / 2, 1060, size, 0.12, "center",
                    per=lambda i, c: {"dy": (5 + 10 * hp) * math.sin(2 * math.pi * 23 * t + i * 2.1),
                                      "dx": 3 * math.sin(2 * math.pi * 31 * t + i)})
    surf.flush()
    front, fs, fc = new_layer()
    mono(fc, "agudos", 72, 140, 26, SOMBRA, 0.9)
    mono(fc, "2 — 20 khz", W - 72, 140, 26, SOMBRA, 0.9, "right")
    mono(fc, "onda corta · rápida · fina", 72, H - 120, 22, SOMBRA, 0.8)
    fs.flush()
    return comp_premult(arr, front)


def sc_silencio(t):
    u = t - 8.0
    cam = (540, 960, 1.0 + 0.1 * ease_in_out(u / 2), 1.5 * ease_in_out(u / 2))
    arr, surf, ctx = new_layer(HUESO)
    apply_cam(ctx, cam)
    for k in range(10):
        R0 = 280 + k * 125
        r = R0 * (1 - ease_in_out(min(1, u / 1.3))) + 40 * k * (1 - min(1, u / 1.3))
        a = (1 - min(1, u / 1.2)) * (0.9 - k * 0.07)
        if r < 2 or a <= 0:
            continue
        ctx.set_source_rgba(*CARBON, a); ctx.set_line_width(2)
        ctx.new_path()
        for jj in range(181):
            th = jj / 180 * 2 * math.pi
            rr = r + (1 - min(1, u / 1.1)) * 26 * math.sin(th * (7 + k) + k + u * 9) * math.sin(th * 3 - u * 4)
            (ctx.move_to if jj == 0 else ctx.line_to)(W / 2 + rr * math.cos(th), H / 2 + rr * math.sin(th))
        ctx.close_path(); ctx.stroke()
    a = ease((u - 0.5) / 0.6) * (1 - ease((u - 1.75) / 0.25))
    ctx.set_source_rgba(*CARBON, a)
    vtype.draw_text(ctx, "silencio.", 100, W / 2, H / 2 + 50, 150, 0.02 + 0.12 * ease_out(u / 2), "center")
    mono(ctx, "cancelación activa de ruido", W / 2, H / 2 + 170, 24, SOMBRA, a, "center")
    ctx.set_source_rgba(*ROJO, ease((u - 1.2) / 0.3)); ctx.arc(W / 2, H / 2 - 160, 9, 0, 2 * math.pi); ctx.fill()
    surf.flush()
    return arr


def sc_build(t, f):
    """Fly through a tunnel of rings, faster and faster; every roll hit lights one red."""
    u = (t - 10.0) / 2.0
    rolls = EV["roll"]
    arr, surf, ctx = new_layer(CARBON)
    camz = 9000 * u ** 2.2
    roll = 8 * math.sin(u * 5) * u + 40 * ease((u - 0.75) / 0.25)
    sh = pulse(t, rolls, 16)
    ctx.translate(W / 2 + 10 * sh * NOISE[f % 4000, 0], H / 2 + 10 * sh * NOISE[f % 4000, 1]); ctx.rotate(math.radians(roll))
    focal = 900
    li = last_i(t, rolls)
    age = t - rolls[li] if li >= 0 else 9
    for i in range(60, -1, -1):
        z = i * 260 - camz + 300
        if z < 40 or z > 9000:
            continue
        r = focal * 520 / z
        depth = 1 - min(1, z / 9000)
        red = age < 0.3 and (i % 4 == li % 4)
        col = ROJO if red else HUESO
        ctx.set_source_rgba(*col, (0.15 + 0.85 * depth ** 1.5) * (1.0 if not red else 1.0))
        ctx.set_line_width(max(1, 7 * depth ** 2 * (2.2 if red else 1)))
        ctx.arc(0, 0, r, 0, 2 * math.pi); ctx.stroke()
    ctx.identity_matrix()
    # the wordmark arrives at the end of the tunnel and we dive into its o
    if u > 0.55:
        k = (u - 0.55) / 0.45
        S = 0.6 + 2.6 * ease_in_out(min(1, k / 0.6)) + 120 * ease(max(0, (k - 0.6) / 0.4)) ** 3
        wob = 1 + 3 * sh
        dys = tuple(d * wob * math.cos(t * 18) for d in DYS)
        focus = ease(max(0, (k - 0.55) / 0.45))
        cx = W / 2 + 174 * S * focus
        cy = H / 2 - dys[0] * S * focus
        ctx.save(); ctx.translate(W / 2, H / 2); ctx.rotate(math.radians(roll)); ctx.translate(-W / 2, -H / 2)
        brand_wordmark(ctx, cx, cy, S, dys, HUESO)
        ctx.restore()
    surf.flush()
    return arr


DROP = [  # (source, src start, src end, bg, word, word colour, bud scale, bud y)
    (120, 4.05, 5.40, ROJO, "graves.", HUESO, 1.05, 900),
    (30, 6.15, 6.75, CARBON, "claridad.", HUESO, 1.0, 960),
    (30, 7.55, 8.20, CARBON, "40 horas.", ROJO, 1.0, 960),
    (30, 8.45, 9.30, ROJO, "cero ruido.", HUESO, 1.0, 900),
    (30, 9.40, 10.1, CARBON, "sin cables.", HUESO, 1.0, 900),
    (120, 4.70, 5.55, ROJO, "todo el día.", HUESO, 1.05, 900),
    (30, 2.40, 3.30, CARBON, "onda", HUESO, 1.0, 900),
    (30, 10.8, 11.6, ROJO, "uno.", HUESO, 1.0, 900),
]


def sc_drop(t, f):
    b = min(7, int((t - 12.0) / BEAT))
    u = (t - 12.0 - b * BEAT) / BEAT
    src, s0, s1, bgc, word, wcol, bs, by = DROP[b]
    kp = pulse(t, [x for x in EV["kick"] if 12 <= x < 16], 8)
    rots = [-4, 3, -2, 5, -3, 2, -5, 0]
    cam = (540 + 18 * kp * NOISE[f % 4000, 0], 960 + 18 * kp * NOISE[f % 4000, 1],
           1.18 - 0.16 * ease_out(u * 1.4) + 0.05 * kp, rots[b] * (1 - ease_out(u * 1.2)))
    arr, surf, ctx = new_layer(bgc)
    apply_cam(ctx, cam)
    # giant word BEHIND the earbud
    size = min(420, fit(word, 900, 1040))
    ctx.set_source_rgb(*wcol)
    slide = 1 - ease_out(u * 3)
    vtype.draw_text(ctx, word, 900 - 300 * ease_out(u * 2), W / 2, 1140 + 160 * slide, size, -0.02, "center",
                    per=lambda i, c: {"alpha": ease(u * 9 - i * 0.4)})
    # stab rings from the bud
    for x in EV["stab"]:
        if 12 <= x <= t and t - x < 0.35:
            age = (t - x) / 0.35
            ctx.set_source_rgba(*HUESO, 0.7 * (1 - age)); ctx.set_line_width(3)
            ctx.arc(540, by, 160 + 760 * ease_out(age), 0, 2 * math.pi); ctx.stroke()
    surf.flush()
    ts = s0 + (s1 - s0) * u
    arr = place_bud(arr, bud_at(ts, src), cam, 540, by, bs)
    # front: outline onda sweeping across on the clap beats + HUD
    front, fs, fc = new_layer()
    if b % 2 == 1:
        apply_cam(fc, cam)
        vtype.STROKE[0] = 3
        fc.set_source_rgba(*HUESO, 0.9)
        vtype.draw_text(fc, "onda", 700, W + 300 - 2900 * u, 1280, 900, -0.02, "left")
        vtype.STROKE[0] = 0
        fc.identity_matrix()
    mono(fc, "onda uno", 72, 120, 24, HUESO, 0.85)
    mono(fc, "%02d / 08" % (b + 1), W - 72, 120, 24, HUESO, 0.85, "right")
    if t - 12.0 < 0.08:
        fc.set_source_rgba(*HUESO, 1 - (t - 12.0) / 0.08); fc.paint()
    fs.flush()
    return comp_premult(arr, front)


def sc_final(t):
    u = t - 16.0
    cam = (540, 980 - 40 * ease_out(u / 3), 1.08 - 0.08 * ease_out(u / 3), 0)
    arr, surf, ctx = new_layer(HUESO)
    apply_cam(ctx, cam)
    for k in range(5):
        age = u - k * 0.32
        if age > 0:
            r = 140 + 900 * ease_out(min(1, age / 1.8))
            ctx.set_source_rgba(*ROJO, max(0, 1 - age / 1.8) * 0.8); ctx.set_line_width(3)
            ctx.arc(540, 760, r, 0, 2 * math.pi); ctx.stroke()
    surf.flush()
    arr = place_bud(arr, bud_at(9.4 + u * 0.85), cam, 540, 760, 0.62)
    front, fs, fc = new_layer()
    apply_cam(fc, cam)
    amp = 1 + 2.6 * math.exp(-u * 2.2) * math.cos(u * 2 * math.pi * 3.2)
    dys = tuple(d * amp for d in DYS)
    S = 1.55 * (1 + 0.15 * math.exp(-u * 7))
    brand_wordmark(fc, W / 2, 1370, S, dys, CARBON)
    tag = "sonido que se expande."
    n = int(len(tag) * ease((u - 0.6) / 0.8))
    fc.set_source_rgb(*CARBON)
    vtype.draw_text(fc, tag, 300, W / 2, 1600, 60, 0, "center", per=lambda i, c: {"alpha": 1.0 if i < n else 0.0})
    fc.identity_matrix()
    mono(fc, "onda uno · 2027", W / 2, H - 140, 26, SOMBRA, ease((u - 1.4) / 0.5), "center")
    fs.flush()
    return comp_premult(arr, front)


def scene(t, f):
    if t < 2.0:
        return sc_intro(t)
    if t < 4.0:
        return sc_mas(t)
    if t < 6.0:
        return sc_graves(t, f)
    if t < 8.0:
        return sc_agudos(t, f)
    if t < 10.0:
        return sc_silencio(t)
    if t < 12.0:
        return sc_build(t, f)
    if t < 16.0:
        return sc_drop(t, f)
    return sc_final(t)


# ------------------------------------------------------------------ grade
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
VIG = 1 - 0.38 * (((xx - W / 2) / (W * 0.75)) ** 2 + ((yy - H / 2) / (H * 0.72)) ** 2)
VIG = np.clip(VIG, 0.55, 1)[:, :, None].astype(np.float32)
GRAIN = [(rnd.standard_normal((H // 2, W // 2)) * 7).astype(np.float32) for _ in range(6)]


def grade(img, f):
    bgr = img[:, :, :3].astype(np.float32)
    # bloom: bright parts, blurred at quarter size
    small = cv2.resize(bgr, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
    k = float(np.clip((150 - small.mean()) / 60, 0, 1))
    if k > 0:
        lum = small.max(2, keepdims=True)
        hl = small * np.clip((lum - 170) / 85, 0, 1)
        hl = cv2.GaussianBlur(hl, (0, 0), 9)
        bgr += cv2.resize(hl, (W, H), interpolation=cv2.INTER_LINEAR) * 0.45 * k
    bgr *= VIG
    g = cv2.resize(GRAIN[f % 6], (W, H), interpolation=cv2.INTER_LINEAR)
    bgr += g[:, :, None]
    out = bgr.clip(0, 255).astype(np.uint8)
    # lateral chromatic fringe
    out[:, :, 2] = cv2.warpAffine(out[:, :, 2], np.float32([[1.002, 0, -1.08], [0, 1.002, -1.92]]), (W, H), borderMode=cv2.BORDER_REFLECT)
    out[:, :, 0] = cv2.warpAffine(out[:, :, 0], np.float32([[0.998, 0, 1.08], [0, 0.998, 1.92]]), (W, H), borderMode=cv2.BORDER_REFLECT)
    return out


def render_frame(f):
    t0 = f / FPS
    acc = None
    for k in range(SUB):
        t = t0 + (k / SUB - 0.5) * SHUTTER / FPS
        t = max(0.0, min(DUR - 1e-3, t))
        # never blur across a hard cut on a beat
        if math.floor(t / BEAT) != math.floor(t0 / BEAT) and abs(t0 / BEAT - round(t0 / BEAT)) < 1e-6:
            t = t0
        fr = scene(t, f)
        acc = fr.astype(np.uint16) if acc is None else acc + fr
    img = (acc // SUB).astype(np.uint8)
    return grade(img, f)


def main(test=None):
    if test:
        for tt in test:
            f = int(round(tt * FPS))
            cv2.imwrite("/tmp/k2_%05.2f.jpg" % tt, render_frame(f), [cv2.IMWRITE_JPEG_QUALITY, 90])
        return
    out = "/mnt/user-data/outputs/onda/motion/onda-subilo.mp4"
    tmpv = "/home/claude/onda/motion/k2_video.tmp.mp4"
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", "%dx%d" % (W, H),
                          "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "17",
                          "-pix_fmt", "yuv420p", tmpv], stdin=subprocess.PIPE)
    for f in range(int(DUR * FPS)):
        p.stdin.write(np.ascontiguousarray(render_frame(f)).tobytes())
    p.stdin.close(); p.wait()
    if p.returncode:
        sys.exit("video failed")
    tmpo = out[:-4] + ".tmp.mp4"
    r = subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", tmpv, "-i", "/home/claude/onda/motion/k_track.wav",
                        "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-shortest",
                        "-movflags", "+faststart", tmpo])
    if r.returncode == 0:
        os.replace(tmpo, out)
    print("exit", r.returncode)


if __name__ == "__main__":
    main([float(x) for x in sys.argv[1:]] or None)
