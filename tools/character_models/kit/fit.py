"""Turns one sculpted T- or A-pose figure into a skinned T-pose figure, from joint positions read off its painting."""
import numpy as np
from .field import SIDES
from .sculpt import smoothstep
from .sculptfig import limb

unit = lambda v: v / (np.linalg.norm(v) + 1e-9)


def turn(a, b):
    """Smallest rotation taking direction a to direction b."""
    a, b = unit(a), unit(b)
    v, w = np.cross(a, b), 1 + a @ b
    K = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]])
    return np.eye(3) + K + K @ K / w


def depth(P, joints):
    """Joints given as (x, y) get the middle depth of the body there."""
    out = {}
    for n, j in joints.items():
        j = np.array(j, float)
        if len(j) == 2:
            q = P[np.hypot(np.abs(P[:, 0]) - j[0], P[:, 1] - j[1]) < .05]
            j = np.array([*j, (np.percentile(q[:, 2], 5) + np.percentile(q[:, 2], 95)) / 2 if len(q) else 0.])
        out[n] = j
    return out


def arm_masks(P, j, head, reach, m, grip=None):
    """How much each point belongs to an arm (either side), and its split into upper arm, forearm and hand."""
    a, b, h = j["UpperArm"], j["LowerArm"], j["Hand"]
    Q = np.stack([np.abs(P[:, 0]), P[:, 1], P[:, 2]], 1)
    u = unit(h - a)
    t = (Q - a) @ u
    near = np.linalg.norm(Q - a - t[:, None] * u, axis=1)
    arm = smoothstep(-m, m, t) * (1 - smoothstep(reach, reach * 1.2, near)) * (1 - head)
    arm = arm * np.maximum(smoothstep(a[0] - .006, a[0] + .014, Q[:, 0]), smoothstep(a[1] - .07, a[1] - .04, Q[:, 1]))
    low = .29 if grip is None else min(.29, grip[1] - .16)
    # everything out past the elbow is arm, however big the fist
    arm = np.maximum(arm, smoothstep(b[0] - .01, b[0] + .03, Q[:, 0]) * (Q[:, 1] > low) * (1 - head))
    l1, l2 = np.linalg.norm(b - a), np.linalg.norm(h - b)
    parts = limb(t, [l1, l1 + l2], .02)
    if grip is not None:  # a hanging paw: everything past the wrist, seen along the paw itself, is hand
        k = smoothstep(-.012, .012, (Q - h) @ unit(np.asarray(grip) - h)) * smoothstep(l1 * .9, l1 * 1.1, t)
        parts = [parts[0] * (1 - k), (parts[1] + parts[2]) * (1 - k), k]
        arm = np.maximum(arm, k * smoothstep(b[0] - .055, b[0] - .045, Q[:, 0]) * (Q[:, 1] > low) * (1 - head))
    return arm, parts


def soften(M, P, F, times=6):
    """Average values over neighbouring points; M is (points, values)."""
    from scipy.sparse import coo_matrix, diags
    _, k = np.unique(np.round(P, 5), axis=0, return_inverse=True)
    k = k.reshape(-1)
    e = np.concatenate([k[F[:, [0, 1]]], k[F[:, [1, 2]]], k[F[:, [2, 0]]]])
    e = np.concatenate([e, e[:, ::-1]])
    n = k.max() + 1
    A = coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), (n, n)).tocsr()
    A.data[:] = 1
    A = diags(1 / np.maximum(np.asarray(A.sum(1)).ravel(), 1)) @ A
    m = np.zeros((n, M.shape[1]))
    m[k] = M
    for _ in range(times):
        m = .5 * m + .5 * (A @ m)
    return m[k]


def straighten(P, N, j, grip, arm, parts):
    """Rotate each arm piece so the arm lies along x. Returns new points, normals, joints and grip."""
    a, b, h, g = j["UpperArm"], j["LowerArm"], j["Hand"], np.array(grip, float)
    x = np.array([1., 0, 0])
    R = [turn(b - a, x), turn(h - b, x), turn(g - h, x)]
    b2 = a + x * np.linalg.norm(b - a)
    h2 = b2 + x * np.linalg.norm(h - b)
    g2 = h2 + x * np.linalg.norm(g - h)
    s = np.where(P[:, :1] < 0, -1., 1.)
    mir = np.concatenate([s, np.ones((len(P), 2))], 1)
    Q, M = P * mir, N * mir
    q, n = Q * (1 - arm[:, None]), M * (1 - arm[:, None])
    for w, r, o, to in zip(parts, R, (a, b, h), (a, b2, h2)):
        k = (arm * w)[:, None]
        q = q + ((Q - o) @ r.T + to) * k
        n = n + (M @ r.T) * k
    n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-9
    return q * mir, n * mir, {**j, "LowerArm": b2, "Hand": h2}, g2


def weights(P0, j, arm, parts, rig, head, cloth=None, hem=.2, sash=None, tail=None, top=None):
    """P0: points in the painted pose. Masks are arrays over the points."""
    W = np.zeros((len(P0), len(rig.names)))
    s, y, z = P0.T
    x = np.abs(s)

    def put(b, w):
        W[:, rig.index[b]] += w
    top = np.zeros(len(P0)) if top is None else top * head
    put("Head", head - top)
    if top.any():
        put("Topknot1", top)
    for side, k in SIDES:
        m = arm * (s * k > 0)
        for b, w in zip(("UpperArm", "LowerArm", "Hand"), parts):
            put(side + b, m * w)
    body = np.clip(1 - head - arm, 0, 1)
    if tail is not None:
        put("Tail1", body * tail)
        body = body * (1 - tail)
    hy, uy = j["Hips"][1], j["UpperLeg"][1]
    low = body * smoothstep(hy + .055, hy + .015, y)
    up = body - low
    a, b, d = limb(y, [(j["Chest"][1] + j["Spine"][1]) / 2, (j["UpperChest"][1] + j["Chest"][1]) / 2], .025)
    neck = smoothstep(j["Neck"][1] - .01, j["Neck"][1] + .015, y) * (x < .08)
    put("Neck", up * neck)
    for n, w in (("Spine", a), ("Chest", b), ("UpperChest", d)):
        put(n, up * (1 - neck) * w)
    if sash is not None:
        hang = low * sash * smoothstep(hy + .02, hy - .01, y)
        i = np.clip((hy - y) / (hy - hem) * 3 - .5, 0, 2)
        for n in range(3):
            put(f"Sash{n + 1}", hang * np.clip(1 - np.abs(i - n), 0, 1))
        low = low - hang
    leg = smoothstep(uy + .035, uy - .055, y)
    if cloth is not None:
        leg = np.where(cloth > .5, .5 * smoothstep(uy + .06, uy - .05, y), leg)
    put("Hips", low * (1 - leg))
    ul, ll, ft = limb(-y, [-j["LowerLeg"][1], -j["Foot"][1] - .005], .016)
    toe = ft * smoothstep(j["Toes"][2] - .015, j["Toes"][2] + .015, z)
    for side, k in SIDES:
        m = low * leg * smoothstep(-.014, .014, s * k)
        for b, w in (("UpperLeg", ul), ("LowerLeg", ll), ("Foot", ft - toe), ("Toes", toe)):
            put(side + b, m * w)
    return np.maximum(W, 0) + 1e-9
