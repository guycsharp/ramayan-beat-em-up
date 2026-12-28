"""Meshes: skin from fields, hard parts (weapons, jewels, cloth strips), and painted regions."""
import numpy as np
from .field import surface, rot
from .simplify import simplify

DETAIL = [1.0]  # segments used by round hard parts; lower for ordinary enemies


def seg(n, least=5):
    return max(int(round(n * DETAIL[0])), least)


class Mesh:
    """P positions, N normals, W bone weights, S shade 0..1 per vertex; F triangles, C colour per face."""

    def __init__(self, P, N, W, S, F, C):
        self.P, self.N, self.W, self.S, self.F, self.C = P, N, W, S, F, C

    @staticmethod
    def join(ms):
        off = np.cumsum([0] + [len(m.P) for m in ms])
        return Mesh(*[np.concatenate([getattr(m, a) for m in ms]) for a in "PNWS"],
                    np.concatenate([m.F + o for m, o in zip(ms, off)]), np.concatenate([m.C for m in ms]))

    def paint(self, fn, color, only=None):
        """Colour the region where fn(P) > 0, cutting triangles so the border is crisp."""
        s = np.asarray(fn(self.P), float)
        s = np.where(np.abs(s) < 1e-7, 1e-7, s)
        F, C = self.F, self.C
        ok = np.ones(len(F), bool) if only is None else np.isin(C, only)
        pos = s[F] > 0
        n = pos.sum(1)
        C = C.copy()
        C[ok & (n == 3)] = color
        cut = np.flatnonzero(ok & (n > 0) & (n < 3))
        if not len(cut):
            self.C = C
            return self
        f, p, m = F[cut], pos[cut], n[cut]
        lone = np.where(m == 1, p.argmax(1), (~p).argmax(1))
        r = np.arange(len(cut))
        a, b, c = f[r, lone], f[r, (lone + 1) % 3], f[r, (lone + 2) % 3]
        edges = np.sort(np.concatenate([np.stack([a, b], 1), np.stack([a, c], 1)]), 1)
        ue, inv = np.unique(edges, axis=0, return_inverse=True)
        inv = inv.reshape(-1)
        t = s[ue[:, 0]] / (s[ue[:, 0]] - s[ue[:, 1]])
        t = np.clip(t, .02, .98)

        def mix(A):
            tt = t.reshape(-1, *[1] * (A.ndim - 1))
            return np.concatenate([A, A[ue[:, 0]] * (1 - tt) + A[ue[:, 1]] * tt])
        nv = len(self.P)
        self.P, self.N, self.W, self.S = mix(self.P), mix(self.N), mix(self.W), mix(self.S)
        ab, ac = inv[:len(cut)] + nv, inv[len(cut):] + nv
        lc = np.where(m == 1, color, C[cut])
        oc = np.where(m == 1, C[cut], color)
        keep = np.ones(len(F), bool)
        keep[cut] = False
        self.F = np.concatenate([F[keep], np.stack([a, ab, ac], 1), np.stack([ab, b, c], 1), np.stack([ab, c, ac], 1)])
        self.C = np.concatenate([C[keep], lc, oc, oc])
        return self

    def cull(self, fn):
        """Drop faces fully inside fn(P) > 0 (skin hidden under clothes)."""
        k = ~(np.asarray(fn(self.P))[self.F] > 0).all(1)
        self.F, self.C = self.F[k], self.C[k]
        return self


def skin(field, rig, box, h, color, soft=.02, target=None, hide=None, focus=None):
    P, F = surface(field, box[0], box[1], h)
    if hide is not None:
        F = F[~hide(P)[F].all(1)]
        used, F = np.unique(F, return_inverse=True)
        P, F = P[used], F.reshape(-1, 3)
    if target:
        P, F = simplify(P, F, int(target), None if focus is None else focus(P))
        for _ in range(2):
            P = P - np.clip(field(P), -h, h)[:, None] * field.grad(P) * .8
    N = field.grad(P)
    # cavity: concave creases darker, ridges lighter
    e = 1.1 * h
    lap = sum(field(P + e * a) + field(P - e * a) for a in np.eye(3)) / (e * e)
    size = np.linalg.norm(P.max(0) - P.min(0))
    cav = np.clip(lap * size * .006, -.22, .16)
    return Mesh(P, N, field.weights(P, rig, soft), .55 + cav, F, np.full(len(F), color))


def normals(P, F, crease):
    """Corner normals with hard edges above the crease angle. Returns unshared corners."""
    e = P[F]
    fn = np.cross(e[:, 1] - e[:, 0], e[:, 2] - e[:, 0])
    un = fn / (np.linalg.norm(fn, axis=1, keepdims=True) + 1e-15)
    _, key = np.unique(np.round(P, 6), axis=0, return_inverse=True)
    key = key.reshape(-1)[F]
    adj = {}
    for i, t in enumerate(key):
        for v in t:
            adj.setdefault(int(v), []).append(i)
    out = np.zeros((len(F), 3, 3))
    c = np.cos(np.radians(crease))
    for i, t in enumerate(key):
        for j, v in enumerate(t):
            a = np.array(adj[int(v)])
            a = a[un[a] @ un[i] > c]
            out[i, j] = fn[a].sum(0) if len(a) else un[i]
    out /= np.linalg.norm(out, axis=2, keepdims=True) + 1e-15
    return out


def hard(P, F, color, W, crease=40, shade=.55):
    """W: (V,B) weights. Normals are split at sharp edges."""
    P, F = np.asarray(P, float), np.asarray(F, int)
    a = P[F]
    F = F[np.linalg.norm(np.cross(a[:, 1] - a[:, 0], a[:, 2] - a[:, 0]), axis=1) > 1e-10]
    a = P[F]
    if (np.cross(a[:, 1] - P.mean(0), a[:, 2] - P.mean(0)) * (a[:, 0] - P.mean(0))).sum() < 0:
        F = F[:, ::-1]  # keep outsides facing out
    N = normals(P, F, crease).reshape(-1, 3)
    idx = F.reshape(-1)
    S = np.full(len(idx), shade) + .1 * N[:, 1]
    return Mesh(P[idx], N, W[idx], S, np.arange(len(idx)).reshape(-1, 3), np.full(len(F), color))


# ---- raw shapes: return (P, F, t) with t = position 0..1 along the shape ----
def tube(path, radii, sides=8, up=(0, 0, 1), closed=False, caps=True, phase=0.):
    path = np.asarray(path, float)
    n = len(path)
    R = np.asarray(radii, float)
    if R.ndim == 0:
        R = np.full(n, R)
    if R.ndim == 1:
        R = np.stack([R, R], 1)
    T = np.roll(path, -1, 0) - np.roll(path, 1, 0) if closed else np.gradient(path, axis=0)
    T /= np.linalg.norm(T, axis=1, keepdims=True) + 1e-12
    u = np.asarray(up, float)
    U = np.zeros((n, 3))
    for i in range(n):
        v = u - T[i] * (u @ T[i])
        if np.linalg.norm(v) < 1e-3:
            v = np.cross(T[i], [1, .3, .2])
        u = v / np.linalg.norm(v)
        U[i] = u
    V = np.cross(T, U)
    a = 2 * np.pi * (np.arange(sides) + phase) / sides
    ring = path[:, None] + (np.cos(a)[None, :, None] * V[:, None] * R[:, None, :1]
                            + np.sin(a)[None, :, None] * U[:, None] * R[:, None, 1:])
    P = ring.reshape(-1, 3)
    F = []
    for i in range(n if closed else n - 1):
        k = (i + 1) % n
        for j in range(sides):
            l = (j + 1) % sides
            F += [(i * sides + j, i * sides + l, k * sides + l), (i * sides + j, k * sides + l, k * sides + j)]
    t = np.repeat(np.linspace(0, 1, n), sides)
    if caps and not closed:
        P = np.concatenate([P, path[[0, -1]]])
        t = np.append(t, [0, 1])
        s, e = n * sides, n * sides + 1
        for j in range(sides):
            l = (j + 1) % sides
            F += [(s, l, j), (e, (n - 1) * sides + j, (n - 1) * sides + l)]
    return P, np.array(F), t


def ring(c, rx, rz, r, R=None, n=18, sides=5, squash=1.):
    n, sides = min(seg(n, 8), 16 if rx > .08 else 12), 4
    a = 2 * np.pi * np.arange(n) / n
    p = np.stack([rx * np.cos(a), 0 * a, -rz * np.sin(a)], 1)
    P, F, t = tube(p, np.full((n, 2), [r * 1.1, r * squash * 1.1]), sides, up=(0, 1, 0), closed=True)
    if R is not None:
        P = P @ np.asarray(R).T
    return P + np.asarray(c), F, t


def lathe(profile, n=16):
    """profile: (radius, y) from bottom to top, spun around Y."""
    n = seg(n, 6)
    pr = np.asarray(profile, float)
    P, F, t = tube(np.stack([0 * pr[:, 0], pr[:, 1] + np.arange(len(pr)) * 1e-7, 0 * pr[:, 0]], 1),
                   np.maximum(pr[:, 0], 1e-5), n)
    return P, F, t


def ball(c, r, n=10):
    n = max(n if n < 7 else int(n * .9), 5)
    a = np.linspace(-np.pi / 2, np.pi / 2, max(n // 2 + 1, 4))
    P, F, t = lathe(np.stack([np.cos(a), np.sin(a)], 1), n)
    return P * np.asarray(r) + np.asarray(c), F, t


def plate(poly, thick, bevel=.0):
    """Star-shaped XY outline (counter-clockwise), thickness along Z, sharp rim when bevel = 1."""
    poly = np.asarray(poly, float)
    n = len(poly)
    c = poly.mean(0)
    inner = c + (poly - c) * (1 - .35 * bevel)
    z = thick / 2
    P = np.concatenate([np.c_[inner, np.full(n, z)], np.c_[inner, np.full(n, -z)],
                        np.c_[poly, np.full(n, z * (1 - bevel))], np.c_[poly, np.full(n, -z * (1 - bevel))], [[*c, z], [*c, -z]]])
    F = []
    for i in range(n):
        j = (i + 1) % n
        F += [(4 * n, i, j), (4 * n + 1, n + j, n + i),
              (i, 2 * n + i, 2 * n + j), (i, 2 * n + j, j),
              (2 * n + i, 3 * n + i, 3 * n + j), (2 * n + i, 3 * n + j, 2 * n + j),
              (3 * n + i, n + i, n + j), (3 * n + i, n + j, 3 * n + j)]
    return P, np.array(F), np.zeros(len(P))


def place(shape, R=None, at=(0, 0, 0), s=1.):
    P, F, t = shape
    P = P * s
    if R is not None:
        R = np.asarray(R)
        P = P @ R.T
        if np.linalg.det(R) < 0:
            F = F[:, ::-1]
    return P + np.asarray(at), F, t
