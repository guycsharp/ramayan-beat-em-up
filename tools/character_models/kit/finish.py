"""Lays a concept painting over the front of its sculpted figure."""
import os
import numpy as np
from PIL import Image
from scipy.ndimage import maximum_filter
from .sculpt import smoothstep


def mix(a, b, k):
    return a * (1 - k[:, None]) + b * k[:, None]


def overpaint(c, pos, n, H, HF, src, bright=1.06, picture="concept_crop.png"):
    """Lay the concept painting over every surface that faces the front and is not hidden."""
    im = np.asarray(Image.open(os.path.join(src, picture)).convert("RGB"), float) / 255
    S = im.shape[0]

    def at(p, s, dx, dy):
        x = np.clip((.5 + p[:, 0] * s + dx) * S - .5, 0, S - 1.01)
        y = np.clip((1 - p[:, 1] * s + dy) * S - .5, 0, S - 1.01)
        i, j = x.astype(int), y.astype(int)
        u, v = (x - i)[:, None], (y - j)[:, None]
        return (im[j, i] * (1 - u) + im[j, i + 1] * u) * (1 - v) + (im[j + 1, i] * (1 - u) + im[j + 1, i + 1] * u) * v
    # nearest surface seen from the front
    G = 420
    half = max(.55, np.abs(H[:, 0]).max() + .02)
    cell = lambda p: (np.clip(((p[:, 0] + half) / (2 * half) * G).astype(int), 0, G - 1), np.clip((p[:, 1] / 1.1 * G).astype(int), 0, G - 1))
    T = np.concatenate([H, H[HF].mean(1)])
    z = np.full((G, G), -9.)
    np.maximum.at(z, cell(T), T[:, 2])
    z = maximum_filter(z, 3)  # no gaps between sample points
    seen = smoothstep(.045, .012, z[cell(pos)] - pos[:, 2])
    q = np.flatnonzero((seen > .9) & (n[:, 2] > .6))
    q = q[:: max(len(q) // 9000, 1)]
    best = (9, None)
    box = np.argwhere(im.max(2) > .06)
    lo, up = box.min(0), box.max(0) + 1
    if up[0] - lo[0] < .95 * S:  # wider than tall: the figure does not fill the picture from top to bottom
        best = (9, ((up[0] - lo[0]) / S, (lo[1] + up[1]) / 2 / S - .5, up[0] / S - 1))
    for step in (.004, .0015, .0006):
        s0, x0, y0 = best[1] or (1.0, 0., .004)
        for s in s0 + np.arange(-3, 4) * step:
            for dx in x0 + np.arange(-2, 3) * step:
                for dy in y0 + np.arange(-3, 4) * step:
                    e = np.abs(at(pos[q], s, dx, dy) - c[q]).mean()
                    if e < best[0]:
                        best = (e, (s, dx, dy))
    print("painting alignment", best)
    f = at(pos, *best[1])
    ok = f.max(1) > .035  # outside the figure the crop is black
    w = smoothstep(.38, .66, n[:, 2]) * seen * ok
    return mix(c, np.clip(f * bright, 0, 1), w)


def painter(src, **kw):
    return lambda c, pos, n, H, HF: overpaint(c, pos, n, H, HF, src, **kw)
