"""Variable-weight Urbanist outlines for cairo: any weight 100–900, per-letter transforms."""
import os, pickle, math
import numpy as np

FONT = "/home/claude/onda/fonts/Urbanist.ttf"
CACHE = "/home/claude/onda/motion/vtype_cache.pkl"
WEIGHTS = [100, 200, 300, 400, 500, 600, 700, 800, 900]
CHARS = "abcdefghijklmnopqrstuvwxyzáéíóúñ0123456789.,:·-–!?¡¿%/+− "


def _build():
    from fontTools.ttLib import TTFont
    from fontTools.varLib.instancer import instantiateVariableFont
    data = {}
    for w in WEIGHTS:
        f = instantiateVariableFont(TTFont(FONT), {"wght": w}, optimize=False)
        cmap, glyf, hmtx = f.getBestCmap(), f["glyf"], f["hmtx"]
        upm = f["head"].unitsPerEm
        for ch in CHARS:
            g = cmap.get(ord(ch))
            if g is None:
                continue
            coords, ends, flags = glyf[g].getCoordinates(glyf)
            data.setdefault(ch, []).append((np.array(coords, float) / upm, list(ends), [b & 1 for b in flags], hmtx[g][0] / upm))
    pickle.dump(data, open(CACHE, "wb"))
    return data


G = pickle.load(open(CACHE, "rb")) if os.path.exists(CACHE) else _build()


def glyph(ch, w):
    """(coords, ends, on, advance) at weight w, interpolated between the two nearest instances."""
    w = min(900, max(100, w))
    i = min(7, int((w - 100) // 100))
    u = (w - WEIGHTS[i]) / 100
    a, b = G[ch][i], G[ch][i + 1]
    if len(a[0]) != len(b[0]):
        a = b if u > 0.5 else a
        return a
    return a[0] * (1 - u) + b[0] * u, a[1], a[2], a[3] * (1 - u) + b[3] * u


def draw_contours(ctx, coords, ends, on):
    start = 0
    for end in ends:
        pts = coords[start:end + 1]; fl = on[start:end + 1]
        start = end + 1
        n = len(pts)
        if n == 0:
            continue
        # start on an on-curve point (or the midpoint of two off points)
        k0 = next((k for k in range(n) if fl[k]), None)
        if k0 is None:
            p0 = (pts[0] + pts[1]) / 2
            seq = [(pts[(k) % n], fl[k % n]) for k in range(1, n + 1)]
        else:
            p0 = pts[k0]
            seq = [(pts[(k0 + k) % n], fl[(k0 + k) % n]) for k in range(1, n + 1)]
        ctx.move_to(p0[0], -p0[1])
        cur = p0; ctrl = None
        for p, isOn in seq:
            if isOn:
                if ctrl is None:
                    ctx.line_to(p[0], -p[1])
                else:
                    _quad(ctx, cur, ctrl, p)
                    ctrl = None
                cur = p
            else:
                if ctrl is not None:
                    mid = (ctrl + p) / 2
                    _quad(ctx, cur, ctrl, mid)
                    cur = mid
                ctrl = p
        if ctrl is not None:
            _quad(ctx, cur, ctrl, p0)
        ctx.close_path()


def _quad(ctx, p0, c, p1):
    c1 = p0 + (c - p0) * 2 / 3
    c2 = p1 + (c - p1) * 2 / 3
    ctx.curve_to(c1[0], -c1[1], c2[0], -c2[1], p1[0], -p1[1])


def advance(ch, w):
    return glyph(ch, w)[3]


def measure(text, w, track=0.0):
    return sum(advance(c, w) for c in text) + track * max(0, len(text) - 1)


STROKE = [0]


def draw_letter(ctx, ch, w, x, y, size, sx=1.0, sy=1.0, rot=0.0, anchor_y=0.0):
    """Draw one glyph with baseline at (x, y); sx/sy scale around the glyph's bottom-centre (anchor_y in em above baseline)."""
    coords, ends, on, adv = glyph(ch, w)
    if ch == " ":
        return adv * size
    ctx.save()
    cx = adv * size / 2
    ctx.translate(x + cx, y - anchor_y * size)
    if rot:
        ctx.rotate(rot)
    ctx.scale(size * sx, size * sy)
    ctx.translate(-adv / 2, anchor_y)
    ctx.new_path()
    draw_contours(ctx, coords, ends, on)
    ctx.restore()
    if STROKE[0]:
        ctx.set_line_width(STROKE[0]); ctx.stroke()
    else:
        ctx.fill()
    return adv * size


def draw_text(ctx, text, w, x, y, size, track=0.0, align="left", per=None):
    """per(i, ch) -> dict(sx, sy, rot, dy, w, alpha, color) for per-letter animation."""
    total = measure(text, w, track) * size
    if align == "center":
        x -= total / 2
    elif align == "right":
        x -= total
    for i, ch in enumerate(text):
        o = per(i, ch) if per else {}
        ww = o.get("w", w)
        if "color" in o:
            ctx.set_source_rgba(*o["color"], o.get("alpha", 1.0))
        if o.get("alpha", 1.0) > 0.001:
            draw_letter(ctx, ch, ww, x + o.get("dx", 0), y + o.get("dy", 0), size, o.get("sx", 1), o.get("sy", 1), o.get("rot", 0), o.get("ay", 0))
        x += (advance(ch, w) + track) * size
    return total
