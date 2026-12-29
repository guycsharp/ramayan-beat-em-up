"""Small enemies give up: they kneel, put the weapon down, raise both hands and may then run away without it."""
import numpy as np
from scipy.spatial.transform import Rotation, Slerp


def drops(c):
    """Gives every weapon its own bone, so that it can leave the hand. Remembers its shape: [(bone, points, shaft, thin side)]"""
    out = {}
    for i, (part, P, N, bone, slot) in enumerate(c.parts):
        if not isinstance(bone, str) or bone == "Spine":
            continue
        if bone in ("RightHand", "LeftHand"):
            side = bone[:-4]
            bone = c.rig.add("Weapon" + side, bone, c.grip[side])
            c.parts[i] = (part, P, N, bone, slot)
        at = c.rig[bone]
        w, V = np.linalg.eigh(np.cov((P - P.mean(0)).T))
        shaft, thin = V[:, 2], V[:, 0]
        out[bone] = (P, shaft * np.sign((P.mean(0) - at) @ shaft or 1), thin)
    return [(b, *v) for b, v in out.items()]


def lay(c, G, T, w):
    """w: 0 in the hand .. 1 lying flat on the ground, where the hand let go."""
    r = c.rig
    f0 = int(np.argmax(w > .001)) - 1
    for bone, P, shaft, thin in c.drops:
        i = r.index[bone]
        up = np.sign((G[f0, i] @ thin)[1]) or 1.
        side = np.sign(T[f0, i, 0]) or 1.
        a = np.array([.70 * side, 0, .714])
        goal = np.stack([a, np.cross([0, 1., 0], a), [0, 1., 0]], 1) @ np.stack([shaft, np.cross(thin * up, shaft), thin * up], 1).T
        q = (P - r[bone]) @ goal.T
        at = T[f0, i] * [1, 0, 1] + [0, .012 - q[:, 1].min(), 0]
        turn = Slerp([0, 1], Rotation.from_matrix([G[f0, i], goal]))
        kids = [j for j in range(len(r.names)) if r.parent[j] == i]
        for f in range(f0, len(w)):
            G[f, i] = turn(w[f]).as_matrix()
            T[f, i] = T[f0, i] * (1 - w[f]) + at * w[f]
            for j in kids:
                G[f, j], T[f, j] = G[f, i], T[f, i] + G[f, i] @ (r.pos[j] - r.pos[i])


def surrender(c, clips, knee=-.44, low=-.86):
    """Adds "yield" (1.2 s, ends still; the weapon is on the ground at .62 s) and "run_off" (loop, hands up, no weapon)."""
    from .clips import seq, walk
    c.drops = drops(c)
    c.extra = (*getattr(c, "extra", ()), ("lay", 0.), ("held", 1.))
    s = clips["idle"][1][0][1]
    legs = dict(hip=(0, knee, -.02), lf=(.14, 0, .34), rf=(.12, .04, -.50), lt=(0, 8), rt=(70, 8), hr=(0, 0, 0))
    down = dict(legs, sp=(34, 0, 0), hd=(-4, 0, 0), rh=(.30, low, .36), lh=(.42, low + .06, .30), rw=(.35, -.25, .9), lw=(.35, -.25, .9))
    up = dict(legs, sp=(8, 0, 0), hd=(20, 0, 0), rh=(.66, .74, .14), lh=(.66, .74, .14), rw=(.05, 1, .15), lw=(.05, 1, .15), re=(.7, -.7, -.1), le=(.7, -.7, -.1), two=0)
    clips["yield"] = seq(s, (.20, dict(hip=(0, -.14, -.05), sp=(22, 0, 0), hd=(4, 0, 0))), (.46, dict(down, lay=0.)), (.62, dict(down, lay=1.)), (.95, dict(up, sp=(4, 0, 0), hd=(10, 0, 0))), (1.2, up))
    w = walk({**s, "hr": (0, 0, 0), "sp": (14, 0, 0), "hd": (0, 0, 0), "rh": (.62, .76, .12), "lh": (.62, .76, .12), "rw": (.05, 1, .15), "lw": (.05, 1, .15), "re": (.7, -.7, -.1), "le": (.7, -.7, -.1), "two": 0}, T=.55, stride=.40, lift=.22, lean=12, arms=.8)
    clips["run_off"] = w[0], [(t, {**d, "held": .01}) for t, d in w[1]]
    return clips
