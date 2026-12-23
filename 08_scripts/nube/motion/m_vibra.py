import math, sys
sys.path.insert(0, "/home/claude/onda/motion")
from mlib import *

W, H, FPS, DUR = 1080, 1350, 30, 6.0
OUT = "/mnt/user-data/outputs/onda/motion/onda-la-palabra-vibra.mp4"
S = 1.8


def draw(t):
    s, c = surface(W, H, HUESO)
    ph = 2 * math.pi * t / 1.5
    dys = [DYS[k] * math.cos(ph) for k in range(4)]
    c.save()
    c.translate(W / 2 - 224 * S, 560 - 24 * S)
    c.scale(S, S)
    wordmark(c, dys)
    c.restore()
    img = to_pil(s)
    img = text(img, (W / 2, 880), "sonido que se expande.", 66, "#1C1B19", anchor="mm")
    img = text(img, (W / 2, 1250), "ONDA UNO · AURICULARES INALÁMBRICOS", 22, "#6B665E", mono=True, anchor="mm", tracking=3)
    return img


if __name__ == "__main__":
    if len(sys.argv) > 1:
        for tt in map(float, sys.argv[1:]):
            draw(tt).save("/tmp/vibra_%.2f.png" % tt)
    else:
        v = Video(OUT, W, H, FPS)
        for i in range(int(DUR * FPS)):
            v.frame(draw(i / FPS))
        print("exit", v.close())
