"""Round painted parts: a picture spun round its middle line (maces), and a furry tail with its own bones."""
import os
import numpy as np
from PIL import Image
from scipy.interpolate import CubicSpline
from .sculpt import smooth_normals


def _grid(P, closed):
    """Triangles between rings: P is rings x points x 3, points run once round (first = last)."""
    a, b = P.shape[:2]
    i = np.arange(a - 1)[:, None] * b + np.arange(b - 1)
    i = i.ravel()
    F = np.concatenate([np.stack([i, i + b, i + 1], 1), np.stack([i + 1, i + b, i + b + 1], 1)])
    Q = P.reshape(-1, 3)
    area = np.linalg.norm(np.cross(Q[F[:, 1]] - Q[F[:, 0]], Q[F[:, 2]] - Q[F[:, 0]]), axis=1)
    F = F[area > 1e-10]
    mid = np.repeat(P.mean(1), b, 0)
    n = np.cross(Q[F[:, 1]] - Q[F[:, 0]], Q[F[:, 2]] - Q[F[:, 0]])
    if (n * (Q[F].mean(1) - mid[F].mean(1))).sum() < 0:
        F = F[:, ::-1]
    return Q, F


class Turned:
    """Same interface as Cutout: height 1, base at 0. The outline of the picture is spun into a round shape."""

    def __init__(self, folder, name, size, sides=14, rings=34):
        im = np.asarray(Image.open(os.path.join(folder, name + ".png")).convert("RGB"))
        mk = np.asarray(Image.open(os.path.join(folder, name + "_mask.png")).convert("L").resize(im.shape[1::-1])) > 127
        ys = np.flatnonzero(mk.any(1))
        im, mk = im[ys[0]:ys[-1] + 1], mk[ys[0]:ys[-1] + 1]
        h = len(im)
        xs = np.array([[np.flatnonzero(r)[0], np.flatnonzero(r)[-1]] for r in mk], float)
        mid = np.median(xs.mean(1))
        half = xs[:, 1] - xs[:, 0]
        half = half / 2
        # more rings where the outline changes quickly
        d = np.abs(np.gradient(half)) + .12
        s = np.concatenate([[0], np.cumsum(d)])
        y = np.unique(np.interp(np.linspace(0, s[-1], rings), s, np.arange(h + 1)).round().clip(0, h - 1).astype(int))
        r = half[y].copy()
        r[[0, -1]] = 0
        a = np.linspace(0, 2 * np.pi, sides + 1)
        P = np.stack([r[:, None] * np.cos(a) / h, np.repeat(1 - y[:, None] / h, len(a), 1), r[:, None] * np.sin(a) / h], 2)
        self.P, self.F = _grid(P, True)
        self.N = smooth_normals(self.P, self.F)
        x = 1 - 2 * np.abs(((a / np.pi + 1) % 2) - 1)  # -1..1 across the picture, there and back
        w = im.shape[1]
        px = mid + half[y][:, None] * x * -.93
        W, H = size
        self.size, self.radius = size, half.max() / h
        x0, x1 = max(int(mid - half.max()) - 3, 0), min(int(mid + half.max()) + 4, w)
        # fill the background so that no grey edge shows
        im = im.copy()
        for k in range(h):
            l, q = int(xs[k, 0]) + 3, int(xs[k, 1]) - 3
            if q > l:
                im[k, :l], im[k, q:] = im[k, l], im[k, q]
        self.img = np.asarray(Image.fromarray(np.rot90(im[:, x0:x1]).copy()).resize((W, H), Image.LANCZOS), float) / 255
        self.UV = np.stack([np.repeat(y[:, None] / h, len(a), 1), 1 - (px - x0) / (x1 - x0)], 2).reshape(-1, 2).clip(.004, .996)


class Tail:
    """Tube along a curve (metres), textured with a fur picture whose hairs point along it."""

    def __init__(self, path, radius, picture, size, sides=9, rings=30):
        path = np.asarray(path, float)
        t = np.linspace(0, 1, len(path))
        u = np.linspace(0, 1, rings)
        c = CubicSpline(t, path)(u)
        d = np.gradient(c, axis=0)
        d /= np.linalg.norm(d, axis=1, keepdims=True)
        r = np.interp(u, *np.array(radius).T)
        x = np.cross(d, [1., 0, 0])
        x /= np.linalg.norm(x, axis=1, keepdims=True)
        z = np.cross(d, x)
        a = np.linspace(0, 2 * np.pi, sides + 1)
        P = c[:, None] + r[:, None, None] * (x[:, None] * np.cos(a)[:, None] + z[:, None] * np.sin(a)[:, None])
        self.P, self.F = _grid(P, True)
        self.N = smooth_normals(self.P, self.F)
        v = 1 - np.abs(((a / np.pi + 1) % 2) - 1)
        self.UV = np.stack([np.repeat(u[:, None], len(a), 1), np.repeat(v[None], rings, 0)], 2).reshape(-1, 2).clip(.004, .996)
        self.size, self.t = size, np.repeat(u, len(a))
        self.img = np.asarray(Image.open(picture).convert("RGB").resize(size, Image.LANCZOS), float) / 255
        self.curve = lambda q: CubicSpline(t, path)(q)
