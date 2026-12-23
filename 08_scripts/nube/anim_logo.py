"""Logo animation: the isotype (one cycle) closes into the o, then n-d-a arrive.
Draws frames with cairo, encodes H.264 + GIF."""
import math, os, subprocess, sys
import cairocffi as cairo
sys.path.insert(0, "/home/claude/onda")
from logo import T, GAP, ASC, OV, OSC

W = H = 1080
FPS = 30
DUR = 5.0
OUT = "/home/claude/onda/raw/logo_anim"
os.makedirs(OUT, exist_ok=True)


def hexrgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


BG, INK, RED = hexrgb("#EEEBE4"), hexrgb("#1C1B19"), hexrgb("#B3322A")


def ease(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def ease_out(t):
    t = max(0.0, min(1.0, t))
    return 1 - (1 - t) ** 3


def mix(a, b, t):
    return tuple(x + (y - x) * t for x, y in zip(a, b))


def sector(ctx, cx, cy, r, t, a0, a1):
    """ring sector between angles a0 -> a1 (radians, cairo y-down)."""
    if abs(a1 - a0) < 1e-4:
        return
    ctx.new_path()
    ctx.arc(cx, cy, r, a0, a1)
    ctx.arc_negative(cx, cy, r - t, a1, a0)
    ctx.close_path()
    ctx.fill()


def rect(ctx, x, y, w, h):
    ctx.rectangle(x, y, w, h)
    ctx.fill()


STEP = 100 - T            # isotype: trough centre offset from crest centre
R0 = 50 + OV
N_X, D_X, A_X = 100 + GAP, 2 * (100 + GAP), 3 * (100 + GAP)
WM_CX = (448) / 2          # wordmark centre (x), y centre ~ (100 - ASC)/2
ISO_CX = 50 + STEP / 2

frames = int(DUR * FPS)
for fi in range(frames):
    t = fi / FPS
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H)
    ctx = cairo.Context(surf)
    ctx.set_source_rgb(*BG)
    ctx.paint()

    # phases
    draw = ease_out(t / 0.9)                 # 0 -> 0.9 s: the cycle draws itself
    close = ease((t - 1.3) / 0.9)            # 1.3 -> 2.2 s: trough slides under the crest -> o
    letters = [(ease_out((t - (2.3 + 0.18 * k)) / 0.6)) for k in range(3)]   # n, d, a arrive
    cam = ease((t - 2.2) / 1.0)              # camera recentres on the wordmark

    scale = 3.2 - 1.5 * cam                  # px per unit
    cx_units = ISO_CX + (WM_CX - ISO_CX) * cam
    cy_units = 50 + ((100 - ASC) / 2 - 50) * cam
    ctx.translate(W / 2, H / 2)
    ctx.scale(scale, scale)
    ctx.translate(-cx_units, -cy_units)

    # crest: top half of the o (angles pi -> 2pi), drawn from the left
    ctx.set_source_rgb(*INK)
    oy = 50 - OSC * close
    sector(ctx, 50, oy, 50 + OV * close, T, math.pi, math.pi + math.pi * draw)
    # trough: bottom half, starts after the crest, red -> ink as it closes into the o
    tx = 50 + STEP * (1 - close)
    ctx.set_source_rgb(*mix(RED, INK, close))
    tdraw = ease_out((t - 0.35) / 0.9)
    # drawn from its left end (angle pi) back toward 0
    sector(ctx, tx, oy, 50 + OV * close, T, math.pi - math.pi * tdraw, math.pi)

    # n, d, a
    for k, (lx, kind) in enumerate(((N_X, "n"), (D_X, "d"), (A_X, "a"))):
        p = letters[k]
        if p <= 0:
            continue
        ctx.save()
        ctx.translate(40 * (1 - p), OSC if kind in ("n", "a") else -OSC)
        ctx.push_group()
        ctx.set_source_rgb(*INK)
        if kind == "n":
            rect(ctx, lx, 0, T, 100)
            sector(ctx, lx + 50, 50, 50, T, math.pi, 2 * math.pi)
            rect(ctx, lx + 100 - T, 50, T, 50)
        else:
            sector(ctx, lx + 50, 50, R0, T, 0, 2 * math.pi)
            if kind == "d":
                rect(ctx, lx + 100 - T, -ASC, T, 100 + ASC)
            else:
                rect(ctx, lx + 100 - T, 0, T, 100)
        ctx.pop_group_to_source()
        ctx.paint_with_alpha(p)
        ctx.restore()
    surf.write_to_png("%s/f%03d.png" % (OUT, fi))

dst = "/mnt/user-data/outputs/onda/motion"
os.makedirs(dst, exist_ok=True)
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", OUT + "/f%03d.png",
                "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", dst + "/onda-logo-animacion.mp4"], check=True)
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", OUT + "/f%03d.png",
                "-vf", "fps=20,scale=540:-1:flags=lanczos,split[a][b];[a]palettegen=max_colors=32[p];[b][p]paletteuse",
                dst + "/onda-logo-animacion.gif"], check=True)
print("ok", frames)
