"""A sea serpent: its coils lie under water, neck and head stand out of it. The neck is one row of bones along the painted S curve."""
import numpy as np
from scipy.interpolate import PchipInterpolator, CubicSpline
from .body import Figure
from .field import rot
from .pose import FPS, bake
from .sculpt import smoothstep
from .sculptfig import SculptFigure

NAMES = ("Hips", "Spine", "Chest", "UpperChest", "Neck", "Neck2", "Head")
N = len(NAMES)
BASE = dict(at=(0, 0, 0), turn=(0, 0, 0), bend=(0,) * N, sway=(0,) * N, roll=(0,))


class Serpent(SculptFigure):
    """path: (height, depth) of every bone and of the snout, fractions of the sculpt's height. water: height of the water line, which becomes the origin."""

    def __init__(self, body, height, path, water):
        Figure.__init__(self, height=height, budget=20000)
        self.H, self.part, self.water = height, body, water
        self.parts, self.used, self.halfway = [], 0, []
        body.P[:, 1] -= water
        self.path = np.array([(0, y - water, z) for y, z in path], float)
        for i, n in enumerate(NAMES):
            self.rig.add(n, NAMES[i - 1] if i else None, self.path[i] * height)
        self.u = height

    def animate(self, clips):
        return {n: bake(self.rig, *self.pose(keys, loop)) for n, (loop, keys) in clips.items()}

    def pose(self, keys, loop):
        """bend: degrees each piece leans further forward than painted; sway: sideways; both add up along the neck."""
        cur, rows, times = dict(BASE), [], []
        for t, d in keys:
            assert not set(d) - set(BASE), d
            cur = {**cur, **d}
            rows.append(cur)
            times.append(t)
        if loop:
            rows[-1] = rows[0]
        n = max(int(round(times[-1] * FPS)), 2) + 1
        x = np.linspace(0, times[-1], n)
        q = {}
        for k in BASE:
            Y = np.array([r[k] for r in rows], float)
            q[k] = CubicSpline(times, Y, bc_type="periodic")(x) if loop and len(times) > 2 else PchipInterpolator(times, Y)(x)
        rest = np.array(self.rig.pos)
        G, T = np.zeros((n, N, 3, 3)), np.zeros((n, N, 3))
        for f in range(n):
            R = rot(*q["turn"][f])
            for i in range(N):
                T[f, i] = rest[0] + q["at"][f] * self.H if i == 0 else T[f, i - 1] + R @ (rest[i] - rest[i - 1])
                R = R @ rot(q["bend"][f, i], q["sway"][f, i], q["roll"][f, 0] if i == N - 1 else 0)
                G[f, i] = R
        return G, T


def weights(P, c):
    """Every point follows the nearest piece of the path, blended along it; everything near the coils stays with them."""
    W = np.zeros((len(P), N))
    A, B = c.path[:-1], c.path[1:]
    p = P * [0, 1, 1]
    d = B - A
    t = np.clip(((p[:, None] - A) * d).sum(2) / (d * d).sum(1), 0, 1)
    near = np.linalg.norm(p[:, None] - A - t[..., None] * d, axis=2)
    i = near.argmin(1)
    r = np.arange(len(P))
    s = np.clip(i + t[r, i] - .5, 0, N - 1)
    i = np.minimum(np.floor(s).astype(int), N - 2)
    k = smoothstep(0, 1, s - i)
    W[r, i] += 1 - k
    W[r, i + 1] += k
    low = np.maximum(1 - smoothstep(-.10, .02, P[:, 1]), (P[:, 1] < .04) & (P[:, 2] < .12))
    W *= 1 - low[:, None]
    W[:, 0] += low
    return W + 1e-9
