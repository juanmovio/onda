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


CY = "/home/claude/onda/cy/%s/%04d.png"
CY_START = {"intro": 1, "giro": 101, "macro": 201, "estuche": 301, "par": 401, "final": 501}
CY_LEN = {"intro": 61, "giro": 41, "macro": 41, "estuche": 41, "par": 41, "final": 91}


@lru_cache(maxsize=64)
def cy_frame(shot, k):
    k = max(0, min(CY_LEN[shot] - 1, k))
    im = cv2.imread(CY % (shot, CY_START[shot] + k), cv2.IMREAD_UNCHANGED)   # straight alpha from Blender
    a = im[:, :, 3:4].astype(np.uint16)
    im[:, :, :3] = (im[:, :, :3].astype(np.uint16) * a // 255).astype(np.uint8)
    return im


def cy_at(shot, tsec):
    return cy_frame(shot, int(round(tsec * 30)))


# ---- light: masks in screen space (quarter resolution, upscaled)
QW, QH = W // 4, H // 4
QY, QX = np.mgrid[0:QH, 0:QW].astype(np.float32) * 4


def spot(cx, cy, rx, ry, inten=1.0, soft=1.0):
    d = ((QX - cx) / rx) ** 2 + ((QY - cy) / ry) ** 2
    return inten * np.exp(-d * 1.6 / soft)


def blade(y, width, inten=1.0, ang=0.0):
    d = (QY - y) * math.cos(ang) - (QX - W / 2) * math.sin(ang)
    return inten * np.exp(-(d / width) ** 2)


def light(arr, mask, ambient=0.0, bg=None):
    """Multiply the frame by ambient + mask (screen-space light). bg: colour the darkness falls to."""
    m = cv2.resize(np.clip(ambient + mask, 0, 1.6).astype(np.float32), (W, H), interpolation=cv2.INTER_LINEAR)[:, :, None]
    rgb = arr[:, :, :3].astype(np.float32)
    if bg is None:
        out = rgb * m
    else:
        base = np.array([bg[2] * 255, bg[1] * 255, bg[0] * 255], np.float32)
        out = base * 0.0 + rgb * m
    arr[:, :, :3] = out.clip(0, 255).astype(np.uint8)
    return arr


def glow(arr, mask, color, k=1.0):
    m = cv2.resize(mask.astype(np.float32), (W, H), interpolation=cv2.INTER_LINEAR)[:, :, None]
    col = np.array([color[2], color[1], color[0]], np.float32) * 255 * k
    arr[:, :, :3] = (arr[:, :, :3].astype(np.float32) + m * col).clip(0, 255).astype(np.uint8)
    return arr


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
    """Black. A light strip finds the earbud (Cycles), the word is lit by a spot that follows it."""
    hats = [x for x in EV["hat"] if x < 2.0]
    cam = (540, 980, 1.0 + 0.10 * ease_in_out(t / 2), -1.5 * ease_in_out(t / 2))
    arr, surf, ctx = new_layer(CARBON)
    apply_cam(ctx, cam)
    word = "escuchá."
    n = min(len(word), max(0, last_i(t, hats) - 5))
    size = fit(word, 300, 960)
    ctx.set_source_rgba(*HUESO, 1.0)
    vtype.draw_text(ctx, word, 300, W / 2, 1560, size, align="center",
                    per=lambda i, c: {"alpha": 1.0 if i < n else 0.0, "w": 200 + 600 * pulse(t, hats[i + 5:i + 6], 10)})
    surf.flush()
    sx = -300 + 1700 * ease_in_out(min(1, t / 1.3))
    m = spot(sx, 1500, 600, 300, 1.2) + spot(540, 1300, 900, 900, 0.75 * ease((t - 0.9) / 0.8))
    arr = light(arr, m, 0.0)
    arr = place_bud(arr, cy_at("intro", t), (540, 960, 1.0, 0), 540, 960, 1.0)
    front, fs, fc = new_layer()
    a = ease((t - 0.3) / 0.6)
    mono(fc, "onda uno", 72, 120, 24, NACAR, 0.85 * a)
    mono(fc, "%03d bpm" % min(120, int(120 * ease_out(t / 1.4))), W - 72, 120, 24, NACAR, 0.85 * a, "right")
    fs.flush()
    return comp_premult(arr, front)


MAS_Y = [470, 980, 1500]


def sc_mas(t):
    """Each beat a stage spot snaps onto the new word; the camera pushes in close and then lets go."""
    beats = [2.0, 2.5, 3.0, 3.5]
    b = last_i(t, beats)
    if b < 3:
        u = (t - beats[b]) / BEAT
        prev_y = MAS_Y[b - 1] if b > 0 else MAS_Y[0] - 900
        k = ease_in_out(min(1, (t - beats[b]) / 0.13))
        cy = prev_y + (MAS_Y[b] - prev_y) * k
        rots = [-6, 5, -4]
        rot = rots[b] * (1 - ease_out(u))
        zoom = 1.72 - 0.32 * ease_out(u * 1.3)
        if b == 2 and t > 3.28:
            pb = ease_in_out((t - 3.28) / 0.22)
            cy = cy + (990 - cy) * pb; zoom = zoom + (0.92 - zoom) * pb; rot = rot * (1 - pb)
        sh = pulse(t, beats[:3], 10)
        nz = NOISE[int(t * 60) % 4000]
        cam = (540 + 16 * sh * nz[0], cy + 16 * sh * nz[1], zoom, rot)
        arr, surf, ctx = new_layer(CARBON)
        apply_cam(ctx, cam)
        for i in range(b + 1):
            kp = pulse(t, beats[i:i + 1], 7)
            act = i == b
            extruded_word(ctx, "más.", 520 + 380 * kp, W / 2, MAS_Y[i] + 110, 330, 0.0, (540 + 300 * (i - 1), MAS_Y[i] - 700), 1.0 + 1.2 * kp,
                          layers=16, side_a=(0.06, 0.02, 0.02) if act else (0.05, 0.05, 0.05), side_b=(0.45, 0.08, 0.06) if act else SOMBRA,
                          face_top=(0.95, 0.42, 0.36) if act else HUESO, face_bot=ROJO if act else NACAR,
                          sweep=(-200 + 1400 * min(1, (t - beats[i]) / 0.45)) if act else None)
        surf.flush()
        # spot: flickers on at the hit (2 frames), centred on the active word on screen
        on = 0.0 if (t - beats[b]) < 0.022 else (0.55 if (t - beats[b]) < 0.05 else 1.0)
        pull = ease_in_out((t - 3.28) / 0.22) if b == 2 else 0
        m = spot(540, 960, 760 + 500 * pull, 520 + 700 * pull, 1.25 * on) + 0.10
        return light(arr, m, 0.0)
    u = (t - 3.5) / 0.5
    kp = pulse(t, [3.5], 6)
    nz = NOISE[int(t * 90) % 4000]
    cam = (540 + 34 * kp * nz[0], 1150 + 34 * kp * nz[1], 0.85 + 0.55 * ease_out(u), 4 * (1 - ease_out(u * 2)))
    arr, surf, ctx = new_layer(ROJO)
    apply_cam(ctx, cam)
    size = fit("fuerte.", 900, 1000)
    ctx.set_source_rgb(*HUESO)
    ctx.save(); ctx.translate(W / 2, 1180); ctx.scale(1, 1 + 2.4 * ease_out(u * 1.6) - 0.5 * kp); ctx.translate(-W / 2, -1180)
    extruded_word(ctx, "fuerte.", 900, W / 2, 1180, size, 0.0, (540, 2400), 0.8 + 1.4 * kp, layers=16,
                  side_a=(0.12, 0.02, 0.02), side_b=(0.30, 0.05, 0.04), face_top=(1, 1, 1), face_bot=HUESO,
                  sweep=-300 + 1700 * u, per=lambda i, c: {"dy": -40 * kp * math.sin(i * 1.7 + t * 30)})
    ctx.restore()
    surf.flush()
    arr = light(arr, spot(540, 900, 900, 1300, 1.0) + 0.35, 0.0)
    arr = glow(arr, np.ones((QH, QW), np.float32), HUESO, 0.55 * math.exp(-(t - 3.5) * 14))
    front, fs, fc = new_layer()
    mono(fc, "+ 12 db", 72, 140, 26, HUESO, 0.9)
    fs.flush()
    return comp_premult(arr, front)


# ---------------------------------------------------------------- lit, extruded type
def extruded_word(ctx, word, wgt, x0, y0, size, track, vp, depth, layers=14, side_a=(0.20, 0.05, 0.04), side_b=ROJO,
                  face_top=HUESO, face_bot=NACAR, sweep=None, per=None):
    """Pseudo-3D type: back layers stepped toward a vanishing point (dark->red), then a lit front face
    with a vertical gradient and an optional specular sweep (sweep = x position of the highlight)."""
    total = vtype.measure(word, wgt, track) * size
    xs = []
    x = x0 - total / 2
    for i, ch in enumerate(word):
        xs.append(x)
        x += (vtype.advance(ch, wgt) + track) * size
    for k in range(layers, 0, -1):
        f = k / layers
        col = tuple(side_a[j] + (side_b[j] - side_a[j]) * (1 - f) ** 1.5 for j in range(3))
        ctx.set_source_rgb(*col)
        for i, ch in enumerate(word):
            o = per(i, ch) if per else {}
            cx = xs[i] + o.get("dx", 0); cy = y0 + o.get("dy", 0)
            ox = (vp[0] - cx) * f * 0.045 * depth; oy = (vp[1] - cy) * f * 0.045 * depth
            vtype.draw_letter(ctx, ch, o.get("w", wgt), cx + ox, cy + oy, size, o.get("sx", 1), o.get("sy", 1))
    g = cairo.LinearGradient(0, y0 - size * 0.75, 0, y0 + size * 0.1)
    g.add_color_stop_rgb(0, *face_top); g.add_color_stop_rgb(1, *face_bot)
    ctx.set_source(g)
    for i, ch in enumerate(word):
        o = per(i, ch) if per else {}
        vtype.draw_letter(ctx, ch, o.get("w", wgt), xs[i] + o.get("dx", 0), y0 + o.get("dy", 0), size, o.get("sx", 1), o.get("sy", 1))
    if sweep is not None:
        g2 = cairo.LinearGradient(sweep - 160, 0, sweep + 160, 0)
        g2.add_color_stop_rgba(0, 1, 1, 1, 0); g2.add_color_stop_rgba(0.5, 1, 1, 1, 0.85); g2.add_color_stop_rgba(1, 1, 1, 1, 0)
        ctx.set_source(g2)
        for i, ch in enumerate(word):
            o = per(i, ch) if per else {}
            vtype.draw_letter(ctx, ch, o.get("w", wgt), xs[i] + o.get("dx", 0), y0 + o.get("dy", 0), size, o.get("sx", 1), o.get("sy", 1))
    return xs, total


# radial shockwave on the finished frame
SY, SX = np.mgrid[0:H, 0:W].astype(np.float32)


def shockwave(img, t, times, cx=540, cy=1000, speed=2600, amp=34, width=140):
    dx = np.zeros((H, W), np.float32)
    r = np.sqrt((SX - cx) ** 2 + (SY - cy) ** 2) + 1e-3
    active = False
    for x in times:
        age = t - x
        if 0 <= age < 0.5:
            R = speed * age
            dx += amp * math.exp(-age * 5) * np.exp(-((r - R) / width) ** 2)
            active = True
    if not active:
        return img
    mx = SX - dx * (SX - cx) / r
    my = SY - dx * (SY - cy) / r
    return cv2.remap(img, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)


DUST = np.random.default_rng(5).random((180, 4)).astype(np.float32)


def beam_and_dust(arr, t, apex=(540, -200), spread=0.42, inten=0.16):
    q = np.zeros((QH, QW), np.float32)
    ang = np.arctan2(QX - apex[0], QY - apex[1] + 1e-3)
    q = np.exp(-(ang / spread) ** 2) * np.clip((QY - apex[1]) / 1600, 0, 1) * inten
    arr = glow(arr, q, HUESO, 1.0)
    surf = cairo.ImageSurface.create_for_data(memoryview(arr.reshape(-1)), cairo.FORMAT_ARGB32, W, H, W * 4)
    c = cairo.Context(surf)
    for px, py, sz, ph in DUST:
        x = px * W + 30 * math.sin(t * 0.7 + ph * 9)
        y = (py * H - t * 40 * (0.5 + sz)) % H
        a = math.exp(-(math.atan2(x - apex[0], y - apex[1]) / spread) ** 2)
        if a > 0.05:
            c.set_source_rgba(*HUESO, 0.55 * a * (0.4 + 0.6 * math.sin(t * 3 + ph * 20) ** 2))
            c.arc(x, y, 0.8 + 2.2 * sz, 0, 2 * math.pi); c.fill()
    surf.flush()
    return arr


def keystone(arr, top_shrink, tilt_deg, shift=(0, 0), zoom=1.0):
    """Perspective tilt of a finished layer: narrower top = low camera looking up."""
    a = math.radians(tilt_deg)
    src = np.float32([[0, 0], [W, 0], [W, H], [0, H]])
    dx = W * top_shrink / 2
    dst = np.float32([[dx, 0], [W - dx, 0], [W, H], [0, H]])
    cxy = np.float32([W / 2, H / 2])
    rot = np.float32([[math.cos(a), -math.sin(a)], [math.sin(a), math.cos(a)]])
    dst = ((dst - cxy) * zoom) @ rot.T + cxy + np.float32(shift)
    M = cv2.getPerspectiveTransform(src, dst)
    return cv2.warpPerspective(arr, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0))


def sc_graves(t, f):
    """Bass. Heavy extruded letters fall one per bass note and slam down; every kick throws a shockwave
    through the frame and pumps the extrusion. Low camera, a beam of light and dust from above."""
    u = t - 4.0
    bass = [x for x in EV["bass"] if 4.0 <= x < 6.0]
    kicks = [x for x in EV["kick"] if 4.0 <= x < 6.0]
    kp = pulse(t, kicks, 6)
    arr, surf, ctx = new_layer(CARBON)
    surf.flush()
    arr = beam_and_dust(arr, t, inten=0.12 + 0.10 * kp)
    lay, ls, lc = new_layer()
    word, wgt = "graves", 880
    size = fit(word, wgt, 960, 0.02)
    land = 1250

    def per(i, ch):
        tb = bass[i] if i < len(bass) else 4.0
        a = t - tb
        if a < 0:
            return {"dy": -3000}
        fall = min(1, a / 0.13)
        dy = -900 * (1 - fall ** 2)
        sq = math.exp(-max(0, a - 0.13) * 9) * (a > 0.13)
        return {"dy": dy - 30 * kp, "sy": 1 - 0.28 * sq + 0.10 * kp, "sx": 1 + 0.18 * sq}
    sweep = -300 + 1700 * ((u * 0.75) % 1.0)
    extruded_word(lc, word, wgt, W / 2, land, size, 0.02, (540, 200), 1.0 + 0.9 * kp, layers=22, sweep=sweep, per=per)
    ls.flush()
    wob = smooth_noise(t, 2, 0.9)
    lay = keystone(lay, 0.22 + 0.06 * kp, -4 + 3 * wob, (12 * kp * NOISE[f % 4000, 0], 60 - 40 * kp), 1.0 + 0.08 * u / 2 + 0.05 * kp)
    arr = comp_premult(arr, lay)
    arr = light(arr, spot(540, 1050, 760, 700, 1.0 + 0.4 * kp) + 0.25, 0.0)
    if u > 1.88:
        w = ease_in_out((u - 1.88) / 0.12)
        arr = glow(arr, np.ones((QH, QW), np.float32), HUESO, w)
    out = shockwave(arr, t, kicks, cy=1050)
    front, fs, fc = new_layer()
    mono(fc, "graves", 72, 140, 26, NACAR, 0.9)
    mono(fc, "20 — 250 hz", W - 72, 140, 26, NACAR, 0.9, "right")
    mono(fc, "onda larga · lenta · pesada", 72, H - 120, 22, NACAR, 0.7)
    fs.flush()
    return comp_premult(np.ascontiguousarray(out), front)


def sc_agudos(t, f):
    """Treble. A thin word sliced into strips that shiver at high frequency, echoes racing upward,
    laser lines and glints on every hi-hat, camera snapping on the 16ths."""
    u = t - 6.0
    hats = sorted([x for x in EV["hat"] if 6.0 <= x < 8.0])
    hp = pulse(t, hats, 22)
    hi_ = last_i(t, hats)
    six = 6.0 + int(u / 0.125) * 0.125
    snap = NOISE[(int(u / 0.125) * 13) % 4000]
    arr, surf, ctx = new_layer((0.045, 0.045, 0.047))
    # lasers behind
    for k in range(4):
        ph = t * (1.7 + k * 0.6) + k * 1.3
        y = (ph % 1.0) * 2600 - 300
        ctx.set_source_rgba(*(ROJO if k % 2 else HUESO), 0.55 + 0.45 * hp)
        ctx.set_line_width(3.0)
        ctx.move_to(-100, y); ctx.line_to(W + 100, y - 900 + k * 260); ctx.stroke()
    surf.flush()
    lay, ls, lc = new_layer()
    word = "agudos"
    wgt = 110 + 90 * hp
    size = fit(word, 110, 1020, 0.03)
    scroll = (t * 1100) % (size * 1.0)
    for k in range(-4, 5):
        if k == 0:
            continue
        lc.set_source_rgba(*HUESO, 0.22 / abs(k) ** 0.8)
        vtype.draw_text(lc, word, 110, W / 2, 1040 + k * size * 1.0 - scroll, size, 0.03, "center")
    g = cairo.LinearGradient(0, 1040 - size * 0.7, 0, 1040)
    g.add_color_stop_rgb(0, 1, 1, 1); g.add_color_stop_rgb(1, *NACAR)
    lc.set_source(g)
    vtype.draw_text(lc, word, wgt, W / 2, 1040, size, 0.03, "center")
    ls.flush()
    # slit-scan: strips re-cut on every hi-hat, shiver at 30 Hz
    rs = np.random.default_rng(1000 + max(0, hi_))
    y = 0
    while y < H:
        hgt = int(rs.integers(6, 40))
        off = int((rs.random() - 0.5) * (22 + 150 * hp) + 5 * math.sin(2 * math.pi * 31 * t + y * 0.05))
        if off:
            lay[y:y + hgt] = np.roll(lay[y:y + hgt], off, 1)
        y += hgt
    # chromatic split on the hats
    s = int(10 * hp)
    if s:
        lay[:, :, 2] = np.roll(lay[:, :, 2], s, 1); lay[:, :, 0] = np.roll(lay[:, :, 0], -s, 1)
    cam = (540, 1000, 1.0 + 0.12 * ease_in_out(u / 2) + 0.03 * hp, 3.0 * snap[0])
    M = cam_matrix(cam)
    lay = cv2.warpAffine(lay, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0))
    arr = comp_premult(arr, lay)
    # glints on the hats at the top of the letters
    front, fs, fc = new_layer()
    if hi_ >= 0 and t - hats[hi_] < 0.14:
        a = 1 - (t - hats[hi_]) / 0.14
        rg = np.random.default_rng(77 + hi_)
        for _ in range(3):
            gx = W / 2 + (rg.random() - 0.5) * 900; gy = 1040 - size * (0.45 + 0.3 * rg.random())
            L_ = 60 + 140 * rg.random()
            for (ddx, ddy, ln) in ((1, 0, L_), (0, 1, L_ * 0.6)):
                gr = cairo.LinearGradient(gx - ddx * ln, gy - ddy * ln, gx + ddx * ln, gy + ddy * ln)
                gr.add_color_stop_rgba(0, 1, 1, 1, 0); gr.add_color_stop_rgba(0.5, 1, 1, 1, a); gr.add_color_stop_rgba(1, 1, 1, 1, 0)
                fc.set_source(gr); fc.set_line_width(2.5)
                fc.move_to(gx - ddx * ln, gy - ddy * ln); fc.line_to(gx + ddx * ln, gy + ddy * ln); fc.stroke()
            rad = cairo.RadialGradient(gx, gy, 0, gx, gy, 26)
            rad.add_color_stop_rgba(0, 1, 1, 1, a); rad.add_color_stop_rgba(1, 1, 1, 1, 0)
            fc.set_source(rad); fc.arc(gx, gy, 26, 0, 2 * math.pi); fc.fill()
    mono(fc, "agudos", 72, 140, 26, NACAR, 0.9)
    mono(fc, "2 — 20 khz", W - 72, 140, 26, NACAR, 0.9, "right")
    mono(fc, "onda corta · rápida · fina", 72, H - 120, 22, NACAR, 0.7)
    if u < 0.07:
        fc.set_source_rgba(1, 1, 1, 1 - u / 0.07); fc.paint()
    fs.flush()
    arr = comp_premult(arr, front)
    return light(arr, spot(540, 1000, 900, 800, 0.9) + 0.35 + 0.4 * hp, 0.0)


def sc_silencio(t):
    """Light on a pale room, the noise rings close in, and the lights go out one by one."""
    u = t - 8.0
    cam = (540, 960, 1.0 + 0.32 * ease_in_out(u / 2), 1.5 * ease_in_out(u / 2))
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
    a = ease((u - 0.45) / 0.5)
    ctx.set_source_rgba(*CARBON, a)
    vtype.draw_text(ctx, "silencio.", 100, W / 2, H / 2 + 60, 200, 0.02 + 0.10 * ease_out(u / 2), "center")
    mono(ctx, "cancelación activa de ruido", W / 2, H / 2 + 200, 26, SOMBRA, a, "center")
    surf.flush()
    dark = ease((u - 1.35) / 0.55)
    m = spot(540, 980, 900, 1100, 1.0 - 0.6 * dark) + 0.45 * (1 - dark)
    arr = light(arr, m, 0.0)
    front, fs, fc = new_layer()
    fc.set_source_rgba(*ROJO, ease((u - 1.1) / 0.3)); fc.arc(W / 2, H / 2 - 230 * (1 + 0.32 * ease_in_out(u / 2)) / 1.32 * 1.0, 10, 0, 2 * math.pi); fc.fill()
    fs.flush()
    return comp_premult(arr, front)


DROP = [  # (shot, first frame index, bg, word, word colour)
    ("giro", 0, ROJO, "graves.", HUESO),
    ("giro", 20, CARBON, "claridad.", HUESO),
    ("macro", 0, CARBON, "40 horas.", ROJO),
    ("macro", 22, ROJO, "cero ruido.", HUESO),
    ("estuche", 0, CARBON, "sin cables.", HUESO),
    ("estuche", 20, ROJO, "todo el día.", HUESO),
    ("par", 0, CARBON, "onda", HUESO),
    ("par", 20, ROJO, "uno.", HUESO),
]


def sc_drop(t, f):
    b = min(7, int((t - 12.0) / BEAT))
    u = (t - 12.0 - b * BEAT) / BEAT
    shot, k0, bgc, word, wcol = DROP[b]
    kp = pulse(t, [x for x in EV["kick"] if 12 <= x < 16], 8)
    rots = [-3, 2, -2, 3, -2, 2, -3, 0]
    nz = NOISE[f % 4000]
    cam = (540 + 14 * kp * nz[0], 960 + 14 * kp * nz[1], 1.10 - 0.10 * ease_out(u * 1.4) + 0.04 * kp, rots[b] * (1 - ease_out(u * 1.2)))
    arr, surf, ctx = new_layer(bgc)
    apply_cam(ctx, cam)
    size = min(460, fit(word, 900, 1060))
    slide = 1 - ease_out(u * 3)
    if shot != "macro":
        ctx.set_source_rgb(*wcol)
        wy = 1600 if shot == "estuche" else 1180
        dark = tuple(c * 0.25 for c in wcol)
        extruded_word(ctx, word, 900 - 300 * ease_out(u * 2), W / 2, wy + 160 * slide, size, -0.02, (540, wy - 900), 0.55 + 0.6 * kp,
                      layers=10, side_a=(0.03, 0.03, 0.03), side_b=dark, face_top=tuple(min(1, c * 1.25 + 0.1) for c in wcol), face_bot=wcol,
                      sweep=-200 + 1500 * u, per=lambda i, c: {"dy": 0 if ease(u * 9 - i * 0.4) > 0.5 else 4000})
    for x in EV["stab"]:
        if 12 <= x <= t and t - x < 0.35:
            age = (t - x) / 0.35
            ctx.set_source_rgba(*HUESO, 0.6 * (1 - age)); ctx.set_line_width(3)
            ctx.arc(540, 900, 160 + 760 * ease_out(age), 0, 2 * math.pi); ctx.stroke()
    surf.flush()
    # stage light: dark edges, a backlight behind the product
    arr = light(arr, spot(540, 900, 640, 900, 1.0) + 0.30, 0.0)
    arr = glow(arr, spot(540, 880, 300, 380, 1.0), HUESO, 0.22 + 0.25 * kp)
    arr = place_bud(arr, cy_frame(shot, k0 + int(round(u * 15))), cam, 540, 960, 1.18 if shot == 'estuche' else 1.0)
    front, fs, fc = new_layer()
    if b % 2 == 1:
        apply_cam(fc, cam)
        vtype.STROKE[0] = 3
        fc.set_source_rgba(*HUESO, 0.85)
        vtype.draw_text(fc, "onda", 700, W + 300 - 2900 * u, 1340, 900, -0.02, "left")
        vtype.STROKE[0] = 0
        fc.identity_matrix()
    if shot == "macro":
        g = fc.get_source() if False else None
        grad = cairo.LinearGradient(0, H - 520, 0, H)
        grad.add_color_stop_rgba(0, 0, 0, 0, 0); grad.add_color_stop_rgba(1, 0, 0, 0, 0.75)
        fc.set_source(grad); fc.rectangle(0, H - 520, W, 520); fc.fill()
        fsz = min(250, fit(word, 900, 960))
        fc.set_source_rgb(*wcol)
        vtype.draw_text(fc, word, 900 - 300 * ease_out(u * 2), W / 2, 1740 + 120 * slide, fsz, -0.02, "center",
                        per=lambda i, c: {"alpha": ease(u * 9 - i * 0.4)})
    mono(fc, "onda uno", 72, 120, 24, HUESO, 0.85)
    mono(fc, "%02d / 08" % (b + 1), W - 72, 120, 24, HUESO, 0.85, "right")
    if t - 12.0 < 0.08:
        fc.set_source_rgba(*HUESO, 1 - (t - 12.0) / 0.08); fc.paint()
    fs.flush()
    return comp_premult(arr, front)


def sc_final(t):
    """From black: the case and both earbuds come up in the light (Cycles), then the wordmark settles."""
    u = t - 16.0
    cam = (540, 960, 1.0, 0)
    arr, surf, ctx = new_layer(CARBON)
    for k in range(5):
        age = u - 0.6 - k * 0.32
        if age > 0:
            r = 200 + 900 * ease_out(min(1, age / 1.8))
            ctx.set_source_rgba(*ROJO, max(0, 1 - age / 1.8) * 0.7); ctx.set_line_width(3)
            ctx.arc(540, 820, r, 0, 2 * math.pi); ctx.stroke()
    surf.flush()
    up = ease((u - 0.2) / 1.2)
    arr = glow(arr, spot(540, 800, 520, 640, 1.0), HUESO, 0.16 * up)
    arr = place_bud(arr, cy_at("final", u), cam, 540, 760, 0.86)
    front, fs, fc = new_layer()
    amp = 1 + 2.6 * math.exp(-max(0, u - 1.0) * 2.2) * math.cos(max(0, u - 1.0) * 2 * math.pi * 3.2)
    dys = tuple(d * amp for d in DYS)
    wa = ease((u - 0.9) / 0.3)
    fc.push_group()
    brand_wordmark(fc, W / 2, 1470, 1.45, dys, HUESO)
    fc.pop_group_to_source(); fc.paint_with_alpha(wa)
    tag = "sonido que se expande."
    n = int(len(tag) * ease((u - 1.4) / 0.8))
    fc.set_source_rgb(*HUESO)
    vtype.draw_text(fc, tag, 300, W / 2, 1690, 58, 0, "center", per=lambda i, c: {"alpha": 1.0 if i < n else 0.0})
    mono(fc, "onda uno · 2027", W / 2, H - 130, 26, NACAR, ease((u - 2.0) / 0.5), "center")
    fs.flush()
    out = comp_premult(arr, front)
    sw = (u - 1.3) / 0.9
    if 0 < sw < 1:
        out = glow(out, spot(-100 + 1280 * ease_in_out(sw), 1440, 170, 110, 1.0), HUESO, 0.35 * math.sin(math.pi * sw))
    return out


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
            cv2.imwrite("/tmp/k4_%05.2f.jpg" % tt, render_frame(f), [cv2.IMWRITE_JPEG_QUALITY, 90])
        return
    out = "/mnt/user-data/outputs/onda/motion/onda-subilo.mp4"
    tmpv = "/home/claude/onda/motion/k4_video.tmp.mp4"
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
