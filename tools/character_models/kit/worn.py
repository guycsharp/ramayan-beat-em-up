"""A bow worn across the body, which one hand can take off and use.

Bones: Bow (below UpperChest) carries the bow. Every animation says where it is, so the game only has to play the animation.
BowCord and BowString (below Bow) are the straight string that can be drawn. WornCord is the string lying across the chest.
Only one of the two strings has size 1 at any time, the other has size 0.01.
"""
import numpy as np
from scipy.spatial import ConvexHull
from scipy.spatial.transform import Rotation, Slerp
from .mesh import tube


def wear(c, part, L, wide, lean, at, torso, tilt=0., cord="#fff3d0", rad=.0085):
    """part: painted bow with its string side at +X. lean: degrees from upright, positive towards the left shoulder.
    at: where the middle of the bow sits on the back, metres. torso: points of the body the string lies on, metres."""
    from .field import rot
    tips = [part.P[np.abs(part.P[:, 1] - y) < .02][:, 0].mean() for y in (.09, .91)]
    mid = part.P[np.abs(part.P[:, 1] - .5) < .03][:, 0].mean()
    sx = (np.mean(tips) - mid) * L * wide
    # bow axes: x to the string, y along the bow. On the back x points forwards.
    R = rot(0, 0, -lean) @ rot(tilt, 0, 0) @ np.array([[0, 0, -1.], [0, 1, 0], [1, 0, 0]])
    at = np.array(at, float)
    r = c.rig
    r.add("Bow", "UpperChest", at)
    c.attach(part, R, at - R @ [mid * L * wide, .5 * L, 0], [L * wide, L, L * wide], "Bow")
    a, b, m = (at + R @ v for v in ([sx, -.41 * L, 0], [sx, .41 * L, 0], [sx, 0, 0]))
    r.add("BowCord", "Bow", m)
    r.add("BowString", "BowCord", m)
    c.props["string"] = "BowString"
    P, F, t = tube(np.stack([a, m, b]), rad, 4)

    def follow(P, t):
        k = (1 - np.abs(np.clip(t, 0, 1) - .5) * 2)[:, None]
        return r.one("BowCord", len(P)) * (1 - k) + r.one("BowString", len(P)) * k
    c.add((P, F, t), cord, follow, 180, .85)
    # string on the body: the tight loop around a slice of the torso, front half
    y, n = R[:, 1], R[:, 2]
    x = np.cross(y, n)
    q = torso[np.abs((torso - at) @ n) < .03] - at
    q = np.stack([q @ x, q @ y], 1)
    ends = np.stack([(a - at) @ np.stack([x, y], 1), (b - at) @ np.stack([x, y], 1)])
    q = np.concatenate([ends, q[(q[:, 1] > ends[0, 1]) & (q[:, 1] < ends[1, 1])]])
    h = list(ConvexHull(q).vertices)
    k = h.index(0)
    h = h[k:] + h[:k]
    e = h.index(1)
    ways = [h[:e + 1], [0] + h[e:][::-1]]
    path = q[max(ways, key=lambda w: q[w][:, 0].mean())]
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))]
    s = np.linspace(0, d[-1], 15)
    path = np.stack([np.interp(s, d, path[:, i]) for i in (0, 1)], 1)
    path[1:-1, 0] += .010
    c.rig.add("WornCord", "UpperChest", at + x * path[7, 0] + y * path[7, 1])
    c.add(tube(at + path[:, :1] * x + path[:, 1:] * y, rad, 5), cord, "WornCord", 180, .85)
    c.worn = dict(rest=R, at=at, hand=c.held("Left") @ rot(0, 180, 0), grip=c.grip["Left"])


def carry(c, G, T, take):
    """take 0: on the back. take 1: in the left hand. In between the bow travels from one to the other."""
    w, r = c.worn, c.rig
    b, h, u = r.index["Bow"], r.index["LeftHand"], r.index["UpperChest"]
    rest = np.array(r.pos)
    for f, t in enumerate(take):
        if t > 0:
            t = np.clip(t, 0, 1)
            Gh = G[f, h] @ w["hand"] @ w["rest"].T
            Th = T[f, h] + G[f, h] @ (w["grip"] - rest[h])
            G[f, b] = Slerp([0, 1], Rotation.from_matrix([G[f, b], Gh]))(t).as_matrix()
            T[f, b] = T[f, b] * (1 - t) + Th * t + G[f, u] @ [.30 * c.u * np.sin(np.pi * t), 0, 0]
        for k in ("BowCord", "BowString"):
            i, p = r.index[k], r.parent[r.index[k]]
            G[f, i], T[f, i] = G[f, b], T[f, p] + G[f, p if p != b else b] @ (rest[i] - rest[p])
