"""onda pro – motion. Same language as "subilo": virtual camera, motion blur by sub-frames, Cycles shots
composited with stage light, variable Urbanist type, mono labels, film grade.
1080x1920, 30 fps, 20 s, synced to p_track.wav."""
import json, math, os, subprocess, sys
from functools import lru_cache
import numpy as np, cv2
import cairocffi as cairo
sys.path.insert(0, "/home/claude/onda/motion")
import vtype
import k7_main as K
from mlib import cycle, HUESO, CARBON, ROJO, NACAR, SOMBRA, DYS, ease, ease_out, ease_in_out
from k7_main import (W, H, QW, QH, NOISE, new_layer, comp_premult, light, glow, spot, mono, fit, brand_wordmark,
                     extruded_word, apply_cam, place_bud, grade, shockwave)

FPS, DUR = 30, 20.0
EV = json.load(open("/home/claude/onda/motion_pro/p_events.json"))
BEAT = 0.5
SUB, SHUTTER = 3, 0.5
CYP = "/home/claude/onda/cy_pro/%04d.png"
SHOT = {"encendido": (1, 66), "revelado": (101, 226), "vincha": (301, 334), "mic": (351, 384),
        "led": (401, 434), "usb": (451, 484), "giro": (501, 596), "final": (601, 720)}
DEEP = (0.045, 0.044, 0.042)


def pulse(t, times, decay=9.0):
    return K.pulse(t, sorted(times), decay)


def last_i(t, times):
    return sum(1 for x in times if x <= t + 1e-6) - 1


@lru_cache(maxsize=96)
def cyp(fr):
    im = cv2.imread(CYP % fr, cv2.IMREAD_UNCHANGED)
    a = im[:, :, 3:4].astype(np.uint16)
    im[:, :, :3] = (im[:, :, :3].astype(np.uint16) * a // 255).astype(np.uint8)
    return im


def shot(name, tl, rate=30.0, offset=0):
    a, b = SHOT[name]
    return cyp(max(a, min(b, a + offset + int(round(tl * rate)))))


def labels(fc, right, a=1.0, col=HUESO):
    mono(fc, "onda pro", 72, 120, 24, col, 0.85 * a)
    mono(fc, right, W - 72, 120, 24, col, 0.85 * a, "right")


def flash(fc, age, dur=0.08, col=HUESO):
    if 0 <= age < dur:
        fc.set_source_rgba(*col, 1 - age / dur); fc.paint()


# ------------------------------------------------------------------ 0-2 encendido
def sc_encendido(t):
    """Dark. Macro on the plate: the LED fills along the wave, a rim light finds the cup."""
    cam = (540, 960, 1.0 + 0.06 * ease_in_out(t / 2), 0.8 * ease_in_out(t / 2))
    arr, surf, ctx = new_layer(DEEP)
    surf.flush()
    arr = place_bud(arr, shot("encendido", t), cam, 540, 960, 1.0)
    ch = [x for x in EV["chirp"] if x < 2.0]
    front, fs, fc = new_layer()
    a = ease((t - 0.25) / 0.5)
    labels(fc, "%02d%%" % min(100, int(100 * ease_in_out(max(0.0, t - 0.2) / 1.15))), a, NACAR)
    # the word: thin -> heavy on every chirp
    word = "encendé."
    n = int(round(len(word) * ease((t - 0.9) / 0.55)))
    size = fit(word, 300, 900)
    cp = pulse(t, ch, 12)
    fc.set_source_rgba(*HUESO, 1.0)
    vtype.draw_text(fc, word, 260, W / 2, 1640, size, align="center",
                    per=lambda i, c: {"alpha": 1.0 if i < n else 0.0, "w": 200 + 500 * cp + 200 * ease((t - 1.6) / 0.35)})
    mono(fc, "isotipo led", W / 2, 1730, 22, NACAR, 0.8 * ease((t - 1.2) / 0.4), "center")
    fs.flush()
    out = comp_premult(arr, front)
    if t > 1.75:
        out = glow(out, spot(540, 960, 900, 1300, 1.0), HUESO, 0.9 * ease((t - 1.75) / 0.25) ** 2)
    return out


# ------------------------------------------------------------------ 2-6 revelado
REV_WORDS = [("cada", HUESO), ("paso.", ROJO), ("cada", HUESO), ("disparo.", ROJO)]


def sc_revelado(t, f):
    u = t - 2.0
    kicks = [x for x in EV["kick"] if 2.0 <= x < 6.0]
    kp = pulse(t, kicks, 8)
    nz = NOISE[f % 4000]
    cam = (540 + 9 * kp * nz[0], 960 + 9 * kp * nz[1], 1.0 + 0.025 * kp + 0.04 * ease_in_out(u / 4), 0)
    arr, surf, ctx = new_layer(CARBON)
    apply_cam(ctx, cam)
    if u < 2.0:
        b = int(u / BEAT)
        v = (u - b * BEAT) / BEAT
        word, col = REV_WORDS[b]
        size = min(420, fit(word, 900, 1040))
        dark = tuple(c * 0.25 for c in col)
        z = 1.25 - 0.25 * ease_out(v * 2.2)
        ctx.save(); ctx.translate(540, 700); ctx.scale(z, z); ctx.translate(-540, -700)
        extruded_word(ctx, word, 900 - 200 * ease_out(v * 2), W / 2, 850, size, -0.02, (540, 1500), 0.7 + 0.5 * kp,
                      layers=10, side_a=(0.03, 0.03, 0.03), side_b=dark, face_top=tuple(min(1, c * 1.25 + 0.1) for c in col), face_bot=col,
                      sweep=-200 + 1500 * v)
        ctx.restore()
    else:
        v = u - 2.0
        n1 = int(round(11 * ease(v / 0.6)))
        ctx.set_source_rgba(*HUESO, 1)
        s1 = fit("lo escuchás", 200, 900)
        vtype.draw_text(ctx, "lo escuchás", 200, W / 2, 430, s1, align="center", per=lambda i, c: {"alpha": 1.0 if i < n1 else 0.0})
        s2 = min(330, fit("primero.", 900, 1000))
        dark = tuple(c * 0.25 for c in ROJO)
        k = ease_out((v - 0.5) / 0.4)
        if k > 0:
            extruded_word(ctx, "primero.", 300 + 600 * k, W / 2, 1720 + 120 * (1 - k), s2, -0.02, (540, 900), 0.6 + 0.5 * kp,
                          layers=10, side_a=(0.03, 0.03, 0.03), side_b=dark, face_top=(0.85, 0.32, 0.27), face_bot=ROJO,
                          sweep=-300 + 1700 * ease((v - 0.6) / 1.2))
    surf.flush()
    arr = light(arr, spot(540, 980, 700, 1050, 1.0) + 0.38, 0.0)
    arr = glow(arr, spot(540, 960, 360, 420, 1.0), HUESO, 0.08 + 0.14 * kp)
    arr = place_bud(arr, shot("revelado", u), cam, 540, 960, 1.0)
    front, fs, fc = new_layer()
    labels(fc, "%02d / 04" % (1 + min(3, int(u))))
    flash(fc, u)
    fs.flush()
    return comp_premult(arr, front)


# ------------------------------------------------------------------ 6-10 detalles
DET = [("vincha", "cuero.", "cuero sintético · costura roja", HUESO),
       ("mic", "voz clara.", "micrófono desmontable", HUESO),
       ("led", "luz propia.", "isotipo led", ROJO),
       ("usb", "2.4 ghz.", "receptor usb inalámbrico", HUESO)]


def sc_detalles(t, f):
    k = min(3, int(t - 6.0))
    v = t - 6.0 - k
    name, word, spec, col = DET[k]
    kp = pulse(t, [x for x in EV["kick"] if 6.0 <= x < 10.0], 9)
    nz = NOISE[f % 4000]
    z = 1.12 - 0.12 * ease_out(v * 2.5)
    cam = (540 + 6 * kp * nz[0], 960 + 6 * kp * nz[1], z, 1.5 * (1 - ease_out(v * 2)) * (1 if k % 2 else -1))
    arr, surf, ctx = new_layer(DEEP)
    surf.flush()
    arr = place_bud(arr, shot(name, v, offset=1), cam, 540, 960, 1.0)
    arr = light(arr, spot(540, 900, 900, 1200, 0.5) + 0.62, 0.0)
    front, fs, fc = new_layer()
    g = cairo.LinearGradient(0, H - 620, 0, H)
    g.add_color_stop_rgba(0, 0, 0, 0, 0); g.add_color_stop_rgba(1, 0, 0, 0, 0.8)
    fc.set_source(g); fc.rectangle(0, H - 620, W, 620); fc.fill()
    size = min(230, fit(word, 900, 960))
    slide = 1 - ease_out(v * 3)
    fc.set_source_rgb(*col)
    vtype.draw_text(fc, word, 900 - 400 * ease_out(v * 2.5), W / 2, 1690 + 110 * slide, size, -0.02, "center",
                    per=lambda i, c: {"alpha": ease(v * 9 - i * 0.4)})
    mono(fc, spec, W / 2, 1772, 22, NACAR, 0.85 * ease((v - 0.2) / 0.3), "center")
    # thin progress line, one segment per detail
    for j in range(4):
        x0 = 72 + j * (W - 144) / 4
        fc.set_source_rgba(*(ROJO if j == k else SOMBRA), 1.0 if j <= k else 0.6)
        fc.rectangle(x0 + 4, 160, (W - 144) / 4 - 8, 3); fc.fill()
    labels(fc, "%02d / 04" % (k + 1))
    flash(fc, v, 0.07)
    fs.flush()
    out = comp_premult(arr, front)
    return shockwave(out, t, [6.0 + k], cx=540, cy=960, speed=2800, amp=22, width=120)


# ------------------------------------------------------------------ 10-12 build (isotype, then onda + pro)
def sc_build(t, f):
    u = t - 10.0
    arr, surf, ctx = new_layer(CARBON)
    z = 1.0 + 0.06 * ease_in_out(u / 2)
    ctx.translate(W / 2, H / 2); ctx.scale(z, z); ctx.translate(-W / 2, -H / 2)
    S = 3.1
    x0 = W / 2 - (4 * 50 - 8) * S / 2
    yc = 880
    d = ease_in_out(min(1, max(0, (u - 0.05) / 1.05)))
    rp = pulse(t, EV["roll"], 18) if u > 1.1 else 0
    ctx.save(); ctx.translate(x0, yc); ctx.scale(S, S)
    cycle(ctx, 0, 0, 50, 8, HUESO, ROJO, d)
    ctx.restore()
    if 0 < d < 1:
        if d < 0.5:
            a = math.pi + math.pi * (d * 2); cxp = x0 + 50 * S; col = HUESO
        else:
            a = math.pi - math.pi * (d * 2 - 1); cxp = x0 + (50 + 92) * S; col = ROJO
        px, py = cxp + 46 * S * math.cos(a), yc + 46 * S * math.sin(a)
        rad = cairo.RadialGradient(px, py, 0, px, py, 70)
        rad.add_color_stop_rgba(0, *col, 0.95); rad.add_color_stop_rgba(1, *col, 0)
        ctx.set_source(rad); ctx.arc(px, py, 70, 0, 2 * math.pi); ctx.fill()
    wa = [ease((u - 1.1 - k * 0.11) / 0.32) for k in range(4)]
    for k in range(4):
        if wa[k] > 0:
            ctx.push_group()
            brand_wordmark(ctx, W / 2, 1300 + 18 * (1 - wa[k]), 1.25, DYS, HUESO)
            ctx.pop_group_to_source()
            lx = W / 2 - 224 * 1.25 + k * 116 * 1.25
            ctx.save(); ctx.rectangle(lx - 6, 1080, 116 * 1.25 + 4, 400); ctx.clip(); ctx.paint_with_alpha(wa[k]); ctx.restore()
    pa = ease((u - 1.55) / 0.2)
    if pa > 0:
        ctx.set_source_rgba(*ROJO, pa)
        vtype.draw_text(ctx, "pro", 800, W / 2, 1520 + 30 * (1 - pa), 110, 0.02, "center")
    surf.flush()
    arr = light(arr, spot(540, 1000, 820, 900, 1.0 + 0.15 * rp) + 0.18, 0.0)
    arr = glow(arr, spot(540, yc, 420, 300, 1.0), HUESO, 0.05 + 0.05 * rp)
    front, fs, fc = new_layer()
    labels(fc, "sonido que se expande.", ease(u / 0.4), NACAR)
    fs.flush()
    arr = comp_premult(arr, front)
    if u > 1.82:
        arr = glow(arr, np.ones((QH, QW), np.float32), HUESO, ease((u - 1.82) / 0.18) * 0.9)
    return arr


# ------------------------------------------------------------------ 12-16 drop
DROP = [("giro", ROJO, "7.1", HUESO), ("giro", CARBON, "envolvente.", HUESO), ("led", CARBON, "53 mm.", ROJO),
        ("giro", ROJO, "graves.", HUESO), ("usb", CARBON, "sin cables.", HUESO), ("giro", ROJO, "30 horas.", HUESO),
        ("giro", CARBON, "onda", HUESO), ("giro", ROJO, "pro.", HUESO)]


def sc_drop(t, f):
    b = min(7, int((t - 12.0) / BEAT))
    u = (t - 12.0 - b * BEAT) / BEAT
    name, bgc, word, wcol = DROP[b]
    kp = pulse(t, [x for x in EV["kick"] if 12 <= x < 16], 8)
    rots = [-3, 2, -2, 3, -2, 2, -3, 0]
    nz = NOISE[f % 4000]
    cam = (540 + 14 * kp * nz[0], 960 + 14 * kp * nz[1], 1.10 - 0.10 * ease_out(u * 1.4) + 0.04 * kp, rots[b] * (1 - ease_out(u * 1.2)))
    arr, surf, ctx = new_layer(bgc)
    apply_cam(ctx, cam)
    size = min(460, fit(word, 900, 1060))
    slide = 1 - ease_out(u * 3)
    macro = name != "giro"
    if not macro:
        dark = tuple(c * 0.25 for c in wcol)
        wy = 1690
        extruded_word(ctx, word, 900 - 300 * ease_out(u * 2), W / 2, wy + 160 * slide, size, -0.02, (540, wy - 900), 0.55 + 0.6 * kp,
                      layers=10, side_a=(0.03, 0.03, 0.03), side_b=dark, face_top=tuple(min(1, c * 1.25 + 0.1) for c in wcol), face_bot=wcol,
                      sweep=-200 + 1500 * u, per=lambda i, c: {"dy": 0 if ease(u * 9 - i * 0.4) > 0.5 else 4000})
    for x in EV["stab"]:
        if 12 <= x <= t and t - x < 0.35:
            age = (t - x) / 0.35
            ctx.set_source_rgba(*HUESO, 0.6 * (1 - age)); ctx.set_line_width(3)
            ctx.arc(540, 900, 160 + 760 * ease_out(age), 0, 2 * math.pi); ctx.stroke()
    surf.flush()
    arr = light(arr, spot(540, 900, 640, 900, 1.0) + 0.30, 0.0)
    arr = glow(arr, spot(540, 880, 300, 380, 1.0), HUESO, 0.22 + 0.25 * kp)
    if macro:
        img = shot(name, 0.45 + u * 0.5, offset=1)
    else:
        img = cyp(min(SHOT["giro"][1], SHOT["giro"][0] + int(round((t - 12.0) * 24))))
    arr = place_bud(arr, img, cam, 540, 960, 1.0)
    front, fs, fc = new_layer()
    if b % 2 == 1 and not macro:
        apply_cam(fc, cam)
        vtype.STROKE[0] = 3
        fc.set_source_rgba(*HUESO, 0.85)
        vtype.draw_text(fc, "onda", 700, W + 300 - 2900 * u, 1500, 900, -0.02, "left")
        vtype.STROKE[0] = 0
        fc.identity_matrix()
    if macro:
        grad = cairo.LinearGradient(0, H - 560, 0, H)
        grad.add_color_stop_rgba(0, 0, 0, 0, 0); grad.add_color_stop_rgba(1, 0, 0, 0, 0.78)
        fc.set_source(grad); fc.rectangle(0, H - 560, W, 560); fc.fill()
        fsz = min(250, fit(word, 900, 960))
        fc.set_source_rgb(*wcol)
        vtype.draw_text(fc, word, 900 - 300 * ease_out(u * 2), W / 2, 1740 + 120 * slide, fsz, -0.02, "center",
                        per=lambda i, c: {"alpha": ease(u * 9 - i * 0.4)})
    labels(fc, "%02d / 08" % (b + 1))
    flash(fc, t - 12.0)
    fs.flush()
    return comp_premult(arr, front)


# ------------------------------------------------------------------ 16-20 final
def sc_final(t):
    u = t - 16.0
    cam = (540, 960, 1.0 + 0.03 * ease_in_out(u / 4), 0)
    arr, surf, ctx = new_layer(CARBON)
    for k in range(5):
        age = u - 1.45 - k * 0.3
        if age > 0:
            r = 180 + 900 * ease_out(min(1, age / 1.8))
            ctx.set_source_rgba(*ROJO, max(0, 1 - age / 1.8) * 0.6); ctx.set_line_width(3)
            ctx.arc(540, 640, r, 0, 2 * math.pi); ctx.stroke()
    surf.flush()
    up = ease((u - 0.3) / 1.6)
    arr = light(arr, spot(540, 800, 800, 1100, 1.0) * up + 0.25 + 0.75 * up, 0.0)
    arr = glow(arr, spot(540, 700, 520, 560, 1.0), HUESO, 0.10 * up)
    arr = place_bud(arr, shot("final", u), cam, 540, 960, 1.0)
    front, fs, fc = new_layer()
    amp = 1 + 2.6 * math.exp(-max(0, u - 2.0) * 2.2) * math.cos(max(0, u - 2.0) * 2 * math.pi * 3.2)
    dys = tuple(d * amp for d in DYS)
    wa = ease((u - 1.9) / 0.3)
    fc.push_group()
    brand_wordmark(fc, W / 2 - 95, 1555, 1.25, dys, HUESO)
    fc.pop_group_to_source(); fc.paint_with_alpha(wa)
    pa = ease_out((u - 2.25) / 0.3)
    if pa > 0:
        fc.set_source_rgba(*ROJO, pa)
        vtype.draw_text(fc, "pro", 800, W / 2 + 236 + 40 * (1 - pa), 1617, 118, 0.0, "left")
    tag = "sonido que se expande."
    n = int(len(tag) * ease((u - 2.5) / 0.8))
    fc.set_source_rgb(*HUESO)
    vtype.draw_text(fc, tag, 300, W / 2, 1735, 54, 0, "center", per=lambda i, c: {"alpha": 1.0 if i < n else 0.0})
    mono(fc, "onda pro · 2027", W / 2, H - 110, 24, NACAR, ease((u - 3.0) / 0.5), "center")
    labels(fc, "", ease((u - 0.5) / 0.6), NACAR)
    fs.flush()
    out = comp_premult(arr, front)
    sw = (u - 2.4) / 0.9
    if 0 < sw < 1:
        out = glow(out, spot(-100 + 1280 * ease_in_out(sw), 1520, 170, 110, 1.0), HUESO, 0.35 * math.sin(math.pi * sw))
    if u > 3.4:
        out = light(out, np.full((QH, QW), 1 - ease((u - 3.4) / 0.6), np.float32), 0.0)
    return out


def scene(t, f):
    if t < 2.0:
        return sc_encendido(t)
    if t < 6.0:
        return sc_revelado(t, f)
    if t < 10.0:
        return sc_detalles(t, f)
    if t < 12.0:
        return sc_build(t, f)
    if t < 16.0:
        return sc_drop(t, f)
    return sc_final(t)


CUTS = [2.0, 6.0, 7.0, 8.0, 9.0, 10.0, 12.0, 16.0] + [12.0 + k * BEAT for k in range(8)]


def render_frame(f):
    t0 = f / FPS
    acc = None
    for k in range(SUB):
        t = t0 + (k / SUB - 0.5) * SHUTTER / FPS
        t = max(0.0, min(DUR - 1e-3, t))
        if any(t < c <= t0 + 1e-6 for c in CUTS):      # never blur across a cut
            t = t0
        fr = scene(t, f)
        acc = fr.astype(np.uint16) if acc is None else acc + fr
    img = (acc // SUB).astype(np.uint8)
    return grade(img, f)


def main(test=None):
    if test:
        for tt in test:
            fr = int(round(tt * FPS))
            cv2.imwrite("/tmp/p_%05.2f.jpg" % tt, render_frame(fr), [cv2.IMWRITE_JPEG_QUALITY, 90])
        return
    out = "/mnt/user-data/outputs/onda/motion/onda-pro.mp4"
    tmpv = "/home/claude/onda/motion_pro/p_video.tmp.mp4"
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", "%dx%d" % (W, H),
                          "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "17",
                          "-pix_fmt", "yuv420p", tmpv], stdin=subprocess.PIPE)
    for fr in range(int(DUR * FPS)):
        p.stdin.write(np.ascontiguousarray(render_frame(fr)).tobytes())
    p.stdin.close(); p.wait()
    if p.returncode:
        sys.exit("video failed")
    tmpo = out[:-4] + ".tmp.mp4"
    r = subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", tmpv, "-i", "/home/claude/onda/motion_pro/p_track.wav",
                        "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-shortest",
                        "-movflags", "+faststart", tmpo])
    if r.returncode == 0:
        os.replace(tmpo, out)
    print("exit", r.returncode)


if __name__ == "__main__":
    main([float(x) for x in sys.argv[1:]] or None)
