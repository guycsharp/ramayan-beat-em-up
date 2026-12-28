"""Soft shapes: a body is a set of rounded primitives blended into one skin."""
import numpy as np

SIDES = (("Left", 1.0), ("Right", -1.0))


def _smin(a, b, k):
    if k <= 0:
        return np.minimum(a, b)
    h = np.maximum(k - np.abs(a - b), 0) / k
    return np.minimum(a, b) - h * h * k * 0.25


def rot(x=0, y=0, z=0):
    """Rotation matrix from degrees, applied Z, then X, then Y."""
    x, y, z = np.radians([x, y, z])
    cx, sx, cy, sy, cz, sz = np.cos(x), np.sin(x), np.cos(y), np.sin(y), np.cos(z), np.sin(z)
    rx = np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]])
    ry = np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]])
    rz = np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]])
    return ry @ rx @ rz


class Field:
    """Signed distance field. A '*' in a bone name mirrors the shape to both sides."""

    def __init__(self):
        self.items, self.disp = [], []

    def _add(self, make, bone, op, k):
        if "*" in bone:
            for side, s in SIDES:
                self.items.append((make(np.array([s, 1.0, 1.0]), s), op, k, bone.replace("*", side)))
        else:
            self.items.append((make(np.ones(3), 1.0), op, k, bone))
        return self

    def ell(self, bone, c, r, k=.03, op="+", r3=None):
        c, r = np.asarray(c, float), np.broadcast_to(np.asarray(r, float), 3)
        inv = None if r3 is None else np.asarray(r3).T

        def make(m, s):
            def f(p):
                q = p * m - c
                if inv is not None:
                    q = q @ inv.T
                k0 = np.sqrt(((q / r) ** 2).sum(1)) + 1e-9
                k1 = np.sqrt(((q / r ** 2) ** 2).sum(1)) + 1e-9
                return k0 * (k0 - 1) / k1
            return f
        return self._add(make, bone, op, k)

    def cap(self, bone, a, b, ra, rb=None, k=.03, op="+"):
        a, b = np.asarray(a, float), np.asarray(b, float)
        rb = ra if rb is None else rb
        ab = b - a
        L = max(ab @ ab, 1e-12)

        def make(m, s):
            def f(p):
                q = p * m - a
                t = np.clip(q @ ab / L, 0, 1)
                return np.sqrt(((q - t[:, None] * ab) ** 2).sum(1)) - (ra + (rb - ra) * t)
            return f
        return self._add(make, bone, op, k)

    def chain(self, bone, pts, radii, k=.01, op="+"):
        for i in range(len(pts) - 1):
            self.cap(bone, pts[i], pts[i + 1], radii[i], radii[i + 1], k, op)
        return self

    def __call__(self, p):
        d = np.full(len(p), 1e3)
        for f, op, k, _ in self.items:
            v = f(p)
            d = _smin(d, v, k) if op == "+" else -_smin(-d, v, k)
        for g in self.disp:
            d = d - g(p)
        return d

    def grad(self, p, e=.003):
        g = np.stack([self(p + e * a) - self(p - e * a) for a in np.eye(3)], 1)
        return g / (np.linalg.norm(g, axis=1, keepdims=True) + 1e-9)

    def weights(self, p, rig, soft):
        d = np.full((len(p), len(rig.names)), 1e3)
        for f, op, _, bone in self.items:
            if op == "+":
                j = rig.index[bone]
                d[:, j] = np.minimum(d[:, j], f(p))
        return np.exp(-(d - d.min(1, keepdims=True)) / soft)


def surface(field, lo, hi, h):
    """Vectorised surface nets, then snapped onto the true surface."""
    lo, hi = np.asarray(lo, float), np.asarray(hi, float)
    n = np.maximum(np.ceil((hi - lo) / h).astype(int) + 1, 3)
    ax = [lo[i] + h * np.arange(n[i]) for i in range(3)]
    grid = np.stack(np.meshgrid(*ax, indexing="ij"), -1).reshape(-1, 3)
    D = field(grid).reshape(n)
    c = n - 1
    acc, cnt = np.zeros((*c, 3)), np.zeros(c)
    base = np.stack(np.meshgrid(*[np.arange(v) for v in c], indexing="ij"), -1).astype(float)
    for a in range(3):
        o1, o2 = [i for i in range(3) if i != a]
        for u in (0, 1):
            for v in (0, 1):
                s0 = [slice(0, c[i]) for i in range(3)]
                s0[o1], s0[o2] = slice(u, c[o1] + u), slice(v, c[o2] + v)
                s1 = list(s0)
                s1[a] = slice(1, c[a] + 1)
                d0, d1 = D[tuple(s0)], D[tuple(s1)]
                x = (d0 < 0) != (d1 < 0)
                t = np.where(x, d0 / np.where(x, d0 - d1, 1), 0)
                off = base.copy()
                off[..., o1] += u
                off[..., o2] += v
                off[..., a] += t
                acc += off * x[..., None]
                cnt += x
    act = cnt > 0
    ids = np.full(c, -1)
    ids[act] = np.arange(act.sum())
    P = acc[act] / cnt[act][:, None] * h + lo
    quads = []
    ins = D < 0
    for a in range(3):
        b, d = (a + 1) % 3, (a + 2) % 3
        s0 = [slice(1, c[i]) for i in range(3)]
        s0[a] = slice(0, c[a])
        s1 = list(s0)
        s1[a] = slice(1, c[a] + 1)
        cross = ins[tuple(s0)] != ins[tuple(s1)]
        w = np.argwhere(cross)
        if not len(w):
            continue
        flip = ~ins[tuple(s0)][cross]
        w[:, b] += 1
        w[:, d] += 1
        eb, ed = np.eye(3, dtype=int)[b], np.eye(3, dtype=int)[d]
        q = np.stack([ids[tuple((w - x * eb - y * ed).T)] for x, y in ((1, 1), (0, 1), (0, 0), (1, 0))], 1)
        q[flip] = q[flip][:, ::-1]
        quads.append(q)
    Q = np.concatenate(quads)
    for _ in range(3):
        P = P - np.clip(field(P), -h, h)[:, None] * field.grad(P) * .8
    d1 = ((P[Q[:, 0]] - P[Q[:, 2]]) ** 2).sum(1)
    d2 = ((P[Q[:, 1]] - P[Q[:, 3]]) ** 2).sum(1)
    F = np.where((d1 < d2)[:, None, None], Q[:, [[0, 1, 2], [0, 2, 3]]], Q[:, [[0, 1, 3], [1, 2, 3]]]).reshape(-1, 3)
    e = P[F]
    area = np.linalg.norm(np.cross(e[:, 1] - e[:, 0], e[:, 2] - e[:, 0]), axis=1)
    return P, F[area > 1e-9]
