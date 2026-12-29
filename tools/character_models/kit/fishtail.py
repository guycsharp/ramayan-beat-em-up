"""A fish tail for a figure whose legs were never sculpted: a chain of bones from the hips down, posed by hand and resting on the ground."""
import numpy as np
from .field import rot

N = 5
SIT = (-14, 4, 34, 66, 82)  # how far each piece bends back, degrees from hanging straight down
REST = (("fin", tuple(float(v) for v in SIT)), ("side", (0.,)), ("wave", (0.,)), ("beats", (1.,)), ("ground", (1.,)))


def tail(c, top, bottom, z, thick=.035):
    """top, bottom: heights where the tail starts and ends; z: depth of its middle, all fractions of height.
    thick: how far the flesh of the fluke reaches below its bones; negative when the sculpted tail curves up."""
    c.fin_thick = thick
    c.fin_y = np.linspace(top, bottom, N + 1)
    for i in range(N):
        c.rig.add(f"Fin{i + 1}", f"Fin{i}" if i else "Hips", np.array([0, c.fin_y[i], z]) * c.H)
    c.fin_len = (c.fin_y[0] - c.fin_y[-1]) / N * c.H
    c.extra, c.after = REST, pose


def weights(base):
    """Whatever hangs on hips and legs below the start of the tail follows the tail instead."""
    names = ["Hips"] + [s + b for s in ("Left", "Right") for b in ("UpperLeg", "LowerLeg", "Foot", "Toes")]

    def go(P, c):
        W = np.asarray(base(P, c)).copy()
        ids = [c.rig.index[n] for n in names]
        m = W[:, ids].sum(1)
        W[:, ids] = 0
        t = (c.fin_y[0] - P[:, 1]) / (c.fin_y[0] - c.fin_y[1]) - .5  # 0 at the middle of the first piece
        t = np.clip(t, -1, N - 1)
        a = np.floor(t).astype(int)
        k = t - a
        bones = np.array([c.rig.index["Hips"]] + [c.rig.index[f"Fin{i + 1}"] for i in range(N)])
        r = np.arange(len(P))
        W[r, bones[a + 1]] += m * (1 - k)
        W[r, bones[np.minimum(a + 2, N)]] += m * k
        return W
    return go


def pose(c, G, T, q):
    r, n = c.rig, len(G)
    I = r.index
    ids = [I[f"Fin{i + 1}"] for i in range(N)]
    for f in range(n):
        up = np.clip(G[f, I["Hips"]][1, 1] * 2 - .6, 0, 1)  # 1 standing, 0 lying
        ph = 2 * np.pi * f / max(n - 1, 1) * round(float(q["beats"][f, 0]))
        for i, b in enumerate(ids):
            p = r.parent[b]
            T[f, b] = T[f, p] + G[f, p] @ (r.pos[b] - r.pos[p])
            a = q["fin"][f, i] * (.15 + .85 * up) + q["wave"][f, 0] * (.3 + .25 * i) * np.sin(ph - .8 * i)
            G[f, b] = G[f, I["Hips"]] @ rot(0, q["side"][f, 0] * (i + 1) / N, 0) @ rot(a, 0, 0)
        tips = np.array([T[f, b] + G[f, b] @ [0, -c.fin_len, 0] for b in ids])
        T[f, :, 1] -= (min(tips[:, 1].min(), T[f, ids, 1].min()) - c.fin_thick * c.H) * up * q["ground"][f, 0]
