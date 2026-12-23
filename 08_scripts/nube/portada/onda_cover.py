"""onda – Behance cover (static JPG) and in-project animated loop (GIF 1920x1080, 5 s)."""
import math, os, sys, glob
import numpy as np
import cairocffi as cairo
from PIL import Image, ImageFont, ImageDraw

HUESO = (0xEE, 0xEB, 0xE4); CARBON = (0x1C, 0x1B, 0x19); ROJO = (0xB3, 0x32, 0x2A)
NACAR = (0xD6, 0xD1, 0xC7); SOMBRA = (0x4A, 0x47, 0x43); DEEP = (0x0B, 0x0B, 0x0A)
FONT_U = "/home/claude/fonts/Urbanist.ttf"; FONT_M = "/home/claude/fonts/PlexMono-Regular.ttf"
FR = "/mnt/user-data/uploads/onda/cy_hero/%04d.png"
FRAMES = sorted(int(os.path.basename(p)[:4]) for p in glob.glob(FR.replace("%04d", "*")))


def c01(x): return max(0.0, min(1.0, x))
def ease(x): x = c01(x); return x * x * (3 - 2 * x)
def eout(x): x = c01(x); return 1 - (1 - x) ** 3
def ein(x): x = c01(x); return x ** 3
def rgb(c, a=1.0): return (c[0] / 255, c[1] / 255, c[2] / 255, a)


def ufont(size, wght):
    f = ImageFont.truetype(FONT_U, size); f.set_variation_by_axes([wght]); return f


# ---------------------------------------------------------------- background (static)
def background(W, H, light=(0.5, 0.32)):
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    cx, cy = light[0] * W, light[1] * H
    d = np.sqrt(((x - cx) / (0.75 * W)) ** 2 + ((y - cy) / (0.75 * H)) ** 2)
    glow = np.clip(1 - d, 0, 1) ** 2
    vig = np.clip(np.sqrt(((x - W / 2) / (0.62 * W)) ** 2 + ((y - H / 2) / (0.62 * H)) ** 2) - 0.55, 0, 1)
    base = np.array(CARBON, np.float32) * (0.62 + 0.38 * glow[..., None]) + np.array(DEEP, np.float32) * 0
    base = base * (1 - 0.55 * vig[..., None])
    return base


def grain(W, H, amt=5.0, seed=7):
    rng = np.random.default_rng(seed)
    return rng.normal(0, amt, (H, W, 1)).astype(np.float32)


# ---------------------------------------------------------------- vector layer (cairo)
class Vec:
    def __init__(self, W, H):
        self.W, self.H = W, H
        self.s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
        self.c = cairo.Context(self.s)

    def rgba(self):
        a = np.frombuffer(self.s.get_data(), np.uint8).reshape(self.H, self.W, 4).astype(np.float32)
        al = a[..., 3:4] / 255.0
        rgb_ = np.where(al > 0, a[..., [2, 1, 0]] / np.maximum(al, 1e-6), 0)  # unpremultiply BGRA
        return rgb_, al


def iso_arcs(c, cx, cy, r, t, p_crest, p_valley, q_crest=0.0, q_valley=0.0, alpha=1.0):
    """crest centred at (cx, cy), trough centred at (cx + 2r, cy); p = drawn-on, q = drawn-off (trim start)"""
    c.set_line_width(t); c.set_line_cap(cairo.LINE_CAP_BUTT)
    if p_crest > q_crest:
        c.new_path(); c.arc(cx, cy, r, math.pi + math.pi * q_crest, math.pi + math.pi * p_crest)
        c.set_source_rgba(*rgb(HUESO, alpha)); c.stroke()
    if p_valley > q_valley:
        c.new_path(); c.arc_negative(cx + 2 * r, cy, r, math.pi - math.pi * q_valley, math.pi - math.pi * p_valley)
        c.set_source_rgba(*rgb(ROJO, alpha)); c.stroke()


def wordmark(c, cx, cy, S, color, letter_state=None):
    """'onda' from its geometry (letters 100 wide, step 116, stroke 8, offsets -11/+11, d ascender 52).
    letter_state(j) -> (opacity, dy)"""
    X0, Y0, T = cx - 224 * S, cy - 50 * S, 8 * S
    DY = [-11, 11, -11, 11]
    for k, kind in enumerate("onda"):
        op, ody = letter_state(k) if letter_state else (1.0, 0.0)
        if op <= 0:
            continue
        x, dy = X0 + k * 116 * S, DY[k] * S + ody
        c.set_source_rgba(*rgb(color, op)); c.set_line_width(T); c.set_line_cap(cairo.LINE_CAP_BUTT)
        if kind == "n":
            r, cxn, cyn = 46 * S, x + 50 * S, Y0 + 50 * S + dy
            c.new_path(); c.move_to(x + 4 * S, Y0 + dy); c.line_to(x + 4 * S, Y0 + 100 * S + dy); c.stroke()
            c.new_path(); c.move_to(x + 4 * S, Y0 + 100 * S + dy); c.line_to(x + 4 * S, cyn)
            c.arc(cxn, cyn, r, math.pi, 2 * math.pi); c.line_to(x + 96 * S, Y0 + 100 * S + dy); c.stroke()
        else:
            c.new_path(); c.arc(x + 50 * S, Y0 + 50 * S + dy, 47.2 * S, 0, 2 * math.pi); c.stroke()
            if kind != "o":
                top = -52 if kind == "d" else 0
                c.new_path(); c.move_to(x + 96 * S, Y0 + top * S + dy); c.line_to(x + 96 * S, Y0 + 100 * S + dy); c.stroke()


def ring(c, cx, cy, r, w, a):
    if a <= 0: return
    c.new_path(); c.arc(cx, cy, r, 0, 2 * math.pi); c.set_line_width(w); c.set_source_rgba(*rgb(ROJO, a)); c.stroke()


# ---------------------------------------------------------------- text layer (PIL)
def text_layer(W, H, items):
    """items: (x, y, text, font, color, opacity, anchor, tracking_px)"""
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for x, y, txt, f, col, op, anc, tr in items:
        if op <= 0: continue
        fill = col + (int(255 * op),)
        if not tr:
            d.text((x, y), txt, font=f, fill=fill, anchor=anc); continue
        w = sum(f.getlength(ch) for ch in txt) + tr * (len(txt) - 1)
        xx = x - (w if anc[0] == "r" else w / 2 if anc[0] == "m" else 0)
        for ch in txt:
            d.text((xx, y), ch, font=f, fill=fill, anchor="l" + anc[1]); xx += f.getlength(ch) + tr
    a = np.asarray(im).astype(np.float32)
    return a[..., :3], a[..., 3:4] / 255.0


def over(base, rgb_, al):
    return base * (1 - al) + rgb_ * al


# ---------------------------------------------------------------- products
_cache = {}
def product(idx, W, H, scale, off):
    """final-shot frame idx (1..102) as RGBA float, scaled and placed"""
    near = min(FRAMES, key=lambda f: abs(f - idx))
    key = (near, W, H, scale, off)
    if key not in _cache:
        im = Image.open(FR % near).convert("RGBA")
        im = im.resize((int(im.width * scale), int(im.height * scale)), Image.LANCZOS)
        can = Image.new("RGBA", (W, H), (0, 0, 0, 0)); can.paste(im, off)
        a = np.asarray(can).astype(np.float32)
        _cache[key] = (a[..., :3], a[..., 3:4] / 255.0)
        if len(_cache) > 70: _cache.pop(next(iter(_cache)))
    return _cache[key]


def product_file(path, W, H, scale, off):
    im = Image.open(path).convert("RGBA")
    im = im.resize((int(im.width * scale), int(im.height * scale)), Image.LANCZOS)
    can = Image.new("RGBA", (W, H), (0, 0, 0, 0)); can.paste(im, off)
    a = np.asarray(can).astype(np.float32)
    return a[..., :3], a[..., 3:4] / 255.0


# ---------------------------------------------------------------- the loop (1920x1080)
W, H, FPS, DUR = 1920, 1080, 25, 5.0
PS, POFF = 0.90, (150, 64)
HEAD_CX = POFF[0] + 1028 * PS
R, T = 335, 335 * 8 / 46
ISO_CX, ISO_CY = HEAD_CX, 400


def state(t):
    s = {}
    s["pc"] = eout((t - 0.15) / 0.70); s["pv"] = eout((t - 0.55) / 0.70)
    s["qc"] = ein((t - 3.75) / 0.55); s["qv"] = ein((t - 3.95) / 0.60)
    # products: final-shot frame index (light reveal) and opacity
    if t < 0.6: fi = 1
    elif t < 2.2: fi = 1 + 59 * ease((t - 0.6) / 1.6)
    elif t < 3.6: fi = 60
    elif t < 4.5: fi = 60 - 59 * ease((t - 3.6) / 0.9)
    else: fi = 1
    s["fi"] = fi
    s["po"] = ease((t - 0.6) / 0.5) * (1 - ease((t - 4.2) / 0.4))
    s["wm"] = lambda j: (ease((t - (1.75 + 0.09 * j)) / 0.18) * (1 - ease((t - (3.45 + 0.06 * j)) / 0.16)),
                         26 * (1 - eout((t - (1.75 + 0.09 * j)) / 0.30)) + 34 * ein((t - (3.45 + 0.06 * j)) / 0.25))
    s["tag"] = ease((t - 2.15) / 0.3) * (1 - ease((t - 3.35) / 0.25))
    s["ring"] = (t - 2.35) / 1.4
    return s


BG = None; GR = None


def frame(t):
    global BG, GR
    if BG is None:
        BG = background(W, H); GR = grain(W, H, float(os.environ.get("GRAIN", "5")))
    s = state(t)
    img = BG.copy()
    v = Vec(W, H)
    # expanding ring from the trough centre
    u = s["ring"]
    if 0 <= u <= 1:
        ring(v.c, ISO_CX + 2 * R, ISO_CY, R * (1 + 1.6 * eout(u)), 3, 0.5 * (1 - u))
    iso_arcs(v.c, ISO_CX, ISO_CY, R, T, s["pc"], s["pv"], s["qc"], s["qv"])
    rgb_, al = v.rgba(); img = over(img, rgb_, al)
    if s["po"] > 0:
        prgb, pal = product(s["fi"], W, H, PS, POFF)
        img = over(img, prgb, pal * s["po"])
    v2 = Vec(W, H)
    wordmark(v2.c, 96 + 224 * 1.6, 938, 1.6, HUESO, s["wm"])
    rgb_, al = v2.rgba(); img = over(img, rgb_, al)
    f_tag = ufont(46, 250); f_red = ufont(46, 850); f_m = ImageFont.truetype(FONT_M, 17)
    trgb, tal = text_layer(W, H, [
        (96 + 448 * 1.6 + 48, 950, "sonido que se expande.", f_tag, HUESO, s["tag"], "ls", 0),
        (96 + 448 * 1.6 + 48, 890, "uno · pro · ola", f_red, ROJO, s["tag"], "ls", 0),
        (96, 80, "ONDA — AUDIO", f_m, NACAR, 0.75, "ls", 3.4),
        (1824, 80, "LÍNEA 2027", f_m, NACAR, 0.75, "rs", 3.4),
    ])
    img = over(img, trgb, tal)
    img = np.clip(img + GR, 0, 255).astype(np.uint8)
    return Image.fromarray(img)


# ---------------------------------------------------------------- cover (static)
def cover(CW=1616, CH=1264):
    bg = background(CW, CH, light=(0.5, 0.36)); gr = grain(CW, CH)
    ps, off = 0.5, (0, 0)
    hx = 1749.5 * ps
    r, t = 345, 345 * 8 / 46
    img = bg.copy()
    v = Vec(CW, CH)
    iso_arcs(v.c, hx, 410, r, t, 1, 1)
    rgb_, al = v.rgba(); img = over(img, rgb_, al)
    prgb, pal = product_file("/mnt/user-data/uploads/onda/behance/portada_raw_0060.png", CW, CH, ps, off)
    img = over(img, prgb, pal)
    v2 = Vec(CW, CH)
    wordmark(v2.c, 80 + 224 * 1.75, 1060, 1.75, HUESO)
    rgb_, al = v2.rgba(); img = over(img, rgb_, al)
    f_tag = ufont(50, 250); f_red = ufont(50, 850); f_m = ImageFont.truetype(FONT_M, 19)
    trgb, tal = text_layer(CW, CH, [
        (80, 1205, "sonido que se expande.", f_tag, HUESO, 1, "ls", 0),
        (CW - 80, 1205, "uno · pro · ola", f_red, ROJO, 1, "rs", 0),
        (80, 86, "ONDA — AUDIO", f_m, NACAR, 0.75, "ls", 3.6),
        (CW - 80, 86, "LÍNEA 2027", f_m, NACAR, 0.75, "rs", 3.6),
    ])
    img = over(img, trgb, tal)
    return Image.fromarray(np.clip(img + gr, 0, 255).astype(np.uint8))


if __name__ == "__main__":
    mode = sys.argv[1]
    if mode == "cover":
        cover().save(sys.argv[2], quality=92, subsampling=0)
    elif mode == "still":
        for tt in sys.argv[3:]:
            frame(float(tt)).save(sys.argv[2] % float(tt))
    elif mode == "frames":
        os.makedirs(sys.argv[2], exist_ok=True)
        n = int(round(DUR * FPS))
        for i in range(n):
            frame(i / FPS).save(os.path.join(sys.argv[2], "%04d.png" % i), compress_level=1)
