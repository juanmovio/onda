"""onda – animated project separators (1920x200, seamless loop GIF)."""
import math, os, sys
import numpy as np
import cairocffi as cairo
from PIL import Image

_SRC = open("/home/claude/portada/onda_cover.py").read(); exec(_SRC[:_SRC.index("\nif " + "__name__")])

W, H, FPS, DUR = 1920, 100, 25, 4.0
CY = 50
R_ISO = 17; T_ISO = R_ISO * 8 / 46          # isotype, brand ratio
S_WM = 0.28                                  # wordmark scale
GAP = 22
ISO_W = 4 * R_ISO + T_ISO
WM_W = 448 * S_WM
LOCK_W = ISO_W + GAP + WM_W
LX0 = W / 2 - LOCK_W / 2                     # lock-up left edge
ISO_CX = LX0 + T_ISO / 2 + R_ISO             # crest centre
WM_CX = LX0 + ISO_W + GAP + WM_W / 2
r_w, t_w = 9, 1.5                           # side wave module
PERIOD = 4 * r_w

PALETTES = {
    "carbon": dict(bg=(0x1C, 0x1B, 0x19), crest=HUESO, valley=ROJO, word=HUESO, wave=(0x4A, 0x47, 0x43)),
    "hueso":  dict(bg=(0xEE, 0xEB, 0xE4), crest=CARBON, valley=ROJO, word=CARBON, wave=(0xC9, 0xC3, 0xB8)),
    "rojo":   dict(bg=ROJO, crest=HUESO, valley=CARBON, word=HUESO, wave=(0x8F, 0x26, 0x20)),
    "crema":  dict(bg=(0xF4, 0xED, 0xE4), crest=CARBON, valley=ROJO, word=CARBON, wave=(0xD9, 0xD0, 0xC3)),
    "negro":  dict(bg=(0x00, 0x00, 0x00), crest=HUESO, valley=ROJO, word=HUESO, wave=(0x36, 0x34, 0x31)),
    "nacar":  dict(bg=NACAR, crest=CARBON, valley=ROJO, word=CARBON, wave=(0xB9, 0xB2, 0xA6)),
}


def wave_line(c, x0, x1, phase, color, direction):
    """chain of alternating semicircles from x0 to x1, scrolling by phase (px) in direction (+1 right, -1 left)"""
    c.set_line_width(t_w); c.set_line_cap(cairo.LINE_CAP_BUTT); c.set_source_rgba(*rgb(color))
    off = (phase * direction) % PERIOD
    start = x0 - PERIOD * 2 + off
    k = 0
    x = start
    while x < x1 + PERIOD:
        cx = x + r_w
        c.new_path()
        if k % 2 == 0: c.arc(cx, CY, r_w, math.pi, 2 * math.pi)
        else: c.arc_negative(cx, CY, r_w, math.pi, 0)
        c.stroke()
        x += 2 * r_w; k += 1


def frame(t, P):
    img = np.zeros((H, W, 3), np.float32) + np.array(P["bg"], np.float32)
    # side waves, flowing outward, faded at both ends
    v = Vec(W, H)
    phase = PERIOD * 2 * t / DUR
    gapL, gapR = LX0 - 40, LX0 + LOCK_W + 40
    wave_line(v.c, 0, gapL, phase, P["wave"], -1)
    wave_line(v.c, gapR, W, phase, P["wave"], +1)
    wr, wa = v.rgba()
    x = np.arange(W, dtype=np.float32)
    fade = np.where(x < W / 2, np.clip(x / 260, 0, 1) * np.clip((gapL - x) / 120, 0, 1),
                    np.clip((W - x) / 260, 0, 1) * np.clip((x - gapR) / 120, 0, 1))
    img = over(img, wr, wa * fade[None, :, None])
    # lock-up
    pc = eout((t - 0.10) / 0.55); pv = eout((t - 0.45) / 0.55)
    qc = ein((t - 2.85) / 0.45); qv = ein((t - 3.05) / 0.45)
    v2 = Vec(W, H); c = v2.c
    c.set_line_width(T_ISO); c.set_line_cap(cairo.LINE_CAP_BUTT)
    if pc > qc:
        c.new_path(); c.arc(ISO_CX, CY, R_ISO, math.pi + math.pi * qc, math.pi + math.pi * pc)
        c.set_source_rgba(*rgb(P["crest"])); c.stroke()
    if pv > qv:
        c.new_path(); c.arc_negative(ISO_CX + 2 * R_ISO, CY, R_ISO, math.pi - math.pi * qv, math.pi - math.pi * pv)
        c.set_source_rgba(*rgb(P["valley"])); c.stroke()
    def ls(j):
        tin, tout = 0.75 + 0.08 * j, 2.55 + 0.06 * j
        op = ease((t - tin) / 0.16) * (1 - ease((t - tout) / 0.14))
        dy = 9 * (1 - eout((t - tin) / 0.28)) + 11 * ein((t - tout) / 0.22)
        return op, dy
    wordmark(c, WM_CX, CY + 4, S_WM, P["word"], ls)
    r2, a2 = v2.rgba(); img = over(img, r2, a2)
    return Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))


if __name__ == "__main__":
    outdir = sys.argv[1]; os.makedirs(outdir, exist_ok=True)
    names = sys.argv[2:] or list(PALETTES)
    n = int(round(DUR * FPS))
    for nm in names:
        d = os.path.join(outdir, nm); os.makedirs(d, exist_ok=True)
        for i in range(n):
            frame(i / FPS, PALETTES[nm]).save(os.path.join(d, "%04d.png" % i), compress_level=1)
