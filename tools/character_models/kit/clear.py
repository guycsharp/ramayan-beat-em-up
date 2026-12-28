"""Keeps a long weapon above the ground: it tilts and rolls inside the fist, as little and as smoothly as possible."""
import numpy as np
from scipy.ndimage import gaussian_filter1d
from scipy.spatial import ConvexHull
from scipy.spatial.transform import Rotation

TILT = np.radians(np.arange(-90, 91, 6.))
ROLL = np.radians(np.arange(-90, 91, 10.))


def clear(rig, G, T, bone, points, axis, margin=.03):
    """bone turns about its own origin. points, axis: the weapon and its shaft direction in the rest pose."""
    i = rig.index[bone]
    q = points[ConvexHull(points).vertices] - rig.pos[i]
    low = lambda g, t: (q @ g.T)[:, 1].min() + t[1]
    if min(low(g, t) for g, t in zip(G[:, i], T[:, i])) > -.02:
        return
    a, r = [x.ravel() for x in np.meshgrid(TILT, ROLL, indexing="ij")]
    n = len(G)
    shaft = G[:, i] @ axis
    side = np.cross(shaft, [0, 1., 0])
    side /= np.linalg.norm(side, axis=1, keepdims=True) + 1e-9
    for f in range(1, n):  # do not flip when the shaft passes upright
        if side[f] @ side[f - 1] < 0:
            side[f] *= -1
    turn = lambda f, a, r: Rotation.from_rotvec(np.multiply.outer(a, side[f])) * Rotation.from_rotvec(np.multiply.outer(r, shaft[f]))
    cost = np.zeros((n, len(a)))
    for f in range(n):
        R = turn(f, a, r).as_matrix() @ G[f, i]
        y = np.einsum("sj,pj->sp", R[:, 1], q).min(1) + T[f, i, 1]
        cost[f] = np.maximum(margin - y, 0) * 400 + a ** 2 + .15 * r ** 2
    step = 8 * ((a[:, None] - a) ** 2 + .3 * (r[:, None] - r) ** 2)
    best, back = cost[0] + 1e6 * (np.arange(len(a)) != cost[0].argmin()), []  # clips that follow each other share this pose
    for f in range(1, n):
        s = best[:, None] + step
        back.append(s.argmin(0))
        best = s.min(0) + cost[f]
    k = [cost[-1].argmin()]
    for b in back[::-1]:
        k.append(b[k[-1]])
    k = np.array(k[::-1])
    A, B = (gaussian_filter1d(v[k], 1.0, mode="nearest") for v in (a, r))
    for f in range(n):
        G[f, i] = turn(f, A[f], B[f]).as_matrix() @ G[f, i]
