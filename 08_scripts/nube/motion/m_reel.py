"""onda uno – vertical product reel (1080x1920, 30 fps): five renders with slow push-ins,
'o' iris transitions, one line of copy each, and a closing card with the vibrating wordmark."""
import math, sys
import numpy as np, cv2
sys.path.insert(0, "/home/claude/onda/motion")
from mlib import *

W, H, FPS = 1080, 1920, 30
OUT = "/mnt/user-data/outputs/onda/motion/onda-uno-reel.mp4"
SRC = "/home/claude/onda/v2/"
SCENES = [  # file, start centre, end centre, start zoom, end zoom, copy, label
    ("onda-uno-v2-cerrado.jpg", (1020, 900), (920, 760), 1.0, 1.14, "sonido que se expande.", "01 · ONDA UNO"),
    ("onda-uno-v2-macro.jpg", (1560, 950), (1180, 900), 1.05, 1.12, "un círculo y una línea.", "02 · EL AURICULAR"),
    ("onda-uno-v2-hero.jpg", (1150, 980), (1150, 800), 1.0, 1.16, "se guardan solos.", "03 · EL ESTUCHE"),
    ("onda-uno-v2-despiece.jpg", (1000, 1050), (1000, 950), 1.0, 1.1, "cada pieza, en su lugar.", "04 · POR DENTRO"),
    ("onda-uno-v2-hueso-hero.jpg", (1180, 1000), (1120, 820), 1.0, 1.14, "carbón o hueso.", "05 · TERMINACIONES"),
]
SEG = 2.7      # seconds per scene
TR = 0.6       # iris transition
END = 3.6
imgs = [cv2.cvtColor(cv2.imread(SRC + s[0]), cv2.COLOR_BGR2RGB) for s in SCENES]


def frame_of(k, u):
    """Scene k at progress u in [0,1] as a 1080x1920 RGB array."""
    src = imgs[k]
    sh, sw = src.shape[:2]
    f, c0, c1, z0, z1 = SCENES[k][0], SCENES[k][1], SCENES[k][2], SCENES[k][3], SCENES[k][4]
    e = ease_in_out(u) * 0.85 + u * 0.15
    cx = c0[0] + (c1[0] - c0[0]) * e
    cy = c0[1] + (c1[1] - c0[1]) * e
    z = z0 + (z1 - z0) * e
    ch = sh / z
    cw = ch * W / H
    cx = min(max(cx, cw / 2), sw - cw / 2)
    cy = min(max(cy, ch / 2), sh - ch / 2)
    sc = W / cw
    M = np.float32([[sc, 0, -(cx - cw / 2) * sc], [0, sc, -(cy - ch / 2) * sc]])
    return cv2.warpAffine(src, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)


def end_card(t):
    s, c = surface(W, H, HUESO)
    S = 1.75
    ph = 2 * math.pi * t / 1.5
    amp = ease_out(t / 0.8)
    dys = [DYS[k] * math.cos(ph) * amp + DYS[k] * (1 - amp) for k in range(4)]
    c.save(); c.translate(W / 2 - 224 * S, 820 - 24 * S); c.scale(S, S)
    wordmark(c, dys)
    c.restore()
    k = 0.9
    c.save(); c.translate(W / 2 - 96 * k, 1300); c.scale(k, k)
    cycle(c, 0, 0, 50, T, CARBON, ROJO, ease_out((t - 0.4) / 0.9))
    c.restore()
    img = to_pil(s)
    a = ease((t - 0.6) / 0.6)
    img = text(img, (W / 2, 1080), "onda uno", 64, "#1C1B19", alpha=a, anchor="mm", weight="Regular")
    img = text(img, (W / 2, 1160), "auriculares inalámbricos · 2027", 34, "#6B665E", alpha=a, anchor="mm")
    return np.asarray(img)


def overlay(img, k, u, dur):
    tin = ease((u * dur - 0.35) / 0.5)
    tout = 1 - ease((u * dur - (dur - TR - 0.35)) / 0.35)
    a = min(tin, tout)
    pil = Image.fromarray(img)
    pil = text(pil, (84, 1650), SCENES[k][6], 24, "#4A4743", alpha=a, mono=True, tracking=3)
    pil = text(pil, (80, 1745), SCENES[k][5], 76, "#1C1B19", alpha=a, dy=(1 - tin) * 18)
    return np.asarray(pil)


def iris(a, b, p):
    """Reveal b inside an expanding circle (the o), with a thin ring at its edge."""
    r = int(ease_in_out(p) * math.hypot(W, H) * 0.55)
    mask = np.zeros((H, W), np.uint8)
    cv2.circle(mask, (W // 2, H // 2 - 80), r, 255, -1, lineType=cv2.LINE_AA)
    m = (mask.astype(np.float32) / 255)[..., None]
    out = (a * (1 - m) + b * m).astype(np.uint8)
    if 0 < p < 1:
        cv2.circle(out, (W // 2, H // 2 - 80), r, (238, 235, 228), 6, lineType=cv2.LINE_AA)
    return out


def render(test_times=None):
    total = SEG * len(SCENES) + END
    v = None if test_times else Video(OUT, W, H, FPS)
    times = test_times or [i / FPS for i in range(int(total * FPS))]
    for t in times:
        k = min(int(t // SEG), len(SCENES))
        if k < len(SCENES):
            u = (t - k * SEG) / SEG
            img = overlay(frame_of(k, u), k, u, SEG)
            tt = t - k * SEG
            if tt > SEG - TR:   # transition into the next scene
                p = (tt - (SEG - TR)) / TR
                nxt = frame_of(k + 1, 0.0) if k + 1 < len(SCENES) else end_card(0.0)
                img = iris(img, nxt, p)
        else:
            img = end_card(t - k * SEG)
        if v:
            v.frame(Image.fromarray(img))
        else:
            Image.fromarray(img).save("/tmp/reel_%.2f.jpg" % t, quality=90)
    if v:
        print("exit", v.close())


if __name__ == "__main__":
    render([float(x) for x in sys.argv[1:]] or None)
