"""Reduce triangles while keeping the shape (quadric edge collapse)."""
import heapq
import numpy as np


def simplify(P, F, target, weight=None):
    """weight: per-vertex importance; higher keeps more detail there."""
    if len(F) <= target:
        return P, F
    P = P.copy()
    e = P[F]
    n = np.cross(e[:, 1] - e[:, 0], e[:, 2] - e[:, 0])
    a = np.linalg.norm(n, axis=1, keepdims=True)
    n = n / (a + 1e-15)
    pl = np.c_[n, -(n * e[:, 0]).sum(1)]
    K = np.einsum("fi,fj->fij", pl, pl) * a[:, :, None]
    Q = np.zeros((len(P), 4, 4))
    for i in range(3):
        np.add.at(Q, F[:, i], K)
    if weight is not None:
        Q *= weight[:, None, None]
    tris = [tuple(t) for t in F.tolist()]
    vf = [set() for _ in range(len(P))]
    for i, t in enumerate(tris):
        for v in t:
            vf[v].add(i)
    E = np.unique(np.sort(np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]), 1), axis=0)
    ver = [0] * len(P)
    alive = len(F)

    def costs(E):
        q = Q[E[:, 0]] + Q[E[:, 1]]
        A, B = P[E[:, 0]], P[E[:, 1]]
        C = np.stack([(A + B) / 2, A, B], 1)
        h = np.concatenate([C, np.ones((*C.shape[:2], 1))], 2)
        c = np.einsum("nki,nij,nkj->nk", h, q, h)
        k = c.argmin(1)
        r = np.arange(len(E))
        # the small length term keeps triangles even in flat areas
        return c[r, k] + 1e-5 * ((A - B) ** 2).sum(1) ** 1.5, C[r, k]
    c, X = costs(E)
    heap = [(ci, int(u), int(v), 0, 0, tuple(x)) for ci, (u, v), x in zip(c.tolist(), E, X.tolist())]
    heapq.heapify(heap)
    dead = set()
    while alive > target and heap:
        _, u, v, a_, b_, x = heapq.heappop(heap)
        if u in dead or v in dead or ver[u] != a_ or ver[v] != b_:
            continue
        shared = vf[u] & vf[v]
        nu = {w for t in vf[u] for w in tris[t]} - {u, v}
        nv = {w for t in vf[v] for w in tris[t]} - {u, v}
        if len(nu & nv) != len(shared) or len(nu | nv) < 4:
            continue
        ok = True
        for s, fs in ((u, vf[u] - shared), (v, vf[v] - shared)):
            for t in fs:
                i, j, k = tris[t]
                p = [P[i], P[j], P[k]]
                q = [x if w == s else y for w, y in zip((i, j, k), p)]

                def nrm(p):
                    ax, ay, az = p[1][0] - p[0][0], p[1][1] - p[0][1], p[1][2] - p[0][2]
                    bx, by, bz = p[2][0] - p[0][0], p[2][1] - p[0][1], p[2][2] - p[0][2]
                    return ay * bz - az * by, az * bx - ax * bz, ax * by - ay * bx
                m, o = nrm(p), nrm(q)
                d = m[0] * o[0] + m[1] * o[1] + m[2] * o[2]
                if d <= 0 or d * d < .12 * (m[0] ** 2 + m[1] ** 2 + m[2] ** 2) * (o[0] ** 2 + o[1] ** 2 + o[2] ** 2):
                    ok = False
                    break
            if not ok:
                break
        if not ok:
            continue
        P[u] = x
        Q[u] += Q[v]
        for t in shared:
            for w in tris[t]:
                vf[w].discard(t)
            tris[t] = None
        alive -= len(shared)
        for t in vf[v]:
            tris[t] = tuple(u if w == v else w for w in tris[t])
            vf[u].add(t)
        dead.add(v)
        ver[u] += 1
        nb = sorted({w for t in vf[u] for w in tris[t]} - {u})
        Eu = np.array([(u, w) for w in nb])
        c, X = costs(Eu)
        for ci, w, y in zip(c.tolist(), nb, X.tolist()):
            heapq.heappush(heap, (ci, u, w, ver[u], ver[w], tuple(y)))
    F = np.array([t for t in tris if t is not None])
    used, inv = np.unique(F, return_inverse=True)
    return P[used], inv.reshape(-1, 3)
