"""Shared drawing for onda brand motions: cairo shapes + PIL type, piped to ffmpeg."""
import math, subprocess, os
import numpy as np
import cairocffi as cairo
from PIL import Image, ImageDraw, ImageFont

FONT = "/home/claude/onda/fonts/Urbanist.ttf"
MONO = "/home/claude/onda/fonts/IBMPlexMono-Regular.ttf"
T, GAP, ASC, OSC, OV = 8, 16, 52, 11, 1.2
DYS = (-OSC, OSC, -OSC, OSC)


def rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


HUESO, CARBON, ROJO, NACAR, SOMBRA = rgb("#EEEBE4"), rgb("#1C1B19"), rgb("#B3322A"), rgb("#D6D1C7"), rgb("#4A4743")


def ease(t):
    t = max(0.0, min(1.0, t)); return t * t * (3 - 2 * t)


def ease_out(t):
    t = max(0.0, min(1.0, t)); return 1 - (1 - t) ** 3


def ease_in_out(t):
    t = max(0.0, min(1.0, t)); return 4 * t ** 3 if t < 0.5 else 1 - (-2 * t + 2) ** 3 / 2


def sector(ctx, cx, cy, r, t, a0, a1):
    if abs(a1 - a0) < 1e-5:
        return
    ctx.new_path()
    ctx.arc(cx, cy, r, a0, a1)
    ctx.arc_negative(cx, cy, r - t, a1, a0)
    ctx.close_path(); ctx.fill()


def rect(ctx, x, y, w, h):
    ctx.rectangle(x, y, w, h); ctx.fill()


def letter(ctx, kind, x, dy, t=T, reveal=1.0):
    """Draw one lowercase letter at x (units), offset dy. reveal draws round parts progressively."""
    R0 = 50 + OV
    if kind == "o":
        sector(ctx, x + 50, 50 + dy, R0, t, -math.pi / 2, -math.pi / 2 + 2 * math.pi * reveal)
    elif kind == "n":
        rect(ctx, x, dy + 100 * (1 - reveal), t, 100 * reveal)
        sector(ctx, x + 50, 50 + dy, 50, t, math.pi, math.pi + math.pi * reveal)
        rect(ctx, x + 100 - t, 50 + dy, t, 50 * reveal)
    else:
        sector(ctx, x + 50, 50 + dy, R0, t, -math.pi / 2, -math.pi / 2 + 2 * math.pi * reveal)
        top = -ASC if kind == "d" else 0
        hgt = 100 - top
        rect(ctx, x + 100 - t, dy + 100 - hgt * reveal, t, hgt * reveal)


def wordmark(ctx, dys=DYS, t=T, reveal=(1, 1, 1, 1), alpha=(1, 1, 1, 1), ink=CARBON):
    x = 0
    for k, kind in enumerate("onda"):
        if alpha[k] > 0:
            ctx.push_group()
            ctx.set_source_rgb(*ink)
            letter(ctx, kind, x, dys[k], t, reveal[k])
            ctx.pop_group_to_source(); ctx.paint_with_alpha(alpha[k])
        x += 100 + GAP


def cycle(ctx, x, y, r=50, t=T, ink=CARBON, accent=ROJO, draw=1.0):
    """Isotype: crest (top half) + trough (bottom half) starting at (x, y) = left end on the axis."""
    step = 2 * r - t
    ctx.set_source_rgb(*ink)
    d1 = min(1.0, draw * 2)
    sector(ctx, x + r, y, r, t, math.pi, math.pi + math.pi * d1)
    d2 = max(0.0, draw * 2 - 1)
    if d2 > 0:
        ctx.set_source_rgb(*accent)
        sector(ctx, x + r + step, y, r, t, math.pi - math.pi * d2, math.pi)


class Video:
    def __init__(self, path, w, h, fps=30):
        self.w, self.h, self.fps, self.path = w, h, fps, path
        self.tmp = path[:-4] + ".tmp.mp4"
        self.p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                                   "-s", "%dx%d" % (w, h), "-r", str(fps), "-i", "-",
                                   "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p",
                                   "-movflags", "+faststart", self.tmp], stdin=subprocess.PIPE)

    def frame(self, img):
        self.p.stdin.write(np.asarray(img.convert("RGB")).tobytes())

    def close(self):
        self.p.stdin.close(); self.p.wait()
        if self.p.returncode == 0:
            os.replace(self.tmp, self.path)
        return self.p.returncode


def surface(w, h, bg):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, w, h)
    c = cairo.Context(s)
    c.set_source_rgb(*bg); c.paint()
    return s, c


def to_pil(s):
    w, h = s.get_width(), s.get_height()
    a = np.ndarray((h, w, 4), np.uint8, buffer=s.get_data()).copy()
    return Image.fromarray(a[:, :, [2, 1, 0]])


_fonts = {}


def font(size, weight="Light", mono=False):
    key = (size, weight, mono)
    if key not in _fonts:
        f = ImageFont.truetype(MONO if mono else FONT, size)
        if not mono:
            f.set_variation_by_name(weight)
        _fonts[key] = f
    return _fonts[key]


def text(img, xy, s, size, color="#1C1B19", alpha=1.0, weight="Light", mono=False, anchor="la", tracking=0, dy=0):
    if alpha <= 0:
        return img
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    f = font(size, weight, mono)
    col = tuple(int(color.lstrip("#")[i:i + 2], 16) for i in (0, 2, 4)) + (int(255 * alpha),)
    x, y = xy
    if tracking:
        # manual letter spacing
        total = sum(d.textlength(ch, font=f) for ch in s) + tracking * (len(s) - 1)
        if anchor[0] == "m":
            x -= total / 2
        elif anchor[0] == "r":
            x -= total
        for ch in s:
            d.text((x, y + dy), ch, font=f, fill=col, anchor="l" + anchor[1])
            x += d.textlength(ch, font=f) + tracking
    else:
        d.text((x, y + dy), s, font=f, fill=col, anchor=anchor)
    base = img.convert("RGBA")
    base.alpha_composite(layer)
    return base.convert("RGB")
