"""One picture per character, three across:  python sheetall.py out.png name[:clip@time] ..."""
import os
import sys
from concurrent.futures import ProcessPoolExecutor
from build import OUT
from kit.gltf import Glb
from kit.render import shot, sheet

W, H, COLS = 420, 460, 6


def one(a):
    n, _, p = a.partition(":")
    clip, _, t = (p or "idle@0").partition("@")
    g = Glb(os.path.join(OUT, n + ".glb"))
    P, _ = g.pose("idle", 0)
    lo, hi = P.min(0), P.max(0)
    span = max((hi[1] - min(lo[1], 0)) * 1.18, (hi[2] - lo[2]) * .95, (hi[0] - lo[0]) * 1.0)
    return shot(g, clip, float(t or 0), -48, 6, span=span, size=(W, H), center=(0, span * .44, 0))


if __name__ == "__main__":
    with ProcessPoolExecutor(12) as ex:
        im = list(ex.map(one, sys.argv[2:]))
    sheet(im, min(COLS, len(im))).save(sys.argv[1])
