"""ONDA logo geometry. Units: x-height = 100 (y 0..100), ascender to y = -ASC.
Every shape is a filled path; rings are cut with opposite winding, so the
marks are transparent on any background (no fill-rule needed)."""

C = "#1C1B19"   # carbón
B = "#EEEBE4"   # hueso
R = "#B3322A"   # rojo señal
P = "#D6D1C7"   # nácar
S = "#4A4743"   # sombra
Q = "#6B665E"   # texto secundario

T = 8          # stroke (liviana)
GAP = 16       # letter gap
OV = 1.2       # optical overshoot for round shapes
ASC = 52       # ascender above x-height
OSC = 11       # wave offset: o and d sit OSC higher, n and a OSC lower
DYS = (-OSC, OSC, -OSC, OSC)


def f(v):
    return ("%.2f" % v).rstrip("0").rstrip(".")


def ring_d(cx, cy, r, t):
    ri = r - t
    return ("M%s %s A%s %s 0 1 1 %s %s A%s %s 0 1 1 %s %s Z "
            "M%s %s A%s %s 0 1 0 %s %s A%s %s 0 1 0 %s %s Z") % (
        f(cx - r), f(cy), f(r), f(r), f(cx + r), f(cy), f(r), f(r), f(cx - r), f(cy),
        f(cx - ri), f(cy), f(ri), f(ri), f(cx + ri), f(cy), f(ri), f(ri), f(cx - ri), f(cy))


def half_d(cx, cy, r, t, top=True):
    ri = r - t
    if top:
        return "M%s %s A%s %s 0 0 1 %s %s H%s A%s %s 0 0 0 %s %s Z" % (
            f(cx - r), f(cy), f(r), f(r), f(cx + r), f(cy), f(cx + ri), f(ri), f(ri), f(cx - ri), f(cy))
    return "M%s %s A%s %s 0 0 0 %s %s H%s A%s %s 0 0 1 %s %s Z" % (
        f(cx - r), f(cy), f(r), f(r), f(cx + r), f(cy), f(cx + ri), f(ri), f(ri), f(cx - ri), f(cy))


def rect_d(x, y, w, h):
    return "M%s %s H%s V%s H%s Z" % (f(x), f(y), f(x + w), f(y + h), f(x))


def path(d, fill):
    return '<path d="%s" fill="%s"/>' % (d, fill)


# ---- letters: each returns (list of (d, role)), advance width ----
R0 = 50 + OV  # round radius with overshoot


def o(x, t=T):
    return [(ring_d(x + 50, 50, R0, t), "o")], 100


def n(x, t=T):
    return [(rect_d(x, 0, t, 100), "n"),
            (half_d(x + 50, 50, 50, t, True), "arch"),
            (rect_d(x + 100 - t, 50, t, 50), "n")], 100


def d(x, t=T):
    return [(ring_d(x + 50, 50, R0, t), "d"),
            (rect_d(x + 100 - t, -ASC, t, 100 + ASC), "d")], 100


def a(x, t=T):
    return [(ring_d(x + 50, 50, R0, t), "a"),
            (rect_d(x + 100 - t, 0, t, 100), "a")], 100


def wordmark(t=T, gap=GAP, dys=DYS):
    """The final wordmark: letters offset up and down so the word itself reads as a wave."""
    shapes, x = [], 0
    for fn, dy in zip((o, n, d, a), dys):
        s, w = fn(x, t)
        shapes += [(dd, role, dy) for dd, role in s]
        x += w + gap
    return shapes, x - gap   # width 448 at defaults


def cycle(t=T, r=50):
    """Isotype: the o cut in half and unrolled -> one period (crest + trough)."""
    step = 2 * r - t
    return [(half_d(r, r, r, t, True), "crest"), (half_d(r + step, r, r, t, False), "trough")], r + step + r


def render(shapes, ink=C, accent=None, accent_roles=()):
    out = []
    for sh in shapes:
        dd, role = sh[0], sh[1]
        dy = sh[2] if len(sh) > 2 else 0
        p = path(dd, accent if (accent and role in accent_roles) else ink)
        out.append('<g transform="translate(0 %s)">%s</g>' % (f(dy), p) if dy else p)
    return "".join(out)


def svg_inline(inner, vb, width, label=None):
    x0, y0, vw, vh = vb
    h = width * vh / vw
    aria = 'role="img" aria-label="%s"' % label if label else 'aria-hidden="true"'
    return '<svg viewBox="%s %s %s %s" style="width: %spx; height: %spx" %s>%s</svg>' % (
        f(x0), f(y0), f(vw), f(vh), f(width), f(h), aria, inner)


def svg_file(inner, vb, width=None):
    x0, y0, vw, vh = vb
    width = width or vw * 4
    h = width * vh / vw
    return '<svg xmlns="http://www.w3.org/2000/svg" viewBox="%s %s %s %s" width="%s" height="%s">%s</svg>\n' % (
        f(x0), f(y0), f(vw), f(vh), f(width), f(h), inner)


# handy view boxes
WM_W = 448
WM_VB = (-4, -ASC - OSC - 4, WM_W + 8, 100 + ASC + 2 * OSC + 8)


def lockup(t=T, gap=56, accent=R):
    cs, cw = cycle(t)
    ws, ww = wordmark(t)
    inner = render(cs, C, accent, ("trough",))
    inner += '<g transform="translate(%s %s)">%s</g>' % (f(cw + gap), f(0), render(ws))
    return inner, cw + gap + ww
