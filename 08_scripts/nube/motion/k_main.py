"""onda – "subilo": kinetic type piece synced to k_track.wav. 1080x1920, 30 fps, 19 s."""
import json, math, os, subprocess, sys
import numpy as np, cv2
import cairocffi as cairo
sys.path.insert(0, "/home/claude/onda/motion")
import vtype
from mlib import wordmark, HUESO, CARBON, ROJO, NACAR, SOMBRA, DYS, ease, ease_out, ease_in_out

W, H, FPS, DUR = 1080, 1920, 30, 19.0
EV = json.load(open("/home/claude/onda/motion/k_events.json"))
RMS, BANDS = np.array(EV["rms"]), np.array(EV["bands"])
BEAT = 0.5
rng = np.random.default_rng(3)
SHAKE = rng.standard_normal((int(DUR * FPS) + 2, 2))


def pulse(t, times, decay=9.0):
    """Envelope of the latest event at or before t."""
    p = [x for x in times if x <= t + 1e-6]
    return math.exp(-(t - p[-1]) * decay) if p else 0.0


def last_i(t, times):
    return sum(1 for x in times if x <= t + 1e-6) - 1


def mono(ctx, txt, x, y, size, color, alpha=1.0, align="left", track=0.12):
    ctx.select_font_face("IBM Plex Mono")
    ctx.set_font_size(size)
    txt = txt.upper()
    widths = [ctx.text_extents(c)[4] for c in txt]
    total = sum(widths) + track * size * (len(txt) - 1)
    if align == "center":
        x -= total / 2
    elif align == "right":
        x -= total
    ctx.set_source_rgba(*color, alpha)
    for c, w in zip(txt, widths):
        ctx.move_to(x, y); ctx.show_text(c); x += w + track * size


def fit(text, wght, width, track=0.0):
    return width / vtype.measure(text, wght, track)


def bg(ctx, c):
    ctx.set_source_rgb(*c); ctx.paint()


def brand_wordmark(ctx, cx, cy, S, dys=DYS, ink=CARBON):
    ctx.save(); ctx.translate(cx - 224 * S, cy - 50 * S); ctx.scale(S, S)
    wordmark(ctx, dys, ink=ink)
    ctx.restore()


# ---------------------------------------------------------------- photos for the drop
SRC = "/home/claude/onda/v2/onda-uno-v2-%s.jpg"
CUTS = [("cerrado", 900, 820, 1.0, "graves."), ("macro", 1450, 900, 1.3, "claridad."),
        ("hero", 1150, 900, 1.0, "40 horas."), ("despiece", 1000, 1000, 1.08, "cero ruido."),
        ("hueso-hero", 1480, 950, 1.0, "sin cables."), ("macro", 1520, 760, 1.85, "todo el día."),
        ("cerrado", 760, 620, 1.55, "onda"), ("hueso-hero", 1180, 820, 1.2, "uno.")]
IMG = {}
for name, *_ in CUTS:
    if name not in IMG:
        im = cv2.imread(SRC % name)
        IMG[name] = cv2.cvtColor(im, cv2.COLOR_BGR2BGRA)
GRAD = np.zeros((H, W, 1), np.float32)
yy = np.arange(H)[:, None] / H
GRAD[:, :, 0] = np.clip((yy - 0.58) / 0.3, 0, 1) ** 1.3 * 0.92
HUESO_BGRA = np.array([228, 235, 238, 255], np.float32)


def photo_frame(k, u, split):
    name, cx, cy, z, _ = CUTS[k]
    src = IMG[name]
    sh, sw = src.shape[:2]
    zz = z * (1.0 + 0.10 * (1 - ease_out(u * 2)) + 0.03 * u)
    ch = sh / zz; cw = ch * W / H
    cx = min(max(cx, cw / 2), sw - cw / 2); cy = min(max(cy, ch / 2), sh - ch / 2)
    sc = W / cw
    M = np.float32([[sc, 0, -(cx - cw / 2) * sc], [0, sc, -(cy - ch / 2) * sc]])
    out = cv2.warpAffine(src, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    out = (out * (1 - GRAD) + HUESO_BGRA * GRAD).astype(np.uint8)
    s = int(split)
    if s:
        out[:, :, 2] = np.roll(out[:, :, 2], s, 1)   # red channel right
        out[:, :, 0] = np.roll(out[:, :, 0], -s, 1)  # blue channel left
    return np.ascontiguousarray(out)


# ---------------------------------------------------------------- scenes
def s_intro(ctx, t):
    bg(ctx, CARBON)
    hats = [x for x in EV["hat"] if x < 2.0]
    hp = pulse(t, hats, 30)
    # oscilloscope line with a travelling pulse
    pos = ease_in_out(t / 2.0) * 1.3 - 0.15
    amp = 40 + 300 * (t / 2.0) ** 2
    for k, (col, lw, off) in enumerate([(ROJO, 3, 0.05), (SOMBRA, 2, -0.05), (HUESO, 4, 0.0)]):
        ctx.set_source_rgb(*col); ctx.set_line_width(lw)
        ctx.new_path()
        for i in range(0, W + 1, 4):
            x = i / W
            g = math.exp(-((x - pos - off) / (0.08 + 0.1 * t / 2)) ** 2)
            y = 1300 + amp * g * math.sin(x * (60 + k * 9) - t * 25) + hp * 10 * math.sin(x * 210 + k)
            (ctx.move_to if i == 0 else ctx.line_to)(i, y)
        ctx.stroke()
    # escuchá. typed letter by letter on the 16ths
    word = "escuchá."
    n = min(len(word), max(0, last_i(t, hats) - 5))
    if n > 0:
        size = fit(word, 200, 900)
        ctx.set_source_rgb(*HUESO)
        vtype.draw_text(ctx, word, 200, W / 2, 900, size, align="center",
                        per=lambda i, c: {"alpha": 1.0 if i < n else 0.0, "w": 200 + 500 * pulse(t, hats[i + 5:i + 6], 14)})
    mono(ctx, "onda uno", 72, 120, 24, NACAR, 0.8)
    mono(ctx, "%03d bpm" % min(120, int(120 * ease_out(t / 1.4))), W - 72, 120, 24, NACAR, 0.8, "right")


def s_mas(ctx, t, f):
    kicks = [2.0, 2.5, 3.0]
    b = last_i(t, [2.0, 2.5, 3.0, 3.5])
    if b < 3:
        bg(ctx, CARBON)
        for i in range(b + 1):
            kp = pulse(t, kicks[i:i + 1], 7)
            size = [300, 380, 470][i]
            y = [620, 1060, 1580][i]
            col = ROJO if i == b else HUESO
            ctx.set_source_rgb(*col)
            punch = 1 + 0.18 * kp
            ctx.save(); ctx.translate(W / 2, y); ctx.scale(punch, punch); ctx.translate(-W / 2, -y)
            vtype.draw_text(ctx, "más.", 420 + 480 * kp, W / 2, y, size, align="center")
            ctx.restore()
    else:
        u = (t - 3.5) / 0.5
        bg(ctx, ROJO)
        kp = pulse(t, [3.5], 6)
        sx = 1.0
        size = fit("fuerte.", 900, 1000)
        ctx.set_source_rgb(*HUESO)
        ctx.save()
        ctx.translate(W / 2, 1180); ctx.scale(1, 1 + 2.6 * ease_out(u * 1.6) - 0.5 * kp); ctx.translate(-W / 2, -1180)
        vtype.draw_text(ctx, "fuerte.", 900, W / 2, 1180, size, align="center",
                        per=lambda i, c: {"dy": -40 * kp * math.sin(i * 1.7 + t * 30)})
        ctx.restore()
        mono(ctx, "+ 12 db", 72, 160, 26, HUESO, 0.9)


def s_graves(ctx, t, f):
    second = t >= 6.0
    bands = BANDS[min(f, len(BANDS) - 1)]
    if not second:
        bg(ctx, CARBON)
        word, ink, barcol, lo = "graves", HUESO, ROJO, 0
    else:
        bg(ctx, HUESO)
        word, ink, barcol, lo = "agudos", CARBON, ROJO, 2
    # 36 EQ bars interpolated from 8 bands, with a little per-bar jitter
    nb = 36
    vals = np.interp(np.linspace(0, 7, nb), np.arange(8), bands)
    jit = 0.85 + 0.3 * np.abs(np.sin(np.arange(nb) * 2.3 + t * 17))
    bw = W / nb
    ctx.set_source_rgb(*barcol)
    for i, v in enumerate(vals * jit):
        h = 60 + 820 * v ** 1.6
        if not second:
            ctx.rectangle(i * bw + 2, H - h, bw - 4, h)
        else:
            ctx.rectangle(i * bw + 2, 0, bw - 4, h * 0.85)
    ctx.fill()
    # the word: each letter is a band
    size = fit(word, 500, 940, 0.05)
    base = 1180 if not second else 1260
    ctx.set_source_rgb(*ink)

    def per(i, c):
        v = bands[min(7, lo + i)]
        return {"sy": 0.5 + 1.7 * v ** 1.4, "sx": 1.0, "w": 150 + 600 * v, "dy": 0}
    vtype.draw_text(ctx, word, 500, W / 2, base, size, 0.05, "center", per)
    mono(ctx, "20 hz" if not second else "20 khz", 72, 140 if not second else H - 100, 26, ink, 0.85)
    mono(ctx, "graves" if not second else "agudos", W - 72, 140 if not second else H - 100, 26, ink, 0.85, "right")


def s_silencio(ctx, t):
    u = t - 8.0
    bg(ctx, HUESO)
    # noise rings collapsing inward and cancelling
    for k in range(9):
        R0 = 300 + k * 130
        r = R0 * (1 - ease_in_out(min(1, u / 1.3))) + 40 * k * (1 - min(1, u / 1.3))
        a = (1 - min(1, u / 1.2)) * (0.9 - k * 0.07)
        if r < 2 or a <= 0:
            continue
        ctx.set_source_rgba(*CARBON, a); ctx.set_line_width(2)
        ctx.new_path()
        for j in range(181):
            th = j / 180 * 2 * math.pi
            rr = r + (1 - min(1, u / 1.1)) * 26 * math.sin(th * (7 + k) + k + u * 9) * math.sin(th * 3 - u * 4)
            (ctx.move_to if j == 0 else ctx.line_to)(W / 2 + rr * math.cos(th), H / 2 + rr * math.sin(th))
        ctx.close_path(); ctx.stroke()
    # the word: thin, slowly opening
    a = ease((u - 0.5) / 0.6) * (1 - ease((u - 1.75) / 0.25))
    size = 150
    ctx.set_source_rgba(*CARBON, a)
    vtype.draw_text(ctx, "silencio.", 100, W / 2, H / 2 + 50, size, 0.02 + 0.12 * ease_out(u / 2), "center")
    mono(ctx, "cancelación activa de ruido", W / 2, H / 2 + 170, 24, SOMBRA, a, "center")
    # a single red dot holds the centre
    ctx.set_source_rgba(*ROJO, ease((u - 1.2) / 0.3))
    ctx.arc(W / 2, H / 2 - 160, 9, 0, 2 * math.pi); ctx.fill()


def s_build(ctx, t, f):
    u = (t - 10.0) / 2.0
    rolls = EV["roll"]
    rp = pulse(t, rolls, 14)
    bg(ctx, CARBON)
    # rings bursting on every roll hit
    for x in rolls:
        if x <= t:
            age = t - x
            if age < 0.6:
                r = 60 + 1400 * ease_out(age / 0.6)
                ctx.set_source_rgba(*ROJO, (1 - age / 0.6) * 0.9)
                ctx.set_line_width(4 + 10 * (1 - age / 0.6))
                ctx.arc(W / 2, H / 2, r, 0, 2 * math.pi); ctx.stroke()
    # the wordmark, wobbling harder and zooming into the o
    zoom = 2.0 + 1.6 * u + 90 * ease((u - 0.82) / 0.18) ** 3
    wob = 1 + 2.5 * rp + 2 * u
    dys = tuple(d * wob * math.cos(t * 18) for d in DYS)
    sx, sy = SHAKE[f] * (4 + 22 * u)
    # zoom toward the centre of the o (unit x 50, y 50 + dys[0])
    ocx = W / 2 - 224 * zoom + 50 * zoom
    S = zoom
    tx = W / 2 + sx - (50 - 224) * S * ease((u - 0.6) / 0.4) - 224 * S * (1 - ease((u - 0.6) / 0.4)) + 224 * S - 224 * S
    ctx.save()
    focus = ease((u - 0.6) / 0.4)
    cx = W / 2 + sx + (174 * S) * focus      # moves the o's centre to the screen centre as we zoom
    cy = H / 2 + sy - dys[0] * S * focus
    brand_wordmark(ctx, cx, cy, S, dys, HUESO)
    ctx.restore()
    mono(ctx, "%d" % (3 - min(2, int(u * 3))), W / 2, 260, 40, NACAR, 0.9 * (1 - focus), "center")


def s_drop(ctx_holder, t, f):
    b = min(7, int((t - 12.0) / BEAT))
    u = (t - 12.0 - b * BEAT) / BEAT
    kp = pulse(t, [x for x in EV["kick"] if 12 <= x < 16], 8)
    arr = photo_frame(b, u, 22 * kp)
    surf = cairo.ImageSurface.create_for_data(memoryview(arr.reshape(-1)), cairo.FORMAT_RGB24, W, H, W * 4)
    ctx = cairo.Context(surf)
    # stab rings from centre
    for x in EV["stab"]:
        if 12 <= x <= t and t - x < 0.35:
            age = (t - x) / 0.35
            ctx.set_source_rgba(*HUESO, 0.85 * (1 - age)); ctx.set_line_width(3)
            ctx.arc(W / 2, H * 0.42, 120 + 700 * ease_out(age), 0, 2 * math.pi); ctx.stroke()
    if b % 2 == 1:
        vtype.STROKE[0] = 3
        ctx.set_source_rgba(*HUESO, 0.95)
        vtype.draw_text(ctx, "onda", 700, W + 200 - 2600 * u, 1100, 900, -0.02, "left")
        vtype.STROKE[0] = 0
    if t - 12.0 < 0.1:
        ctx.set_source_rgba(*HUESO, 1 - (t - 12.0) / 0.1); ctx.paint()
    # word for this beat
    word = CUTS[b][4]
    size = min(230, fit(word, 800, 940))
    ctx.set_source_rgb(*(ROJO if b in (2, 7) else CARBON))
    slide = 1 - ease_out(u * 3.5)
    vtype.draw_text(ctx, word, 900 - 250 * ease_out(u * 2), 72, 1690 + 90 * slide, size, -0.01, "left",
                    per=lambda i, c: {"alpha": ease(u * 8 - i * 0.35)})
    # scrolling red band
    ctx.set_source_rgb(*ROJO); ctx.rectangle(0, 1760, W, 70); ctx.fill()
    band = "onda uno · sonido que se expande · " * 6
    mono(ctx, band, 40 - ((t - 12) * 520) % 2050, 1806, 26, HUESO)
    mono(ctx, "%02d / 08" % (b + 1), W - 72, 120, 24, CARBON, 0.85, "right")
    hud(ctx, t, CARBON)
    surf.flush()
    return arr


def s_final(ctx, t):
    u = t - 16.0
    bg(ctx, HUESO)
    # rings expanding outward: the sound spreading
    for k in range(5):
        age = u - k * 0.32
        if age > 0:
            r = 140 + 900 * ease_out(min(1, age / 1.8))
            ctx.set_source_rgba(*ROJO, max(0, 1 - age / 1.8) * 0.8); ctx.set_line_width(3)
            ctx.arc(W / 2, 860, r, 0, 2 * math.pi); ctx.stroke()
    amp = 1 + 2.6 * math.exp(-u * 2.2) * math.cos(u * 2 * math.pi * 3.2)
    dys = tuple(d * amp for d in DYS)
    S = 1.85 * (1 + 0.15 * math.exp(-u * 7))
    brand_wordmark(ctx, W / 2, 860, S, dys, CARBON)
    tag = "sonido que se expande."
    n = int(len(tag) * ease((u - 0.6) / 0.8))
    ctx.set_source_rgb(*CARBON)
    vtype.draw_text(ctx, tag, 300, W / 2, 1180, 64, 0, "center", per=lambda i, c: {"alpha": 1.0 if i < n else 0.0})
    mono(ctx, "onda uno · 2027", W / 2, H - 140, 26, SOMBRA, ease((u - 1.4) / 0.5), "center")


def hud(ctx, t, ink=None):
    """Four beat dots, bottom right, lit on the downbeat of each beat while the beat runs."""
    if not (2.0 <= t < 8.0 or 10.0 <= t < 16.0):
        return
    b = int(t / BEAT) % 4
    bp = math.exp(-((t % BEAT)) * 8)
    base = ink or (HUESO if 2.0 <= t < 6.0 or 10 <= t < 12 else CARBON)
    if 3.5 <= t < 4.0:
        base = HUESO
    for k in range(4):
        x = W - 72 - (3 - k) * 30
        if k == b:
            ctx.set_source_rgba(*ROJO if t < 3.5 or t >= 4 else HUESO, 1)
            ctx.arc(x, H - 70, 7 + 4 * bp, 0, 2 * math.pi)
        else:
            ctx.set_source_rgba(*base, 0.35)
            ctx.arc(x, H - 70, 6, 0, 2 * math.pi)
        ctx.fill()


def render_frame(f):
    t = f / FPS
    if 12.0 <= t < 16.0:
        return s_drop(None, t, f)
    arr = np.zeros((H, W, 4), np.uint8)
    surf = cairo.ImageSurface.create_for_data(memoryview(arr.reshape(-1)), cairo.FORMAT_RGB24, W, H, W * 4)
    ctx = cairo.Context(surf)
    if t < 2.0:
        s_intro(ctx, t)
    elif t < 4.0:
        ctx.save(); sx, sy = SHAKE[f] * 26 * pulse(t, [3.5], 6) if t >= 3.5 else (0, 0); ctx.translate(sx, sy)
        s_mas(ctx, t, f); ctx.restore()
    elif t < 8.0:
        s_graves(ctx, t, f)
    elif t < 10.0:
        s_silencio(ctx, t)
    elif t < 12.0:
        s_build(ctx, t, f)
    else:
        s_final(ctx, t)
    hud(ctx, t)
    surf.flush()
    # clap glitch in the graves section: slice and shift horizontal bands
    if 4.0 <= t < 8.0:
        cp = pulse(t, EV["clap"], 18)
        if cp > 0.15:
            for k in range(7):
                y0 = int(rng.integers(0, H - 120)); hh = int(rng.integers(20, 120))
                arr[y0:y0 + hh] = np.roll(arr[y0:y0 + hh], int(rng.integers(-90, 90) * cp), 1)
    return arr


def main(test=None):
    if test:
        for tt in test:
            f = int(round(tt * FPS))
            a = render_frame(f)
            cv2.imwrite("/tmp/k_%05.2f.jpg" % tt, cv2.cvtColor(a, cv2.COLOR_BGRA2BGR), [cv2.IMWRITE_JPEG_QUALITY, 90])
        return
    out = "/mnt/user-data/outputs/onda/motion/onda-subilo.mp4"
    tmpv = "/home/claude/onda/motion/k_video.tmp.mp4"
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", "%dx%d" % (W, H),
                          "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
                          "-pix_fmt", "yuv420p", tmpv], stdin=subprocess.PIPE)
    for f in range(int(DUR * FPS)):
        p.stdin.write(render_frame(f).tobytes())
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
