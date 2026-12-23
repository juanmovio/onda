import math, sys
sys.path.insert(0, "/home/claude/onda/motion")
from mlib import *

W, H, FPS, DUR = 1080, 1350, 30, 8.0
OUT = "/mnt/user-data/outputs/onda/motion/onda-la-o-es-un-ciclo.mp4"
S = 1.6           # px per unit
R = 50
STEP = 2 * R - T  # 92 units
PERIOD = 2 * STEP


def draw(t):
    s, c = surface(W, H, CARBON)
    cx, cy = W / 2, 560
    c.save(); c.translate(cx, cy); c.scale(S, S)
    grow = ease_out((t - 0.0) / 1.1)
    split = ease_in_out((t - 1.3) / 1.0)
    spread = ease_out((t - 2.5) / 2.2)
    rows = ease_out((t - 3.4) / 2.0)
    drift = max(0.0, t - 2.5) * 18          # units per second to the left
    # centre cycle: the o opening into crest + trough
    x0 = -(R + STEP * split / 2) - (drift if spread > 0 else 0) * spread
    c.set_source_rgb(*HUESO)
    sector(c, x0 + R, 0, R + OV * (1 - split), T, math.pi, math.pi + math.pi * grow)
    if grow > 0.5:
        rr = ease((grow - 0.5) * 2)
        c.set_source_rgb(*[a + (b - a) * split for a, b in zip(HUESO, ROJO)])
        sector(c, x0 + R + STEP * split, 0, R + OV * (1 - split), T, math.pi - math.pi * rr, math.pi)
    # the wave train: more cycles to both sides
    if spread > 0:
        n_side = 6
        for k in list(range(-n_side, 0)) + list(range(1, n_side + 1)):
            a = ease((spread * (n_side + 1) - abs(k)) )
            if a <= 0:
                continue
            c.push_group()
            cycle(c, x0 + k * PERIOD, 0, R, T, HUESO, HUESO, 1.0)
            c.pop_group_to_source(); c.paint_with_alpha(a * 0.9)
    # rows above and below: the pattern
    if rows > 0:
        for j in (-2, -1, 1):
            a = ease(rows * 3 - (abs(j) - 1)) * (0.38 if abs(j) == 1 else 0.18)
            if a <= 0:
                continue
            yy = j * 150
            off = (STEP if j % 2 else 0) - drift * (1 + 0.15 * j)
            c.push_group()
            for k in range(-8, 9):
                cycle(c, off + k * PERIOD - R, yy, R, T, HUESO, HUESO, 1.0)
            c.pop_group_to_source(); c.paint_with_alpha(a)
    c.restore()
    img = to_pil(s)
    ta = ease((t - 4.6) / 0.8)
    img = text(img, (W / 2, 1020), "la o es un ciclo.", 72, "#EEEBE4", alpha=ta, anchor="mm", dy=(1 - ta) * 16)
    tb = ease((t - 5.4) / 0.8)
    img = text(img, (W / 2, 1100), "cortada al medio y desplegada, es una onda.", 34, "#9A948A", alpha=tb, anchor="mm")
    tc = ease((t - 6.2) / 0.8)
    if tc > 0:
        s2 = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
        c2 = cairo.Context(s2)
        k = 0.42
        c2.translate(W / 2 - 224 * k, 1240 - 24 * k); c2.scale(k, k)
        wordmark(c2, ink=HUESO)
        a = np.ndarray((H, W, 4), np.uint8, buffer=s2.get_data()).copy()
        rgba = Image.fromarray(a[:, :, [2, 1, 0, 3]], "RGBA")
        rgba.putalpha(rgba.getchannel("A").point(lambda v: int(v * tc)))
        base = img.convert("RGBA"); base.alpha_composite(rgba); img = base.convert("RGB")
    return img


if __name__ == "__main__":
    if len(sys.argv) > 1:
        for tt in map(float, sys.argv[1:]):
            draw(tt).save("/tmp/ciclo_%.2f.png" % tt)
    else:
        v = Video(OUT, W, H, FPS)
        for i in range(int(DUR * FPS)):
            v.frame(draw(i / FPS))
        print("exit", v.close())
